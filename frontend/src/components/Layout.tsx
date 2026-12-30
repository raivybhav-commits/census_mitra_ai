import React, { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import {
  Accessibility,
  AlertTriangle,
  BookOpen,
  ExternalLink,
  Globe,
  Home,
  Menu,
  MessageSquareText,
  Mic,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  X,
} from "lucide-react";
import { useLanguage } from "../context/LanguageContext";
import { LANGUAGE_LABELS } from "../i18n/translations";
import type { LanguageCode } from "../types";
import { ConsentBanner } from "./ConsentBanner";

export function Layout({ children }: { children: React.ReactNode }) {
  const { language, setLanguage, t } = useLanguage();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { to: "/", label: t.nav.home },
    { to: "/assistant", label: t.nav.assistant },
    { to: "/voice", label: t.nav.voice },
    { to: "/myth-buster", label: t.nav.mythBuster },
    { to: "/learning-hub", label: t.nav.learningHub },
    { to: "/public-updates", label: t.nav.publicUpdates },
    { to: "/simplify-translate", label: t.nav.simplifyTranslate },
    { to: "/about", label: t.nav.about },
    { to: "/contact", label: t.nav.contact },
  ];

  const mobileTabs = [
    { to: "/", label: t.nav.home, icon: Home },
    { to: "/assistant", label: "AI", icon: MessageSquareText },
    { to: "/voice", label: "Voice", icon: Mic },
    { to: "/myth-buster", label: "Myths", icon: ShieldAlert },
    { to: "/learning-hub", label: "Learn", icon: BookOpen },
  ];

  return (
    <div className="min-h-screen flex flex-col overflow-x-hidden pb-[4.5rem] md:pb-0">
      {/* Sleek Single-Line Prototype Ribbon */}
      <div className="bg-[#142B4A] text-white text-[10px] sm:text-[11px]">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-2 px-3 py-1 sm:px-6 lg:px-8">
          <div className="flex items-center gap-1.5 min-w-0">
            <AlertTriangle className="h-3 w-3 shrink-0 text-[#FFC857]" />
            <span className="truncate font-medium sm:hidden">
              Independent Prototype • No Aadhaar/OTP
            </span>
            <span className="truncate font-medium hidden sm:inline">
              Independent Prototype • Not official Census of India • No Aadhaar / OTP
            </span>
          </div>
          <Link
            to="/about"
            className="shrink-0 rounded-full bg-[#FFC857]/20 px-2 py-0.5 text-[9px] sm:text-[10px] font-bold text-[#FFC857] hover:bg-[#FFC857]/30 whitespace-nowrap"
          >
            {t.demoModeBadge}
          </Link>
        </div>
      </div>

      {/* Main Sticky Header */}
      <header className="sticky top-0 z-40 border-b border-[#DCE8F7]/90 bg-white/95 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-2 px-3 py-2.5 sm:px-6 sm:py-3 lg:px-8">
          <Link to="/" className="flex items-center gap-2 shrink-0 group min-w-0">
            <div className="flex h-9 w-9 sm:h-10 sm:w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#2878E5] via-[#18B6A4] to-[#8067E8] text-white shadow-soft transition-transform group-hover:scale-105 shrink-0">
              <Sparkles className="h-4 w-4 sm:h-5 sm:w-5" />
            </div>
            <div className="min-w-0">
              <div className="text-sm sm:text-base font-extrabold leading-none text-[#142B4A] tracking-tight truncate">
                Census Mitra <span className="text-[#2878E5]">AI</span>
              </div>
              <div className="mt-0.5 text-[9px] sm:text-[10px] font-semibold uppercase tracking-wider text-[#18B6A4]">
                Kasaragod Pilot
              </div>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden xl:flex items-center gap-0.5" aria-label="Primary navigation">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `rounded-lg px-2.5 py-2 text-xs font-semibold transition-all whitespace-nowrap ${
                    isActive
                      ? "bg-[#EBF3FC] text-[#2878E5]"
                      : "text-[#354E6E] hover:bg-[#F2F7FD] hover:text-[#142B4A]"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          {/* Right Utilities: Trilingual Switcher + Accessibility + Admin */}
          <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
            <div
              className="flex items-center rounded-xl border border-[#DCE8F7] bg-[#F2F7FD] p-0.5"
              role="group"
              aria-label="Language selector"
            >
              <Globe className="ml-1.5 mr-1 h-3.5 w-3.5 text-[#5A7391] hidden sm:block" />
              {(["ml", "en", "kn"] as LanguageCode[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => setLanguage(code)}
                  className={`rounded-lg px-1.5 sm:px-2 py-1 text-[10px] sm:text-[11px] font-bold transition-all ${
                    language === code
                      ? "bg-[#142B4A] text-white shadow-sm"
                      : "text-[#425D7D] hover:text-[#142B4A]"
                  }`}
                  title={LANGUAGE_LABELS[code].english}
                >
                  {LANGUAGE_LABELS[code].short}
                </button>
              ))}
            </div>

            <Link
              to="/accessibility"
              title={t.nav.accessibility}
              aria-label={t.nav.accessibility}
              className="hidden sm:inline-flex h-9 w-9 items-center justify-center rounded-xl border border-[#DCE8F7] bg-white text-[#142B4A] hover:border-[#8067E8] hover:text-[#8067E8] transition-colors"
            >
              <Accessibility className="h-4 w-4" />
            </Link>

            <Link
              to="/admin"
              className="hidden md:inline-flex items-center gap-1.5 rounded-xl bg-[#142B4A] px-3 py-2 text-xs font-semibold text-white hover:bg-[#1E3C66] transition-colors"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-[#18B6A4]" />
              {t.nav.admin}
            </Link>

            <button
              type="button"
              className="xl:hidden inline-flex h-9 w-9 items-center justify-center rounded-xl border border-[#DCE8F7] bg-white text-[#142B4A] active:scale-95 transition-transform"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label="Toggle navigation menu"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Full-Menu Drawer */}
        {mobileOpen && (
          <div className="xl:hidden border-t border-[#DCE8F7] bg-white px-3 py-3 shadow-xl max-h-[75vh] overflow-y-auto">
            <div className="grid grid-cols-2 gap-2">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `rounded-xl px-3 py-3 text-xs sm:text-sm font-bold text-center transition-all ${
                      isActive
                        ? "bg-[#EBF3FC] text-[#2878E5] border border-[#2878E5]/25"
                        : "bg-[#F8FBFF] text-[#2D4666] hover:bg-[#EBF3FC]"
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
              <NavLink
                to="/accessibility"
                onClick={() => setMobileOpen(false)}
                className="rounded-xl px-3 py-3 text-xs sm:text-sm font-bold text-center text-[#5B43C7] bg-[#F0ECFD]"
              >
                {t.nav.accessibility}
              </NavLink>
              <NavLink
                to="/admin"
                onClick={() => setMobileOpen(false)}
                className="rounded-xl px-3 py-3 text-xs sm:text-sm font-bold text-center text-white bg-[#142B4A]"
              >
                {t.nav.admin}
              </NavLink>
            </div>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main id="main-content" className="flex-1 w-full min-w-0">
        {children}
      </main>

      {/* Footer */}
      <footer className="mt-10 border-t border-[#DCE8F7] bg-[#142B4A] text-[#CFE0F5]">
        <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
          <div className="grid gap-8 md:grid-cols-4">
            <div className="md:col-span-2">
              <div className="flex items-center gap-2.5">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#2878E5] to-[#18B6A4] text-white">
                  <Sparkles className="h-5 w-5" />
                </div>
                <span className="text-lg font-extrabold text-white">Census Mitra AI</span>
              </div>
              <p className="mt-3 max-w-md text-xs sm:text-sm leading-relaxed text-[#B9CEE6]">
                {t.footer.description}
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <span className="rounded-full bg-white/10 px-3 py-1 text-[11px] font-semibold text-[#FFC857]">
                  Malayalam • English • Kannada
                </span>
                <span className="rounded-full bg-white/10 px-3 py-1 text-[11px] font-semibold text-[#18B6A4]">
                  Kasaragod, Kerala Pilot
                </span>
              </div>
            </div>

            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-white">
                {t.footer.quickLinks}
              </h3>
              <ul className="mt-3 grid grid-cols-2 md:grid-cols-1 gap-2 text-xs sm:text-sm">
                <li><Link to="/assistant" className="hover:text-white transition-colors">{t.nav.assistant}</Link></li>
                <li><Link to="/voice" className="hover:text-white transition-colors">{t.nav.voice}</Link></li>
                <li><Link to="/myth-buster" className="hover:text-white transition-colors">{t.nav.mythBuster}</Link></li>
                <li><Link to="/learning-hub" className="hover:text-white transition-colors">{t.nav.learningHub}</Link></li>
                <li><Link to="/public-updates" className="hover:text-white transition-colors">{t.nav.publicUpdates}</Link></li>
                <li><Link to="/simplify-translate" className="hover:text-white transition-colors">{t.nav.simplifyTranslate}</Link></li>
              </ul>
            </div>

            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-1.5">
                <ShieldCheck className="h-4 w-4 text-[#18B6A4]" />
                {t.footer.safetyTitle}
              </h3>
              <p className="mt-2.5 text-xs leading-relaxed text-[#B9CEE6]">{t.footer.safetyBody}</p>
              <a
                href="https://censusindia.gov.in/"
                target="_blank"
                rel="noreferrer"
                className="mt-4 inline-flex items-center gap-1.5 rounded-lg bg-white/10 px-3 py-2 text-xs font-semibold text-white hover:bg-white/20 transition-colors"
              >
                {t.footer.officialPortal} <ExternalLink className="h-3.5 w-3.5" />
              </a>
            </div>
          </div>

          <div className="mt-8 border-t border-white/10 pt-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-center sm:text-left text-[11px] text-[#9BB4D1]">
            <span>{t.footer.copyright}</span>
            <span>Not an official Census of India service unless authorised.</span>
          </div>
        </div>
      </footer>

      {/* App-Like Mobile Bottom Navigation Bar */}
      <nav
        aria-label="Mobile bottom navigation"
        className="md:hidden fixed bottom-0 left-0 right-0 z-40 border-t border-[#DCE8F7] bg-white/95 backdrop-blur-md shadow-[0_-4px_20px_rgba(20,43,74,0.08)]"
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
                  `flex flex-col items-center justify-center gap-1 text-[10px] font-bold transition-colors ${
                    isActive ? "text-[#2878E5]" : "text-[#5A7391]"
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <div
                      className={`flex h-7 w-11 items-center justify-center rounded-full transition-colors ${
                        isActive ? "bg-[#2878E5]/15 text-[#2878E5]" : ""
                      }`}
                    >
                      <Icon className="h-[18px] w-[18px]" />
                    </div>
                    <span className="truncate max-w-[60px]">{tab.label}</span>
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
