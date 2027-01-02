from __future__ import annotations

import json
import logging
import re
import urllib.request
from typing import Dict, List, Protocol

from app.core.config import get_settings
from app.schemas import Citation

logger = logging.getLogger("census_mitra.llm")
settings = get_settings()

DISCLAIMERS: Dict[str, str] = {
    "en": "Independent awareness prototype — not an official Census of India service unless authorised.",
    "ml": "സ്വതന്ത്ര ബോധവൽക്കരണ പ്രോട്ടോടൈപ്പ് — ഔദ്യോഗികമായി അംഗീകരിക്കപ്പെടാത്ത പക്ഷം ഇന്ത്യൻ സെൻസസ് സേവനമല്ല.",
    "kn": "ಸ್ವತಂತ್ರ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್ — ಅಧಿಕೃತಗೊಳಿಸದ ಹೊರತು ಇದು ಭಾರತೀಯ ಜನಗಣತಿಯ ಅಧಿಕೃತ ಸೇವೆಯಲ್ಲ.",
}

INSUFFICIENT_MESSAGES: Dict[str, str] = {
    "en": (
        "I could not find enough approved evidence in the current Census Mitra knowledge base to answer "
        "this reliably. I do not invent official dates, statistics, or announcements. Please check the "
        "official Office of the Registrar General & Census Commissioner portal (censusindia.gov.in) or "
        "connect a Gemini API key for broader census Q&A."
    ),
    "ml": (
        "ഈ ചോദ്യത്തിന് വിശ്വസനീയമായി ഉത്തരം നൽകാൻ നിലവിലെ രേഖകളിൽ മതിയായ തെളിവുകൾ കണ്ടെത്താനായില്ല. "
        "ഔദ്യോഗിക തീയതികളോ സ്ഥിതിവിവരക്കണക്കുകളോ ഞാൻ സ്വയം സൃഷ്ടിക്കാറില്ല. "
        "ദയവായി ഔദ്യോഗിക സെൻസസ് പോർട്ടൽ (censusindia.gov.in) പരിശോധിക്കുക."
    ),
    "kn": (
        "ಈ ಪ್ರಶ್ನೆಗೆ ವಿಶ್ವಾಸಾರ್ಹವಾಗಿ ಉತ್ತರಿಸಲು ಪ್ರಸ್ತುತ ದಾಖಲೆಗಳಲ್ಲಿ ಸಾಕಷ್ಟು ಪುರಾವೆಗಳು ಕಂಡುಬರಲಿಲ್ಲ. "
        "ನಾನು ಅಧಿಕೃತ ದಿನಾಂಕಗಳು ಅಥವಾ ಅಂಕಿಅಂಶಗಳನ್ನು ಊಹಿಸಿ ಹೇಳುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಅಧಿಕೃತ "
        "ಜನಗಣತಿ ಪೋರ್ಟಲ್ (censusindia.gov.in) ಪರಿಶೀಲಿಸಿ."
    ),
}

MULTILINGUAL_SUMMARIES: Dict[str, Dict[str, str]] = {
    "en": {
        "fallback_simplify": "In simple terms: ",
        "bullet_intro": "Key points:",
    },
    "ml": {
        "fallback_simplify": "ലളിതമായി പറഞ്ഞാൽ: ",
        "bullet_intro": "പ്രധാന കാര്യങ്ങൾ:",
    },
    "kn": {
        "fallback_simplify": "ಸರಳವಾಗಿ ಹೇಳುವುದಾದರೆ: ",
        "bullet_intro": "ಪ್ರಮುಖ ಅಂಶಗಳು:",
    },
}

COMMON_PHRASE_DICT: Dict[str, Dict[str, str]] = {
    "census": {"ml": "സെൻസസ് (ജനസംഖ്യാ കണക്കെടുപ്പ്)", "kn": "ಜನಗಣತಿ"},
    "confidential": {"ml": "രഹസ്യ സ്വഭാവമുള്ളത്", "kn": "ಗೌಪ್ಯವಾದುದು"},
    "privacy": {"ml": "സ്വകാര്യത", "kn": "ಖಾಸಗಿತನ"},
    "enumerator": {"ml": "എന്യൂമറേറ്റർ (സെൻസസ് ഉദ്യോഗസ്ഥൻ)", "kn": "ಗಣತಿದಾರ (ಜನಗಣತಿ ಅಧಿಕಾರಿ)"},
    "aadhaar": {"ml": "ആധാർ", "kn": "ಆಧಾರ್"},
    "otp": {"ml": "OTP (ഒറ്റത്തവണ പാസ്‌വേഡ്)", "kn": "OTP (ಒಂದು ಬಾರಿಯ ಪಾಸ್‌ವರ್ಡ್)"},
    "household": {"ml": "കുടുംബം / വീട്", "kn": "ಕುಟುಂಬ / ಮನೆ"},
    "kasaragod": {"ml": "കാസർകോട്", "kn": "ಕಾಸರಗೋಡು"},
    "kerala": {"ml": "കേരളം", "kn": "ಕೇರಳ"},
    "official": {"ml": "ഔദ്യോഗിക", "kn": "ಅಧಿಕೃತ"},
    "verified": {"ml": "പരിശോധിച്ചുറപ്പിച്ചത്", "kn": "ಪರಿಶೀಲಿಸಲಾಗಿದೆ"},
    "information": {"ml": "വിവരം", "kn": "ಮಾಹಿತಿ"},
    "public": {"ml": "പൊതു", "kn": "ಸಾರ್ವಜನಿಕ"},
    "survey": {"ml": "സർവേ", "kn": "ಸಮೀಕ್ಷೆ"},
    "law": {"ml": "നിയമം", "kn": "ಕಾನೂನು"},
    "citizen": {"ml": "പൗരൻ", "kn": "ನಾಗರಿಕ"},
    "government": {"ml": "സർക്കാർ", "kn": "ಸರ್ಕಾರ"},
    "safety": {"ml": "സുരക്ഷ", "kn": "ಸುರಕ್ಷತೆ"},
    "awareness": {"ml": "ബോധവൽക്കരണം", "kn": "ಜಾಗೃತಿ"},
    "document": {"ml": "രേഖ", "kn": "ದಾಖಲೆ"},
    "update": {"ml": "പുതിയ വിവരം", "kn": "ನವೀಕರಣ"},
    "mandatory": {"ml": "നിർബന്ധിതം", "kn": "ಕಡ್ಡಾಯ"},
}

# Crisp, straight, elder-friendly trilingual answers for core topics
TOPIC_ANSWERS: List[Dict[str, object]] = [
    {
        "keys": ["privacy", "confidential", "secret", "safe", "act", "1948", "court", "share"],
        "en": (
            "Yes. Under Section 15 of the Census Act, 1948, your personal and household census answers are strictly confidential. "
            "They cannot be viewed by the public or used as evidence in ordinary court cases — only combined group statistics are published."
        ),
        "ml": (
            "അതെ. 1948-ലെ സെൻസസ് നിയമത്തിലെ സെക്ഷൻ 15 പ്രകാരം നിങ്ങളുടെ വ്യക്തിഗത വിവരങ്ങൾ പൂർണ്ണമായും രഹസ്യമാണ്. "
            "കോടതികൾക്ക് പോലും വ്യക്തിഗത രേഖകൾ പരിശോധിക്കാൻ കഴിയില്ല; പൊതുവായി മൊത്തത്തിലുള്ള കണക്കുകൾ മാത്രമേ പ്രസിദ്ധീകരിക്കൂ."
        ),
        "kn": (
            "ಹೌದು. 1948 ರ ಜನಗಣತಿ ಕಾಯ್ದೆಯ ಸೆಕ್ಷನ್ 15 ರ ಪ್ರಕಾರ ನಿಮ್ಮ ವೈಯಕ್ತಿಕ ಮಾಹಿತಿ ಸಂಪೂರ್ಣವಾಗಿ ಗೌಪ್ಯವಾಗಿರುತ್ತದೆ. "
            "ನ್ಯಾಯಾಲಯಗಳಿಗೂ ವೈಯಕ್ತಿಕ ದಾಖಲೆಗಳನ್ನು ತೆರೆಯಲು ಅನುಮತಿಯಿಲ್ಲ; ಕೇವಲ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳನ್ನು ಮಾತ್ರ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ."
        ),
    },
    {
        "keys": ["otp", "aadhaar", "scam", "fraud", "phone", "call", "money", "fee", "pay"],
        "en": (
            "No. Census enumerators will NEVER ask for your OTP, bank PIN, or any money. "
            "If someone calls or messages asking for an OTP or fee for census updates, refuse immediately — it is a scam."
        ),
        "ml": (
            "ഇല്ല. സെൻസസ് ഉദ്യോഗസ്ഥർ ഒരിക്കലും OTP, ബാങ്ക് പിൻ നമ്പർ, അല്ലെങ്കിൽ പണം ചോദിക്കില്ല. "
            "ആരെങ്കിലും ഫോണിലൂടെയോ മെസേജിലൂടെയോ OTP അല്ലെങ്കിൽ പണം ചോദിച്ചാൽ ഉടൻ നിരസിക്കുക — അത് തട്ടിപ്പാണ്."
        ),
        "kn": (
            "ಇಲ್ಲ. ಜನಗಣತಿ ಅಧಿಕಾರಿಗಳು ಎಂದಿಗೂ OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಹಣವನ್ನು ಕೇಳುವುದಿಲ್ಲ. "
            "ಯಾರಾದರೂ ಫೋನ್ ಅಥವಾ ಸಂದೇಶದ ಮೂಲಕ OTP ಅಥವಾ ಹಣ ಕೇಳಿದರೆ ತಕ್ಷಣ ನಿರಾಕರಿಸಿ — ಅದು ವಂಚನೆ."
        ),
    },
    {
        "keys": ["enumerator", "verify", "id card", "identity", "official", "badge", "visit"],
        "en": (
            "Ask politely to see their official appointment ID card issued by the district or taluk administration. "
            "If you are ever unsure, you can confirm their visit with your local taluk/village office before answering."
        ),
        "ml": (
            "വീട്ടിൽ വരുന്ന സെൻസസ് ഉദ്യോഗസ്ഥനോട് ജില്ലാ/താലൂക്ക് അധികൃതർ നൽകിയ ഔദ്യോഗിക തിരിച്ചറിയൽ കാർഡ് കാണിക്കാൻ ആവശ്യപ്പെടാം. "
            "സംശയമുണ്ടെങ്കിൽ അടുത്തുള്ള വില്ലേജ്/താലൂക്ക് ഓഫീസിൽ വിളിച്ചു ഉറപ്പുവരുത്തുക."
        ),
        "kn": (
            "ಮನೆಗೆ ಬರುವ ಗಣತಿದಾರರ ಬಳಿ ಜಿಲ್ಲಾ/ತಾಲೂಕು ಅಧಿಕಾರಿಗಳು ನೀಡಿದ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿಯನ್ನು ತೋರಿಸಲು ಕೇಳಿ. "
            "ಸಂದೇಹವಿದ್ದರೆ ಸ್ಥಳೀಯ ತಾಲೂಕು ಅಥವಾ ಗ್ರಾಮ ಕಚೇರಿಯಲ್ಲಿ ದೃಢೀಕರಿಸಿ."
        ),
    },
    {
        "keys": ["self-enumeration", "se id", "2027", "houselisting", "hlo", "digital", "33"],
        "en": (
            "Census 2027 is planned in two digital phases: Phase I (Houselisting & Housing Census, covering 33 items on housing, amenities, and assets) "
            "and Phase II (Population Enumeration). Citizens can also fill forms online via the Self-Enumeration portal (se.census.gov.in) when notified, "
            "which gives an 11-digit SE ID to share with the visiting enumerator."
        ),
        "ml": (
            "2027 സെൻസസ് രണ്ട് ഡിജിറ്റൽ ഘട്ടങ്ങളായാണ് നടത്തുന്നത്: ഘട്ടം 1 (വീടുകളുടെയും സൗകര്യങ്ങളുടെയും 33 ചോദ്യങ്ങളുള്ള ഹൗസ്‌ലിസ്റ്റിംഗ്), "
            "ഘട്ടം 2 (ജനസംഖ്യാ കണക്കെടുപ്പ്). ഔദ്യോഗികമായി അറിയിക്കുമ്പോൾ പൗരന്മാർക്ക് se.census.gov.in വഴി സ്വയം വിവരങ്ങൾ നൽകാം."
        ),
        "kn": (
            "2027 ರ ಜನಗಣತಿಯು ಎರಡು ಡಿಜಿಟಲ್ ಹಂತಗಳಲ್ಲಿ ನಡೆಯಲಿದೆ: ಹಂತ 1 (ಮನೆ ಮತ್ತು ಸೌಲಭ್ಯಗಳ 33 ಪ್ರಶ್ನೆಗಳ ಹೌಸ್‌ಲಿಸ್ಟಿಂಗ್) ಮತ್ತು ಹಂತ 2 (ಜನಸಂಖ್ಯಾ ಗಣತಿ). "
            "ಅಧಿಕೃತವಾಗಿ ಪ್ರಕಟಿಸಿದಾಗ ನಾಗರಿಕರು se.census.gov.in ಮೂಲಕ ಸ್ವಯಂ-ಗಣತಿ ಮಾಡಬಹುದು."
        ),
    },
    {
        "keys": ["kasaragod", "pilot", "kerala", "language", "malayalam", "kannada", "multilingual"],
        "en": (
            "Kasaragod, Kerala was chosen as the pilot region because people there speak Malayalam, Kannada, and English across communities. "
            "Census Mitra AI is an independent awareness demo built to make census information easy to understand in all three languages."
        ),
        "ml": (
            "മലയാളം, കന്നഡ, ഇംഗ്ലീഷ് ഭാഷകൾ സംസാരിക്കുന്ന ബഹുഭാഷാ ജില്ലയായതിനാലാണ് കാസർകോടിനെ പൈലറ്റായി തിരഞ്ഞെടുത്തത്. "
            "മൂന്ന് ഭാഷകളിലും സെൻസസ് വിവരങ്ങൾ ലളിതമായി നൽകുന്ന ഒരു സ്വതന്ത്ര ബോധവൽക്കരണ ഡെമോയാണിത്."
        ),
        "kn": (
            "ಕಾಸರಗೋಡು ಜಿಲ್ಲೆಯಲ್ಲಿ ಮಲಯಾಳಂ, ಕನ್ನಡ ಮತ್ತು ಇಂಗ್ಲಿಷ್ ಭಾಷೆಗಳನ್ನು ಮಾತನಾಡುವ ಜನರಿರುವುದರಿಂದ ಇದನ್ನು ಪೈಲಟ್ ಪ್ರದೇಶವಾಗಿ ಆಯ್ಕೆ ಮಾಡಲಾಗಿದೆ. "
            "ಇದು ಮೂರು ಭಾಷೆಗಳಲ್ಲಿ ಮಾಹಿತಿ ನೀಡುವ ಸ್ವತಂತ್ರ ಜಾಗೃತಿ ಡೆಮೊ ಆಗಿದೆ."
        ),
    },
    {
        "keys": ["tax", "income", "welfare", "ration", "benefit", "scheme"],
        "en": (
            "No. Your census answers are never used for income tax checks or cancelling ration cards or welfare schemes. "
            "Combined census statistics are only used to plan schools, hospitals, water supply, roads, and public services."
        ),
        "ml": (
            "ഇല്ല. സെൻസസ് വിവരങ്ങൾ നികുതി പിരിക്കാനോ റേഷൻ കാർഡോ ക്ഷേമ ആനുകൂല്യങ്ങളോ റദ്ദാക്കാനോ ഉപയോഗിക്കില്ല. "
            "സ്കൂളുകൾ, ആശുപത്രികൾ, കുടിവെള്ളം, റോഡുകൾ എന്നിവ ആസൂത്രണം ചെയ്യാനാണ് മൊത്തത്തിലുള്ള കണക്കുകൾ ഉപയോഗിക്കുന്നത്."
        ),
        "kn": (
            "ಇಲ್ಲ. ಜನಗಣತಿ ಮಾಹಿತಿಯನ್ನು ತೆರಿಗೆ ತನಿಖೆಗೆ ಅಥವಾ ರೇಷನ್ ಕಾರ್ಡ್ ರದ್ದುಪಡಿಸಲು ಬಳಸುವುದಿಲ್ಲ. "
            "ಶಾಲೆಗಳು, ಆಸ್ಪತ್ರೆಗಳು, ಕುಡಿಯುವ ನೀರು ಮತ್ತು ರಸ್ತೆಗಳ ಯೋಜನೆಗೆ ಮಾತ್ರ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳನ್ನು ಬಳಸಲಾಗುತ್ತದೆ."
        ),
    },
]


class LLMProvider(Protocol):
    name: str
    mode: str

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        ...

    def simplify_text(self, text: str, target_language: str, level: str) -> tuple[str, List[str]]:
        ...

    def translate_text(self, text: str, source_language: str, target_language: str) -> str:
        ...


class DemoLLMProvider:
    """Transparent, zero-credential grounded demo provider. Gives straight, clean answers."""

    name = "demo-grounded-v1"
    mode = "demo"

    def _match_topic_translation(self, text: str, language: str) -> str | None:
        lowered = text.lower()
        for entry in TOPIC_ANSWERS:
            keys = entry["keys"]
            if any(k in lowered for k in keys):  # type: ignore[union-attr]
                val = entry.get(language)
                if val:
                    return str(val)
        return None

    def _clean_complete_sentences(self, text: str, max_sentences: int = 3) -> str:
        cleaned = re.sub(r"\s+", " ", text).strip()
        sentences = re.split(r"(?<=[.!?])\s+", cleaned)
        # Drop leading partial fragment if chunk started mid-sentence
        if sentences and sentences[0] and sentences[0][0].islower():
            sentences = sentences[1:]
        picked = [s.strip() for s in sentences if len(s.strip()) > 12][:max_sentences]
        if picked:
            return " ".join(picked)
        return cleaned[:280].rsplit(" ", 1)[0] + ("..." if len(cleaned) > 280 else "")

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        if not sufficient or not citations:
            return INSUFFICIENT_MESSAGES.get(language, INSUFFICIENT_MESSAGES["en"])

        top = citations[0]
        # Prefer crisp, straight topic answer when matched
        direct = self._match_topic_translation(f"{question} {top.title} {top.excerpt}", language)
        if direct:
            return direct

        if language in ("ml", "kn"):
            note = (
                "കുറിപ്പ്: കൂടുതൽ വിശദാംശങ്ങൾക്ക് താഴെയുള്ള ഉറവിടം കാണുക (ലൈവ് വിവർത്തനത്തിന് Gemini API കീ ചേർക്കുക)."
                if language == "ml"
                else "ಸೂಚನೆ: ಹೆಚ್ಚಿನ ವಿವರಗಳಿಗೆ ಕೆಳಗಿನ ಮೂಲವನ್ನು ನೋಡಿ (ಲೈವ್ ಅನುವಾದಕ್ಕಾಗಿ Gemini API ಕೀ ಸೇರಿಸಿ)."
            )
            return f"{self._clean_complete_sentences(top.excerpt)}\n\n{note}"

        return self._clean_complete_sentences(top.excerpt, max_sentences=3)

    def simplify_text(self, text: str, target_language: str, level: str) -> tuple[str, List[str]]:
        sentences = [
            s.strip()
            for s in text.replace("\n", " ").split(".")
            if len(s.strip()) > 8
        ]
        if not sentences:
            sentences = [text.strip()]

        replacements = [
            ("pursuant to", "under"),
            ("hereinabove", "above"),
            ("aforementioned", "this"),
            ("confidentiality", "privacy"),
            ("enumeration", "official counting"),
            ("enumerator", "official census worker"),
            ("subsequently", "later"),
            ("mandatory", "required by law"),
            ("aggregate", "combined group"),
            ("dissemination", "sharing"),
            ("individual particulars", "personal details"),
            ("admissible", "allowed"),
            ("jurisdiction", "area"),
            ("verification", "checking"),
            ("stipulates", "states"),
            ("facilitate", "help"),
            ("commence", "start"),
            ("notwithstanding", "even if"),
            ("in accordance with", "following"),
        ]

        plain_sentences: List[str] = []
        for s in sentences:
            out = s
            for old, new in replacements:
                out = out.replace(old, new).replace(old.capitalize(), new.capitalize())
            if level == "very_simple" and len(out.split()) > 22:
                words = out.split()
                out = " ".join(words[:20]) + "..."
            plain_sentences.append(out.rstrip(".") + ".")

        if level == "very_simple":
            plain_sentences = plain_sentences[:3]
        elif level == "bullets":
            plain_sentences = plain_sentences[:5]

        key_points = [s.rstrip(".") for s in plain_sentences[:4]]

        if target_language in ("ml", "kn"):
            localized = self._match_topic_translation(text, target_language)
            if localized:
                return localized, [localized]
            prefix = MULTILINGUAL_SUMMARIES[target_language]["fallback_simplify"]
            return f"{prefix}{' '.join(plain_sentences[:2])}", key_points

        if level == "bullets":
            body = MULTILINGUAL_SUMMARIES["en"]["bullet_intro"] + "\n" + "\n".join(f"• {p}" for p in plain_sentences)
            return body, key_points
        return " ".join(plain_sentences), key_points

    def translate_text(self, text: str, source_language: str, target_language: str) -> str:
        if source_language == target_language:
            return text
        if target_language in ("ml", "kn"):
            topic_hit = self._match_topic_translation(text, target_language)
            if topic_hit:
                return topic_hit
            translated_body = text
            glossary_hits = []
            for en_word, translations in sorted(COMMON_PHRASE_DICT.items(), key=lambda x: len(x[0]), reverse=True):
                if target_language in translations and re.search(rf"\b{re.escape(en_word)}\b", translated_body, re.IGNORECASE):
                    target_word = translations[target_language].split(" (")[0]
                    translated_body = re.sub(rf"\b{re.escape(en_word)}\b", target_word, translated_body, flags=re.IGNORECASE)
                    glossary_hits.append(f"{en_word} → {translations[target_language]}")
            header = (
                "ഡെമോ വിവർത്തനം (പ്രധാന പദങ്ങൾ മലയാളത്തിലേക്ക് മാറ്റിയിട്ടുണ്ട്):"
                if target_language == "ml"
                else "ಡೆಮೊ ಅನುವಾದ (ಪ್ರಮುಖ ಪದಗಳನ್ನು ಕನ್ನಡಕ್ಕೆ ಅನುವಾದಿಸಲಾಗಿದೆ):"
            )
            glossary_block = (
                ("\n\n" + ("പദാവലി:\n" if target_language == "ml" else "ಪದಕೋಶ:\n") + "\n".join(f"• {g}" for g in glossary_hits[:8]))
                if glossary_hits
                else ""
            )
            return f"{header}\n\n{translated_body}{glossary_block}"

        detected_terms = []
        for en_word, translations in COMMON_PHRASE_DICT.items():
            for lang in ("ml", "kn"):
                val = translations.get(lang, "")
                root = val.split(" ")[0].strip("()")
                if root and len(root) >= 3 and root in text:
                    detected_terms.append(f"{root} → {en_word}")
        if detected_terms:
            return f"DEMO Translation:\nOriginal: {text}\nRecognized terms: {', '.join(detected_terms)}"
        return f"DEMO Translation (add GEMINI_API_KEY for full neural translation): {text}"


class OpenAIProvider(DemoLLMProvider):
    """Live OpenAI-compatible provider."""

    name = "openai"
    mode = "live"

    def _call_chat(self, system: str, user: str) -> str:
        payload = {
            "model": settings.llm_model if settings.llm_model != "demo-grounded-v1" else "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.15,
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.openai_api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data["choices"][0]["message"]["content"]).strip()

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        lang_label = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(language, "English")
        context = "\n\n".join(f"[{c.title}] {c.excerpt}" for c in citations) if citations else "No local excerpt matched."
        system = (
            "You are Census Mitra AI, a friendly, elder-friendly civic awareness assistant for India (pilot: Kasaragod, Kerala). "
            f"Give a direct, straight, clear answer in simple {lang_label} (2-5 sentences unless a list is needed). "
            "Use the provided RAG context first when relevant, and use your general knowledge of the Census of India, Census Act 1948, "
            "and Census 2027 digital framework to answer ANY census-related question. "
            "Never invent unannounced official dates; advise checking censusindia.gov.in for live official schedules. "
            "If the question is completely unrelated to census or civic awareness, politely say you only answer census questions."
        )
        try:
            return self._call_chat(system, f"RAG Context:\n{context}\n\nUser Question: {question}")
        except Exception as exc:
            logger.warning("OpenAI call failed, falling back to demo: %s", exc)
            return super().generate_grounded_answer(question, language, citations, sufficient)


class GeminiProvider(DemoLLMProvider):
    """Live Google Gemini provider. Answers all census questions directly using RAG context + Gemini."""

    name = "gemini"
    mode = "live"

    def _call_gemini(self, prompt: str) -> str:
        model = settings.llm_model if settings.llm_model != "demo-grounded-v1" else "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={settings.gemini_api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 650},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        lang_label = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(language, "English")
        context = "\n\n".join(f"[{c.title}] {c.excerpt}" for c in citations) if citations else "No local document matched."
        prompt = (
            f"You are Census Mitra AI, a helpful, elder-friendly civic awareness assistant for India (pilot: Kasaragod, Kerala).\n"
            f"Respond in clear, simple, direct {lang_label}. Give a straight answer right away without robotic disclaimers or boilerplate.\n"
            "Use the RAG Context below if relevant, AND use your knowledge of the Census of India, Census Act 1948, and Census 2027 "
            "Houselisting/Population Enumeration to answer any census-related question.\n"
            "Never invent unannounced official future dates; if unsure of a live date, advise checking censusindia.gov.in.\n"
            "If the question is completely unrelated to census or civic awareness, politely explain that you only assist with census topics.\n\n"
            f"RAG Context:\n{context}\n\nQuestion: {question}"
        )
        try:
            return self._call_gemini(prompt)
        except Exception as exc:
            logger.warning("Gemini API call failed, falling back to demo: %s", exc)
            return super().generate_grounded_answer(question, language, citations, sufficient)

    def simplify_text(self, text: str, target_language: str, level: str) -> tuple[str, List[str]]:
        lang_label = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(target_language, "English")
        style = {
            "simple": "short, everyday sentences easy for elders to read",
            "very_simple": "very short, ultra-simple sentences (under 15 words each)",
            "bullets": "3 to 5 clear bullet points",
        }.get(level, "plain language")
        prompt = (
            f"Rewrite the following civic/census text into {style} in {lang_label}. "
            "Return only the simplified text.\n\nText:\n" + text
        )
        try:
            out = self._call_gemini(prompt)
            points = [line.lstrip("•-* ").strip() for line in out.splitlines() if line.strip()][:4]
            return out, points or [out]
        except Exception as exc:
            logger.warning("Gemini simplify failed, falling back: %s", exc)
            return super().simplify_text(text, target_language, level)

    def translate_text(self, text: str, source_language: str, target_language: str) -> str:
        if source_language == target_language:
            return text
        src = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(source_language, "English")
        tgt = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(target_language, "Malayalam")
        prompt = (
            f"Translate the following text accurately and naturally from {src} into {tgt}. "
            "Keep it clear and easy for citizens to understand. Return only the translation.\n\n" + text
        )
        try:
            return self._call_gemini(prompt)
        except Exception as exc:
            logger.warning("Gemini translate failed, falling back: %s", exc)
            return super().translate_text(text, source_language, target_language)


def get_llm_provider() -> LLMProvider:
    if settings.llm_provider == "openai" and settings.openai_api_key:
        return OpenAIProvider()
    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        return GeminiProvider()
    if settings.gemini_api_key:
        return GeminiProvider()
    if settings.openai_api_key:
        return OpenAIProvider()
    return DemoLLMProvider()
