import React, { useState } from "react";
import { AlertTriangle, CheckCircle2, Mail, Send, ShieldCheck } from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { useLanguage } from "../context/LanguageContext";
import { apiRequest } from "../lib/api";
import { checkClientSafety } from "../lib/guardrail";

export function ContactPage() {
  const { language, t } = useLanguage();
  const [topic, setTopic] = useState("General Awareness Feedback");
  const [message, setMessage] = useState("");
  const [consent, setConsent] = useState(false);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSuccess(null);
    setError(null);
    if (!consent) {
      setError("Please confirm the privacy consent checkbox before sending.");
      return;
    }
    const safety = checkClientSafety(message, language);
    if (safety.blocked) {
      setError(safety.message || "Sensitive input blocked.");
      return;
    }
    setLoading(true);
    try {
      const res = await apiRequest<{ message: string }>("/contact", {
        method: "POST",
        body: JSON.stringify({
          topic,
          language,
          message,
          consent_given: consent,
        }),
      });
      setSuccess(res.message);
      setMessage("");
      setConsent(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <PageHeader
        badge="Safe Civic Inquiry"
        title="Contact & Feedback"
        subtitle="Send non-sensitive questions about this Kasaragod awareness prototype, accessibility suggestions, or translation feedback."
        icon={<Mail className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8 grid gap-6 md:grid-cols-5">
        <div className="md:col-span-3 cm-card p-6 sm:p-8">
          <h2 className="text-lg font-bold text-[#142B4A]">Send a non-sensitive message</h2>
          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-bold text-[#142B4A] mb-1.5">Topic</label>
              <select
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="cm-input"
              >
                <option>General Awareness Feedback</option>
                <option>Malayalam / Kannada Translation Suggestion</option>
                <option>Accessibility Improvement</option>
                <option>Report a Census Myth for Review</option>
                <option>School / College Pilot Demo Request</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-[#142B4A] mb-1.5">Message</label>
              <textarea
                rows={5}
                required
                minLength={8}
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Write your feedback or suggestion here (do NOT enter Aadhaar, OTP, phone, or household census data)..."
                className="cm-input"
              />
            </div>

            <label className="flex items-start gap-2.5 text-xs text-[#47607E] cursor-pointer">
              <input
                type="checkbox"
                checked={consent}
                onChange={(e) => setConsent(e.target.checked)}
                className="mt-0.5 h-4 w-4 accent-[#2878E5]"
              />
              <span>
                I understand this is an independent DEMO prototype, and I am NOT submitting any
                household census responses, Aadhaar numbers, OTPs, or confidential personal information.
              </span>
            </label>

            {error && (
              <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2.5 text-xs font-semibold text-red-700">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}
            {success && (
              <div className="flex items-center gap-2 rounded-xl border border-[#18B6A4]/40 bg-[#18B6A4]/10 px-3 py-2.5 text-xs font-semibold text-[#0F7B6E]">
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                <span>{success}</span>
              </div>
            )}

            <button type="submit" disabled={loading} className="cm-btn-primary w-full sm:w-auto">
              <Send className="h-4 w-4" /> {loading ? t.common.loading : t.common.submit}
            </button>
          </form>
        </div>

        <div className="md:col-span-2 space-y-4">
          <div className="cm-card p-5 bg-[#142B4A] text-white">
            <div className="flex items-center gap-2 text-sm font-bold text-[#18B6A4]">
              <ShieldCheck className="h-5 w-5" /> Privacy Guarantee
            </div>
            <p className="mt-2 text-xs leading-relaxed text-[#CFE0F5]">
              We do not collect names, phone numbers, Aadhaar, OTPs, or household data in this contact
              form. Messages are scanned by PII guardrails before saving to the DEMO inbox.
            </p>
          </div>
          <div className="cm-card p-5">
            <h3 className="text-sm font-bold text-[#142B4A]">Looking for official support?</h3>
            <p className="cm-muted mt-1.5 text-xs text-[#4D6684] leading-relaxed">
              For authoritative Government of India census circulars, notifications, or official
              helpdesk contacts, always visit{" "}
              <a
                href="https://censusindia.gov.in/"
                target="_blank"
                rel="noreferrer"
                className="font-bold text-[#2878E5] hover:underline"
              >
                censusindia.gov.in
              </a>
              .
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
