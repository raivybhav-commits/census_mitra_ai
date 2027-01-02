import React from "react";
import { Link } from "react-router-dom";
import {
  Accessibility,
  BellRing,
  BookOpen,
  Languages,
  MessageSquareText,
  Mic,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { useLanguage } from "../context/LanguageContext";

export function HomePage() {
  const { language, setLanguage, t } = useLanguage();

  const copy = {
    en: {
      greeting: "Hello! How can we help?",
      sub: "Tap any colorful box below",
      askTitle: "Ask a Question",
      voiceTitle: "Speak by Voice",
      mythTitle: "Check a Rumor",
      learnTitle: "Learn & Quiz",
      updatesTitle: "Updates",
      translateTitle: "Translate",
      easyReadTitle: "Text Size",
    },
    ml: {
      greeting: "നമസ്കാരം! എന്ത് സഹായമാണ് വേണ്ടത്?",
      sub: "താഴെയുള്ള ബോക്സിൽ തൊടുക",
      askTitle: "ചോദ്യം ചോദിക്കാം",
      voiceTitle: "സംസാരിക്കാം",
      mythTitle: "സത്യാവസ്ഥ അറിയാം",
      learnTitle: "പഠിക്കാം & ക്വിസ്",
      updatesTitle: "അറിയിപ്പുകൾ",
      translateTitle: "വിവർത്തനം",
      easyReadTitle: "വലിയ അക്ഷരം",
    },
    kn: {
      greeting: "ನಮಸ್ಕಾರ! ನಿಮಗೆ ಏನು ಸಹಾಯ ಬೇಕು?",
      sub: "ಕೆಳಗಿನ ಬಣ್ಣದ ಬಾಕ್ಸ್ ಒತ್ತಿರಿ",
      askTitle: "ಪ್ರಶ್ನೆ ಕೇಳಿ",
      voiceTitle: "ಮಾತನಾಡಿ ಕೇಳಿ",
      mythTitle: "ವದಂತಿ ಪರಿಶೀಲಿಸಿ",
      learnTitle: "ಕಲಿಯಿರಿ & ಕ್ವಿಜ್",
      updatesTitle: "ಮಾಹಿತಿಗಳು",
      translateTitle: "ಅನುವಾದಿಸಿ",
      easyReadTitle: "ದೊಡ್ಡ ಅಕ್ಷರ",
    },
  }[language];

  const mainTiles = [
    {
      to: "/assistant",
      title: copy.askTitle,
      icon: MessageSquareText,
      bg: "bg-gradient-to-br from-[#2878E5] to-[#1A5FC2] text-white",
      iconWrap: "bg-white/25 text-white",
    },
    {
      to: "/voice",
      title: copy.voiceTitle,
      icon: Mic,
      bg: "bg-gradient-to-br from-[#18B6A4] to-[#0E8F81] text-white",
      iconWrap: "bg-white/25 text-white",
    },
    {
      to: "/myth-buster",
      title: copy.mythTitle,
      icon: ShieldAlert,
      bg: "bg-gradient-to-br from-[#8067E8] to-[#5D44C7] text-white",
      iconWrap: "bg-white/25 text-white",
    },
    {
      to: "/learning-hub",
      title: copy.learnTitle,
      icon: BookOpen,
      bg: "bg-gradient-to-br from-[#FFC857] to-[#F3AE29] text-[#142B4A]",
      iconWrap: "bg-[#142B4A]/15 text-[#142B4A]",
    },
  ];

  const quickTools = [
    {
      to: "/public-updates",
      title: copy.updatesTitle,
      icon: BellRing,
      style: "bg-[#EAF3FF] text-[#1A5FC2] border-[#BBD6FA]",
    },
    {
      to: "/simplify-translate",
      title: copy.translateTitle,
      icon: Languages,
      style: "bg-[#E6F8F6] text-[#0E7A6E] border-[#AEE6DF]",
    },
    {
      to: "/accessibility",
      title: copy.easyReadTitle,
      icon: Accessibility,
      style: "bg-[#F0ECFD] text-[#5D44C7] border-[#CFC3FA]",
    },
  ];

  return (
    <div className="mx-auto max-w-4xl px-4 py-8 sm:px-6 sm:py-12 space-y-8">
      {/* Bright, Friendly Welcome Banner */}
      <section className="rounded-3xl bg-gradient-to-r from-[#EBF3FC] via-[#E6F8F6] to-[#F0ECFD] border-2 border-white p-6 sm:p-10 text-center shadow-card">
        <div className="inline-flex items-center gap-2 rounded-full bg-white px-4 py-1.5 text-xs sm:text-sm font-extrabold text-[#2878E5] shadow-sm">
          <Sparkles className="h-4 w-4 text-[#18B6A4]" />
          <span>{t.nav.home} • Kasaragod</span>
        </div>

        <h1 className="mt-4 text-3xl sm:text-4xl font-extrabold text-[#142B4A] leading-snug">
          {copy.greeting}
        </h1>
        <p className="mt-2 text-base sm:text-lg font-semibold text-[#47607E]">
          {copy.sub}
        </p>

        {/* Big Clear Language Buttons */}
        <div className="mt-6 flex flex-wrap items-center justify-center gap-2.5">
          {[
            { code: "ml" as const, label: "മലയാളം" },
            { code: "en" as const, label: "English" },
            { code: "kn" as const, label: "ಕನ್ನಡ" },
          ].map((l) => (
            <button
              key={l.code}
              type="button"
              onClick={() => setLanguage(l.code)}
              className={`rounded-2xl px-5 py-2.5 text-sm sm:text-base font-extrabold transition-all ${
                language === l.code
                  ? "bg-[#142B4A] text-white shadow-md scale-105"
                  : "bg-white text-[#142B4A] border border-[#CFE0F5] hover:bg-[#F7FAFE]"
              }`}
            >
              {l.label}
            </button>
          ))}
        </div>
      </section>

      {/* 4 Big Colorful Elder-Friendly Action Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 gap-4 sm:gap-6">
        {mainTiles.map((tile) => {
          const Icon = tile.icon;
          return (
            <Link
              key={tile.to}
              to={tile.to}
              className={`${tile.bg} rounded-3xl p-7 sm:p-8 shadow-card hover:shadow-card-hover transition-all hover:-translate-y-1 active:scale-[0.98] flex items-center gap-5`}
            >
              <div
                className={`flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl ${tile.iconWrap}`}
              >
                <Icon className="h-8 w-8" />
              </div>
              <span className="text-xl sm:text-2xl font-extrabold leading-tight">
                {tile.title}
              </span>
            </Link>
          );
        })}
      </section>

      {/* 3 Simple Secondary Colorful Pills */}
      <section className="grid grid-cols-3 gap-3 sm:gap-4">
        {quickTools.map((tool) => {
          const Icon = tool.icon;
          return (
            <Link
              key={tool.to}
              to={tool.to}
              className={`${tool.style} border-2 rounded-2xl p-4 sm:p-5 flex flex-col items-center justify-center gap-2 text-center shadow-sm hover:-translate-y-0.5 transition-all`}
            >
              <Icon className="h-7 w-7" />
              <span className="text-xs sm:text-base font-extrabold">{tool.title}</span>
            </Link>
          );
        })}
      </section>
    </div>
  );
}
