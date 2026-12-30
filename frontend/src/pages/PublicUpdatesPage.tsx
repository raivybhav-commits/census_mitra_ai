import React, { useEffect, useState } from "react";
import { BellRing, Calendar, ExternalLink, FileText, MapPin } from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { useLanguage } from "../context/LanguageContext";
import { pickLocalized } from "../i18n/translations";
import { apiRequest } from "../lib/api";
import type { AnnouncementItem } from "../types";

interface PublicDoc {
  id: number;
  title: string;
  source_org: string;
  source_url?: string | null;
  category: string;
  jurisdiction: string;
  version: string;
  summary?: string | null;
  chunk_count: number;
  is_demo: boolean;
}

export function PublicUpdatesPage() {
  const { language, t } = useLanguage();
  const [announcements, setAnnouncements] = useState<AnnouncementItem[]>([]);
  const [sources, setSources] = useState<PublicDoc[]>([]);
  const [category, setCategory] = useState("all");
  const [loadErr, setLoadErr] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiRequest<AnnouncementItem[]>("/announcements"),
      apiRequest<PublicDoc[]>("/documents/public"),
    ])
      .then(([anns, docs]) => {
        setAnnouncements(anns);
        setSources(docs);
      })
      .catch(() => setLoadErr("Could not reach backend API. Please try again."));
  }, []);

  const filtered =
    category === "all" ? announcements : announcements.filter((a) => a.category === category);

  return (
    <div>
      <PageHeader
        badge="Module 5 • Reviewed Notices"
        title={t.modules.items.publicUpdates.title}
        subtitle={t.modules.items.publicUpdates.desc}
        icon={<BellRing className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8 space-y-12">
        {loadErr && (
          <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm font-semibold text-amber-900">
            {loadErr}
          </div>
        )}
        {/* Filter Bar */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap gap-2">
            {[
              { id: "all", label: t.common.all },
              { id: "pilot_update", label: "Pilot Updates" },
              { id: "safety_advisory", label: "Safety Advisories" },
              { id: "accessibility", label: "Accessibility" },
            ].map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setCategory(c.id)}
                className={`rounded-full px-4 py-1.5 text-xs font-bold transition-all ${
                  category === c.id
                    ? "bg-[#142B4A] text-white"
                    : "bg-white border border-[#DCE8F7] text-[#354E6E] hover:bg-[#EBF3FC]"
                }`}
              >
                {c.label}
              </button>
            ))}
          </div>
          <span className="cm-badge bg-[#FFC857]/25 text-[#7A5200]">
            {t.common.demoNotice}
          </span>
        </div>

        {/* Announcements */}
        <div className="grid gap-5">
          {filtered.map((a) => (
            <article
              key={a.id}
              className={`cm-card p-6 border-l-4 ${
                a.priority === "high"
                  ? "border-l-[#2878E5]"
                  : a.priority === "normal"
                  ? "border-l-[#18B6A4]"
                  : "border-l-[#8067E8]"
              }`}
            >
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span className="rounded-full bg-[#FFC857]/25 px-2.5 py-0.5 font-bold text-[#7A5200]">
                  DEMO
                </span>
                <span className="rounded-full bg-[#EBF3FC] px-2.5 py-0.5 font-semibold text-[#2878E5] capitalize">
                  {a.category.replace("_", " ")}
                </span>
                <span className="inline-flex items-center gap-1 text-[#5A7391]">
                  <MapPin className="h-3 w-3" /> {a.jurisdiction}
                </span>
                <span className="inline-flex items-center gap-1 text-[#5A7391]">
                  <Calendar className="h-3 w-3" /> v{a.version}
                </span>
              </div>
              <h2 className="mt-3 text-xl font-extrabold text-[#142B4A]">
                {pickLocalized(a as unknown as Record<string, unknown>, "title", language)}
              </h2>
              <p className="mt-2 text-sm font-semibold text-[#2878E5]">
                {pickLocalized(a as unknown as Record<string, unknown>, "summary", language)}
              </p>
              <p className="cm-muted mt-2 text-sm leading-relaxed text-[#47607E]">
                {pickLocalized(a as unknown as Record<string, unknown>, "body", language)}
              </p>
              <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-[#EDF3FA] pt-3 text-xs">
                <span className="text-[#5A7391]">{a.source_label}</span>
                {a.source_url && (
                  <a
                    href={a.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-bold text-[#2878E5] hover:underline"
                  >
                    Official Portal <ExternalLink className="h-3 w-3" />
                  </a>
                )}
              </div>
            </article>
          ))}
        </div>

        {/* Approved RAG Knowledge Sources Registry */}
        <div>
          <h2 className="text-2xl font-extrabold text-[#142B4A]">
            Approved Knowledge Sources (RAG Registry)
          </h2>
          <p className="cm-muted mt-1 text-sm text-[#5A7391]">
            Only documents listed here as approved are retrieved by the AI Census Assistant and Myth Buster.
          </p>
          <div className="mt-5 grid gap-4 md:grid-cols-2">
            {sources.map((d) => (
              <div key={d.id} className="cm-card p-5">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2 text-[#142B4A] font-bold text-sm">
                    <FileText className="h-4 w-4 text-[#18B6A4] shrink-0" />
                    <span>{d.title}</span>
                  </div>
                  <span className="rounded-full bg-[#18B6A4]/15 px-2 py-0.5 text-[10px] font-bold text-[#0F7B6E] shrink-0">
                    v{d.version}
                  </span>
                </div>
                <p className="mt-2 text-xs text-[#4D6684]">{d.summary}</p>
                <div className="mt-3 flex items-center justify-between text-[11px] text-[#68819E]">
                  <span>{d.source_org} • {d.chunk_count} chunks</span>
                  {d.source_url && (
                    <a
                      href={d.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="font-semibold text-[#2878E5] hover:underline"
                    >
                      Link
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
