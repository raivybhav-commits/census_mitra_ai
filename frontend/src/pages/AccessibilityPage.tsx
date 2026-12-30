import React from "react";
import { Accessibility, Eye, Keyboard, RotateCcw, Type, Volume2 } from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { useAccessibility } from "../context/AccessibilityContext";
import { useLanguage } from "../context/LanguageContext";
import { speakText } from "../lib/api";

export function AccessibilityPage() {
  const { settings, updateSetting, resetSettings, announce } = useAccessibility();
  const { language, t } = useLanguage();

  const toggle = (key: "highContrast" | "dyslexicFont" | "reducedMotion" | "wideSpacing" | "simplifiedLayout" | "autoReadAloud", label: string) => {
    const next = !settings[key];
    updateSetting(key, next);
    announce(`${label} ${next ? "enabled" : "disabled"}`);
  };

  const sampleRead = () => {
    const msg =
      language === "ml"
        ? "സെൻസസ് മിത്ര AI എല്ലാവർക്കും എളുപ്പത്തിൽ ഉപയോഗിക്കാവുന്നതാണ്."
        : language === "kn"
        ? "ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ಎಲ್ಲರಿಗೂ ಸುಲಭವಾಗಿ ಬಳಸಬಹುದಾದ ವೇದಿಕೆಯಾಗಿದೆ."
        : "Census Mitra AI is designed to be accessible, readable, and clear for every citizen.";
    speakText(msg, language);
  };

  return (
    <div>
      <PageHeader
        badge="Module 7 • Inclusive Design"
        badgeColor="bg-[#8067E8]/15 text-[#5B43C7]"
        title={t.modules.items.accessibility.title}
        subtitle={t.modules.items.accessibility.desc}
        icon={<Accessibility className="h-3.5 w-3.5" />}
      >
        <button type="button" onClick={resetSettings} className="cm-btn-secondary">
          <RotateCcw className="h-4 w-4" /> Reset Defaults
        </button>
      </PageHeader>

      <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8 space-y-6">
        {/* Font Scale Slider */}
        <div className="cm-card p-6">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#2878E5]/10 text-[#2878E5]">
                <Type className="h-5 w-5" />
              </div>
              <div>
                <h2 className="text-base font-bold text-[#142B4A]">Text Size Scaling</h2>
                <p className="cm-muted text-xs text-[#5A7391]">
                  Adjust reading size across every page ({Math.round(settings.fontScale * 100)}%)
                </p>
              </div>
            </div>
            <span className="rounded-lg bg-[#EBF3FC] px-3 py-1 text-sm font-extrabold text-[#2878E5]">
              {Math.round(settings.fontScale * 100)}%
            </span>
          </div>
          <input
            type="range"
            min={0.9}
            max={1.35}
            step={0.05}
            value={settings.fontScale}
            onChange={(e) => updateSetting("fontScale", parseFloat(e.target.value))}
            aria-label="Text size scaling"
            className="mt-5 w-full accent-[#2878E5]"
          />
          <div className="mt-2 flex justify-between text-xs text-[#5A7391]">
            <span>90% Compact</span>
            <span>100% Default</span>
            <span>135% Large</span>
          </div>
        </div>

        {/* Toggle Cards */}
        <div className="grid gap-4 md:grid-cols-2">
          {[
            {
              key: "highContrast" as const,
              title: "High Contrast Mode",
              desc: "Switches to deep dark background with crisp white text and warm yellow card outlines.",
            },
            {
              key: "dyslexicFont" as const,
              title: "Dyslexia-Friendly Typography",
              desc: "Uses Atkinson Hyperlegible font with wider letter and word spacing for easier scanning.",
            },
            {
              key: "wideSpacing" as const,
              title: "Generous Line Spacing",
              desc: "Increases paragraph line height to reduce visual crowding on longer notices.",
            },
            {
              key: "reducedMotion" as const,
              title: "Reduced Motion",
              desc: "Minimizes animations and transitions for motion-sensitive readers.",
            },
            {
              key: "simplifiedLayout" as const,
              title: "Simplified Reading Focus",
              desc: "Highlights calm, distraction-free reading preference across modules.",
            },
            {
              key: "autoReadAloud" as const,
              title: "Read-Aloud Assistance",
              desc: "Marks preference for spoken voice guidance in Malayalam, English, and Kannada.",
            },
          ].map((item) => {
            const active = settings[item.key];
            return (
              <button
                key={item.key}
                type="button"
                role="switch"
                aria-checked={active}
                onClick={() => toggle(item.key, item.title)}
                className={`cm-card flex items-start justify-between gap-4 p-5 text-left transition-all ${
                  active ? "border-[#2878E5] ring-2 ring-[#2878E5]/20" : ""
                }`}
              >
                <div>
                  <div className="text-sm font-bold text-[#142B4A]">{item.title}</div>
                  <p className="cm-muted mt-1 text-xs leading-relaxed text-[#5A7391]">{item.desc}</p>
                </div>
                <div
                  className={`mt-1 flex h-6 w-11 shrink-0 items-center rounded-full p-0.5 transition-colors ${
                    active ? "bg-[#18B6A4]" : "bg-[#CFE0F5]"
                  }`}
                >
                  <div
                    className={`h-5 w-5 rounded-full bg-white shadow transition-transform ${
                      active ? "translate-x-5" : "translate-x-0"
                    }`}
                  />
                </div>
              </button>
            );
          })}
        </div>

        {/* Audio & Keyboard Helpers */}
        <div className="grid gap-4 md:grid-cols-2">
          <div className="cm-card p-6">
            <div className="flex items-center gap-2 text-base font-bold text-[#142B4A]">
              <Volume2 className="h-5 w-5 text-[#18B6A4]" /> Test Voice Read-Aloud
            </div>
            <p className="cm-muted mt-2 text-xs text-[#5A7391]">
              Hear a sample announcement in your currently selected language ({language.toUpperCase()}) using
              your device speech engine.
            </p>
            <button type="button" onClick={sampleRead} className="cm-btn-primary mt-4">
              <Volume2 className="h-4 w-4" /> Play Sample Audio
            </button>
          </div>
          <div className="cm-card p-6">
            <div className="flex items-center gap-2 text-base font-bold text-[#142B4A]">
              <Keyboard className="h-5 w-5 text-[#8067E8]" /> Keyboard Navigation Tips
            </div>
            <ul className="cm-muted mt-2 space-y-1.5 text-xs text-[#4D6684]">
              <li><strong className="text-[#142B4A]">Tab / Shift+Tab:</strong> Move between interactive controls</li>
              <li><strong className="text-[#142B4A]">Enter / Space:</strong> Activate buttons, flip cards, or toggles</li>
              <li><strong className="text-[#142B4A]">Visible Focus Rings:</strong> Every button and input is outlined</li>
              <li className="flex items-center gap-1 pt-1 text-[#18B6A4] font-semibold">
                <Eye className="h-3.5 w-3.5" /> Settings persist locally in your browser (zero tracking)
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
