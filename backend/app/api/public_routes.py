from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.agents.orchestrator import orchestrator
from app.core.config import get_settings
from app.core.database import get_db
from app.core.guardrails import check_sensitive_input, redact_pii
from app.core.security import hash_client_identifier
from app.models import (
    Announcement,
    ContactInquiry,
    Document,
    FAQ,
    FeedbackEntry,
    LearningCard,
    MythEntry,
    Quiz,
    QuizAttempt,
    QuizQuestion,
)
from app.schemas import (
    AssistantAskRequest,
    AssistantAskResponse,
    ContactCreate,
    FeedbackCreate,
    MythCheckRequest,
    MythCheckResponse,
    QuizSubmitRequest,
    QuizSubmitResponse,
    SimplifyRequest,
    SimplifyResponse,
    TTSRequest,
    TranslateRequest,
    TranslateResponse,
    VoiceQueryRequest,
    VoiceQueryResponse,
)
from app.services.llm_provider import DISCLAIMERS, get_llm_provider
from app.services.speech_provider import get_speech_provider

router = APIRouter(tags=["Public Modules"])
settings = get_settings()


def _client_hash(request: Request) -> str:
    ip = request.client.host if request.client else "unknown"
    return hash_client_identifier(ip)


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    llm = get_llm_provider()
    speech = get_speech_provider()
    approved_docs = db.query(Document).filter(Document.status == "approved").count()
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "pilot_region": settings.pilot_region,
        "mode": llm.mode,
        "llm_provider": llm.name,
        "vector_store": settings.vector_store_backend,
        "asr_provider": speech.asr_name,
        "tts_provider": speech.tts_name,
        "n8n_enabled": settings.n8n_enabled,
        "approved_documents": approved_docs,
        "disclaimer": DISCLAIMERS["en"],
    }


@router.post("/assistant/ask", response_model=AssistantAskResponse)
def ask_assistant(
    payload: AssistantAskRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    return orchestrator.information.run(
        db=db,
        question=payload.question,
        language=payload.language,
        client_hash=_client_hash(request),
    )


@router.post("/voice/query", response_model=VoiceQueryResponse)
def voice_query(
    payload: VoiceQueryRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    return orchestrator.voice.run(
        db=db,
        transcript=payload.transcript,
        language=payload.language,
        prefer_concise=payload.prefer_concise,
        client_hash=_client_hash(request),
    )


@router.post("/voice/tts")
def voice_tts(payload: TTSRequest):
    guard = check_sensitive_input(payload.text)
    if guard.blocked:
        raise HTTPException(status_code=400, detail="Sensitive input blocked for privacy safety.")
    speech = get_speech_provider()
    result = speech.synthesize(payload.text, payload.language)
    return {
        "provider": result.provider,
        "mode": result.mode,
        "locale": result.locale,
        "text": result.text,
        "audio_data_url": result.audio_data_url,
        "client_synthesis_recommended": result.client_synthesis_recommended,
    }


@router.post("/myths/check", response_model=MythCheckResponse)
def check_myth(
    payload: MythCheckRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    return orchestrator.verification.run(
        db=db,
        claim=payload.claim,
        language=payload.language,
        client_hash=_client_hash(request),
    )


@router.get("/myths")
def list_myths(
    verdict: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(MythEntry).filter(MythEntry.status == "approved")
    if verdict and verdict != "all":
        q = q.filter(MythEntry.verdict == verdict)
    if category and category != "all":
        q = q.filter(MythEntry.category == category)
    items = q.order_by(MythEntry.id.asc()).all()
    return [
        {
            "id": m.id,
            "category": m.category,
            "verdict": m.verdict,
            "claim_en": m.claim_en,
            "explanation_en": m.explanation_en,
            "claim_ml": m.claim_ml,
            "explanation_ml": m.explanation_ml,
            "claim_kn": m.claim_kn,
            "explanation_kn": m.explanation_kn,
            "evidence_summary": m.evidence_summary,
            "source_title": m.source_title,
            "source_url": m.source_url,
            "is_demo": m.is_demo,
        }
        for m in items
    ]


@router.get("/faqs")
def list_faqs(
    category: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(FAQ).filter(FAQ.status == "approved")
    if category and category != "all":
        query = query.filter(FAQ.category == category)
    items = query.order_by(FAQ.display_order.asc(), FAQ.id.asc()).all()
    if q:
        needle = q.lower()
        items = [
            f
            for f in items
            if needle in f.question_en.lower()
            or needle in f.answer_en.lower()
            or needle in f.question_ml.lower()
            or needle in f.question_kn.lower()
        ]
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
            "version": f.version,
            "is_demo": f.is_demo,
        }
        for f in items
    ]


@router.get("/announcements")
def list_public_announcements(
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Announcement).filter(Announcement.status == "published")
    if category and category != "all":
        q = q.filter(Announcement.category == category)
    items = q.order_by(Announcement.published_at.desc(), Announcement.id.desc()).all()
    return [
        {
            "id": a.id,
            "slug": a.slug,
            "category": a.category,
            "jurisdiction": a.jurisdiction,
            "title_en": a.title_en,
            "summary_en": a.summary_en,
            "body_en": a.body_en,
            "title_ml": a.title_ml,
            "summary_ml": a.summary_ml,
            "body_ml": a.body_ml,
            "title_kn": a.title_kn,
            "summary_kn": a.summary_kn,
            "body_kn": a.body_kn,
            "source_label": a.source_label,
            "source_url": a.source_url,
            "priority": a.priority,
            "version": a.version,
            "is_demo": a.is_demo,
            "published_at": a.published_at.isoformat() if a.published_at else None,
        }
        for a in items
    ]


@router.get("/documents/public")
def list_public_sources(db: Session = Depends(get_db)):
    docs = (
        db.query(Document)
        .filter(Document.status == "approved")
        .order_by(Document.id.asc())
        .all()
    )
    return [
        {
            "id": d.id,
            "title": d.title,
            "source_org": d.source_org,
            "source_url": d.source_url,
            "category": d.category,
            "jurisdiction": d.jurisdiction,
            "version": d.version,
            "summary": d.summary,
            "chunk_count": d.chunk_count,
            "is_demo": d.is_demo,
            "updated_at": d.updated_at.isoformat() if d.updated_at else None,
        }
        for d in docs
    ]


@router.get("/learning/cards")
def list_learning_cards(category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(LearningCard)
    if category and category != "all":
        q = q.filter(LearningCard.category == category)
    cards = q.order_by(LearningCard.display_order.asc(), LearningCard.id.asc()).all()
    return [
        {
            "id": c.id,
            "category": c.category,
            "difficulty": c.difficulty,
            "icon_name": c.icon_name,
            "accent_color": c.accent_color,
            "front_en": c.front_en,
            "back_en": c.back_en,
            "front_ml": c.front_ml,
            "back_ml": c.back_ml,
            "front_kn": c.front_kn,
            "back_kn": c.back_kn,
            "is_demo": c.is_demo,
        }
        for c in cards
    ]


@router.get("/quizzes")
def list_quizzes(db: Session = Depends(get_db)):
    quizzes = db.query(Quiz).filter(Quiz.is_published.is_(True)).order_by(Quiz.id.asc()).all()
    out = []
    for quiz in quizzes:
        questions = (
            db.query(QuizQuestion)
            .filter(QuizQuestion.quiz_id == quiz.id)
            .order_by(QuizQuestion.display_order.asc(), QuizQuestion.id.asc())
            .all()
        )
        out.append(
            {
                "id": quiz.id,
                "slug": quiz.slug,
                "category": quiz.category,
                "difficulty": quiz.difficulty,
                "title_en": quiz.title_en,
                "description_en": quiz.description_en,
                "title_ml": quiz.title_ml,
                "description_ml": quiz.description_ml,
                "title_kn": quiz.title_kn,
                "description_kn": quiz.description_kn,
                "is_demo": quiz.is_demo,
                "question_count": len(questions),
                "questions": [
                    {
                        "id": qq.id,
                        "question_en": qq.question_en,
                        "options_en": json.loads(qq.options_en_json),
                        "question_ml": qq.question_ml,
                        "options_ml": json.loads(qq.options_ml_json),
                        "question_kn": qq.question_kn,
                        "options_kn": json.loads(qq.options_kn_json),
                    }
                    for qq in questions
                ],
            }
        )
    return out


@router.post("/quizzes/{quiz_id}/submit", response_model=QuizSubmitResponse)
def submit_quiz(
    quiz_id: int,
    payload: QuizSubmitRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id, Quiz.is_published.is_(True)).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    questions = (
        db.query(QuizQuestion)
        .filter(QuizQuestion.quiz_id == quiz_id)
        .order_by(QuizQuestion.display_order.asc(), QuizQuestion.id.asc())
        .all()
    )
    if not questions:
        raise HTTPException(status_code=400, detail="Quiz has no questions")

    score = 0
    results = []
    for idx, q in enumerate(questions):
        selected = payload.answers[idx] if idx < len(payload.answers) else -1
        is_correct = selected == q.correct_index
        if is_correct:
            score += 1
        explanation = {
            "en": q.explanation_en,
            "ml": q.explanation_ml,
            "kn": q.explanation_kn,
        }[payload.language]
        results.append(
            {
                "question_id": q.id,
                "selected_index": selected,
                "correct_index": q.correct_index,
                "is_correct": is_correct,
                "explanation": explanation,
            }
        )

    total = len(questions)
    pct = round((score / total) * 100.0, 1)
    badge, recommendation = orchestrator.education.evaluate_quiz(score, total, payload.language)
    db.add(
        QuizAttempt(
            quiz_id=quiz.id,
            language=payload.language,
            score=score,
            total_questions=total,
            percentage=pct,
            client_hash=_client_hash(request),
        )
    )
    db.commit()
    return QuizSubmitResponse(
        quiz_id=quiz.id,
        score=score,
        total_questions=total,
        percentage=pct,
        badge=badge,
        results=results,
        recommendation=recommendation,
    )


@router.post("/simplify", response_model=SimplifyResponse)
def simplify_document(
    payload: SimplifyRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    return orchestrator.language.simplify(
        db=db,
        text=payload.text,
        source_language=payload.source_language,
        target_language=payload.target_language,
        level=payload.level,
        client_hash=_client_hash(request),
    )


@router.post("/translate", response_model=TranslateResponse)
def translate_document(
    payload: TranslateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    return orchestrator.language.translate(
        db=db,
        text=payload.text,
        source_language=payload.source_language,
        target_language=payload.target_language,
        client_hash=_client_hash(request),
    )


@router.post("/feedback")
def submit_feedback(
    payload: FeedbackCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    if payload.comment:
        guard = check_sensitive_input(payload.comment)
        if guard.blocked:
            raise HTTPException(
                status_code=400,
                detail="Please remove Aadhaar, OTP, or personal confidential details before submitting feedback.",
            )
    entry = FeedbackEntry(
        module=payload.module,
        language=payload.language,
        rating=payload.rating,
        comment=redact_pii(payload.comment) if payload.comment else None,
        status="new",
        client_hash=_client_hash(request),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "status": "received", "message": "Thank you for helping improve Census Mitra AI."}


@router.post("/contact")
def submit_contact(payload: ContactCreate, db: Session = Depends(get_db)):
    if not payload.consent_given:
        raise HTTPException(status_code=400, detail="Privacy consent is required before submitting an inquiry.")
    guard = check_sensitive_input(payload.message)
    if guard.blocked:
        raise HTTPException(
            status_code=400,
            detail="Safety Notice: Do not send Aadhaar numbers, OTPs, or household census responses through this form.",
        )
    inquiry = ContactInquiry(
        topic=payload.topic,
        language=payload.language,
        message=redact_pii(payload.message),
        consent_given=True,
        status="open",
    )
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    return {
        "id": inquiry.id,
        "status": "received",
        "message": "Your non-sensitive awareness inquiry has been recorded (DEMO inbox).",
    }
