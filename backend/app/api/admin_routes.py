from __future__ import annotations

import io
import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.agents.orchestrator import orchestrator
from app.core.config import get_settings
from app.core.database import get_db
from app.core.guardrails import check_sensitive_input
from app.core.security import create_access_token, get_current_user, require_roles, verify_password
from app.models import (
    Announcement,
    AnnouncementVersion,
    AuditLog,
    ContactInquiry,
    Document,
    DocumentChunk,
    FAQ,
    FeedbackEntry,
    InteractionLog,
    MythEntry,
    Quiz,
    QuizAttempt,
    QuizQuestion,
    SystemSetting,
    User,
)
from app.schemas import (
    AnnouncementCreate,
    AnnouncementReview,
    DocumentCreate,
    DocumentStatusUpdate,
    FAQCreate,
    LoginRequest,
    LoginResponse,
    QuizCreate,
    QuizQuestionCreate,
    SettingUpdate,
    UserPublic,
)
from app.services.n8n_client import dispatch_n8n_event
from app.services.rag import index_document, reindex_all_documents

router = APIRouter(tags=["Admin Portal & RBAC"])
settings = get_settings()


def _audit(
    db: Session,
    user: User,
    action: str,
    resource_type: str,
    resource_id: str | int | None = None,
    details: str | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_user_id=user.id,
            actor_email=user.email,
            actor_role=user.role,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id) if resource_id is not None else None,
            details=details,
        )
    )


def _slugify(value: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return s[:120] or f"item-{int(datetime.now().timestamp())}"


@router.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.strip().lower()).first()
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    user.last_login_at = datetime.now(timezone.utc)
    _audit(db, user, "auth_login", "user", user.id, "Successful admin login")
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id), "role": user.role, "email": user.email})
    return LoginResponse(access_token=token, user=UserPublic.model_validate(user))


@router.get("/auth/me", response_model=UserPublic)
def get_me(current_user: User = Depends(get_current_user)):
    return UserPublic.model_validate(current_user)


@router.get("/admin/analytics")
def get_analytics(
    _user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer", "analyst"])),
    db: Session = Depends(get_db),
):
    logs = db.query(InteractionLog).all()
    by_language = Counter(l.language for l in logs)
    by_module = Counter(l.module for l in logs)
    by_outcome = Counter(l.outcome for l in logs)
    myth_verdicts = Counter(l.outcome for l in logs if l.module == "myth_buster")

    # Daily trend over last 14 days
    today = datetime.now(timezone.utc).date()
    daily_counts: dict[str, int] = {(today - timedelta(days=i)).isoformat(): 0 for i in range(13, -1, -1)}
    for l in logs:
        if l.created_at:
            key = l.created_at.date().isoformat()
            if key in daily_counts:
                daily_counts[key] += 1

    quiz_attempts = db.query(QuizAttempt).all()
    avg_quiz_pct = (
        round(sum(a.percentage for a in quiz_attempts) / len(quiz_attempts), 1)
        if quiz_attempts
        else 0.0
    )

    feedback = db.query(FeedbackEntry).all()
    avg_rating = (
        round(sum(f.rating for f in feedback) / len(feedback), 2) if feedback else 0.0
    )

    return {
        "totals": {
            "interactions": len(logs),
            "approved_documents": db.query(Document).filter(Document.status == "approved").count(),
            "total_chunks": db.query(DocumentChunk).count(),
            "published_announcements": db.query(Announcement).filter(Announcement.status == "published").count(),
            "pending_announcements": db.query(Announcement).filter(Announcement.status == "pending_review").count(),
            "approved_faqs": db.query(FAQ).filter(FAQ.status == "approved").count(),
            "myth_entries": db.query(MythEntry).count(),
            "quiz_attempts": len(quiz_attempts),
            "avg_quiz_score_pct": avg_quiz_pct,
            "feedback_count": len(feedback),
            "avg_feedback_rating": avg_rating,
            "blocked_pii_events": by_outcome.get("blocked_pii", 0),
        },
        "by_language": [{"name": k, "count": v} for k, v in by_language.items()],
        "by_module": [{"name": k, "count": v} for k, v in by_module.items()],
        "myth_verdicts": [{"name": k, "count": v} for k, v in myth_verdicts.items()],
        "daily_trend": [{"date": d, "count": c} for d, c in daily_counts.items()],
        "privacy_note": "All analytics are strictly aggregate with hashed client keys and zero stored personal census responses.",
    }


# === Documents & RAG ===
@router.get("/admin/documents")
def admin_list_documents(
    _user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer", "analyst"])),
    db: Session = Depends(get_db),
):
    docs = db.query(Document).order_by(Document.updated_at.desc(), Document.id.desc()).all()
    return [
        {
            "id": d.id,
            "title": d.title,
            "source_org": d.source_org,
            "source_url": d.source_url,
            "category": d.category,
            "language": d.language,
            "jurisdiction": d.jurisdiction,
            "version": d.version,
            "status": d.status,
            "is_demo": d.is_demo,
            "chunk_count": d.chunk_count,
            "summary": d.summary,
            "content_hash": d.content_hash[:12] if d.content_hash else None,
            "updated_at": d.updated_at.isoformat() if d.updated_at else None,
        }
        for d in docs
    ]


@router.post("/admin/documents")
def admin_create_document(
    payload: DocumentCreate,
    user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer"])),
    db: Session = Depends(get_db),
):
    safety = orchestrator.content.check_content_safety(payload.raw_content)
    if not safety["safe"]:
        raise HTTPException(
            status_code=400,
            detail=f"Content blocked by safety guardrail: {safety['reasons']}",
        )
    # Only reviewer or super_admin may directly publish as approved
    status = payload.status
    if status == "approved" and user.role == "content_admin":
        status = "draft"

    doc = Document(
        title=payload.title,
        source_org=payload.source_org,
        source_url=payload.source_url,
        category=payload.category,
        language=payload.language,
        jurisdiction=payload.jurisdiction,
        version=payload.version,
        status=status,
        is_demo=payload.is_demo,
        raw_content=payload.raw_content,
        summary=payload.summary or payload.raw_content[:180],
        uploaded_by=user.id,
        approved_by=user.id if status == "approved" else None,
    )
    db.add(doc)
    db.flush()
    chunks = index_document(db, doc)
    _audit(db, user, "document_created", "document", doc.id, f"v{doc.version} ({status}), {chunks} chunks")
    db.commit()
    dispatch_n8n_event("census-mitra/document-ingested", {"document_id": doc.id, "version": doc.version, "chunk_count": chunks})
    return {"id": doc.id, "status": doc.status, "chunk_count": chunks, "version": doc.version}


@router.post("/admin/documents/upload")
async def admin_upload_document_file(
    title: str = Form(...),
    source_org: str = Form("Uploaded Reference"),
    source_url: str = Form(""),
    category: str = Form("general"),
    language: str = Form("en"),
    version: str = Form("1.0"),
    status: str = Form("approved"),
    file: UploadFile = File(...),
    user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer"])),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    if len(raw_bytes) > 15 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File exceeds 15 MB limit.")

    filename = (file.filename or "document.txt").lower()
    if filename.endswith(".pdf"):
        try:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(raw_bytes))
            pages_text = [page.extract_text() or "" for page in reader.pages]
            text = "\n\n".join(p.strip() for p in pages_text if p.strip())
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not extract text from PDF: {exc}")
        if len(text.strip()) < 20:
            raise HTTPException(
                status_code=400,
                detail="PDF appears to be scanned/image-only with no extractable text.",
            )
    else:
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail="Only PDF or UTF-8 .txt/.md files are supported.")

    if check_sensitive_input(text).blocked:
        raise HTTPException(status_code=400, detail="Uploaded document contains blocked sensitive data (Aadhaar/OTP/confidential ID).")

    effective_status = status if status in ("draft", "approved", "archived") else "draft"
    if effective_status == "approved" and user.role == "content_admin":
        effective_status = "draft"

    doc = Document(
        title=title,
        source_org=source_org,
        source_url=source_url or None,
        category=category,
        language=language,
        jurisdiction="India / Kasaragod Pilot",
        version=version,
        status=effective_status,
        is_demo=False,
        raw_content=text,
        summary=text[:220],
        uploaded_by=user.id,
        approved_by=user.id if effective_status == "approved" else None,
    )
    db.add(doc)
    db.flush()
    chunks = index_document(db, doc)
    _audit(db, user, "document_file_uploaded", "document", doc.id, f"{file.filename} ({chunks} chunks, {effective_status})")
    db.commit()
    return {"id": doc.id, "status": doc.status, "chunk_count": chunks, "filename": file.filename}


@router.patch("/admin/documents/{doc_id}/status")
def admin_update_document_status(
    doc_id: int,
    payload: DocumentStatusUpdate,
    user: User = Depends(require_roles(["super_admin", "reviewer"])),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.status = payload.status
    if payload.version:
        doc.version = payload.version
    if payload.status == "approved":
        doc.approved_by = user.id
    _audit(db, user, f"document_{payload.status}", "document", doc.id, f"v{doc.version}")
    db.commit()
    return {"id": doc.id, "status": doc.status, "version": doc.version}


@router.post("/admin/documents/reindex")
def admin_reindex(
    user: User = Depends(require_roles(["super_admin", "content_admin"])),
    db: Session = Depends(get_db),
):
    total_chunks = reindex_all_documents(db)
    _audit(db, user, "rag_reindex", "vector_store", "all", f"Re-indexed {total_chunks} chunks")
    db.commit()
    return {"status": "ok", "total_chunks": total_chunks}


# === FAQs ===
@router.get("/admin/faqs")
def admin_list_faqs(
    _user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer", "analyst"])),
    db: Session = Depends(get_db),
):
    items = db.query(FAQ).order_by(FAQ.id.desc()).all()
    return [
        {
            "id": f.id,
            "category": f.category,
            "question_en": f.question_en,
            "answer_en": f.answer_en,
            "question_ml": f.question_ml,
            "answer_ml": f.answer_ml,
            "question_kn": f.question_kn,
            "answer_kn": f.answer_kn,
            "source_title": f.source_title,
            "source_url": f.source_url,
            "status": f.status,
            "version": f.version,
            "is_demo": f.is_demo,
        }
        for f in items
    ]


@router.post("/admin/faqs")
def admin_create_faq(
    payload: FAQCreate,
    user: User = Depends(require_roles(["super_admin", "content_admin"])),
    db: Session = Depends(get_db),
):
    faq = FAQ(**payload.model_dump(), is_demo=True)
    db.add(faq)
    db.flush()
    _audit(db, user, "faq_created", "faq", faq.id, faq.question_en[:80])
    db.commit()
    return {"id": faq.id, "status": faq.status}


@router.delete("/admin/faqs/{faq_id}")
def admin_delete_faq(
    faq_id: int,
    user: User = Depends(require_roles(["super_admin", "content_admin"])),
    db: Session = Depends(get_db),
):
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    db.delete(faq)
    _audit(db, user, "faq_deleted", "faq", faq_id, faq.question_en[:80])
    db.commit()
    return {"deleted": True, "id": faq_id}


# === Announcements & Approval Workflow ===
@router.get("/admin/announcements")
def admin_list_announcements(
    _user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer", "analyst"])),
    db: Session = Depends(get_db),
):
    anns = db.query(Announcement).order_by(Announcement.updated_at.desc(), Announcement.id.desc()).all()
    out = []
    for a in anns:
        versions = (
            db.query(AnnouncementVersion)
            .filter(AnnouncementVersion.announcement_id == a.id)
            .order_by(AnnouncementVersion.version.desc())
            .all()
        )
        out.append(
            {
                "id": a.id,
                "slug": a.slug,
                "category": a.category,
                "jurisdiction": a.jurisdiction,
                "title_en": a.title_en,
                "summary_en": a.summary_en,
                "body_en": a.body_en,
                "title_ml": a.title_ml,
                "title_kn": a.title_kn,
                "priority": a.priority,
                "status": a.status,
                "version": a.version,
                "reviewer_note": a.reviewer_note,
                "is_demo": a.is_demo,
                "published_at": a.published_at.isoformat() if a.published_at else None,
                "history": [
                    {
                        "version": v.version,
                        "status": v.status,
                        "note": v.note,
                        "created_at": v.created_at.isoformat() if v.created_at else None,
                    }
                    for v in versions
                ],
            }
        )
    return out


@router.post("/admin/announcements")
def admin_create_announcement(
    payload: AnnouncementCreate,
    user: User = Depends(require_roles(["super_admin", "content_admin"])),
    db: Session = Depends(get_db),
):
    if check_sensitive_input(payload.body_en).blocked:
        raise HTTPException(status_code=400, detail="Announcement contains sensitive blocked data.")
    slug = f"{_slugify(payload.title_en)}-{int(datetime.now().timestamp())}"
    ann = Announcement(
        slug=slug,
        **payload.model_dump(),
        status="draft",
        version=1,
        created_by=user.id,
    )
    db.add(ann)
    db.flush()
    db.add(
        AnnouncementVersion(
            announcement_id=ann.id,
            version=1,
            status="draft",
            title_en=ann.title_en,
            note="Draft created.",
            changed_by=user.id,
        )
    )
    _audit(db, user, "announcement_draft_created", "announcement", ann.id, ann.title_en[:80])
    db.commit()
    return {"id": ann.id, "status": ann.status, "version": ann.version}


@router.post("/admin/announcements/{ann_id}/review")
def admin_review_announcement(
    ann_id: int,
    payload: AnnouncementReview,
    user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer"])),
    db: Session = Depends(get_db),
):
    ann = db.query(Announcement).filter(Announcement.id == ann_id).first()
    if not ann:
        raise HTTPException(status_code=404, detail="Announcement not found")

    if payload.action == "submit":
        ann.status = "pending_review"
    elif payload.action in ("approve", "reject", "archive"):
        if user.role not in ("reviewer", "super_admin"):
            raise HTTPException(status_code=403, detail="Only Reviewers or Super Admins can approve/reject/archive announcements.")
        if payload.action == "approve":
            ann.status = "published"
            ann.approved_by = user.id
            ann.published_at = datetime.now(timezone.utc)
        elif payload.action == "reject":
            ann.status = "rejected"
        else:
            ann.status = "archived"

    ann.version += 1
    ann.reviewer_note = payload.reviewer_note
    db.add(
        AnnouncementVersion(
            announcement_id=ann.id,
            version=ann.version,
            status=ann.status,
            title_en=ann.title_en,
            note=payload.reviewer_note or f"Transitioned via {payload.action}",
            changed_by=user.id,
        )
    )
    _audit(db, user, f"announcement_{payload.action}", "announcement", ann.id, f"v{ann.version} -> {ann.status}")
    db.commit()

    if ann.status == "published":
        dispatch_n8n_event(
            "census-mitra/announcement-approved",
            {"id": ann.id, "title_en": ann.title_en, "jurisdiction": ann.jurisdiction, "version": ann.version},
        )
    return {"id": ann.id, "status": ann.status, "version": ann.version}


# === Quizzes ===
@router.post("/admin/quizzes")
def admin_create_quiz(
    payload: QuizCreate,
    user: User = Depends(require_roles(["super_admin", "content_admin"])),
    db: Session = Depends(get_db),
):
    quiz = Quiz(**payload.model_dump(), is_demo=True)
    db.add(quiz)
    db.flush()
    _audit(db, user, "quiz_created", "quiz", quiz.id, quiz.title_en)
    db.commit()
    return {"id": quiz.id, "slug": quiz.slug}


@router.post("/admin/quizzes/{quiz_id}/questions")
def admin_add_quiz_question(
    quiz_id: int,
    payload: QuizQuestionCreate,
    user: User = Depends(require_roles(["super_admin", "content_admin"])),
    db: Session = Depends(get_db),
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    count = db.query(func.count(QuizQuestion.id)).filter(QuizQuestion.quiz_id == quiz_id).scalar() or 0
    qq = QuizQuestion(
        quiz_id=quiz_id,
        question_en=payload.question_en,
        options_en_json=json.dumps(payload.options_en, ensure_ascii=False),
        explanation_en=payload.explanation_en,
        question_ml=payload.question_ml,
        options_ml_json=json.dumps(payload.options_ml, ensure_ascii=False),
        explanation_ml=payload.explanation_ml,
        question_kn=payload.question_kn,
        options_kn_json=json.dumps(payload.options_kn, ensure_ascii=False),
        explanation_kn=payload.explanation_kn,
        correct_index=payload.correct_index,
        display_order=count,
    )
    db.add(qq)
    db.flush()
    _audit(db, user, "quiz_question_added", "quiz_question", qq.id, f"quiz={quiz_id}")
    db.commit()
    return {"id": qq.id, "quiz_id": quiz_id}


# === Feedback, Audit Logs, Settings & Retention ===
@router.get("/admin/feedback")
def admin_list_feedback(
    _user: User = Depends(require_roles(["super_admin", "content_admin", "reviewer", "analyst"])),
    db: Session = Depends(get_db),
):
    items = db.query(FeedbackEntry).order_by(FeedbackEntry.created_at.desc()).limit(200).all()
    inquiries = db.query(ContactInquiry).order_by(ContactInquiry.created_at.desc()).limit(50).all()
    return {
        "feedback": [
            {
                "id": f.id,
                "module": f.module,
                "language": f.language,
                "rating": f.rating,
                "comment": f.comment,
                "status": f.status,
                "created_at": f.created_at.isoformat() if f.created_at else None,
            }
            for f in items
        ],
        "inquiries": [
            {
                "id": i.id,
                "topic": i.topic,
                "language": i.language,
                "message": i.message,
                "status": i.status,
                "created_at": i.created_at.isoformat() if i.created_at else None,
            }
            for i in inquiries
        ],
    }


@router.patch("/admin/feedback/{feedback_id}/review")
def admin_mark_feedback_reviewed(
    feedback_id: int,
    user: User = Depends(require_roles(["super_admin", "reviewer", "content_admin"])),
    db: Session = Depends(get_db),
):
    entry = db.query(FeedbackEntry).filter(FeedbackEntry.id == feedback_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Feedback not found")
    entry.status = "reviewed"
    _audit(db, user, "feedback_reviewed", "feedback", entry.id, entry.module)
    db.commit()
    return {"id": entry.id, "status": entry.status}


@router.get("/admin/audit-logs")
def admin_list_audit_logs(
    _user: User = Depends(require_roles(["super_admin", "reviewer", "analyst"])),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(150).all()
    return [
        {
            "id": l.id,
            "actor_email": l.actor_email,
            "actor_role": l.actor_role,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "details": l.details,
            "created_at": l.created_at.isoformat() if l.created_at else None,
        }
        for l in logs
    ]


@router.get("/admin/settings")
def admin_get_settings(
    _user: User = Depends(require_roles(["super_admin", "analyst", "reviewer"])),
    db: Session = Depends(get_db),
):
    rows = db.query(SystemSetting).order_by(SystemSetting.key.asc()).all()
    return {
        "settings": [
            {"key": r.key, "value": r.value, "description": r.description}
            for r in rows
        ],
        "runtime": {
            "llm_provider": settings.llm_provider,
            "llm_mode": settings.effective_llm_mode,
            "vector_store": settings.vector_store_backend,
            "asr_provider": settings.asr_provider,
            "tts_provider": settings.tts_provider,
            "n8n_enabled": settings.n8n_enabled,
            "rate_limit_rpm": settings.rate_limit_requests_per_minute,
        },
    }


@router.put("/admin/settings/{key}")
def admin_update_setting(
    key: str,
    payload: SettingUpdate,
    user: User = Depends(require_roles(["super_admin"])),
    db: Session = Depends(get_db),
):
    row = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if not row:
        row = SystemSetting(key=key, value=payload.value, description=payload.description)
        db.add(row)
    else:
        row.value = payload.value
        if payload.description is not None:
            row.description = payload.description
    _audit(db, user, "setting_updated", "setting", key, f"value={payload.value}")
    db.commit()
    return {"key": row.key, "value": row.value}


@router.post("/admin/retention/purge")
def admin_purge_expired_logs(
    user: User = Depends(require_roles(["super_admin"])),
    db: Session = Depends(get_db),
):
    setting = db.query(SystemSetting).filter(SystemSetting.key == "retention_days").first()
    days = int(setting.value) if setting and setting.value.isdigit() else settings.default_retention_days
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    deleted = db.query(InteractionLog).filter(InteractionLog.created_at < cutoff).delete()
    _audit(db, user, "retention_purge", "interaction_logs", str(days), f"Purged {deleted} records older than {days}d")
    db.commit()
    return {"purged_records": deleted, "retention_days": days}
