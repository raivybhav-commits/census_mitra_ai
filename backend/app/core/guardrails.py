from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

# Patterns for sensitive data that Census Mitra AI must NEVER collect or store
AADHAAR_REGEX = re.compile(r"(?<!\d)(?:\d{4}[\s-]?\d{4}[\s-]?\d{4})(?!\d)")
PAN_REGEX = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
OTP_REGEX = re.compile(
    r"(?:\botp\b|\bone[\s-]?time[\s-]?password\b|\bverification\s*code\b|ഒടിപി|ಒಟಿಪಿ)[^\d]{0,18}\d{4,8}",
    re.IGNORECASE,
)
MOBILE_REGEX = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)")
EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
BANK_OR_CONFIDENTIAL_REGEX = re.compile(
    r"(?:\baccount\s*(?:no|number)\b|\bifsc\b|\bcvv\b|\bhousehold\s*(?:id|serial)\b|\bration\s*card\s*(?:no|number)\b)\s*[:#-]?\s*[A-Za-z0-9-]{4,}",
    re.IGNORECASE,
)
CENSUS_RESPONSE_REGEX = re.compile(
    r"(?:\bmy\s+(?:family|household)\s+has\s+\d+\s+members\b|\bmy\s+income\s+is\b|\bsubmit\s+my\s+census\s+(?:form|data|response)\b|\brecord\s+my\s+household\b)",
    re.IGNORECASE,
)


@dataclass
class GuardrailResult:
    blocked: bool
    reasons: List[str] = field(default_factory=list)
    redacted_text: str = ""
    warning_en: str = ""
    warning_ml: str = ""
    warning_kn: str = ""


def redact_pii(text: str) -> str:
    """Redact potential sensitive identifiers before logging or storing."""
    if not text:
        return ""
    out = AADHAAR_REGEX.sub("[REDACTED_AADHAAR]", text)
    out = PAN_REGEX.sub("[REDACTED_PAN]", out)
    out = OTP_REGEX.sub("[REDACTED_OTP]", out)
    out = MOBILE_REGEX.sub("[REDACTED_PHONE]", out)
    out = EMAIL_REGEX.sub("[REDACTED_EMAIL]", out)
    out = BANK_OR_CONFIDENTIAL_REGEX.sub("[REDACTED_SENSITIVE]", out)
    return out


def check_sensitive_input(text: str) -> GuardrailResult:
    """Detect Aadhaar numbers, OTPs, PAN, confidential IDs, or household census submissions."""
    if not text:
        return GuardrailResult(blocked=False, redacted_text="")

    reasons: List[str] = []
    if AADHAAR_REGEX.search(text):
        reasons.append("aadhaar_number")
    if OTP_REGEX.search(text):
        reasons.append("otp_code")
    if PAN_REGEX.search(text):
        reasons.append("pan_number")
    if BANK_OR_CONFIDENTIAL_REGEX.search(text):
        reasons.append("confidential_identifier")
    if CENSUS_RESPONSE_REGEX.search(text):
        reasons.append("household_census_response")

    if not reasons:
        return GuardrailResult(blocked=False, redacted_text=redact_pii(text))

    return GuardrailResult(
        blocked=True,
        reasons=reasons,
        redacted_text=redact_pii(text),
        warning_en=(
            "Safety Notice: Census Mitra AI is an independent awareness prototype and must NOT "
            "collect Aadhaar numbers, OTPs, confidential IDs, or personal household census responses. "
            "Please remove sensitive details and ask general census awareness questions instead."
        ),
        warning_ml=(
            "സുരക്ഷാ അറിയിപ്പ്: സെൻസസ് മിത്ര AI ഒരു സ്വതന്ത്ര ബോധവൽക്കരണ പ്രോട്ടോടൈപ്പാണ്. "
            "ആധാർ നമ്പർ, OTP, രഹസ്യ തിരിച്ചറിയൽ വിവരങ്ങൾ, അല്ലെങ്കിൽ വ്യക്തിഗത കുടുംബ സെൻസസ് "
            "വിവരങ്ങൾ ഇവിടെ നൽകരുത്. ദയവായി പൊതുവായ സെൻസസ് ചോദ്യങ്ങൾ മാത്രം ചോദിക്കുക."
        ),
        warning_kn=(
            "ಸುರಕ್ಷತಾ ಸೂಚನೆ: ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ಒಂದು ಸ್ವತಂತ್ರ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್ ಆಗಿದೆ. "
            "ಆಧಾರ್ ಸಂಖ್ಯೆ, OTP, ಗೌಪ್ಯ ಗುರುತಿನ ವಿವರಗಳು ಅಥವಾ ವೈಯಕ್ತಿಕ ಕುಟುಂಬ ಜನಗಣತಿ "
            "ಮಾಹಿತಿಯನ್ನು ಇಲ್ಲಿ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ದಯವಿಟ್ಟು ಸಾಮಾನ್ಯ ಜನಗಣತಿ ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಿ."
        ),
    )


def get_warning_for_language(result: GuardrailResult, language: str) -> str:
    if language == "ml":
        return result.warning_ml
    if language == "kn":
        return result.warning_kn
    return result.warning_en
