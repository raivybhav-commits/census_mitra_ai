import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Accessibility,
  ArrowRight,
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
      badge: "Kasaragod Pilot • Independent Demo",
      title: "Your Simple Census Companion",
      sub: "Ask questions, verify rumors, and learn in Malayalam, English, or Kannada.",
      askBtn: "Ask AI Assistant",
      voiceBtn: "Voice Mode",
      sectionTitle: "What would you like to do?",
      cards: [
        {
          to: "/assistant",
          title: t.modules.items.assistant.title,
          hint: "Get clear, source-backed answers",
          icon: MessageSquareText,
          iconBg: "bg-[#EBF3FC] text-[#2878E5]",
        },
        {
          to: "/voice",
          title: t.modules.items.voice.title,
          hint: "Speak or listen in your language",
          icon: Mic,
          iconBg: "bg-[#E6F8F6] text-[#18B6A4]",
        },
        {
          to: "/myth-buster",
          title: t.modules.items.mythBuster.title,
          hint: "Check forwarded claims safely",
          icon: ShieldAlert,
          iconBg: "bg-[#F0ECFD] text-[#8067E8]",
        },
        {
          to: "/learning-hub",
          title: t.modules.items.learningHub.title,
          hint: "Simple flashcards & quick quizzes",
          icon: BookOpen,
          iconBg: "bg-[#FFF6DC] text-[#B37C00]",
        },
      ],
      moreLabel: "More tools:",
    },
    ml: {
      badge: "കാസർകോട് പൈലറ്റ് • സ്വതന്ത്ര ഡെമോ",
      title: "നിങ്ങളുടെ ലളിതമായ സെൻസസ് സഹായി",
      sub: "മലയാളം, ഇംഗ്ലീഷ്, കന്നഡ ഭാഷകളിൽ ചോദ്യങ്ങൾ ചോദിക്കാം, സന്ദേശങ്ങൾ പരിശോധിക്കാം.",
      askBtn: "AI അസിസ്റ്റന്റ്",
      voiceBtn: "വോയ്‌സ് മോഡ്",
      sectionTitle: "നിങ്ങൾക്ക് എന്താണ് വേണ്ടത്?",
      cards: [
        {
          to: "/assistant",
          title: t.modules.items.assistant.title,
          hint: "വ്യക്തമായ ഉത്തരങ്ങൾ നേടാം",
          icon: MessageSquareText,
          iconBg: "bg-[#EBF3FC] text-[#2878E5]",
        },
        {
          to: "/voice",
          title: t.modules.items.voice.title,
          hint: "സംസാരിക്കാം, കേൾക്കാം",
          icon: Mic,
          iconBg: "bg-[#E6F8F6] text-[#18B6A4]",
        },
        {
          to: "/myth-buster",
          title: t.modules.items.mythBuster.title,
          hint: "വ്യാജ സന്ദേശങ്ങൾ പരിശോധിക്കാം",
          icon: ShieldAlert,
          iconBg: "bg-[#F0ECFD] text-[#8067E8]",
        },
        {
          to: "/learning-hub",
          title: t.modules.items.learningHub.title,
          hint: "ലളിതമായ കാർഡുകളും ക്വിസും",
          icon: BookOpen,
          iconBg: "bg-[#FFF6DC] text-[#B37C00]",
        },
      ],
      moreLabel: "കൂടുതൽ:",
    },
    kn: {
      badge: "ಕಾಸರಗೋಡು ಪೈಲಟ್ • ಸ್ವತಂತ್ರ ಡೆಮೊ",
      title: "ನಿಮ್ಮ ಸರಳ ಜನಗಣತಿ ಸಂಗಾತಿ",
      sub: "ಮಲಯಾಳಂ, ಇಂಗ್ಲಿಷ್ ಅಥವಾ ಕನ್ನಡದಲ್ಲಿ ಪ್ರಶ್ನೆ ಕೇಳಿ, ಮಾಹಿತಿ ಪರಿಶೀಲಿಸಿ.",
      askBtn: "AI ಸಹಾಯಕ",
      voiceBtn: "ಧ್ವನಿ ಮೋಡ್",
      sectionTitle: "ನೀವು ಏನು ಮಾಡಲು ಬಯಸುತ್ತೀರಿ?",
      cards: [
        {
          to: "/assistant",
          title: t.modules.items.assistant.title,
          hint: "ಸ್ಪಷ್ಟ ಮತ್ತು ಆಧಾರಿತ ಉತ್ತರಗಳು",
          icon: MessageSquareText,
          iconBg: "bg-[#EBF3FC] text-[#2878E5]",
        },
        {
          to: "/voice",
          title: t.modules.items.voice.title,
          hint: "ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಮಾತನಾಡಿ & ಕೇಳಿ",
          icon: Mic,
          iconBg: "bg-[#E6F8F6] text-[#18B6A4]",
        },
        {
          to: "/myth-buster",
          title: t.modules.items.mythBuster.title,
          hint: "ಸಂದೇಶಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಪರಿಶೀಲಿಸಿ",
          icon: ShieldAlert,
          iconBg: "bg-[#F0ECFD] text-[#8067E8]",
        },
        {
          to: "/learning-hub",
          title: t.modules.items.learningHub.title,
          hint: "ಸರಳ ಕಾರ್ಡ್‌ಗಳು ಮತ್ತು ರಸಪ್ರಶ್ನೆ",
          icon: BookOpen,
          iconBg: "bg-[#FFF6DC] text-[#B37C00]",
        },
      ],
      moreLabel: "ಇನ್ನಷ್ಟು:",
    },
  }[language];

  return (
    <div className="pb-12">
      {/* Clean, Spacious Centered Hero */}
      <section className="cm-hero-mesh text-white">
        <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 sm:py-20 text-center">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.35 }}
          >
            <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3.5 py-1.5 text-xs font-bold backdrop-blur-sm">
              <span className="h-2 w-2 rounded-full bg-[#18B6A4]" />
              {copy.badge}
            </span>

            <h1 className="mt-5 text-3xl font-extrabold tracking-tight sm:text-5xl leading-tight">
              {copy.title}
            </h1>

            <p className="mx-auto mt-4 max-w-xl text-sm sm:text-lg text-[#D8E7F7] leading-relaxed">
              {copy.sub}
            </p>

            {/* Primary Actions */}
            <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-3">
              <Link
                to="/assistant"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2 rounded-2xl bg-[#18B6A4] px-7 py-3.5 text-sm font-extrabold text-[#0A2622] shadow-lg transition-all hover:bg-[#23D4BF]"
              >
                <Sparkles className="h-4 w-4" />
                {copy.askBtn}
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/voice"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2 rounded-2xl bg-white/15 border border-white/25 px-6 py-3.5 text-sm font-bold text-white backdrop-blur-sm transition-all hover:bg-white/25"
              >
                <Mic className="h-4 w-4 text-[#FFC857]" />
                {copy.voiceBtn}
              </Link>
            </div>

            {/* Clean Language Pills */}
            <div className="mt-8 flex items-center justify-center gap-2">
              {[
                { code: "ml" as const, label: "മലയാളം" },
                { code: "en" as const, label: "English" },
                { code: "kn" as const, label: "ಕನ್ನಡ" },
              ].map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => setLanguage(l.code)}
                  className={`rounded-full px-4 py-1.5 text-xs font-bold transition-all ${
                    language === l.code
                      ? "bg-white text-[#142B4A] shadow"
                      : "bg-white/10 text-white/90 hover:bg-white/20"
                  }`}
                >
                  {l.label}
                </button>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* Spacious 2x2 Primary Module Cards */}
      <section className="mx-auto max-w-4xl px-4 sm:px-6 -mt-8 relative z-10">
        <div className="grid gap-4 sm:gap-6 sm:grid-cols-2">
          {copy.cards.map((card) => {
            const Icon = card.icon;
            return (
              <Link
                key={card.to}
                to={card.to}
                className="cm-card-hover flex items-center gap-4 p-6 sm:p-7 group"
              >
                <div
                  className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl ${card.iconBg} transition-transform group-hover:scale-105`}
                >
                  <Icon className="h-7 w-7" />
                </div>
                <div className="min-w-0 flex-1">
                  <h2 className="text-base sm:text-lg font-extrabold text-[#142B4A]">
                    {card.title}
                  </h2>
                  <p className="cm-muted mt-1 text-xs sm:text-sm text-[#5A7391]">
                    {card.hint}
                  </p>
                </div>
                <ArrowRight className="h-4 w-4 shrink-0 text-[#9BB4D1] group-hover:text-[#2878E5] group-hover:translate-x-1 transition-all" />
              </Link>
            );
          })}
        </div>

        {/* Minimal Secondary Links Row */}
        <div className="mt-8 flex flex-wrap items-center justify-center gap-2.5 text-xs font-semibold">
          <span className="text-[#5A7391]">{copy.moreLabel}</span>
          <Link
            to="/public-updates"
            className="inline-flex items-center gap-1.5 rounded-full bg-white border border-[#DCE8F7] px-3.5 py-1.5 text-[#142B4A] hover:border-[#2878E5] transition-colors"
          >
            <BellRing className="h-3.5 w-3.5 text-[#2878E5]" />
            {t.nav.publicUpdates}
          </Link>
          <Link
            to="/simplify-translate"
            className="inline-flex items-center gap-1.5 rounded-full bg-white border border-[#DCE8F7] px-3.5 py-1.5 text-[#142B4A] hover:border-[#18B6A4] transition-colors"
          >
            <Languages className="h-3.5 w-3.5 text-[#18B6A4]" />
            {t.nav.simplifyTranslate}
          </Link>
          <Link
            to="/accessibility"
            className="inline-flex items-center gap-1.5 rounded-full bg-white border border-[#DCE8F7] px-3.5 py-1.5 text-[#142B4A] hover:border-[#8067E8] transition-colors"
          >
            <Accessibility className="h-3.5 w-3.5 text-[#8067E8]" />
            {t.nav.accessibility}
          </Link>
        </div>
      </section>
    </div>
  );
}
