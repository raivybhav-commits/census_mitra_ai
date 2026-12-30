import React, { useState } from "react";
import { Check, Copy, Languages, Sparkles, Volume2 } from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { useLanguage } from "../context/LanguageContext";
import { apiRequest, speakText } from "../lib/api";
import { checkClientSafety } from "../lib/guardrail";
import type { LanguageCode, SimplifyResponse, TranslateResponse } from "../types";

const SAMPLE_CIRCULAR =
  "Pursuant to Section 15 of the Census Act, 1948, all individual particulars collected during enumeration shall maintain strict confidentiality and are not admissible as evidence in ordinary legal proceedings. Subsequently, only aggregate anonymized statistics are approved for dissemination to facilitate public infrastructure planning across each jurisdiction.";

export function SimplifyTranslatePage() {
  const { language, t } = useLanguage();
  const [text, setText] = useState(SAMPLE_CIRCULAR);
  const [sourceLang, setSourceLang] = useState<LanguageCode>("en");
  const [targetLang, setTargetLang] = useState<LanguageCode>(language);
  const [level, setLevel] = useState<"simple" | "very_simple" | "bullets">("simple");
  const [mode, setMode] = useState<"simplify" | "translate">("simplify");
  const [loading, setLoading] = useState(false);
  const [simpRes, setSimpRes] = useState<SimplifyResponse | null>(null);
  const [transRes, setTransRes] = useState<TranslateResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const runAction = async () => {
    const clean = text.trim();
    if (!clean) return;
    const safety = checkClientSafety(clean, targetLang);
    if (safety.blocked) {
      setError(safety.message || "Sensitive input blocked.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      if (mode === "simplify") {
        const res = await apiRequest<SimplifyResponse>("/simplify", {
          method: "POST",
          body: JSON.stringify({
            text: clean,
            source_language: sourceLang,
            target_language: targetLang,
            level,
          }),
        });
        setSimpRes(res);
        setTransRes(null);
      } else {
        const res = await apiRequest<TranslateResponse>("/translate", {
          method: "POST",
          body: JSON.stringify({
            text: clean,
            source_language: sourceLang,
            target_language: targetLang,
          }),
        });
        setTransRes(res);
        setSimpRes(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setLoading(false);
    }
  };

  const outputText =
    mode === "simplify" ? simpRes?.simplified_text || "" : transRes?.translated_text || "";

  const copyOutput = () => {
    if (!outputText) return;
    navigator.clipboard.writeText(outputText).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    });
  };

  return (
    <div>
      <PageHeader
        badge="Module 6 • Language Agent"
        badgeColor="bg-[#18B6A4]/15 text-[#0F7B6E]"
        title={t.modules.items.simplifyTranslate.title}
        subtitle={t.modules.items.simplifyTranslate.desc}
        icon={<Languages className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
        {/* Controls Toolbar */}
        <div className="cm-card mb-6 flex flex-wrap items-center justify-between gap-4 p-4">
          <div className="flex rounded-xl bg-[#F2F7FD] p-1 border border-[#DCE8F7]">
            <button
              type="button"
              onClick={() => setMode("simplify")}
              className={`rounded-lg px-4 py-2 text-xs font-bold ${
                mode === "simplify" ? "bg-[#142B4A] text-white" : "text-[#425D7D]"
              }`}
            >
              Simplify Document
            </button>
            <button
              type="button"
              onClick={() => setMode("translate")}
              className={`rounded-lg px-4 py-2 text-xs font-bold ${
                mode === "translate" ? "bg-[#142B4A] text-white" : "text-[#425D7D]"
              }`}
            >
              Translate EN / ML / KN
            </button>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-xs font-semibold">
            <label className="flex items-center gap-1.5">
              <span className="text-[#5A7391]">From:</span>
              <select
                value={sourceLang}
                onChange={(e) => setSourceLang(e.target.value as LanguageCode)}
                className="rounded-lg border border-[#CFE0F5] bg-white px-2.5 py-1.5 text-[#142B4A]"
              >
                <option value="en">English</option>
                <option value="ml">Malayalam</option>
                <option value="kn">Kannada</option>
              </select>
            </label>
            <label className="flex items-center gap-1.5">
              <span className="text-[#5A7391]">To:</span>
              <select
                value={targetLang}
                onChange={(e) => setTargetLang(e.target.value as LanguageCode)}
                className="rounded-lg border border-[#CFE0F5] bg-white px-2.5 py-1.5 text-[#142B4A]"
              >
                <option value="en">English</option>
                <option value="ml">Malayalam</option>
                <option value="kn">Kannada</option>
              </select>
            </label>
            {mode === "simplify" && (
              <label className="flex items-center gap-1.5">
                <span className="text-[#5A7391]">Level:</span>
                <select
                  value={level}
                  onChange={(e) =>
                    setLevel(e.target.value as "simple" | "very_simple" | "bullets")
                  }
                  className="rounded-lg border border-[#CFE0F5] bg-white px-2.5 py-1.5 text-[#142B4A]"
                >
                  <option value="simple">Simple</option>
                  <option value="very_simple">Very Simple</option>
                  <option value="bullets">Bullet Summary</option>
                </select>
              </label>
            )}
          </div>
        </div>

        {/* Side-by-Side Workspace */}
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="cm-card flex flex-col p-5">
            <div className="mb-2 flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#142B4A]">Original Text / Circular</h2>
              <button
                type="button"
                onClick={() => setText(SAMPLE_CIRCULAR)}
                className="text-xs font-semibold text-[#2878E5] hover:underline"
              >
                Load sample
              </button>
            </div>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={9}
              className="cm-input flex-1 resize-none leading-relaxed"
              placeholder="Paste complex census circular or public notice text..."
            />
            {error && (
              <div className="mt-3 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-xs font-semibold text-red-700">
                {error}
              </div>
            )}
            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs text-[#5A7391]">
                {text.trim() ? text.trim().split(/\s+/).length : 0} words
              </span>
              <button
                type="button"
                onClick={runAction}
                disabled={loading || text.trim().length < 4}
                className="cm-btn-primary"
              >
                <Sparkles className="h-4 w-4" />
                {loading
                  ? t.common.loading
                  : mode === "simplify"
                  ? "Simplify Now"
                  : "Translate Now"}
              </button>
            </div>
          </div>

          <div className="cm-card flex flex-col p-5 bg-[#F8FBFF]">
            <div className="mb-2 flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#142B4A]">
                {mode === "simplify" ? "Plain-Language Output" : "Translated Output"}
              </h2>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  disabled={!outputText}
                  onClick={() => speakText(outputText, targetLang)}
                  className="rounded-lg border border-[#D4E3F6] bg-white px-2.5 py-1 text-xs font-semibold text-[#142B4A] disabled:opacity-40 inline-flex items-center gap-1"
                >
                  <Volume2 className="h-3.5 w-3.5 text-[#18B6A4]" /> {t.common.listen}
                </button>
                <button
                  type="button"
                  disabled={!outputText}
                  onClick={copyOutput}
                  className="rounded-lg border border-[#D4E3F6] bg-white px-2.5 py-1 text-xs font-semibold text-[#142B4A] disabled:opacity-40 inline-flex items-center gap-1"
                >
                  {copied ? (
                    <>
                      <Check className="h-3.5 w-3.5 text-[#18B6A4]" /> {t.common.copied}
                    </>
                  ) : (
                    <>
                      <Copy className="h-3.5 w-3.5" /> {t.common.copy}
                    </>
                  )}
                </button>
              </div>
            </div>

            {outputText ? (
              <div className="flex-1 flex flex-col">
                <div className="mb-3 flex flex-wrap gap-2">
                  {simpRes && (
                    <span className="cm-badge bg-[#18B6A4]/15 text-[#0F7B6E]">
                      {simpRes.reading_level} ({simpRes.simplified_word_count} words)
                    </span>
                  )}
                  <span className="cm-badge bg-[#FFC857]/25 text-[#7A5200]">
                    {(simpRes?.mode || transRes?.mode) === "live" ? "LIVE AI" : "DEMO MODE"}
                  </span>
                </div>
                <div className="flex-1 rounded-xl border border-[#DCE8F7] bg-white p-4 text-sm leading-relaxed text-[#142B4A] whitespace-pre-line">
                  {outputText}
                </div>
                <p className="mt-3 text-[11px] text-[#5A7391]">
                  {simpRes?.note || transRes?.note}
                </p>
              </div>
            ) : (
              <div className="flex flex-1 items-center justify-center rounded-xl border border-dashed border-[#CFE0F5] p-8 text-center text-sm text-[#68819E]">
                Click “{mode === "simplify" ? "Simplify Now" : "Translate Now"}” to generate an accessible
                version in {targetLang.toUpperCase()}.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
