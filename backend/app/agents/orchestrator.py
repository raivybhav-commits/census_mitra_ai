from __future__ import annotations

import re
import time
from typing import Dict, List

from sqlalchemy.orm import Session

from app.core.guardrails import check_sensitive_input, get_warning_for_language
from app.models import InteractionLog, MythEntry
from app.schemas import (
    AssistantAskResponse,
    Citation,
    LanguageCode,
    MythCheckResponse,
    MythVerdict,
    SimplifyResponse,
    TranslateResponse,
    VoiceQueryResponse,
)
from app.services.llm_provider import DISCLAIMERS, get_llm_provider
from app.services.rag import retrieve_evidence
from app.services.speech_provider import get_speech_provider

VERDICT_LABELS: Dict[str, Dict[str, str]] = {
    "supported": {"en": "Supported", "ml": "പിന്തുണയ്ക്കുന്ന വസ്തുത", "kn": "ಬೆಂಬಲಿತ ಮಾಹಿತಿ"},
    "contradicted": {"en": "Contradicted", "ml": "തെറ്റായ അവകാശവാദം", "kn": "ವಿರುದ್ಧವಾದ / ತಪ್ಪು ಮಾಹಿತಿ"},
    "misleading": {
        "en": "Misleading / Context Missing",
        "ml": "തെറ്റിദ്ധരിപ്പിക്കുന്നത് / സന്ദർഭം അപൂർണ്ണം",
        "kn": "ದಾರಿ ತಪ್ಪಿಸುವ / ಸಂದರ್ಭ ಕೊರತೆ",
    },
    "unverified": {"en": "Unverified", "ml": "സ്ഥിരീകരിച്ചിട്ടില്ല", "kn": "ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ"},
}

CAUTION_NOTES: Dict[str, str] = {
    "en": "Cautious verification result based only on approved documents in this prototype. Always confirm latest notices at censusindia.gov.in.",
    "ml": "ഈ പ്രോട്ടോടൈപ്പിലെ അംഗീകൃത രേഖകൾ മാത്രം അടിസ്ഥാനമാക്കിയ ജാഗ്രതയോടെയുള്ള പരിശോധനയാണ്. ഏറ്റവും പുതിയ അറിയിപ്പുകൾ censusindia.gov.in-ൽ സ്ഥിരീകരിക്കുക.",
    "kn": "ಈ ಪ್ರೋಟೋಟೈಪ್‌ನ ಅನುಮೋದಿತ ದಾಖಲೆಗಳ ಆಧಾರದ ಮೇಲೆ ನೀಡಲಾದ ಜಾಗೃತ ಪರಿಶೀಲನೆ. ಇತ್ತೀಚಿನ ಪ್ರಕಟಣೆಗಳಿಗೆ censusindia.gov.in ಪರಿಶೀಲಿಸಿ.",
}

FOLLOW_UPS: Dict[str, List[str]] = {
    "en": [
        "Is my personal census data kept confidential?",
        "How can I verify a census enumerator?",
        "Will census staff ever ask for an OTP?",
    ],
    "ml": [
        "എന്റെ വ്യക്തിഗത സെൻസസ് വിവരങ്ങൾ രഹസ്യമായി സൂക്ഷിക്കുമോ?",
        "സെൻസസ് എന്യൂമറേറ്ററെ എങ്ങനെ തിരിച്ചറിയാം?",
        "സെൻസസ് ഉദ്യോഗസ്ഥർ OTP ചോദിക്കുമോ?",
    ],
    "kn": [
        "ನನ್ನ ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ಮಾಹಿತಿ ಗೌಪ್ಯವಾಗಿರುತ್ತದೆಯೇ?",
        "ಜನಗಣತಿ ಗಣತಿದಾರರನ್ನು ಹೇಗೆ ಪರಿಶೀಲಿಸಬಹುದು?",
        "ಜನಗಣತಿ ಸಿಬ್ಬಂದಿ OTP ಕೇಳುತ್ತಾರೆಯೇ?",
    ],
}


def detect_script_language(text: str, fallback: LanguageCode = "en") -> LanguageCode:
    if re.search(r"[\u0d00-\u0d7f]", text):
        return "ml"
    if re.search(r"[\u0c80-\u0cff]", text):
        return "kn"
    return fallback


def _log_interaction(
    db: Session,
    module: str,
    agent_name: str,
    language: str,
    outcome: str,
    provider_mode: str,
    latency_ms: int,
    client_hash: str | None = None,
) -> None:
    try:
        db.add(
            InteractionLog(
                module=module,
                agent_name=agent_name,
                language=language,
                outcome=outcome,
                provider_mode=provider_mode,
                latency_ms=latency_ms,
                client_hash=client_hash,
            )
        )
        db.commit()
    except Exception:
        db.rollback()


class InformationAgent:
    """Retrieves approved documents, checks evidence sufficiency, and returns grounded answers."""

    name = "InformationAgent"

    def run(
        self,
        db: Session,
        question: str,
        language: LanguageCode,
        client_hash: str | None = None,
    ) -> AssistantAskResponse:
        t0 = time.perf_counter()
        trace = ["GuardrailCheck", "LanguageAgent:Detect", "InformationAgent:RAGRetrieve"]
        guard = check_sensitive_input(question)
        if guard.blocked:
            elapsed = int((time.perf_counter() - t0) * 1000)
            _log_interaction(db, "assistant", self.name, language, "blocked_pii", "demo", elapsed, client_hash)
            return AssistantAskResponse(
                answer=get_warning_for_language(guard, language),
                language=language,
                sufficient_evidence=False,
                confidence=0.0,
                citations=[],
                follow_ups=FOLLOW_UPS.get(language, FOLLOW_UPS["en"]),
                agent_trace=["GuardrailCheck:BlockedPII"],
                mode="demo",
                provider="safety-guardrail",
                blocked_pii=True,
                disclaimer=DISCLAIMERS[language],
            )

        retrieval = retrieve_evidence(db, question)
        trace.append(f"SufficiencyCheck:{'pass' if retrieval.sufficient else 'insufficient'}:{retrieval.top_score}")
        llm = get_llm_provider()
        trace.append(f"LLMProvider:{llm.name}")
        answer = llm.generate_grounded_answer(question, language, retrieval.citations, retrieval.sufficient)
        elapsed = int((time.perf_counter() - t0) * 1000)
        _log_interaction(
            db,
            "assistant",
            self.name,
            language,
            "ok" if retrieval.sufficient else "insufficient_evidence",
            llm.mode,
            elapsed,
            client_hash,
        )
        return AssistantAskResponse(
            answer=answer,
            language=language,
            sufficient_evidence=retrieval.sufficient,
            confidence=round(retrieval.top_score, 3),
            citations=retrieval.citations,
            follow_ups=FOLLOW_UPS.get(language, FOLLOW_UPS["en"]),
            agent_trace=trace,
            mode="live" if llm.mode == "live" else "demo",
            provider=llm.name,
            blocked_pii=False,
            disclaimer=DISCLAIMERS[language],
        )


class LanguageAgent:
    """Handles trilingual simplification and translation with PII guardrails."""

    name = "LanguageAgent"

    def simplify(
        self,
        db: Session,
        text: str,
        source_language: LanguageCode,
        target_language: LanguageCode,
        level: str,
        client_hash: str | None = None,
    ) -> SimplifyResponse:
        t0 = time.perf_counter()
        guard = check_sensitive_input(text)
        if guard.blocked:
            elapsed = int((time.perf_counter() - t0) * 1000)
            _log_interaction(db, "simplify_translate", self.name, target_language, "blocked_pii", "demo", elapsed, client_hash)
            warning = get_warning_for_language(guard, target_language)
            return SimplifyResponse(
                original_word_count=len(text.split()),
                simplified_word_count=0,
                reading_level="blocked",
                simplified_text=warning,
                key_points=[],
                source_language=source_language,
                target_language=target_language,
                blocked_pii=True,
                mode="demo",
                note="Sensitive input blocked for privacy safety.",
            )
        llm = get_llm_provider()
        simplified, key_points = llm.simplify_text(text, target_language, level)
        elapsed = int((time.perf_counter() - t0) * 1000)
        _log_interaction(db, "simplify_translate", self.name, target_language, "ok", llm.mode, elapsed, client_hash)
        level_label = {
            "simple": "Grade 6–7 Plain Language",
            "very_simple": "Grade 4–5 Ultra-Simple",
            "bullets": "Scannable Key Points",
        }.get(level, "Plain Language")
        return SimplifyResponse(
            original_word_count=len(text.split()),
            simplified_word_count=len(simplified.split()),
            reading_level=level_label,
            simplified_text=simplified,
            key_points=key_points,
            source_language=source_language,
            target_language=target_language,
            blocked_pii=False,
            mode="live" if llm.mode == "live" else "demo",
            note=(
                "Live LLM simplification active."
                if llm.mode == "live"
                else "DEMO rule-assisted simplification active — connect OpenAI/Gemini API key for full neural rewriting."
            ),
        )

    def translate(
        self,
        db: Session,
        text: str,
        source_language: LanguageCode,
        target_language: LanguageCode,
        client_hash: str | None = None,
    ) -> TranslateResponse:
        t0 = time.perf_counter()
        guard = check_sensitive_input(text)
        if guard.blocked:
            elapsed = int((time.perf_counter() - t0) * 1000)
            _log_interaction(db, "simplify_translate", self.name, target_language, "blocked_pii", "demo", elapsed, client_hash)
            return TranslateResponse(
                translated_text=get_warning_for_language(guard, target_language),
                source_language=source_language,
                target_language=target_language,
                blocked_pii=True,
                mode="demo",
                note="Sensitive input blocked for privacy safety.",
            )
        llm = get_llm_provider()
        translated = llm.translate_text(text, source_language, target_language)
        elapsed = int((time.perf_counter() - t0) * 1000)
        _log_interaction(db, "simplify_translate", self.name, target_language, "ok", llm.mode, elapsed, client_hash)
        return TranslateResponse(
            translated_text=translated,
            source_language=source_language,
            target_language=target_language,
            blocked_pii=False,
            mode="live" if llm.mode == "live" else "demo",
            note=(
                "Live translation active."
                if llm.mode == "live"
                else "DEMO phrasebook/topic translation active — connect live translation or LLM API for full free-form translation."
            ),
        )


class VoiceAgent:
    """Coordinates ASR transcript detection, InformationAgent grounding, and TTS synthesis."""

    name = "VoiceAgent"

    def __init__(self, info_agent: InformationAgent):
        self.info_agent = info_agent

    def run(
        self,
        db: Session,
        transcript: str,
        language: LanguageCode,
        prefer_concise: bool = True,
        client_hash: str | None = None,
    ) -> VoiceQueryResponse:
        detected = detect_script_language(transcript, fallback=language)
        info_resp = self.info_agent.run(db, transcript, detected, client_hash=client_hash)
        speech = get_speech_provider()
        # Condense for pleasant speech playback
        spoken = info_resp.answer.split("\n\n")[0] if prefer_concise and len(info_resp.answer) > 260 else info_resp.answer
        if len(spoken) < 40 and "\n\n" in info_resp.answer:
            parts = info_resp.answer.split("\n\n")
            spoken = " ".join(parts[:2])
        spoken = re.sub(r"[📌🔗\[\]]", "", spoken).strip()
        tts = speech.synthesize(spoken, detected)
        _log_interaction(db, "voice", self.name, detected, "blocked_pii" if info_resp.blocked_pii else "ok", speech.mode, 12, client_hash)
        return VoiceQueryResponse(
            transcript=transcript,
            detected_language=detected,
            answer=info_resp.answer,
            spoken_text=spoken,
            citations=info_resp.citations,
            sufficient_evidence=info_resp.sufficient_evidence,
            blocked_pii=info_resp.blocked_pii,
            asr_provider=speech.asr_name,
            tts_provider=speech.tts_name,
            mode="live" if info_resp.mode == "live" else "demo",
            audio_data_url=tts.audio_data_url,
            agent_trace=["VoiceAgent:ASR", *info_resp.agent_trace, f"VoiceAgent:TTS:{tts.provider}"],
        )


class VerificationAgent:
    """Cautious myth-checker returning: supported, contradicted, misleading, or unverified."""

    name = "VerificationAgent"

    def run(
        self,
        db: Session,
        claim: str,
        language: LanguageCode,
        client_hash: str | None = None,
    ) -> MythCheckResponse:
        t0 = time.perf_counter()
        guard = check_sensitive_input(claim)
        if guard.blocked:
            elapsed = int((time.perf_counter() - t0) * 1000)
            _log_interaction(db, "myth_buster", self.name, language, "blocked_pii", "demo", elapsed, client_hash)
            return MythCheckResponse(
                claim="[REDACTED]",
                language=language,
                verdict="unverified",
                verdict_label=VERDICT_LABELS["unverified"][language],
                explanation=get_warning_for_language(guard, language),
                evidence_summary="Blocked by privacy safety guardrail.",
                citations=[],
                caution_note=CAUTION_NOTES[language],
                blocked_pii=True,
                mode="demo",
                agent_trace=["GuardrailCheck:BlockedPII"],
            )

        lowered = claim.lower()
        # 1. Check curated approved MythEntry database first using lexical/concept overlap
        approved_myths = db.query(MythEntry).filter(MythEntry.status == "approved").all()
        best_myth: MythEntry | None = None
        best_overlap = 0.0
        claim_words = set(re.findall(r"[a-z0-9]+|[\u0d00-\u0d7f]+|[\u0c80-\u0cff]+", lowered))
        for m in approved_myths:
            ref_text = f"{m.claim_en} {m.claim_ml} {m.claim_kn}".lower()
            ref_words = set(re.findall(r"[a-z0-9]+|[\u0d00-\u0d7f]+|[\u0c80-\u0cff]+", ref_text))
            if not claim_words or not ref_words:
                continue
            overlap = len(claim_words & ref_words) / max(min(len(claim_words), len(ref_words)), 1)
            if overlap > best_overlap:
                best_overlap = overlap
                best_myth = m

        retrieval = retrieve_evidence(db, claim, top_k=3)
        trace = ["GuardrailCheck", "VerificationAgent:CuratedMatch", "InformationAgent:RAGRetrieve"]

        if best_myth and best_overlap >= 0.42:
            verdict: MythVerdict = best_myth.verdict  # type: ignore[assignment]
            explanation = {
                "en": best_myth.explanation_en,
                "ml": best_myth.explanation_ml,
                "kn": best_myth.explanation_kn,
            }[language]
            citations = list(retrieval.citations)
            if best_myth.source_title and not any(c.title == best_myth.source_title for c in citations):
                citations.insert(
                    0,
                    Citation(
                        document_id=0,
                        title=best_myth.source_title,
                        source_org="Census Mitra Verified Reference (DEMO)",
                        source_url=best_myth.source_url,
                        version="1.0",
                        excerpt=best_myth.evidence_summary,
                        score=round(min(0.98, best_overlap), 2),
                        is_demo=best_myth.is_demo,
                    ),
                )
            elapsed = int((time.perf_counter() - t0) * 1000)
            _log_interaction(db, "myth_buster", self.name, language, verdict, "demo", elapsed, client_hash)
            return MythCheckResponse(
                claim=claim,
                language=language,
                verdict=verdict,
                verdict_label=VERDICT_LABELS[verdict][language],
                explanation=explanation,
                evidence_summary=best_myth.evidence_summary,
                citations=citations[:3],
                caution_note=CAUTION_NOTES[language],
                matched_myth_id=best_myth.id,
                mode="demo",
                agent_trace=trace + [f"Verdict:{verdict}"],
            )

        # 2. Heuristic cautious check against approved RAG evidence (never overclaim!)
        if any(k in lowered for k in ["otp", "bank pin", "pay money", "fee to fill", "fine immediately", "രാജി", "പണം നൽക"]):
            verdict = "contradicted"
            explanation = {
                "en": "Approved census awareness guidance states that census participation does not require sharing OTPs, bank PINs, or paying money to enumerators.",
                "ml": "അംഗീകൃത ബോധവൽക്കരണ നിർദ്ദേശങ്ങൾ പ്രകാരം സെൻസസിനായി OTP, ബാങ്ക് പിൻ എന്നിവ നൽകുകയോ പണം അടയ്ക്കുകയോ ചെയ്യേണ്ടതില്ല.",
                "kn": "ಅನುಮೋದಿತ ಜಾಗೃತಿ ಮಾರ್ಗಸೂಚಿಯ ಪ್ರಕಾರ ಜನಗಣತಿಗಾಗಿ OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ನೀಡುವುದು ಅಥವಾ ಹಣ ಪಾವತಿಸುವುದು ಅಗತ್ಯವಿಲ್ಲ.",
            }[language]
            evidence_summary = "Matched official anti-fraud and privacy awareness guidance in approved corpus."
        elif any(k in lowered for k in ["all data sold", "tax raid", "lose ration", "always compulsory aadhaar", "mandatory aadhaar"]):
            verdict = "misleading"
            explanation = {
                "en": "This claim omits important legal context. Individual census responses are confidential under the Census Act, 1948, and are not published as individual profiles or used for routine taxation.",
                "ml": "ഈ അവകാശവാദത്തിൽ പ്രധാന നിയമസന്ദർഭം വിട്ടുപോയിട്ടുണ്ട്. 1948 സെൻസസ് നിയമപ്രകാരം വ്യക്തിഗത വിവരങ്ങൾ രഹസ്യമാണ്.",
                "kn": "ಈ ಹೇಳಿಕೆಯಲ್ಲಿ ಪ್ರಮುಖ ಕಾನೂನು ಸಂದರ್ಭ ಬಿಟ್ಟುಹೋಗಿದೆ. 1948 ಜನಗಣತಿ ಕಾಯ್ದೆಯಡಿ ವೈಯಕ್ತಿಕ ಮಾಹಿತಿ ಗೌಪ್ಯವಾಗಿರುತ್ತದೆ.",
            }[language]
            evidence_summary = "Context-missing claim contrasted with confidentiality provisions."
        elif retrieval.sufficient and retrieval.top_score >= 0.48:
            verdict = "supported"
            explanation = {
                "en": f"Approved reference excerpts generally align with this topic: {retrieval.citations[0].excerpt}",
                "ml": f"അംഗീകൃത റഫറൻസ് രേഖകൾ ഈ വിഷയവുമായി ബന്ധപ്പെട്ടിരിക്കുന്നു: {retrieval.citations[0].excerpt}",
                "kn": f"ಅನುಮೋದಿತ ಉಲ್ಲೇಖ ದಾಖಲೆಗಳು ಈ ವಿಷಯಕ್ಕೆ ಹೊಂದಿಕೆಯಾಗುತ್ತವೆ: {retrieval.citations[0].excerpt}",
            }[language]
            evidence_summary = f"Retrieved approved reference '{retrieval.citations[0].title}' with relevance score {retrieval.top_score}."
        else:
            verdict = "unverified"
            explanation = {
                "en": (
                    "We cannot verify this claim with the currently approved documents in Census Mitra AI. "
                    "Please do not treat unverified forwards as official news. Check censusindia.gov.in for confirmed announcements."
                ),
                "ml": (
                    "നിലവിലുള്ള അംഗീകൃത രേഖകൾ ഉപയോഗിച്ച് ഈ അവകാശവാദം സ്ഥിരീകരിക്കാൻ കഴിയില്ല. "
                    "സ്ഥിരീകരിക്കാത്ത സന്ദേശങ്ങൾ ഔദ്യോഗിക വാർത്തയായി കാണരുത്. censusindia.gov.in പരിശോധിക്കുക."
                ),
                "kn": (
                    "ಪ್ರಸ್ತುತ ಅನುಮೋದಿತ ದಾಖಲೆಗಳ ಮೂಲಕ ಈ ಹೇಳಿಕೆಯನ್ನು ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. "
                    "ಪರಿಶೀಲಿಸದ ಸಂದೇಶಗಳನ್ನು ಅಧಿಕೃತ ಸುದ್ದಿಯಾಗಿ ನಂಬಬೇಡಿ. censusindia.gov.in ಪರಿಶೀಲಿಸಿ."
                ),
            }[language]
            evidence_summary = "Insufficient evidence in approved corpus; cautious 'unverified' verdict returned."

        elapsed = int((time.perf_counter() - t0) * 1000)
        _log_interaction(db, "myth_buster", self.name, language, verdict, "demo", elapsed, client_hash)
        return MythCheckResponse(
            claim=claim,
            language=language,
            verdict=verdict,
            verdict_label=VERDICT_LABELS[verdict][language],
            explanation=explanation,
            evidence_summary=evidence_summary,
            citations=retrieval.citations[:3],
            caution_note=CAUTION_NOTES[language],
            mode="demo",
            agent_trace=trace + [f"Verdict:{verdict}"],
        )


class EducationAgent:
    """Provides quiz grading, badges, and learning recommendations."""

    name = "EducationAgent"

    def evaluate_quiz(self, score: int, total: int, language: LanguageCode) -> tuple[str, str]:
        pct = (score / total * 100.0) if total else 0.0
        if pct >= 85:
            badge = {"en": "Census Champion", "ml": "സെൻസസ് ചാമ്പ്യൻ", "kn": "ಜನಗಣತಿ ಚಾಂಪಿಯನ್"}[language]
            rec = {
                "en": "Excellent awareness! Try exploring the Myth Buster module to help spot misleading forwards.",
                "ml": "മികച്ച അറിവ്! വ്യാജ സന്ദേശങ്ങൾ തിരിച്ചറിയാൻ മിത്ത് ബസ്റ്റർ വിഭാഗം പരിശോധിക്കൂ.",
                "kn": "ಅದ್ಭುತ ಜಾಗೃತಿ! ದಾರಿ ತಪ್ಪಿಸುವ ಸಂದೇಶಗಳನ್ನು ಗುರುತಿಸಲು ಮಿಥ್ ಬಸ್ಟರ್ ಪ್ರಯತ್ನಿಸಿ.",
            }[language]
        elif pct >= 55:
            badge = {"en": "Informed Citizen", "ml": "അറിവുള്ള പൗരൻ", "kn": "ಜಾಗೃತ ನಾಗರಿಕ"}[language]
            rec = {
                "en": "Good progress! Review the flashcards on privacy and enumerator verification to score even higher.",
                "ml": "നല്ല പുരോഗതി! സ്വകാര്യതയെക്കുറിച്ചുള്ള ലേണിംഗ് കാർഡുകൾ വീണ്ടും വായിക്കൂ.",
                "kn": "ಉತ್ತಮ ಪ್ರಗತಿ! ಗೌಪ್ಯತೆ ಮತ್ತು ಗಣತಿದಾರರ ಪರಿಶೀಲನೆಯ ಕಾರ್ಡ್‌ಗಳನ್ನು ಪುನರವಲೋಕಿಸಿ.",
            }[language]
        else:
            badge = {"en": "Awareness Starter", "ml": "പഠനാരംഭകൻ", "kn": "ಜಾಗೃತಿ ಆರಂಭಿಕ"}[language]
            rec = {
                "en": "Great start! Read through the Learning Cards or ask the AI Assistant for simple explanations.",
                "ml": "നല്ല തുടക്കം! ലളിതമായ വിശദീകരണങ്ങൾക്ക് ലേണിംഗ് കാർഡുകളോ AI അസിസ്റ്റന്റോ ഉപയോഗിക്കൂ.",
                "kn": "ಒಳ್ಳೆಯ ಆರಂಭ! ಸರಳ ವಿವರಣೆಗಾಗಿ ಲರ್ನಿಂಗ್ ಕಾರ್ಡ್‌ಗಳು ಅಥವಾ AI ಸಹಾಯಕವನ್ನು ಬಳಸಿ.",
            }[language]
        return badge, rec


class ContentAgent:
    """Validates admin-authored announcements, FAQs, and documents before approval."""

    name = "ContentAgent"

    def check_content_safety(self, text: str) -> Dict[str, object]:
        guard = check_sensitive_input(text)
        return {
            "safe": not guard.blocked,
            "reasons": guard.reasons,
            "recommendation": "Remove any sensitive IDs or personal data before publishing." if guard.blocked else "Ready for reviewer approval.",
        }


class WorkflowOrchestrator:
    """Controlled backend coordinator routing tasks to modular specialized agents."""

    def __init__(self) -> None:
        self.information = InformationAgent()
        self.language = LanguageAgent()
        self.voice = VoiceAgent(self.information)
        self.verification = VerificationAgent()
        self.education = EducationAgent()
        self.content = ContentAgent()


orchestrator = WorkflowOrchestrator()
