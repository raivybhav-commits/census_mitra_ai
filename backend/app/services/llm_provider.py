from __future__ import annotations

import json
import urllib.request
from typing import Dict, List, Protocol

from app.core.config import get_settings
from app.schemas import Citation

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
        "try asking about census privacy, enumerator verification, the Census Act 1948, or general awareness topics."
    ),
    "ml": (
        "ഈ ചോദ്യത്തിന് വിശ്വസനീയമായി ഉത്തരം നൽകാൻ അംഗീകൃത രേഖകളിൽ മതിയായ തെളിവുകൾ കണ്ടെത്താനായില്ല. "
        "ഔദ്യോഗിക തീയതികളോ സ്ഥിതിവിവരക്കണക്കുകളോ പ്രഖ്യാപനങ്ങളോ ഞാൻ സ്വയം സൃഷ്ടിക്കാറില്ല. "
        "ദയവായി ഔദ്യോഗിക സെൻസസ് പോർട്ടൽ (censusindia.gov.in) പരിശോധിക്കുക, അല്ലെങ്കിൽ സെൻസസ് സ്വകാര്യത, "
        "എന്യൂമറേറ്റർ തിരിച്ചറിയൽ, 1948 സെൻസസ് നിയമം എന്നിവയെക്കുറിച്ച് ചോദിക്കുക."
    ),
    "kn": (
        "ಈ ಪ್ರಶ್ನೆಗೆ ವಿಶ್ವಾಸಾರ್ಹವಾಗಿ ಉತ್ತರಿಸಲು ಅನುಮೋದಿತ ದಾಖಲೆಗಳಲ್ಲಿ ಸಾಕಷ್ಟು ಪುರಾವೆಗಳು ಕಂಡುಬರಲಿಲ್ಲ. "
        "ನಾನು ಅಧಿಕೃತ ದಿನಾಂಕಗಳು, ಅಂಕಿಅಂಶಗಳು ಅಥವಾ ಪ್ರಕಟಣೆಗಳನ್ನು ಊಹಿಸಿ ಹೇಳುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಅಧಿಕೃತ "
        "ಜನಗಣತಿ ಪೋರ್ಟಲ್ (censusindia.gov.in) ಪರಿಶೀಲಿಸಿ ಅಥವಾ ಗೌಪ್ಯತೆ, ಗಣತಿದಾರರ ಗುರುತಿನ ಚೀಟಿ, "
        "1948 ಜನಗಣತಿ ಕಾಯ್ದೆಯ ಕುರಿತು ಕೇಳಿ."
    ),
}

# Curated trilingual glossary / phrasebook for realistic, transparent Demo translation & simplification
MULTILINGUAL_SUMMARIES: Dict[str, Dict[str, str]] = {
    "en": {
        "prefix": "Based on approved reference documents in Census Mitra AI (DEMO mode — verify official circulars on censusindia.gov.in):",
        "fallback_simplify": "In simple terms: ",
        "bullet_intro": "Key points:",
    },
    "ml": {
        "prefix": "സെൻസസ് മിത്ര AI-യിലെ അംഗീകൃത റഫറൻസ് രേഖകളുടെ അടിസ്ഥാനത്തിൽ (ഡെമോ മോഡ് — ഔദ്യോഗിക അറിയിപ്പുകൾക്ക് censusindia.gov.in കാണുക):",
        "fallback_simplify": "ലളിതമായി പറഞ്ഞാൽ: ",
        "bullet_intro": "പ്രധാന കാര്യങ്ങൾ:",
    },
    "kn": {
        "prefix": "ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ನ ಅನುಮೋದಿತ ಉಲ್ಲೇಖ ದಾಖಲೆಗಳ ಆಧಾರದ ಮೇಲೆ (ಡೆಮೊ ಮೋಡ್ — ಅಧಿಕೃತ ಪ್ರಕಟಣೆಗಳಿಗೆ censusindia.gov.in ನೋಡಿ):",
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

# Topic-specific natural trilingual grounded explanations for clean demo UX
TOPIC_ANSWERS: List[Dict[str, object]] = [
    {
        "keys": ["privacy", "confidential", "secret", "safe", "act", "1948", "court", "share"],
        "ml": (
            "1948-ലെ സെൻസസ് നിയമപ്രകാരം സെൻസസിനായി ശേഖരിക്കുന്ന വ്യക്തിഗത വിവരങ്ങൾ പൂർണ്ണമായും "
            "രഹസ്യമാണ്. കോടതികൾക്ക് പോലും വ്യക്തിഗത രേഖകൾ പരിശോധിക്കാൻ കഴിയില്ല; സർക്കാർ "
            "നയരൂപീകരണത്തിനായി മൊത്തം സ്ഥിതിവിവരക്കണക്കുകൾ (Aggregate Statistics) മാത്രമാണ് പ്രസിദ്ധീകരിക്കുന്നത്."
        ),
        "kn": (
            "1948 ರ ಜನಗಣತಿ ಕಾಯ್ದೆಯ ಪ್ರಕಾರ, ಜನಗಣತಿಯಲ್ಲಿ ಸಂಗ್ರಹಿಸಲಾಗುವ ವೈಯಕ್ತಿಕ ಮಾಹಿತಿಯು ಸಂಪೂರ್ಣವಾಗಿ "
            "ಗೌಪ್ಯವಾಗಿರುತ್ತದೆ. ನ್ಯಾಯಾಲಯಗಳಿಗೂ ವೈಯಕ್ತಿಕ ದಾಖಲೆಗಳನ್ನು ತೆರೆಯಲು ಅನುಮತಿಯಿಲ್ಲ; ಸಾರ್ವಜನಿಕ "
            "ಯೋಜನೆಗಳಿಗಾಗಿ ಕೇವಲ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳನ್ನು (Aggregate Data) ಮಾತ್ರ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ."
        ),
    },
    {
        "keys": ["otp", "aadhaar", "scam", "fraud", "phone", "call", "money", "fee", "pay"],
        "ml": (
            "ശ്രദ്ധിക്കുക: സെൻസസ് ഉദ്യോഗസ്ഥർ ഒരിക്കലും OTP, ബാങ്ക് വിവരങ്ങൾ, അല്ലെങ്കിൽ പണം "
            "ആവശ്യപ്പെടുകയില്ല. ആരെങ്കിലും ഫോണിലൂടെയോ മെസേജിലൂടെയോ OTP അല്ലെങ്കിൽ ആധാർ "
            "വിവരങ്ങൾ ചോദിച്ചാൽ ഉടൻ നിരസിക്കുകയും ഔദ്യോഗിക അധികൃതരെ അറിയിക്കുകയും ചെയ്യുക."
        ),
        "kn": (
            "ಎಚ್ಚರಿಕೆ: ಜನಗಣತಿ ಅಧಿಕಾರಿಗಳು ಎಂದಿಗೂ OTP, ಬ್ಯಾಂಕ್ ವಿವರಗಳು ಅಥವಾ ಹಣವನ್ನು ಕೇಳುವುದಿಲ್ಲ. "
            "ಯಾರಾದರೂ ಫೋನ್ ಅಥವಾ ಸಂದೇಶದ ಮೂಲಕ OTP ಅಥವಾ ಆಧಾರ್ ವಿವರಗಳನ್ನು ಕೇಳಿದರೆ ದಯವಿಟ್ಟು "
            "ಹಂಚಿಕೊಳ್ಳಬೇಡಿ."
        ),
    },
    {
        "keys": ["enumerator", "verify", "id card", "identity", "official", "badge", "visit"],
        "ml": (
            "വീട് സന്ദർശിക്കുന്ന സെൻസസ് എന്യൂമറേറ്റർമാരുടെ ഔദ്യോഗിക തിരിച്ചറിയൽ കാർഡും "
            "നിയമന ഉത്തരവും നിങ്ങൾക്ക് പരിശോധിക്കാം. സംശയമുണ്ടെങ്കിൽ കാസർകോട് ജില്ലാ/താലൂക്ക് "
            "ഓഫീസ് അല്ലെങ്കിൽ ഔദ്യോഗിക സെൻസസ് പോർട്ടൽ വഴി സ്ഥിരീകരിക്കുക."
        ),
        "kn": (
            "ಮನೆಗೆ ಭೇಟಿ ನೀಡುವ ಜನಗಣತಿ ಗಣತಿದಾರರ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿ ಮತ್ತು ನೇಮಕಾತಿ ಪತ್ರವನ್ನು "
            "ಪರಿಶೀಲಿಸುವ ಹಕ್ಕು ನಿಮಗಿದೆ. ಸಂದೇಹವಿದ್ದರೆ ಸ್ಥಳೀಯ ತಾಲೂಕು/ಜಿಲ್ಲಾ ಕಚೇರಿ ಅಥವಾ ಅಧಿಕೃತ "
            "ಜನಗಣತಿ ಪೋರ್ಟಲ್ ಮೂಲಕ ದೃಢೀಕರಿಸಿ."
        ),
    },
    {
        "keys": ["kasaragod", "pilot", "kerala", "language", "malayalam", "kannada", "multilingual"],
        "ml": (
            "കേരളത്തിലെ കാസർകോട് ജില്ല ബഹുഭാഷാ സമൂഹം (മലയാളം, കന്നഡ, ഇംഗ്ലീഷ്) ആയതിനാലാണ് "
            "സെൻസസ് മിത്ര AI-യുടെ പൈലറ്റ് മേഖലയായി തിരഞ്ഞെടുത്തിരിക്കുന്നത്. ഇത് ഒരു സ്വതന്ത്ര "
            "ബോധവൽക്കരണ പ്രോട്ടോടൈപ്പാണ്."
        ),
        "kn": (
            "ಕೇರಳದ ಕಾಸರಗೋಡು ಜಿಲ್ಲೆಯು ಬಹುಭಾಷಾ ಸಮುದಾಯವನ್ನು (ಮಲಯಾಳಂ, ಕನ್ನಡ, ಇಂಗ್ಲಿಷ್) "
            "ಹೊಂದಿರುವುದರಿಂದ ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ನ ಪೈಲಟ್ ಪ್ರದೇಶವಾಗಿ ಆಯ್ಕೆ ಮಾಡಲಾಗಿದೆ. ಇದು "
            "ಸ್ವತಂತ್ರ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್ ಆಗಿದೆ."
        ),
    },
    {
        "keys": ["tax", "income", "welfare", "ration", "benefit", "scheme"],
        "ml": (
            "സെൻസസ് വിവരങ്ങൾ നികുതി പിരിക്കാനോ റേഷൻ കാർഡ് റദ്ദാക്കാനോ ഉപയോഗിക്കില്ല. "
            "വിദ്യാഭ്യാസം, ആരോഗ്യം, റോഡ്, പാർപ്പിടം തുടങ്ങിയ പൊതുവികസന പദ്ധതികൾ ആസൂത്രണം "
            "ചെയ്യാനാണ് മൊത്തത്തിലുള്ള ജനസംഖ്യാ കണക്കുകൾ ഉപയോഗിക്കുന്നത്."
        ),
        "kn": (
            "ಜನಗಣತಿ ಮಾಹಿತಿಯನ್ನು ತೆರಿಗೆ ವಸೂಲಿ ಮಾಡಲು ಅಥವಾ ರೇಷನ್ ಕಾರ್ಡ್ ರದ್ದುಪಡಿಸಲು ಬಳಸುವುದಿಲ್ಲ. "
            "ಶಿಕ್ಷಣ, ಆರೋಗ್ಯ, ರಸ್ತೆ ಮತ್ತು ವಸತಿಯಂತಹ ಸಾರ್ವಜನಿಕ ಯೋಜನೆಗಳನ್ನು ರೂಪಿಸಲು ಒಟ್ಟು "
            "ಅಂಕಿಅಂಶಗಳನ್ನು ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ."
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
    """Transparent, zero-credential grounded demo provider. Never fabricates facts."""

    name = "demo-grounded-v1"
    mode = "demo"

    def _match_topic_translation(self, text: str, language: str) -> str | None:
        if language == "en":
            return None
        lowered = text.lower()
        for entry in TOPIC_ANSWERS:
            keys = entry["keys"]
            if any(k in lowered for k in keys):  # type: ignore[union-attr]
                return str(entry.get(language, ""))
        return None

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        if not sufficient or not citations:
            return INSUFFICIENT_MESSAGES.get(language, INSUFFICIENT_MESSAGES["en"])

        meta = MULTILINGUAL_SUMMARIES.get(language, MULTILINGUAL_SUMMARIES["en"])
        top = citations[0]

        if language in ("ml", "kn"):
            localized = self._match_topic_translation(f"{question} {top.title} {top.excerpt}", language)
            source_line = (
                f"\n\n📌 {top.title} ({top.source_org}, v{top.version})"
                + (f"\n🔗 {top.source_url}" if top.source_url else "")
            )
            if localized:
                return f"{meta['prefix']}\n\n{localized}{source_line}"
            return (
                f"{meta['prefix']}\n\n"
                f"{top.excerpt}{source_line}\n\n"
                f"({ 'ഡെമോ വിവർത്തന കുറിപ്പ്: കൂടുതൽ ഔദ്യോഗിക വിശദാംശങ്ങൾ ഇംഗ്ലീഷ് ഉറവിടത്തിൽ ഉണ്ട്.' if language == 'ml' else 'ಡೆಮೊ ಅನುವಾದ ಸೂಚನೆ: ಹೆಚ್ಚಿನ ಅಧಿಕೃತ ವಿವರಗಳು ಮೂಲ ಇಂಗ್ಲಿಷ್ ದಾಖಲೆಯಲ್ಲಿವೆ.' })"
            )

        # Grounded English synthesis directly from top approved excerpts
        lines = [meta["prefix"], ""]
        for idx, c in enumerate(citations[:2], start=1):
            clean_excerpt = c.excerpt.replace("\n", " ").strip()
            lines.append(f"{idx}. {clean_excerpt} [{c.title} v{c.version}]")
        lines.append("")
        lines.append("Note: Always cross-check current schedules and official circulars on censusindia.gov.in.")
        return "\n".join(lines)

    def simplify_text(self, text: str, target_language: str, level: str) -> tuple[str, List[str]]:
        sentences = [
            s.strip()
            for s in text.replace("\n", " ").split(".")
            if len(s.strip()) > 8
        ]
        if not sentences:
            sentences = [text.strip()]

        # Replace common legal/bureaucratic phrases with plain language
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

        if target_language == "ml":
            localized = self._match_topic_translation(text, "ml")
            if localized:
                return localized, [localized]
            prefix = MULTILINGUAL_SUMMARIES["ml"]["fallback_simplify"]
            return f"{prefix}{' '.join(plain_sentences[:2])}", key_points

        if target_language == "kn":
            localized = self._match_topic_translation(text, "kn")
            if localized:
                return localized, [localized]
            prefix = MULTILINGUAL_SUMMARIES["kn"]["fallback_simplify"]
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
            # Word-by-word glossary replacement + helpful summary in Demo mode
            import re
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

        # Indic -> English demo mode hint
        detected_terms = []
        for en_word, translations in COMMON_PHRASE_DICT.items():
            for lang in ("ml", "kn"):
                val = translations.get(lang, "")
                root = val.split(" ")[0].strip("()")
                if root and len(root) >= 3 and root in text:
                    detected_terms.append(f"{root} → {en_word}")
        if detected_terms:
            return f"DEMO Translation (connect Gemini/OpenAI API for full neural translation):\nOriginal: {text}\nRecognized terms: {', '.join(detected_terms)}"
        return f"DEMO Translation (connect live LLM/translation API for full output): {text}"


class OpenAIProvider(DemoLLMProvider):
    """Live OpenAI-compatible provider. Falls back cleanly to DemoLLMProvider if key is missing."""

    name = "openai"
    mode = "live"

    def _call_chat(self, system: str, user: str) -> str:
        payload = {
            "model": settings.llm_model if settings.llm_model != "demo-grounded-v1" else "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.1,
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
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data["choices"][0]["message"]["content"]).strip()

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        if not sufficient or not citations:
            return INSUFFICIENT_MESSAGES.get(language, INSUFFICIENT_MESSAGES["en"])
        context = "\n\n".join(f"[{c.title} v{c.version}] {c.excerpt}" for c in citations)
        lang_label = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(language, "English")
        system = (
            "You are Census Mitra AI, an independent civic awareness assistant. "
            f"Answer strictly in {lang_label} using ONLY the provided approved context. "
            "Never invent official dates, statistics, or announcements. Cite document titles."
        )
        return self._call_chat(system, f"Context:\n{context}\n\nQuestion: {question}")


class GeminiProvider(DemoLLMProvider):
    """Live Google Gemini provider adapter. Activated when LLM_PROVIDER=gemini and GEMINI_API_KEY is set."""

    name = "gemini"
    mode = "live"

    def generate_grounded_answer(
        self, question: str, language: str, citations: List[Citation], sufficient: bool
    ) -> str:
        if not sufficient or not citations:
            return INSUFFICIENT_MESSAGES.get(language, INSUFFICIENT_MESSAGES["en"])
        model = settings.llm_model if settings.llm_model != "demo-grounded-v1" else "gemini-2.0-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={settings.gemini_api_key}"
        context = "\n\n".join(f"[{c.title} v{c.version}] {c.excerpt}" for c in citations)
        lang_label = {"en": "English", "ml": "Malayalam", "kn": "Kannada"}.get(language, "English")
        prompt = (
            f"You are Census Mitra AI. Answer strictly in {lang_label} using ONLY the context below. "
            f"Never invent official dates or facts. Cite titles.\n\nContext:\n{context}\n\nQuestion: {question}"
        )
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()


def get_llm_provider() -> LLMProvider:
    if settings.llm_provider == "openai" and settings.openai_api_key:
        return OpenAIProvider()
    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        return GeminiProvider()
    return DemoLLMProvider()
