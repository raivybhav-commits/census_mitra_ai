import React, { useState } from "react";
import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  Cpu,
  Send,
  ShieldAlert,
  Sparkles,
  Volume2,
  VolumeX,
} from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { CitationList } from "../components/CitationList";
import { FeedbackWidget } from "../components/FeedbackWidget";
import { useLanguage } from "../context/LanguageContext";
import { apiRequest, speakText, stopSpeaking } from "../lib/api";
import { checkClientSafety } from "../lib/guardrail";
import type { AssistantAskResponse, LanguageCode } from "../types";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  meta?: AssistantAskResponse;
}

const SAMPLE_PROMPTS: Record<LanguageCode, string[]> = {
  en: [
    "Is my census data kept confidential under the law?",
    "Will a census enumerator ever ask for an OTP?",
    "How can I verify an official census enumerator?",
    "Why was Kasaragod chosen for this pilot?",
  ],
  ml: [
    "സെൻസസ് വിവരങ്ങളുടെ സ്വകാര്യത സുരക്ഷിതമാണോ?",
    "സെൻസസ് ഉദ്യോഗസ്ഥർ OTP ചോദിക്കുമോ?",
    "എന്യൂമറേറ്ററെ എങ്ങനെ തിരിച്ചറിയാം?",
    "എന്തുകൊണ്ടാണ് കാസർകോട് പൈലറ്റ്?",
  ],
  kn: [
    "ಜನಗಣತಿ ಮಾಹಿತಿ ಗೌಪ್ಯವಾಗಿರುತ್ತದೆಯೇ?",
    "ಜನಗಣತಿ ಸಿಬ್ಬಂದಿ OTP ಕೇಳುತ್ತಾರೆಯೇ?",
    "ಗಣತಿದಾರರನ್ನು ಹೇಗೆ ಪರಿಶೀಲಿಸಬಹುದು?",
    "ಕಾಸರಗೋಡು ಪೈಲಟ್ ಬಗ್ಗೆ ತಿಳಿಸಿ",
  ],
};

export function AssistantPage() {
  const { language, t } = useLanguage();
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [guardWarning, setGuardWarning] = useState<string | null>(null);
  const [speakingId, setSpeakingId] = useState<string | null>(null);
  const [showTrace, setShowTrace] = useState<Record<string, boolean>>({});

  const sendQuestion = async (rawQuestion: string) => {
    const q = rawQuestion.trim();
    if (!q || loading) return;

    const safety = checkClientSafety(q, language);
    if (safety.blocked) {
      setGuardWarning(safety.message || "Sensitive information blocked.");
      return;
    }
    setGuardWarning(null);
    setInput("");

    const userMsg: ChatMessage = { id: `u-${Date.now()}`, role: "user", content: q };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await apiRequest<AssistantAskResponse>("/assistant/ask", {
        method: "POST",
        body: JSON.stringify({ question: q, language }),
      });
      setMessages((prev) => [
        ...prev,
        { id: `a-${Date.now()}`, role: "assistant", content: res.answer, meta: res },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          role: "assistant",
          content: err instanceof Error ? err.message : t.common.error,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const toggleSpeak = (msg: ChatMessage) => {
    if (speakingId === msg.id) {
      stopSpeaking();
      setSpeakingId(null);
      return;
    }
    const ok = speakText(msg.content, msg.meta?.language || language);
    if (ok) setSpeakingId(msg.id);
  };

  return (
    <div>
      <PageHeader
        badge="Module 1 • RAG-Grounded AI"
        title={t.modules.items.assistant.title}
        subtitle={t.modules.items.assistant.desc}
        icon={<Bot className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8">
        {/* Safety Notice Pill */}
        <div className="mb-6 flex items-start gap-3 rounded-2xl border border-[#FFC857]/50 bg-[#FFC857]/12 p-4 text-xs sm:text-sm text-[#5C4100]">
          <ShieldAlert className="h-5 w-5 shrink-0 text-[#B37C00] mt-0.5" />
          <div>
            <strong>Privacy Guardrail Active:</strong> Never type Aadhaar numbers, OTPs, bank details, or
            household survey answers. Answers come strictly from approved reference documents — if evidence
            is insufficient, the assistant explicitly says so instead of guessing.
          </div>
        </div>

        {/* Chat Container */}
        <div className="cm-card flex flex-col overflow-hidden min-h-[380px] sm:min-h-[480px]">
          <div className="flex-1 space-y-4 sm:space-y-5 p-3.5 sm:p-6 overflow-y-auto max-h-[60vh] sm:max-h-[600px]">
            {messages.length === 0 && (
              <div className="py-6 text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-[#2878E5] to-[#18B6A4] text-white shadow-soft">
                  <Sparkles className="h-7 w-7" />
                </div>
                <h2 className="mt-4 text-lg font-bold text-[#142B4A]">
                  Ask a grounded census awareness question
                </h2>
                <p className="cm-muted mt-1 text-sm text-[#5A7391]">
                  Try one of these verified sample prompts in your selected language:
                </p>
                <div className="mt-5 grid gap-2.5 sm:grid-cols-2 max-w-2xl mx-auto">
                  {SAMPLE_PROMPTS[language].map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      onClick={() => sendQuestion(prompt)}
                      className="rounded-xl border border-[#D7E6F7] bg-[#F6FAFF] p-3.5 text-left text-xs font-semibold text-[#142B4A] hover:border-[#2878E5] hover:bg-[#EBF3FC] transition-all"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-3xl rounded-2xl px-4 py-3.5 text-sm leading-relaxed ${
                    msg.role === "user"
                      ? "bg-[#142B4A] text-white shadow-soft"
                      : "w-full border border-[#DCE8F7] bg-white text-[#142B4A] shadow-sm"
                  }`}
                >
                  {msg.role === "assistant" && msg.meta && (
                    <div className="mb-2.5 flex flex-wrap items-center justify-between gap-2 border-b border-[#EDF3FA] pb-2">
                      <div className="flex flex-wrap items-center gap-2">
                        {msg.meta.blocked_pii ? (
                          <span className="cm-badge bg-red-100 text-red-700">
                            <AlertTriangle className="h-3 w-3" /> Blocked PII
                          </span>
                        ) : msg.meta.sufficient_evidence ? (
                          <span className="cm-badge bg-[#18B6A4]/15 text-[#0F7B6E]">
                            <CheckCircle2 className="h-3 w-3" /> {t.common.verifiedSource} (
                            {Math.round(msg.meta.confidence * 100)}%)
                          </span>
                        ) : (
                          <span className="cm-badge bg-[#FFC857]/25 text-[#7A5200]">
                            <AlertTriangle className="h-3 w-3" /> {t.common.insufficientEvidence}
                          </span>
                        )}
                        <span className="cm-badge bg-[#EBF3FC] text-[#2878E5] text-[10px]">
                          {msg.meta.mode === "live" ? "LIVE" : "DEMO"} • {msg.meta.provider}
                        </span>
                      </div>

                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => toggleSpeak(msg)}
                          className="inline-flex items-center gap-1 rounded-lg bg-[#F2F7FD] px-2.5 py-1 text-[11px] font-semibold text-[#142B4A] hover:bg-[#E1ECFA]"
                        >
                          {speakingId === msg.id ? (
                            <>
                              <VolumeX className="h-3.5 w-3.5" /> {t.common.stop}
                            </>
                          ) : (
                            <>
                              <Volume2 className="h-3.5 w-3.5" /> {t.common.listen}
                            </>
                          )}
                        </button>
                        <button
                          type="button"
                          onClick={() =>
                            setShowTrace((prev) => ({ ...prev, [msg.id]: !prev[msg.id] }))
                          }
                          className="inline-flex items-center gap-1 rounded-lg bg-[#F2F7FD] px-2 py-1 text-[11px] font-semibold text-[#5A7391] hover:text-[#142B4A]"
                          title="Inspect backend agent workflow trace"
                        >
                          <Cpu className="h-3.5 w-3.5" /> Trace
                        </button>
                      </div>
                    </div>
                  )}

                  <div className="whitespace-pre-line">{msg.content}</div>

                  {showTrace[msg.id] && msg.meta && (
                    <div className="mt-3 rounded-lg bg-[#142B4A] px-3 py-2 text-[11px] font-mono text-[#9DECE2]">
                      {msg.meta.agent_trace.join("  →  ")}
                    </div>
                  )}

                  {msg.meta && msg.meta.citations.length > 0 && (
                    <CitationList citations={msg.meta.citations} />
                  )}

                  {msg.role === "assistant" && msg.meta && !msg.meta.blocked_pii && (
                    <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-[#EDF3FA] pt-3">
                      <FeedbackWidget module="assistant" />
                      {msg.meta.follow_ups.length > 0 && (
                        <div className="flex flex-wrap gap-1.5">
                          {msg.meta.follow_ups.slice(0, 2).map((fu) => (
                            <button
                              key={fu}
                              type="button"
                              onClick={() => sendQuestion(fu)}
                              className="rounded-full bg-[#EBF3FC] px-3 py-1 text-[11px] font-semibold text-[#2878E5] hover:bg-[#DCEAF9]"
                            >
                              + {fu}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-2.5 text-sm font-medium text-[#5A7391]">
                <div className="h-2.5 w-2.5 rounded-full bg-[#2878E5] animate-bounce" />
                <div className="h-2.5 w-2.5 rounded-full bg-[#18B6A4] animate-bounce [animation-delay:0.15s]" />
                <div className="h-2.5 w-2.5 rounded-full bg-[#8067E8] animate-bounce [animation-delay:0.3s]" />
                <span>Retrieving approved evidence...</span>
              </div>
            )}
          </div>

          {/* Input Bar */}
          <div className="border-t border-[#DCE8F7] bg-[#F8FBFF] p-4">
            {guardWarning && (
              <div className="mb-3 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-xs font-semibold text-red-700">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>{guardWarning}</span>
              </div>
            )}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendQuestion(input);
              }}
              className="flex flex-col sm:flex-row gap-2.5"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => {
                  setInput(e.target.value);
                  if (guardWarning) setGuardWarning(null);
                }}
                placeholder={
                  language === "ml"
                    ? "സെൻസസ് ബോധവൽക്കരണ ചോദ്യം ചോദിക്കുക..."
                    : language === "kn"
                    ? "ಜನಗಣತಿ ಜಾಗೃತಿ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ..."
                    : "Ask a census awareness question (no Aadhaar/OTP)..."
                }
                className="cm-input flex-1"
                aria-label="Ask a census awareness question"
              />
              <button type="submit" disabled={loading || !input.trim()} className="cm-btn-primary">
                <Send className="h-4 w-4" />
                {t.common.send}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
