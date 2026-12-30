from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

LanguageCode = Literal["en", "ml", "kn"]
MythVerdict = Literal["supported", "contradicted", "misleading", "unverified"]
UserRole = Literal["super_admin", "content_admin", "reviewer", "analyst"]


class Citation(BaseModel):
    document_id: int
    title: str
    source_org: str
    source_url: Optional[str] = None
    version: str
    excerpt: str
    score: float
    is_demo: bool = True


class AssistantAskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1200)
    language: LanguageCode = "en"
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)


class AssistantAskResponse(BaseModel):
    answer: str
    language: LanguageCode
    sufficient_evidence: bool
    confidence: float
    citations: List[Citation]
    follow_ups: List[str]
    agent_trace: List[str]
    mode: Literal["demo", "live"]
    provider: str
    blocked_pii: bool = False
    disclaimer: str


class VoiceQueryRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=1000)
    language: LanguageCode = "en"
    prefer_concise: bool = True


class VoiceQueryResponse(BaseModel):
    transcript: str
    detected_language: LanguageCode
    answer: str
    spoken_text: str
    citations: List[Citation]
    sufficient_evidence: bool
    blocked_pii: bool = False
    asr_provider: str
    tts_provider: str
    mode: Literal["demo", "live"]
    audio_data_url: Optional[str] = None
    agent_trace: List[str]


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1500)
    language: LanguageCode = "en"


class MythCheckRequest(BaseModel):
    claim: str = Field(..., min_length=4, max_length=1000)
    language: LanguageCode = "en"


class MythCheckResponse(BaseModel):
    claim: str
    language: LanguageCode
    verdict: MythVerdict
    verdict_label: str
    explanation: str
    evidence_summary: str
    citations: List[Citation]
    caution_note: str
    matched_myth_id: Optional[int] = None
    blocked_pii: bool = False
    mode: Literal["demo", "live"]
    agent_trace: List[str]


class SimplifyRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=6000)
    source_language: LanguageCode = "en"
    target_language: LanguageCode = "en"
    level: Literal["simple", "very_simple", "bullets"] = "simple"


class SimplifyResponse(BaseModel):
    original_word_count: int
    simplified_word_count: int
    reading_level: str
    simplified_text: str
    key_points: List[str]
    source_language: LanguageCode
    target_language: LanguageCode
    blocked_pii: bool = False
    mode: Literal["demo", "live"]
    note: str


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=2, max_length=4000)
    source_language: LanguageCode = "en"
    target_language: LanguageCode = "ml"


class TranslateResponse(BaseModel):
    translated_text: str
    source_language: LanguageCode
    target_language: LanguageCode
    blocked_pii: bool = False
    mode: Literal["demo", "live"]
    note: str


class QuizSubmitRequest(BaseModel):
    language: LanguageCode = "en"
    answers: List[int]


class QuizSubmitResponse(BaseModel):
    quiz_id: int
    score: int
    total_questions: int
    percentage: float
    badge: str
    results: List[Dict[str, Any]]
    recommendation: str


class FeedbackCreate(BaseModel):
    module: str = Field(..., min_length=2, max_length=60)
    language: LanguageCode = "en"
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=800)


class ContactCreate(BaseModel):
    topic: str = Field(..., min_length=2, max_length=120)
    language: LanguageCode = "en"
    message: str = Field(..., min_length=8, max_length=1500)
    consent_given: bool


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=4, max_length=255)


class UserPublic(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    last_login_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=300)
    source_org: str = Field(default="Census of India (Public Reference)", max_length=200)
    source_url: Optional[str] = Field(default=None, max_length=500)
    category: str = Field(default="general", max_length=80)
    language: LanguageCode = "en"
    jurisdiction: str = Field(default="Kasaragod, Kerala", max_length=120)
    version: str = Field(default="1.0", max_length=32)
    status: Literal["draft", "approved", "archived"] = "draft"
    raw_content: str = Field(..., min_length=20, max_length=50000)
    summary: Optional[str] = None
    is_demo: bool = True


class DocumentStatusUpdate(BaseModel):
    status: Literal["draft", "approved", "archived"]
    version: Optional[str] = None


class FAQCreate(BaseModel):
    category: str = "general"
    question_en: str
    answer_en: str
    question_ml: str
    answer_ml: str
    question_kn: str
    answer_kn: str
    source_title: Optional[str] = None
    source_url: Optional[str] = None
    status: Literal["draft", "approved", "archived"] = "approved"
    version: str = "1.0"


class AnnouncementCreate(BaseModel):
    category: str = "pilot_update"
    jurisdiction: str = "Kasaragod, Kerala"
    title_en: str
    summary_en: str
    body_en: str
    title_ml: str
    summary_ml: str
    body_ml: str
    title_kn: str
    summary_kn: str
    body_kn: str
    source_label: str = "DEMO Pilot Notice"
    source_url: Optional[str] = None
    priority: Literal["high", "normal", "info"] = "normal"
    is_demo: bool = True


class AnnouncementReview(BaseModel):
    action: Literal["submit", "approve", "reject", "archive"]
    reviewer_note: Optional[str] = None


class QuizCreate(BaseModel):
    slug: str
    category: str = "basics"
    difficulty: str = "beginner"
    title_en: str
    description_en: str
    title_ml: str
    description_ml: str
    title_kn: str
    description_kn: str
    is_published: bool = True


class QuizQuestionCreate(BaseModel):
    question_en: str
    options_en: List[str]
    explanation_en: str
    question_ml: str
    options_ml: List[str]
    explanation_ml: str
    question_kn: str
    options_kn: List[str]
    explanation_kn: str
    correct_index: int = Field(..., ge=0, le=5)


class SettingUpdate(BaseModel):
    value: str
    description: Optional[str] = None
