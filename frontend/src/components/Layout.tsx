import React, { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import {
  Accessibility,
  BookOpen,
  ExternalLink,
  Home,
  Menu,
  MessageSquareText,
  Mic,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Type,
  X,
} from "lucide-react";
import { useAccessibility } from "../context/AccessibilityContext";
import { useLanguage } from "../context/LanguageContext";
import { LANGUAGE_LABELS } from "../i18n/translations";
import type { LanguageCode } from "../types";
import { ConsentBanner } from "./ConsentBanner";

export function Layout({ children }: { children: React.ReactNode }) {
  const { language, setLanguage, t } = useLanguage();
  const { settings, updateSetting } = useAccessibility();
  const [mobileOpen, setMobileOpen] = useState(false);

  // Keep desktop top bar super calm & uncluttered (only 5 core links)
  const primaryNav = [
    { to: "/", label: t.nav.home },
    { to: "/assistant", label: t.nav.assistant },
    { to: "/voice", label: t.nav.voice },
    { to: "/myth-buster", label: t.nav.mythBuster },
    { to: "/learning-hub", label: t.nav.learningHub },
  ];

  const allLinks = [
    ...primaryNav,
    { to: "/public-updates", label: t.nav.publicUpdates },
    { to: "/simplify-translate", label: t.nav.simplifyTranslate },
    { to: "/accessibility", label: t.nav.accessibility },
    { to: "/about", label: t.nav.about },
    { to: "/contact", label: t.nav.contact },
    { to: "/admin", label: t.nav.admin },
  ];

  const mobileTabs = [
    { to: "/", label: t.nav.home, icon: Home },
    { to: "/assistant", label: "Ask AI", icon: MessageSquareText },
    { to: "/voice", label: "Speak", icon: Mic },
    { to: "/myth-buster", label: "Check", icon: ShieldAlert },
    { to: "/learning-hub", label: "Learn", icon: BookOpen },
  ];

  const isLargeText = settings.fontScale >= 1.15;

  return (
    <div className="min-h-screen flex flex-col overflow-x-hidden pb-[4.75rem] md:pb-0">
      {/* Calm, Spacious Elder-Friendly Header */}
      <header className="sticky top-0 z-40 border-b border-[#DCE8F7] bg-white/95 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
          <Link to="/" className="flex items-center gap-2.5 shrink-0">
            <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-[#2878E5] via-[#18B6A4] to-[#8067E8] text-white shadow-soft">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <div className="text-base sm:text-lg font-extrabold leading-none text-[#142B4A]">
                Census Mitra <span className="text-[#2878E5]">AI</span>
              </div>
              <div className="mt-0.5 text-[11px] font-bold text-[#18B6A4]">
                Kasaragod
              </div>
            </div>
          </Link>

          {/* Clean 5-Item Desktop Nav */}
          <nav className="hidden lg:flex items-center gap-1" aria-label="Primary navigation">
            {primaryNav.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `rounded-xl px-3.5 py-2 text-sm font-bold transition-all whitespace-nowrap ${
                    isActive
                      ? "bg-[#2878E5] text-white shadow-sm"
                      : "text-[#142B4A] hover:bg-[#EBF3FC]"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          {/* Elder Helpers: 1-Tap Large Text + Language + Menu */}
          <div className="flex items-center gap-2 shrink-0">
            {/* 1-Tap Large Text Toggle */}
            <button
              type="button"
              onClick={() => updateSetting("fontScale", isLargeText ? 1 : 1.2)}
              title="Toggle Larger Text"
              aria-label="Toggle Larger Text"
              className={`inline-flex h-10 items-center gap-1 rounded-xl border px-2.5 text-xs font-extrabold transition-all ${
                isLargeText
                  ? "border-[#2878E5] bg-[#2878E5] text-white"
                  : "border-[#DCE8F7] bg-[#F2F7FD] text-[#142B4A] hover:bg-[#EBF3FC]"
              }`}
            >
              <Type className="h-4 w-4" />
              <span>{isLargeText ? "A-" : "A+"}</span>
            </button>

            {/* Clear Language Switcher */}
            <div
              className="flex items-center rounded-xl border border-[#DCE8F7] bg-[#F2F7FD] p-1"
              role="group"
              aria-label="Language selector"
            >
              {(["ml", "en", "kn"] as LanguageCode[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => setLanguage(code)}
                  className={`rounded-lg px-2 py-1 text-xs font-extrabold transition-all ${
                    language === code
                      ? "bg-[#142B4A] text-white shadow-sm"
                      : "text-[#354E6E] hover:text-[#142B4A]"
                  }`}
                >
                  {LANGUAGE_LABELS[code].short}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label="Open all pages menu"
              className="inline-flex h-10 items-center gap-1.5 rounded-xl border border-[#DCE8F7] bg-white px-3 text-xs font-bold text-[#142B4A] hover:bg-[#F2F7FD]"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
              <span className="hidden sm:inline">Menu</span>
            </button>
          </div>
        </div>

        {/* Clean Dropdown Drawer for All Pages */}
        {mobileOpen && (
          <div className="border-t border-[#DCE8F7] bg-white px-4 py-4 shadow-xl">
            <div className="mx-auto max-w-6xl grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2.5">
              {allLinks.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `rounded-2xl px-4 py-3.5 text-sm font-bold text-center transition-all ${
                      isActive
                        ? "bg-[#2878E5] text-white shadow-sm"
                        : "bg-[#F2F7FD] text-[#142B4A] hover:bg-[#E1ECFA]"
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            </div>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main id="main-content" className="flex-1 w-full min-w-0">
        {children}
      </main>

      {/* Simple, Clean, Low-Text Footer */}
      <footer className="mt-12 border-t border-[#DCE8F7] bg-[#142B4A] text-white">
        <div className="mx-auto max-w-6xl px-4 py-7 flex flex-col sm:flex-row items-center justify-between gap-4 text-center sm:text-left">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="h-5 w-5 text-[#18B6A4] shrink-0" />
            <span className="text-xs sm:text-sm font-semibold text-[#D8E7F7]">
              Census Mitra AI — Independent Awareness Demo (Not official Census of India)
            </span>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-4 text-xs sm:text-sm font-bold">
            <Link to="/accessibility" className="inline-flex items-center gap-1 text-[#FFC857] hover:underline">
              <Accessibility className="h-4 w-4" /> Accessibility
            </Link>
            <Link to="/about" className="text-[#D8E7F7] hover:text-white">
              About
            </Link>
            <Link to="/contact" className="text-[#D8E7F7] hover:text-white">
              Contact
            </Link>
            <a
              href="https://censusindia.gov.in/"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-[#5BE7D6] hover:underline"
            >
              censusindia.gov.in <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        </div>
      </footer>

      {/* Large Thumb-Friendly Mobile Bottom Bar */}
      <nav
        aria-label="Mobile bottom navigation"
        className="md:hidden fixed bottom-0 left-0 right-0 z-40 border-t border-[#DCE8F7] bg-white shadow-[0_-4px_20px_rgba(20,43,74,0.10)]"
        style={{ paddingBottom: "env(safe-area-inset-bottom)" }}
      >
        <div className="grid grid-cols-5 h-16">
          {mobileTabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <NavLink
                key={tab.to}
                to={tab.to}
                end={tab.to === "/"}
                className={({ isActive }) =>
                  `flex flex-col items-center justify-center gap-1 text-[11px] font-extrabold transition-colors ${
                    isActive ? "text-[#2878E5]" : "text-[#4D6684]"
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <div
                      className={`flex h-7 w-11 items-center justify-center rounded-full ${
                        isActive ? "bg-[#2878E5]/15 text-[#2878E5]" : ""
                      }`}
                    >
                      <Icon className="h-5 w-5" />
                    </div>
                    <span>{tab.label}</span>
                  </>
                )}
              </NavLink>
            );
          })}
        </div>
      </nav>

      <ConsentBanner />
    </div>
  );
}
