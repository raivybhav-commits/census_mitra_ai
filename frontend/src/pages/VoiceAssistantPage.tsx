import React, { useState } from "react";
import { AlertTriangle, CheckCircle2, Mic, MicOff, Play, Square, Volume2 } from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { CitationList } from "../components/CitationList";
import { useLanguage } from "../context/LanguageContext";
import { apiRequest, speakText, stopSpeaking } from "../lib/api";
import { checkClientSafety } from "../lib/guardrail";
import type { LanguageCode, VoiceQueryResponse } from "../types";

const DEMO_VOICE_SAMPLES: { lang: LanguageCode; label: string; text: string }[] = [
  {
    lang: "en",
    label: "English — Enumerator ID",
    text: "How can I verify a census enumerator visiting my home?",
  },
  {
    lang: "ml",
    label: "മലയാളം — OTP സുരക്ഷ",
    text: "സെൻസസ് ഉദ്യോഗസ്ഥർ OTP ചോദിക്കുമോ?",
  },
  {
    lang: "kn",
    label: "ಕನ್ನಡ — ಗೌಪ್ಯತೆ",
    text: "ನನ್ನ ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ಮಾಹಿತಿ ಗೌಪ್ಯವಾಗಿರುತ್ತದೆಯೇ?",
  },
];

interface SpeechRecognitionInstance {
  lang: string;
  interimResults: boolean;
  onresult: ((e: { results: { [i: number]: { [j: number]: { transcript: string } } } }) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

export function VoiceAssistantPage() {
  const { language, setLanguage, t } = useLanguage();
  const [transcript, setTranscript] = useState("");
  const [listening, setListening] = useState(false);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<VoiceQueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [recognitionRef, setRecognitionRef] = useState<SpeechRecognitionInstance | null>(null);

  const runVoiceQuery = async (text: string, overrideLang?: LanguageCode) => {
    const clean = text.trim();
    if (!clean) return;
    const targetLang = overrideLang || language;
    const safety = checkClientSafety(clean, targetLang);
    if (safety.blocked) {
      setError(safety.message || "Sensitive input blocked.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await apiRequest<VoiceQueryResponse>("/voice/query", {
        method: "POST",
        body: JSON.stringify({ transcript: clean, language: targetLang, prefer_concise: true }),
      });
      setResponse(res);
      speakText(res.spoken_text, res.detected_language);
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setLoading(false);
    }
  };

  const toggleMic = () => {
    if (listening && recognitionRef) {
      recognitionRef.stop();
      setListening(false);
      return;
    }
    const w = window as unknown as {
      SpeechRecognition?: new () => SpeechRecognitionInstance;
      webkitSpeechRecognition?: new () => SpeechRecognitionInstance;
    };
    const SR = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!SR) {
      setError(
        "Browser Web Speech microphone API is unavailable in this browser. Use the clearly labelled DEMO voice samples or type your transcript below."
      );
      return;
    }
    setError(null);
    const rec = new SR();
    rec.lang = language === "ml" ? "ml-IN" : language === "kn" ? "kn-IN" : "en-IN";
    rec.interimResults = false;
    rec.onresult = (e) => {
      const heard = e.results?.[0]?.[0]?.transcript || "";
      setTranscript(heard);
      if (heard) runVoiceQuery(heard, language);
    };
    rec.onerror = () => {
      setListening(false);
      setError("Could not capture microphone audio. You can also try a DEMO voice prompt below.");
    };
    rec.onend = () => setListening(false);
    setRecognitionRef(rec);
    setListening(true);
    rec.start();
  };

  return (
    <div>
      <PageHeader
        badge="Module 2 • ASR / TTS Adapters"
        badgeColor="bg-[#18B6A4]/15 text-[#0F7B6E]"
        title={t.modules.items.voice.title}
        subtitle={t.modules.items.voice.desc}
        icon={<Mic className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8 space-y-6">
        <div className="cm-card p-6 sm:p-8 text-center border-t-4 border-t-[#18B6A4]">
          <div className="inline-flex items-center gap-2 rounded-full bg-[#E6F8F6] px-4 py-1.5 text-xs sm:text-sm font-bold text-[#0F7B6E]">
            Tap the green circle to speak, or tap a sample below
          </div>

          <div className="mt-6 flex justify-center">
            <button
              type="button"
              onClick={toggleMic}
              aria-label={listening ? "Stop listening" : "Start voice input"}
              className={`relative flex h-28 w-28 items-center justify-center rounded-full text-white shadow-xl transition-all ${
                listening
                  ? "bg-[#E53E3E] scale-105 animate-pulse"
                  : "bg-gradient-to-br from-[#2878E5] via-[#18B6A4] to-[#8067E8] hover:scale-105"
              }`}
            >
              {listening ? <MicOff className="h-10 w-10" /> : <Mic className="h-10 w-10" />}
            </button>
          </div>

          {/* Animated Waveform Indicator */}
          <div className="mt-5 flex h-8 items-center justify-center gap-1.5" aria-hidden="true">
            {[16, 26, 20, 32, 18, 28, 14, 24, 18].map((h, i) => (
              <div
                key={i}
                className={`w-1.5 rounded-full transition-all duration-300 ${
                  listening || loading ? "bg-[#18B6A4] animate-pulse" : "bg-[#CFE0F5]"
                }`}
                style={{
                  height: listening || loading ? `${h}px` : "8px",
                  animationDelay: `${i * 80}ms`,
                }}
              />
            ))}
          </div>

          <p className="mt-2 text-sm font-semibold text-[#142B4A]">
            {listening
              ? "Listening... Speak clearly in Malayalam, English, or Kannada"
              : loading
              ? "Processing through VoiceAgent → InformationAgent..."
              : "Tap microphone to speak, or select a DEMO voice sample below"}
          </p>

          {/* Language quick pills */}
          <div className="mt-5 flex flex-wrap justify-center gap-2">
            {(["ml", "en", "kn"] as LanguageCode[]).map((code) => (
              <button
                key={code}
                type="button"
                onClick={() => setLanguage(code)}
                className={`rounded-full px-4 py-1.5 text-xs font-bold transition-all ${
                  language === code
                    ? "bg-[#142B4A] text-white"
                    : "bg-[#F2F7FD] text-[#354E6E] hover:bg-[#E1ECFA]"
                }`}
              >
                {code === "ml" ? "മലയാളം (ml-IN)" : code === "kn" ? "ಕನ್ನಡ (kn-IN)" : "English (en-IN)"}
              </button>
            ))}
          </div>

          {/* Manual transcript fallback */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              runVoiceQuery(transcript);
            }}
            className="mt-6 flex flex-col sm:flex-row gap-2.5 max-w-2xl mx-auto"
          >
            <input
              type="text"
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Or type a spoken query transcript..."
              className="cm-input flex-1"
            />
            <button type="submit" disabled={loading || !transcript.trim()} className="cm-btn-primary">
              <Play className="h-4 w-4" /> Ask Voice AI
            </button>
          </form>

          {/* Demo Voice Sample Buttons */}
          <div className="mt-6 border-t border-[#E6EFFA] pt-5">
            <p className="text-xs font-bold uppercase tracking-wider text-[#5A7391] mb-3">
              Try DEMO Multilingual Voice Prompts
            </p>
            <div className="grid gap-2.5 sm:grid-cols-3">
              {DEMO_VOICE_SAMPLES.map((s) => (
                <button
                  key={s.label}
                  type="button"
                  onClick={() => {
                    setLanguage(s.lang);
                    setTranscript(s.text);
                    runVoiceQuery(s.text, s.lang);
                  }}
                  className="rounded-xl border border-[#DCE8F7] bg-[#F7FAFE] p-3 text-left text-xs hover:border-[#18B6A4] hover:bg-[#EBF9F7] transition-all"
                >
                  <div className="font-bold text-[#142B4A]">{s.label}</div>
                  <div className="mt-1 text-[#4D6684]">{s.text}</div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {error && (
          <div className="flex items-start gap-2.5 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
            <AlertTriangle className="h-5 w-5 shrink-0 text-amber-600" />
            <span>{error}</span>
          </div>
        )}

        {response && (
          <div className="cm-card p-6">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E6EFFA] pb-3">
              <div className="flex flex-wrap items-center gap-2">
                {response.blocked_pii ? (
                  <span className="cm-badge bg-red-100 text-red-700">Blocked Sensitive Input</span>
                ) : (
                  <span className="cm-badge bg-[#18B6A4]/15 text-[#0F7B6E]">
                    <CheckCircle2 className="h-3.5 w-3.5" /> Spoken Response Ready ({response.detected_language.toUpperCase()})
                  </span>
                )}
                <span className="cm-badge bg-[#EBF3FC] text-[#2878E5] text-[10px]">
                  {response.asr_provider} • {response.tts_provider}
                </span>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => speakText(response.spoken_text, response.detected_language)}
                  className="cm-btn-secondary py-1.5 text-xs"
                >
                  <Volume2 className="h-3.5 w-3.5 text-[#18B6A4]" /> {t.common.listen}
                </button>
                <button
                  type="button"
                  onClick={stopSpeaking}
                  className="cm-btn-secondary py-1.5 text-xs"
                >
                  <Square className="h-3 w-3" /> {t.common.stop}
                </button>
              </div>
            </div>

            <div className="mt-4">
              <div className="text-xs font-bold uppercase tracking-wider text-[#5A7391]">Transcript</div>
              <p className="mt-1 text-sm font-semibold text-[#142B4A]">“{response.transcript}”</p>
            </div>
            <div className="mt-4">
              <div className="text-xs font-bold uppercase tracking-wider text-[#5A7391]">Answer</div>
              <p className="mt-1 whitespace-pre-line text-sm leading-relaxed text-[#2D4666]">
                {response.answer}
              </p>
            </div>
            <div className="mt-3 rounded-lg bg-[#142B4A] px-3 py-2 text-[11px] font-mono text-[#9DECE2]">
              {response.agent_trace.join(" → ")}
            </div>
            <CitationList citations={response.citations} />
          </div>
        )}
      </div>
    </div>
  );
}
