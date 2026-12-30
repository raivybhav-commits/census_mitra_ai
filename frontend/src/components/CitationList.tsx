import React from "react";
import { BookOpen, ExternalLink } from "lucide-react";
import type { Citation } from "../types";
import { useLanguage } from "../context/LanguageContext";

export function CitationList({ citations }: { citations: Citation[] }) {
  const { t } = useLanguage();
  if (!citations.length) return null;

  return (
    <div className="mt-4 rounded-xl border border-[#DCE8F7] bg-[#F6FAFF] p-4">
      <div className="mb-2.5 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#142B4A]">
        <BookOpen className="h-3.5 w-3.5 text-[#2878E5]" />
        {t.common.sources}
      </div>
      <div className="space-y-2.5">
        {citations.map((c, idx) => (
          <div
            key={`${c.document_id}-${idx}`}
            className="rounded-lg bg-white p-3 border border-[#E4EEF9] text-xs break-words overflow-hidden"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="font-semibold text-[#142B4A]">{c.title}</span>
              <div className="flex items-center gap-1.5">
                {c.is_demo && (
                  <span className="rounded-full bg-[#FFC857]/25 px-2 py-0.5 text-[10px] font-bold text-[#7A5200]">
                    DEMO
                  </span>
                )}
                <span className="rounded-full bg-[#EBF3FC] px-2 py-0.5 text-[10px] font-semibold text-[#2878E5]">
                  v{c.version} • {Math.round(c.score * 100)}%
                </span>
              </div>
            </div>
            <p className="mt-1 text-[#4A6280] leading-relaxed">{c.excerpt}</p>
            <div className="mt-1.5 flex items-center justify-between text-[11px] text-[#68819E]">
              <span>{c.source_org}</span>
              {c.source_url && (
                <a
                  href={c.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-semibold text-[#2878E5] hover:underline"
                >
                  Source <ExternalLink className="h-3 w-3" />
                </a>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
