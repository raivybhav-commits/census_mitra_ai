from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.core.config import get_settings

settings = get_settings()

VOICE_LOCALE_MAP = {
    "en": "en-IN",
    "ml": "ml-IN",
    "kn": "kn-IN",
}


@dataclass
class SpeechSynthesisResult:
    provider: str
    mode: str
    locale: str
    text: str
    audio_data_url: str | None
    client_synthesis_recommended: bool


class SpeechProvider(Protocol):
    asr_name: str
    tts_name: str
    mode: str

    def synthesize(self, text: str, language: str) -> SpeechSynthesisResult:
        ...


class DemoSpeechProvider:
    """Zero-credential speech adapter leveraging client-side Web Speech API with graceful demo fallback."""

    asr_name = "demo-browser-asr"
    tts_name = "demo-browser-tts"
    mode = "demo"

    def synthesize(self, text: str, language: str) -> SpeechSynthesisResult:
        return SpeechSynthesisResult(
            provider=self.tts_name,
            mode=self.mode,
            locale=VOICE_LOCALE_MAP.get(language, "en-IN"),
            text=text,
            audio_data_url=None,
            client_synthesis_recommended=True,
        )


class BhashiniSpeechProvider(DemoSpeechProvider):
    """Adapter placeholder for Digital India Bhashini ASR/TTS pipelines (EN/ML/KN)."""

    asr_name = "bhashini-asr"
    tts_name = "bhashini-tts"
    mode = "live"


def get_speech_provider() -> SpeechProvider:
    if settings.asr_provider == "bhashini" and settings.bhashini_api_key:
        return BhashiniSpeechProvider()
    return DemoSpeechProvider()
