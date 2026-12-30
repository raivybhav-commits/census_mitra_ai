import React, { useState } from "react";
import { CheckCircle2, ThumbsDown, ThumbsUp } from "lucide-react";
import { apiRequest } from "../lib/api";
import { useLanguage } from "../context/LanguageContext";

export function FeedbackWidget({ module }: { module: string }) {
  const { language, t } = useLanguage();
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [comment, setComment] = useState("");
  const [showComment, setShowComment] = useState<number | null>(null);

  const send = async (rating: number) => {
    setLoading(true);
    try {
      await apiRequest("/feedback", {
        method: "POST",
        body: JSON.stringify({
          module,
          language,
          rating,
          comment: comment.trim() || undefined,
        }),
      });
      setSubmitted(true);
    } catch {
      // fail silently for UX smoothness
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="inline-flex items-center gap-2 rounded-xl bg-[#18B6A4]/15 px-3.5 py-2 text-xs font-semibold text-[#0F7B6E]">
        <CheckCircle2 className="h-4 w-4" />
        {t.common.thankYou}
      </div>
    );
  }

  return (
    <div className="flex flex-wrap items-center gap-2.5">
      <span className="text-xs font-medium text-[#5A7391]">{t.common.feedbackPrompt}</span>
      <button
        type="button"
        disabled={loading}
        onClick={() => send(5)}
        className="inline-flex items-center gap-1 rounded-lg border border-[#D4E3F6] bg-white px-2.5 py-1.5 text-xs font-semibold text-[#142B4A] hover:border-[#18B6A4] hover:text-[#18B6A4] transition-colors"
      >
        <ThumbsUp className="h-3.5 w-3.5" /> Yes
      </button>
      <button
        type="button"
        disabled={loading}
        onClick={() => setShowComment(2)}
        className="inline-flex items-center gap-1 rounded-lg border border-[#D4E3F6] bg-white px-2.5 py-1.5 text-xs font-semibold text-[#142B4A] hover:border-[#8067E8] hover:text-[#8067E8] transition-colors"
      >
        <ThumbsDown className="h-3.5 w-3.5" /> Needs work
      </button>
      {showComment !== null && (
        <div className="flex items-center gap-2 w-full sm:w-auto mt-1 sm:mt-0">
          <input
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Optional non-sensitive note..."
            className="rounded-lg border border-[#CFE0F5] px-2.5 py-1 text-xs focus:outline-none focus:border-[#2878E5]"
          />
          <button
            type="button"
            disabled={loading}
            onClick={() => send(showComment)}
            className="rounded-lg bg-[#142B4A] px-3 py-1 text-xs font-semibold text-white"
          >
            Send
          </button>
        </div>
      )}
    </div>
  );
}
