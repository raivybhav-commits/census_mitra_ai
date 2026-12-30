import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  HelpCircle,
  Search,
  ShieldAlert,
  XCircle,
} from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { CitationList } from "../components/CitationList";
import { FeedbackWidget } from "../components/FeedbackWidget";
import { useLanguage } from "../context/LanguageContext";
import { pickLocalized } from "../i18n/translations";
import { apiRequest } from "../lib/api";
import { checkClientSafety } from "../lib/guardrail";
import type { MythCheckResponse, MythEntry, MythVerdict } from "../types";

const VERDICT_META: Record<
  MythVerdict,
  { label: string; badgeClass: string; borderClass: string; icon: typeof CheckCircle2 }
> = {
  supported: {
    label: "Supported",
    badgeClass: "bg-[#18B6A4]/15 text-[#0F7B6E]",
    borderClass: "border-l-4 border-l-[#18B6A4]",
    icon: CheckCircle2,
  },
  contradicted: {
    label: "Contradicted",
    badgeClass: "bg-red-100 text-red-700",
    borderClass: "border-l-4 border-l-red-500",
    icon: XCircle,
  },
  misleading: {
    label: "Misleading / Context Missing",
    badgeClass: "bg-[#FFC857]/30 text-[#7A5200]",
    borderClass: "border-l-4 border-l-[#FFC857]",
    icon: AlertTriangle,
  },
  unverified: {
    label: "Unverified",
    badgeClass: "bg-[#8067E8]/15 text-[#543CB5]",
    borderClass: "border-l-4 border-l-[#8067E8]",
    icon: HelpCircle,
  },
};

export function MythBusterPage() {
  const { language, t } = useLanguage();
  const [claim, setClaim] = useState("");
  const [checking, setChecking] = useState(false);
  const [result, setResult] = useState<MythCheckResponse | null>(null);
  const [myths, setMyths] = useState<MythEntry[]>([]);
  const [filter, setFilter] = useState<string>("all");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiRequest<MythEntry[]>("/myths")
      .then(setMyths)
      .catch(() => setError("Could not load myth library. Check backend connection."));
  }, []);

  const handleCheck = async (text: string) => {
    const clean = text.trim();
    if (!clean) return;
    const safety = checkClientSafety(clean, language);
    if (safety.blocked) {
      setError(safety.message || "Sensitive information blocked.");
      return;
    }
    setError(null);
    setChecking(true);
    try {
      const res = await apiRequest<MythCheckResponse>("/myths/check", {
        method: "POST",
        body: JSON.stringify({ claim: clean, language }),
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setChecking(false);
    }
  };

  const filtered = filter === "all" ? myths : myths.filter((m) => m.verdict === filter);

  return (
    <div>
      <PageHeader
        badge="Module 3 • Cautious Verification Agent"
        badgeColor="bg-[#8067E8]/15 text-[#5B43C7]"
        title={t.modules.items.mythBuster.title}
        subtitle={t.modules.items.mythBuster.desc}
        icon={<ShieldAlert className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8 space-y-10">
        {/* Claim Verification Form */}
        <div className="cm-card p-6 sm:p-8">
          <h2 className="text-xl font-bold text-[#142B4A]">Verify a forwarded claim or rumor</h2>
          <p className="cm-muted mt-1 text-sm text-[#5A7391]">
            We never invent facts. Claims are cautiously checked against approved documents into four
            clear verdicts: Supported, Contradicted, Misleading / Context Missing, or Unverified.
          </p>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleCheck(claim);
            }}
            className="mt-5 flex flex-col gap-3 sm:flex-row"
          >
            <input
              type="text"
              value={claim}
              onChange={(e) => setClaim(e.target.value)}
              placeholder="Paste a census claim or forward (never include Aadhaar/OTP)..."
              className="cm-input flex-1"
            />
            <button type="submit" disabled={checking || claim.trim().length < 4} className="cm-btn-navy">
              <Search className="h-4 w-4" />
              {checking ? t.common.loading : "Check Claim"}
            </button>
          </form>

          {error && (
            <div className="mt-3 rounded-xl bg-red-50 border border-red-200 px-4 py-2.5 text-xs font-semibold text-red-700">
              {error}
            </div>
          )}

          {result && (
            <div className={`mt-6 rounded-2xl border border-[#DCE8F7] bg-[#F8FBFF] p-5 ${VERDICT_META[result.verdict].borderClass}`}>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className={`cm-badge ${VERDICT_META[result.verdict].badgeClass}`}>
                  {React.createElement(VERDICT_META[result.verdict].icon, { className: "h-4 w-4" })}
                  {result.verdict_label}
                </span>
                <span className="text-xs font-semibold text-[#5A7391]">DEMO Verification Result</span>
              </div>
              <p className="mt-3 text-sm font-bold text-[#142B4A]">Claim: “{result.claim}”</p>
              <p className="mt-2 text-sm leading-relaxed text-[#2F4766]">{result.explanation}</p>
              <p className="mt-2 text-xs text-[#5A7391]">
                <strong>Caution:</strong> {result.caution_note}
              </p>
              <CitationList citations={result.citations} />
              <div className="mt-4 pt-3 border-t border-[#E2ECF7]">
                <FeedbackWidget module="myth_buster" />
              </div>
            </div>
          )}
        </div>

        {/* Pre-verified Myth Library */}
        <div>
          <div className="flex flex-wrap items-center justify-between gap-4">
            <h2 className="text-2xl font-extrabold text-[#142B4A]">
              Reviewed Myth-Check Library (DEMO)
            </h2>
            <div className="flex flex-wrap gap-2">
              {["all", "supported", "contradicted", "misleading", "unverified"].map((v) => (
                <button
                  key={v}
                  type="button"
                  onClick={() => setFilter(v)}
                  className={`rounded-full px-3.5 py-1.5 text-xs font-bold capitalize transition-all ${
                    filter === v
                      ? "bg-[#142B4A] text-white"
                      : "bg-white border border-[#DCE8F7] text-[#354E6E] hover:bg-[#EBF3FC]"
                  }`}
                >
                  {v === "all" ? t.common.all : v}
                </button>
              ))}
            </div>
          </div>

          <div className="mt-6 grid gap-5 md:grid-cols-2">
            {filtered.map((m) => {
              const meta = VERDICT_META[m.verdict];
              const Icon = meta.icon;
              return (
                <article key={m.id} className={`cm-card p-5 ${meta.borderClass}`}>
                  <div className="flex items-center justify-between gap-2">
                    <span className={`cm-badge ${meta.badgeClass}`}>
                      <Icon className="h-3.5 w-3.5" />
                      {meta.label}
                    </span>
                    <span className="rounded-full bg-[#FFC857]/20 px-2 py-0.5 text-[10px] font-bold text-[#7A5200]">
                      DEMO
                    </span>
                  </div>
                  <h3 className="mt-3 text-base font-bold text-[#142B4A]">
                    {pickLocalized(m as unknown as Record<string, unknown>, "claim", language)}
                  </h3>
                  <p className="cm-muted mt-2 text-sm leading-relaxed text-[#47607E]">
                    {pickLocalized(m as unknown as Record<string, unknown>, "explanation", language)}
                  </p>
                  <div className="mt-4 flex items-center justify-between border-t border-[#EDF3FA] pt-3 text-xs">
                    <span className="text-[#5A7391] truncate">{m.source_title}</span>
                    <button
                      type="button"
                      onClick={() => {
                        const c = pickLocalized(m as unknown as Record<string, unknown>, "claim", language);
                        setClaim(c);
                        handleCheck(c);
                        window.scrollTo({ top: 0, behavior: "smooth" });
                      }}
                      className="font-bold text-[#2878E5] hover:underline shrink-0 ml-2"
                    >
                      Re-check
                    </button>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
