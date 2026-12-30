import React from "react";
import { Cpu, Globe, Layers, Lock, ShieldCheck, Users } from "lucide-react";
import { PageHeader } from "../components/PageHeader";

export function AboutPage() {
  const agents = [
    { name: "Information Agent", color: "#2878E5", desc: "Retrieves ONLY approved documents, performs evidence sufficiency checks, and attaches citations." },
    { name: "Language Agent", color: "#18B6A4", desc: "Detects EN/ML/KN scripts, simplifies bureaucratic text into plain language, and assists translation." },
    { name: "Voice Agent", color: "#8067E8", desc: "Coordinates ASR transcript detection, concise spoken responses, and TTS adapters." },
    { name: "Verification Agent", color: "#FFC857", desc: "Cautious 4-verdict myth checking (Supported, Contradicted, Misleading, Unverified)." },
    { name: "Education Agent", color: "#2878E5", desc: "Grades multilingual quizzes, awards awareness badges, and suggests learning cards." },
    { name: "Content Agent", color: "#18B6A4", desc: "Validates admin-authored drafts for PII safety before reviewer approval." },
  ];

  return (
    <div>
      <PageHeader
        badge="About the Prototype"
        title="About Census Mitra AI"
        subtitle="An independent trilingual civic-awareness prototype piloted for Kasaragod, Kerala — built to demonstrate trustworthy, accessible, privacy-first AI for public awareness."
        icon={<Globe className="h-3.5 w-3.5" />}
      />

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8 space-y-10">
        <div className="grid gap-6 md:grid-cols-2">
          <div className="cm-card p-6">
            <div className="flex items-center gap-2 text-lg font-bold text-[#142B4A]">
              <Users className="h-5 w-5 text-[#2878E5]" /> Why Kasaragod, Kerala?
            </div>
            <p className="cm-muted mt-3 text-sm leading-relaxed text-[#47607E]">
              Kasaragod is one of India&apos;s richest multilingual districts, where communities navigate daily
              life in Malayalam, Kannada, Tulu, Beary, and English. Designing civic awareness tools for
              Malayalam, English, and Kannada from day one ensures vital public-process guidance reaches
              students, elders, and households clearly.
            </p>
          </div>
          <div className="cm-card p-6 border-l-4 border-l-[#FFC857]">
            <div className="flex items-center gap-2 text-lg font-bold text-[#142B4A]">
              <ShieldCheck className="h-5 w-5 text-[#18B6A4]" /> Independent Prototype Disclosure
            </div>
            <p className="cm-muted mt-3 text-sm leading-relaxed text-[#47607E]">
              Census Mitra AI is <strong>not</strong> an official Government of India or Office of the
              Registrar General &amp; Census Commissioner service unless formally authorised. All sample
              announcements, documents, and analytics entries labelled <strong>DEMO</strong> are illustrative
              software demonstration data.
            </p>
          </div>
        </div>

        <div>
          <h2 className="flex items-center gap-2 text-2xl font-extrabold text-[#142B4A]">
            <Cpu className="h-6 w-6 text-[#8067E8]" /> Controlled Multi-Agent Architecture
          </h2>
          <p className="cm-muted mt-1 text-sm text-[#5A7391]">
            Six specialized backend agents orchestrated deterministically with strict PII guardrails and zero-fabrication retrieval.
          </p>
          <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {agents.map((a) => (
              <div key={a.name} className="cm-card p-5 border-t-4" style={{ borderTopColor: a.color }}>
                <h3 className="text-base font-bold text-[#142B4A]">{a.name}</h3>
                <p className="cm-muted mt-2 text-xs leading-relaxed text-[#4D6684]">{a.desc}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="cm-card p-6 flex flex-col sm:flex-row items-start sm:items-center gap-5 bg-[#F6FAFF]">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[#142B4A] text-[#18B6A4]">
            <Lock className="h-6 w-6" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#142B4A] flex items-center gap-2">
              <Layers className="h-4 w-4 text-[#2878E5]" /> Production-Ready Technology Stack
            </h3>
            <p className="cm-muted mt-1 text-xs leading-relaxed text-[#47607E]">
              React + TypeScript + Tailwind CSS + Recharts frontend • Python FastAPI + SQLAlchemy 2.0 +
              Alembic backend • PostgreSQL + pgvector / ChromaDB / Hybrid Local RAG adapters • Pluggable
              OpenAI / Gemini / Ollama LLM providers • Bhashini / Web Speech ASR/TTS adapters • Optional
              n8n automation webhooks.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
