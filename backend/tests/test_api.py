from __future__ import annotations

import os
import tempfile

# Use an isolated temporary SQLite database for tests
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"
os.environ["RATE_LIMIT_REQUESTS_PER_MINUTE"] = "500"
os.environ["RATE_LIMIT_AI_REQUESTS_PER_MINUTE"] = "500"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    try:
        os.unlink(_tmp.name)
    except OSError:
        pass


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_health_and_disclaimer(client: TestClient):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["pilot_region"] == "Kasaragod, Kerala"
    assert data["mode"] == "demo"
    assert data["approved_documents"] >= 5


def test_assistant_grounded_answer_en_ml_kn(client: TestClient):
    for lang, q in [
        ("en", "Is my census data kept confidential under the Census Act 1948?"),
        ("ml", "സെൻസസ് വിവരങ്ങളുടെ സ്വകാര്യത സുരക്ഷിതമാണോ?"),
        ("kn", "ಜನಗಣತಿ ಮಾಹಿತಿ ಗೌಪ್ಯವಾಗಿರುತ್ತದೆಯೇ?"),
    ]:
        resp = client.post("/api/v1/assistant/ask", json={"question": q, "language": lang})
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert data["sufficient_evidence"] is True
        assert data["blocked_pii"] is False
        assert len(data["citations"]) >= 1
        assert data["language"] == lang
        assert data["mode"] == "demo"


def test_assistant_insufficient_evidence_no_fabrication(client: TestClient):
    resp = client.post(
        "/api/v1/assistant/ask",
        json={"question": "What is the exact price of gold in Kasaragod tomorrow morning?", "language": "en"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["sufficient_evidence"] is False
    assert "do not invent" in data["answer"].lower() or "could not find" in data["answer"].lower()


def test_pii_guardrail_blocks_aadhaar_and_otp(client: TestClient):
    resp1 = client.post(
        "/api/v1/assistant/ask",
        json={"question": "My Aadhaar number is 1234 5678 9012, can you check my census?", "language": "en"},
    )
    assert resp1.status_code == 200
    assert resp1.json()["blocked_pii"] is True

    resp2 = client.post(
        "/api/v1/voice/query",
        json={"transcript": "My OTP is 482913 please verify", "language": "en"},
    )
    assert resp2.status_code == 200
    assert resp2.json()["blocked_pii"] is True

    resp3 = client.post(
        "/api/v1/contact",
        json={"topic": "help", "language": "en", "message": "My Aadhaar 9999 8888 7777", "consent_given": True},
    )
    assert resp3.status_code == 400


def test_myth_buster_all_four_verdicts(client: TestClient):
    cases = [
        ("Individual census answers are legally confidential under the Census Act, 1948.", "supported"),
        ("Citizens must share their bank OTP with callers claiming to update census records.", "contradicted"),
        ("Your household census answers are immediately used to calculate income tax.", "misleading"),
        ("A secret rumor claims purple bicycles are counted on Mars every Friday.", "unverified"),
    ]
    for claim, expected_verdict in cases:
        resp = client.post("/api/v1/myths/check", json={"claim": claim, "language": "en"})
        assert resp.status_code == 200
        assert resp.json()["verdict"] == expected_verdict


def test_voice_and_tts_endpoints(client: TestClient):
    resp = client.post(
        "/api/v1/voice/query",
        json={"transcript": "How can I verify a census enumerator?", "language": "en"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["sufficient_evidence"] is True
    assert data["spoken_text"]
    assert "VoiceAgent:ASR" in data["agent_trace"]

    tts = client.post("/api/v1/voice/tts", json={"text": "Welcome to Census Mitra AI", "language": "en"})
    assert tts.status_code == 200
    assert tts.json()["locale"] == "en-IN"


def test_simplify_and_translate(client: TestClient):
    simp = client.post(
        "/api/v1/simplify",
        json={
            "text": "Pursuant to Section 15, individual particulars collected during enumeration shall maintain confidentiality and are not admissible as evidence.",
            "source_language": "en",
            "target_language": "en",
            "level": "bullets",
        },
    )
    assert simp.status_code == 200
    assert len(simp.json()["key_points"]) >= 1

    tr = client.post(
        "/api/v1/translate",
        json={"text": "Census enumerator privacy is important in Kasaragod.", "source_language": "en", "target_language": "ml"},
    )
    assert tr.status_code == 200
    assert tr.json()["translated_text"]


def test_public_catalog_and_quiz_submission(client: TestClient):
    assert len(client.get("/api/v1/faqs").json()) >= 5
    assert len(client.get("/api/v1/announcements").json()) >= 3
    assert len(client.get("/api/v1/learning/cards").json()) >= 5
    quizzes = client.get("/api/v1/quizzes").json()
    assert len(quizzes) >= 2

    qid = quizzes[0]["id"]
    submit = client.post(f"/api/v1/quizzes/{qid}/submit", json={"language": "en", "answers": [0, 2, 2, 1]})
    assert submit.status_code == 200
    res = submit.json()
    assert res["score"] == 4
    assert res["percentage"] == 100.0


def test_feedback_and_contact_consent(client: TestClient):
    fb = client.post("/api/v1/feedback", json={"module": "assistant", "language": "ml", "rating": 5, "comment": "Very clear!"})
    assert fb.status_code == 200

    no_consent = client.post("/api/v1/contact", json={"topic": "info", "language": "en", "message": "Hello, when is the workshop?", "consent_given": False})
    assert no_consent.status_code == 400

    with_consent = client.post("/api/v1/contact", json={"topic": "info", "language": "en", "message": "Hello, how can schools join the awareness demo?", "consent_given": True})
    assert with_consent.status_code == 200


def test_admin_rbac_and_approval_workflows(client: TestClient):
    # Unauthenticated blocked
    assert client.get("/api/v1/admin/analytics").status_code == 401

    analyst_token = _login(client, "analyst@censusmitra.demo", "Analyst@2026!")
    assert client.get("/api/v1/admin/analytics", headers={"Authorization": f"Bearer {analyst_token}"}).status_code == 200
    # Analyst cannot create documents
    assert client.post(
        "/api/v1/admin/documents",
        headers={"Authorization": f"Bearer {analyst_token}"},
        json={"title": "Test", "raw_content": "This is a long enough sample document content for testing RBAC."},
    ).status_code == 403

    content_token = _login(client, "content@censusmitra.demo", "Content@2026!")
    # Content admin creates draft announcement
    ann = client.post(
        "/api/v1/admin/announcements",
        headers={"Authorization": f"Bearer {content_token}"},
        json={
            "title_en": "DEMO RBAC Workflow Test Notice",
            "summary_en": "Testing draft to published flow.",
            "body_en": "Approved reviewers must verify this notice before publishing.",
            "title_ml": "ഡെമോ",
            "summary_ml": "ഡെമോ",
            "body_ml": "ഡെമോ",
            "title_kn": "ಡೆಮೊ",
            "summary_kn": "ಡೆಮೊ",
            "body_kn": "ಡೆಮೊ",
        },
    )
    assert ann.status_code == 200
    ann_id = ann.json()["id"]

    # Content admin cannot approve/publish
    assert client.post(
        f"/api/v1/admin/announcements/{ann_id}/review",
        headers={"Authorization": f"Bearer {content_token}"},
        json={"action": "approve"},
    ).status_code == 403

    # Reviewer approves announcement
    reviewer_token = _login(client, "reviewer@censusmitra.demo", "Review@2026!")
    approved = client.post(
        f"/api/v1/admin/announcements/{ann_id}/review",
        headers={"Authorization": f"Bearer {reviewer_token}"},
        json={"action": "approve", "reviewer_note": "Verified safe DEMO update."},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "published"

    # Super admin can ingest document and check audit logs + retention purge
    super_token = _login(client, "admin@censusmitra.demo", "Admin@2026!")
    doc = client.post(
        "/api/v1/admin/documents",
        headers={"Authorization": f"Bearer {super_token}"},
        json={
            "title": "Kasaragod Coastal Awareness Supplement (DEMO)",
            "raw_content": "Coastal fishing communities in Kasaragod can access trilingual awareness flyers in Malayalam, Kannada, and English at local libraries.",
            "status": "approved",
            "version": "1.0",
        },
    )
    assert doc.status_code == 200
    assert doc.json()["chunk_count"] >= 1

    logs = client.get("/api/v1/admin/audit-logs", headers={"Authorization": f"Bearer {super_token}"})
    assert logs.status_code == 200
    assert len(logs.json()) >= 3

    purge = client.post("/api/v1/admin/retention/purge", headers={"Authorization": f"Bearer {super_token}"})
    assert purge.status_code == 200
