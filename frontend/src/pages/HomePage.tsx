import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Accessibility,
  ArrowRight,
  Award,
  BellRing,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  Globe,
  HelpCircle,
  Languages,
  Lock,
  MessageSquareText,
  Mic,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Volume2,
  XCircle,
  AlertTriangle,
} from "lucide-react";
import { useLanguage } from "../context/LanguageContext";
import { pickLocalized } from "../i18n/translations";
import { apiRequest } from "../lib/api";
import type { FAQItem, HealthInfo } from "../types";

export function HomePage() {
  const { language, setLanguage, t } = useLanguage();
  const [health, setHealth] = useState<HealthInfo | null>(null);
  const [faqs, setFaqs] = useState<FAQItem[]>([]);
  const [openFaq, setOpenFaq] = useState<number | null>(null);

  useEffect(() => {
    apiRequest<HealthInfo>("/health").then(setHealth).catch(() => null);
    apiRequest<FAQItem[]>("/faqs")
      .then((rows) => setFaqs(rows.slice(0, 3)))
      .catch(() => null);
  }, []);

  const shortHero = {
    en: {
      title: "Smart Census Awareness,",
      accent: "Made Simple & Colorful",
      sub: "Malayalam • English • Kannada — Built for Kasaragod",
      askBtn: "Ask AI",
      voiceBtn: "Voice Mode",
      mythBtn: "Check Myth",
      quickPick: "Pick a Language",
    },
    ml: {
      title: "സെൻസസ് ബോധവൽക്കരണം,",
      accent: "ഇനി വളരെ ലളിതം",
      sub: "മലയാളം • ഇംഗ്ലീഷ് • കന്നഡ — കാസർകോടിനായി",
      askBtn: "AI ചോദിക്കാം",
      voiceBtn: "വോയ്‌സ് മോഡ്",
      mythBtn: "മിത്ത് പരിശോധന",
      quickPick: "ഭാഷ തിരഞ്ഞെടുക്കാം",
    },
    kn: {
      title: "ಜನಗಣತಿ ಜಾಗೃತಿ,",
      accent: "ಈಗ ಇನ್ನಷ್ಟು ಸರಳ",
      sub: "ಮಲಯಾಳಂ • ಇಂಗ್ಲಿಷ್ • ಕನ್ನಡ — ಕಾಸರಗೋಡಿಗಾಗಿ",
      askBtn: "AI ಕೇಳಿ",
      voiceBtn: "ಧ್ವನಿ ಮೋಡ್",
      mythBtn: "ಮಿಥ್ಯ ಪರಿಶೀಲನೆ",
      quickPick: "ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ",
    },
  }[language];

  const bentoLabels = {
    en: {
      explore: "Explore Tools",
      aiTag: "Instant cited answers",
      voiceTag: "Speak & listen",
      mythTag: "4-level fact check",
      learnTag: "Cards & quizzes",
      updatesTag: "Pilot notices",
      transTag: "Simplify & translate",
      a11yTag: "Easy reading mode",
      safeTitle: "100% Privacy First",
      noAadhaar: "No Aadhaar",
      noOtp: "No OTP",
      citedOnly: "Verified Sources",
      faqTitle: "Quick Answers",
      readyTitle: "Ready to explore?",
      readyBtn: "Start Chatting",
    },
    ml: {
      explore: "ടൂളുകൾ കാണാം",
      aiTag: "തെളിവുള്ള ഉത്തരങ്ങൾ",
      voiceTag: "സംസാരിക്കാം & കേൾക്കാം",
      mythTag: "4-തരം പരിശോധന",
      learnTag: "കാർഡുകൾ & ക്വിസ്",
      updatesTag: "പൈലറ്റ് അറിയിപ്പുകൾ",
      transTag: "ലളിതമാക്കൽ & വിവർത്തനം",
      a11yTag: "വായിക്കാൻ എളുപ്പം",
      safeTitle: "100% സ്വകാര്യത",
      noAadhaar: "ആധാർ വേണ്ട",
      noOtp: "OTP വേണ്ട",
      citedOnly: "അംഗീകൃത ഉറവിടങ്ങൾ",
      faqTitle: "പെട്ടെന്നുള്ള ഉത്തരങ്ങൾ",
      readyTitle: "തുടങ്ങാം?",
      readyBtn: "ചാറ്റ് തുടങ്ങാം",
    },
    kn: {
      explore: "ಸಾಧನಗಳನ್ನು ನೋಡಿ",
      aiTag: "ಪುರಾವೆ ಆಧಾರಿತ ಉತ್ತರಗಳು",
      voiceTag: "ಮಾತನಾಡಿ & ಕೇಳಿ",
      mythTag: "4-ಹಂತದ ಪರಿಶೀಲನೆ",
      learnTag: "ಕಾರ್ಡ್‌ಗಳು & ರಸಪ್ರಶ್ನೆ",
      updatesTag: "ಪೈಲಟ್ ಪ್ರಕಟಣೆಗಳು",
      transTag: "ಸರಳೀಕರಣ & ಅನುವಾದ",
      a11yTag: "ಸುಲಭ ಓದುವ ಮೋಡ್",
      safeTitle: "100% ಗೌಪ್ಯತೆ",
      noAadhaar: "ಆಧಾರ್ ಬೇಡ",
      noOtp: "OTP ಬೇಡ",
      citedOnly: "ಪರಿಶೀಲಿಸಿದ ಮೂಲಗಳು",
      faqTitle: "ತ್ವರಿತ ಉತ್ತರಗಳು",
      readyTitle: "ಆರಂಭಿಸೋಣವೇ?",
      readyBtn: "ಚಾಟ್ ಆರಂಭಿಸಿ",
    },
  }[language];

  return (
    <div className="space-y-12 pb-8">
      {/* === COMPACT COLORFUL HERO === */}
      <section className="cm-hero-mesh relative overflow-hidden text-white">
        {/* Soft Glowing Orbs */}
        <div className="pointer-events-none absolute -top-20 left-1/4 h-72 w-72 rounded-full bg-[#18B6A4]/25 blur-3xl" />
        <div className="pointer-events-none absolute bottom-0 right-10 h-64 w-64 rounded-full bg-[#FFC857]/20 blur-3xl" />

        <div className="relative mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-12 lg:px-8 lg:py-16">
          <div className="grid items-center gap-7 sm:gap-10 lg:grid-cols-12">
            {/* Left Punchy Hero */}
            <motion.div
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4 }}
              className="lg:col-span-7 min-w-0"
            >
              <div className="inline-flex items-center gap-2 rounded-full border border-white/25 bg-white/15 px-3 py-1 text-[11px] sm:text-xs font-bold backdrop-blur-sm">
                <span className="h-2 w-2 rounded-full bg-[#18B6A4] animate-pulse" />
                <span>Kasaragod Pilot</span>
                <span className="text-white/50">•</span>
                <span className="text-[#FFC857]">DEMO</span>
              </div>

              <h1 className="mt-4 text-[1.95rem] font-extrabold leading-[1.16] tracking-tight sm:mt-5 sm:text-5xl lg:text-[3.5rem] break-words">
                {shortHero.title}
                <span className="block bg-gradient-to-r from-[#5BE7D6] via-[#FFC857] to-[#A996FF] bg-clip-text text-transparent">
                  {shortHero.accent}
                </span>
              </h1>

              <p className="mt-3 sm:mt-4 inline-flex items-center gap-1.5 text-xs sm:text-base font-semibold text-[#D8E7F7]">
                <Globe className="h-4 w-4 shrink-0 text-[#18B6A4]" />
                <span>{shortHero.sub}</span>
              </p>

              {/* Action Pills — Thumb-Friendly Grid on Mobile */}
              <div className="mt-6 grid grid-cols-2 gap-2.5 sm:mt-7 sm:flex sm:flex-wrap sm:items-center sm:gap-3">
                <Link
                  to="/assistant"
                  className="col-span-2 inline-flex items-center justify-center gap-2 rounded-2xl bg-[#18B6A4] px-6 py-3.5 text-sm font-extrabold text-[#0A2622] shadow-lg transition-all hover:bg-[#23D4BF] active:scale-[0.98]"
                >
                  <Sparkles className="h-4 w-4" />
                  {shortHero.askBtn}
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/voice"
                  className="inline-flex items-center justify-center gap-1.5 rounded-2xl bg-[#FFC857] px-4 py-3 text-xs sm:text-sm font-extrabold text-[#142B4A] shadow-lg transition-all hover:bg-[#FFD374] active:scale-[0.98]"
                >
                  <Mic className="h-4 w-4 shrink-0" />
                  <span className="truncate">{shortHero.voiceBtn}</span>
                </Link>
                <Link
                  to="/myth-buster"
                  className="inline-flex items-center justify-center gap-1.5 rounded-2xl border border-white/30 bg-white/10 px-4 py-3 text-xs sm:text-sm font-bold text-white backdrop-blur-sm transition-all hover:bg-white/20 active:scale-[0.98]"
                >
                  <ShieldAlert className="h-4 w-4 shrink-0 text-[#FFC857]" />
                  <span className="truncate">{shortHero.mythBtn}</span>
                </Link>
              </div>

              {/* Instant Language Switcher Chips */}
              <div className="mt-7 flex flex-wrap items-center gap-2">
                <span className="text-[11px] font-bold uppercase tracking-wider text-[#B6CEE8] mr-1">
                  {shortHero.quickPick}:
                </span>
                {[
                  { code: "ml" as const, label: "മലയാളം" },
                  { code: "en" as const, label: "English" },
                  { code: "kn" as const, label: "ಕನ್ನಡ" },
                ].map((l) => (
                  <button
                    key={l.code}
                    type="button"
                    onClick={() => setLanguage(l.code)}
                    className={`rounded-full px-3.5 py-1 text-xs font-bold transition-all ${
                      language === l.code
                        ? "bg-white text-[#142B4A] shadow-md scale-105"
                        : "bg-white/15 text-white hover:bg-white/25"
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
              </div>
            </motion.div>

            {/* Right Interactive Colorful Tiles */}
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.45, delay: 0.08 }}
              className="lg:col-span-5 grid grid-cols-2 gap-3.5"
            >
              <Link
                to="/assistant"
                className="col-span-2 rounded-3xl bg-gradient-to-br from-[#2878E5] to-[#1D5BB8] p-5 shadow-xl transition-transform hover:-translate-y-1 border border-white/20"
              >
                <div className="flex items-center justify-between">
                  <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white/20">
                    <MessageSquareText className="h-5 w-5 text-white" />
                  </div>
                  <span className="rounded-full bg-[#18B6A4] px-2.5 py-0.5 text-[10px] font-extrabold text-[#0A2622]">
                    RAG • CITED
                  </span>
                </div>
                <div className="mt-4 space-y-2">
                  <div className="w-4/5 rounded-2xl bg-white/20 px-3 py-2 text-xs font-semibold">
                    “Safe from OTP scams?”
                  </div>
                  <div className="ml-auto w-11/12 rounded-2xl bg-white px-3 py-2 text-xs font-bold text-[#142B4A] flex items-center gap-1.5 shadow">
                    <CheckCircle2 className="h-4 w-4 text-[#18B6A4] shrink-0" />
                    Never share OTPs!
                  </div>
                </div>
              </Link>

              <Link
                to="/voice"
                className="rounded-3xl bg-gradient-to-br from-[#18B6A4] to-[#0F8C7E] p-4 shadow-xl transition-transform hover:-translate-y-1 border border-white/20"
              >
                <Volume2 className="h-6 w-6 text-white" />
                <div className="mt-3 flex h-7 items-end gap-1" aria-hidden="true">
                  {[12, 22, 16, 28, 18, 24, 14].map((h, i) => (
                    <span
                      key={i}
                      className="w-1.5 rounded-full bg-white/90 animate-pulse"
                      style={{ height: `${h}px`, animationDelay: `${i * 110}ms` }}
                    />
                  ))}
                </div>
                <div className="mt-3 text-sm font-extrabold">{t.nav.voice}</div>
              </Link>

              <Link
                to="/myth-buster"
                className="rounded-3xl bg-gradient-to-br from-[#8067E8] to-[#5F45C8] p-4 shadow-xl transition-transform hover:-translate-y-1 border border-white/20"
              >
                <ShieldAlert className="h-6 w-6 text-[#FFC857]" />
                <div className="mt-3 grid grid-cols-2 gap-1.5 text-[10px] font-bold">
                  <span className="rounded-lg bg-[#18B6A4]/90 px-1.5 py-1 text-center text-[#0A2622]">✓ True</span>
                  <span className="rounded-lg bg-red-400/90 px-1.5 py-1 text-center text-white">✕ Myth</span>
                  <span className="rounded-lg bg-[#FFC857] px-1.5 py-1 text-center text-[#142B4A]">! Warn</span>
                  <span className="rounded-lg bg-white/25 px-1.5 py-1 text-center text-white">? Check</span>
                </div>
                <div className="mt-3 text-sm font-extrabold">{t.nav.mythBuster}</div>
              </Link>
            </motion.div>
          </div>
        </div>
      </section>

      {/* === 4 COLORFUL STAT PILLS === */}
      <section className="mx-auto max-w-7xl px-3 sm:px-6 lg:px-8 -mt-5 sm:-mt-6 relative z-10">
        <div className="grid grid-cols-2 gap-2.5 sm:gap-4 md:grid-cols-4">
          {[
            { val: health?.approved_documents ?? 6, label: t.hero.statsDocs, bg: "bg-[#2878E5]", text: "text-white" },
            { val: "3", label: t.hero.statsLangs, bg: "bg-[#18B6A4]", text: "text-[#0A2622]" },
            { val: "7", label: t.hero.statsModules, bg: "bg-[#8067E8]", text: "text-white" },
            { val: "0", label: t.hero.statsPrivacy, bg: "bg-[#FFC857]", text: "text-[#142B4A]" },
          ].map((s) => (
            <div
              key={s.label}
              className={`${s.bg} ${s.text} rounded-2xl p-3 sm:p-4 shadow-card flex items-center justify-between gap-2 transition-transform hover:-translate-y-0.5 min-w-0`}
            >
              <span className="text-2xl sm:text-3xl font-black leading-none shrink-0">{s.val}</span>
              <span className="text-right text-[10px] sm:text-[11px] font-bold leading-tight opacity-90 break-words">
                {s.label}
              </span>
            </div>
          ))}
        </div>
      </section>

      {/* === 7-MODULE COLORFUL BENTO GRID (Minimal Text, Max Visuals) === */}
      <section className="mx-auto max-w-7xl px-3 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-4 sm:mb-6">
          <h2 className="text-xl sm:text-3xl font-extrabold tracking-tight text-[#142B4A] flex items-center gap-2">
            <span className="flex h-8 w-8 sm:h-9 sm:w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#2878E5] to-[#8067E8] text-white shrink-0">
              <Sparkles className="h-4 w-4" />
            </span>
            {bentoLabels.explore}
          </h2>
          <span className="hidden sm:inline-flex cm-badge bg-[#EBF3FC] text-[#2878E5]">
            7 Interactive Modules
          </span>
        </div>

        <div className="grid gap-3.5 sm:gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {/* 1. AI Assistant — Large 2-col vibrant blue card */}
          <Link
            to="/assistant"
            className="sm:col-span-2 group relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#2878E5] via-[#246CD0] to-[#18B6A4] p-7 text-white shadow-card hover:shadow-card-hover transition-all hover:-translate-y-1"
          >
            <div className="absolute -right-8 -bottom-8 h-44 w-44 rounded-full bg-white/15 blur-xl transition-transform group-hover:scale-125" />
            <div className="relative flex flex-col justify-between h-full min-h-[175px]">
              <div className="flex items-center justify-between">
                <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-white/20 backdrop-blur-sm">
                  <MessageSquareText className="h-7 w-7 text-white" />
                </div>
                <span className="flex h-10 w-10 items-center justify-center rounded-full bg-white text-[#2878E5] transition-transform group-hover:translate-x-1">
                  <ArrowRight className="h-5 w-5" />
                </span>
              </div>
              <div className="mt-6">
                <h3 className="text-2xl font-extrabold">{t.modules.items.assistant.title}</h3>
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <span className="rounded-full bg-white/20 px-3 py-1 text-xs font-bold">{bentoLabels.aiTag}</span>
                  <span className="rounded-full bg-[#FFC857] px-3 py-1 text-xs font-extrabold text-[#142B4A]">ML • EN • KN</span>
                </div>
              </div>
            </div>
          </Link>

          {/* 2. Voice Assistant — Teal card */}
          <Link
            to="/voice"
            className="group rounded-3xl bg-[#E6F8F6] border-2 border-[#18B6A4]/30 p-6 shadow-card hover:border-[#18B6A4] hover:shadow-card-hover transition-all hover:-translate-y-1 flex flex-col justify-between min-h-[175px]"
          >
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#18B6A4] text-white shadow-soft">
                <Mic className="h-6 w-6" />
              </div>
              <div className="flex items-end gap-1 h-6" aria-hidden="true">
                {[10, 18, 24, 14, 20].map((h, i) => (
                  <span key={i} className="w-1 rounded-full bg-[#18B6A4]" style={{ height: `${h}px` }} />
                ))}
              </div>
            </div>
            <div className="mt-5">
              <h3 className="text-lg font-extrabold text-[#142B4A]">{t.modules.items.voice.title}</h3>
              <span className="mt-1.5 inline-block rounded-full bg-white px-3 py-0.5 text-xs font-bold text-[#0F7B6E]">
                {bentoLabels.voiceTag}
              </span>
            </div>
          </Link>

          {/* 3. Myth Buster — Violet card */}
          <Link
            to="/myth-buster"
            className="group rounded-3xl bg-[#F0ECFD] border-2 border-[#8067E8]/30 p-6 shadow-card hover:border-[#8067E8] hover:shadow-card-hover transition-all hover:-translate-y-1 flex flex-col justify-between min-h-[175px]"
          >
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#8067E8] text-white shadow-soft">
                <ShieldAlert className="h-6 w-6" />
              </div>
              <div className="flex items-center gap-1">
                <CheckCircle2 className="h-4 w-4 text-[#18B6A4]" />
                <XCircle className="h-4 w-4 text-red-500" />
                <AlertTriangle className="h-4 w-4 text-[#D99B00]" />
                <HelpCircle className="h-4 w-4 text-[#8067E8]" />
              </div>
            </div>
            <div className="mt-5">
              <h3 className="text-lg font-extrabold text-[#142B4A]">{t.modules.items.mythBuster.title}</h3>
              <span className="mt-1.5 inline-block rounded-full bg-white px-3 py-0.5 text-xs font-bold text-[#5B43C7]">
                {bentoLabels.mythTag}
              </span>
            </div>
          </Link>

          {/* 4. Learning Hub — Warm Yellow card */}
          <Link
            to="/learning-hub"
            className="group rounded-3xl bg-[#FFF6DC] border-2 border-[#FFC857]/60 p-6 shadow-card hover:border-[#F0B028] hover:shadow-card-hover transition-all hover:-translate-y-1 flex flex-col justify-between min-h-[170px]"
          >
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#FFC857] text-[#142B4A] shadow-soft">
                <BookOpen className="h-6 w-6" />
              </div>
              <Award className="h-6 w-6 text-[#B37C00]" />
            </div>
            <div className="mt-5">
              <h3 className="text-lg font-extrabold text-[#142B4A]">{t.modules.items.learningHub.title}</h3>
              <span className="mt-1.5 inline-block rounded-full bg-white px-3 py-0.5 text-xs font-bold text-[#8A5D00]">
                {bentoLabels.learnTag}
              </span>
            </div>
          </Link>

          {/* 5. Public Updates — Sky Blue card */}
          <Link
            to="/public-updates"
            className="group rounded-3xl bg-[#EAF3FF] border-2 border-[#2878E5]/25 p-6 shadow-card hover:border-[#2878E5] hover:shadow-card-hover transition-all hover:-translate-y-1 flex flex-col justify-between min-h-[170px]"
          >
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#2878E5] text-white shadow-soft">
                <BellRing className="h-6 w-6" />
              </div>
              <span className="rounded-full bg-[#FFC857] px-2.5 py-0.5 text-[10px] font-black text-[#142B4A]">
                DEMO
              </span>
            </div>
            <div className="mt-5">
              <h3 className="text-lg font-extrabold text-[#142B4A]">{t.modules.items.publicUpdates.title}</h3>
              <span className="mt-1.5 inline-block rounded-full bg-white px-3 py-0.5 text-xs font-bold text-[#2878E5]">
                {bentoLabels.updatesTag}
              </span>
            </div>
          </Link>

          {/* 6. Simplify & Translate — Gradient Soft Blue-Violet */}
          <Link
            to="/simplify-translate"
            className="group rounded-3xl bg-gradient-to-br from-[#2878E5]/12 via-white to-[#8067E8]/15 border-2 border-[#8067E8]/25 p-6 shadow-card hover:border-[#2878E5] hover:shadow-card-hover transition-all hover:-translate-y-1 flex flex-col justify-between min-h-[170px]"
          >
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-[#2878E5] to-[#8067E8] text-white shadow-soft">
                <Languages className="h-6 w-6" />
              </div>
              <div className="flex gap-1 text-[10px] font-extrabold text-[#142B4A]">
                <span className="rounded bg-[#EBF3FC] px-1.5 py-0.5">EN</span>
                <span className="rounded bg-[#E6F8F6] px-1.5 py-0.5">ML</span>
                <span className="rounded bg-[#F0ECFD] px-1.5 py-0.5">KN</span>
              </div>
            </div>
            <div className="mt-5">
              <h3 className="text-lg font-extrabold text-[#142B4A]">{t.modules.items.simplifyTranslate.title}</h3>
              <span className="mt-1.5 inline-block rounded-full bg-white px-3 py-0.5 text-xs font-bold text-[#5B43C7]">
                {bentoLabels.transTag}
              </span>
            </div>
          </Link>

          {/* 7. Accessibility — Deep Navy Pop Card */}
          <Link
            to="/accessibility"
            className="group rounded-3xl bg-[#142B4A] p-6 text-white shadow-card hover:shadow-card-hover transition-all hover:-translate-y-1 flex flex-col justify-between min-h-[170px]"
          >
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#18B6A4] text-[#0A2622]">
                <Accessibility className="h-6 w-6" />
              </div>
              <span className="text-xl font-black text-[#FFC857]">Aa</span>
            </div>
            <div className="mt-5">
              <h3 className="text-lg font-extrabold text-white">{t.modules.items.accessibility.title}</h3>
              <span className="mt-1.5 inline-block rounded-full bg-white/15 px-3 py-0.5 text-xs font-bold text-[#5BE7D6]">
                {bentoLabels.a11yTag}
              </span>
            </div>
          </Link>
        </div>
      </section>

      {/* === COMPACT PRIVACY TRIO STRIP === */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-white border border-[#DCE8F7] shadow-card p-6 sm:p-7 flex flex-col md:flex-row items-center justify-between gap-5">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[#142B4A] text-[#18B6A4]">
              <Lock className="h-6 w-6" />
            </div>
            <div className="text-xl font-extrabold text-[#142B4A]">{bentoLabels.safeTitle}</div>
          </div>

          <div className="flex flex-wrap justify-center gap-3">
            <span className="inline-flex items-center gap-2 rounded-2xl bg-[#FFF6DC] px-4 py-2.5 text-xs font-extrabold text-[#7A5200]">
              <ShieldCheck className="h-4 w-4 text-[#B37C00]" /> {bentoLabels.noAadhaar}
            </span>
            <span className="inline-flex items-center gap-2 rounded-2xl bg-[#F0ECFD] px-4 py-2.5 text-xs font-extrabold text-[#5B43C7]">
              <ShieldCheck className="h-4 w-4 text-[#8067E8]" /> {bentoLabels.noOtp}
            </span>
            <span className="inline-flex items-center gap-2 rounded-2xl bg-[#E6F8F6] px-4 py-2.5 text-xs font-extrabold text-[#0F7B6E]">
              <CheckCircle2 className="h-4 w-4 text-[#18B6A4]" /> {bentoLabels.citedOnly}
            </span>
          </div>
        </div>
      </section>

      {/* === COMPACT FAQ ACCORDION === */}
      {faqs.length > 0 && (
        <section className="mx-auto max-w-4xl px-4 sm:px-6 lg:px-8">
          <h2 className="text-center text-2xl font-extrabold text-[#142B4A] mb-5">
            {bentoLabels.faqTitle}
          </h2>
          <div className="space-y-2.5">
            {faqs.map((f) => {
              const isOpen = openFaq === f.id;
              return (
                <div key={f.id} className="cm-card overflow-hidden">
                  <button
                    type="button"
                    onClick={() => setOpenFaq(isOpen ? null : f.id)}
                    className="flex w-full items-center justify-between gap-4 px-5 py-3.5 text-left text-sm font-bold text-[#142B4A] hover:bg-[#F7FAFE]"
                  >
                    <span>{pickLocalized(f as unknown as Record<string, unknown>, "question", language)}</span>
                    <ChevronDown
                      className={`h-4 w-4 shrink-0 text-[#2878E5] transition-transform ${
                        isOpen ? "rotate-180" : ""
                      }`}
                    />
                  </button>
                  {isOpen && (
                    <div className="border-t border-[#E6EFFA] px-5 py-3.5 text-xs leading-relaxed text-[#47607E]">
                      {pickLocalized(f as unknown as Record<string, unknown>, "answer", language)}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* === BOTTOM COLORFUL CTA PILL === */}
      <section className="mx-auto max-w-5xl px-3 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-gradient-to-r from-[#2878E5] via-[#18B6A4] to-[#8067E8] p-6 sm:p-9 text-white shadow-xl flex flex-col sm:flex-row items-center justify-between gap-4 sm:gap-5 text-center sm:text-left">
          <h2 className="text-xl sm:text-3xl font-extrabold tracking-tight">
            {bentoLabels.readyTitle}
          </h2>
          <div className="flex flex-col w-full sm:w-auto sm:flex-row gap-2.5 sm:gap-3">
            <Link
              to="/assistant"
              className="inline-flex items-center justify-center gap-2 rounded-2xl bg-white px-6 py-3 text-sm font-extrabold text-[#142B4A] shadow-md hover:scale-105 transition-transform"
            >
              <Sparkles className="h-4 w-4 text-[#2878E5]" />
              {bentoLabels.readyBtn}
            </Link>
            <Link
              to="/learning-hub"
              className="inline-flex items-center justify-center gap-2 rounded-2xl bg-[#142B4A]/85 px-5 py-3 text-sm font-bold text-white hover:bg-[#142B4A] transition-colors"
            >
              <Award className="h-4 w-4 text-[#FFC857]" />
              {t.nav.learningHub}
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
