import React, { createContext, useContext, useEffect, useState } from "react";

export interface AccessibilitySettings {
  fontScale: number; // 0.9 to 1.4
  highContrast: boolean;
  dyslexicFont: boolean;
  reducedMotion: boolean;
  wideSpacing: boolean;
  simplifiedLayout: boolean;
  autoReadAloud: boolean;
}

const DEFAULT_SETTINGS: AccessibilitySettings = {
  fontScale: 1,
  highContrast: false,
  dyslexicFont: false,
  reducedMotion: false,
  wideSpacing: false,
  simplifiedLayout: false,
  autoReadAloud: false,
};

interface AccessibilityContextValue {
  settings: AccessibilitySettings;
  updateSetting: <K extends keyof AccessibilitySettings>(key: K, value: AccessibilitySettings[K]) => void;
  resetSettings: () => void;
  announce: (msg: string) => void;
}

const AccessibilityContext = createContext<AccessibilityContextValue | undefined>(undefined);
const STORAGE_KEY = "census_mitra_a11y";

export function AccessibilityProvider({ children }: { children: React.ReactNode }) {
  const [settings, setSettings] = useState<AccessibilitySettings>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) return { ...DEFAULT_SETTINGS, ...JSON.parse(saved) };
    } catch {
      // ignore
    }
    return DEFAULT_SETTINGS;
  });
  const [liveMsg, setLiveMsg] = useState("");

  useEffect(() => {
    const root = document.documentElement;
    root.style.setProperty("--font-scale", String(settings.fontScale));
    root.classList.toggle("a11y-high-contrast", settings.highContrast);
    root.classList.toggle("a11y-dyslexic", settings.dyslexicFont);
    root.classList.toggle("a11y-reduced-motion", settings.reducedMotion);
    root.classList.toggle("a11y-wide-spacing", settings.wideSpacing);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
    } catch {
      // ignore
    }
  }, [settings]);

  const updateSetting = <K extends keyof AccessibilitySettings>(
    key: K,
    value: AccessibilitySettings[K]
  ) => {
    setSettings((prev) => ({ ...prev, [key]: value }));
  };

  const resetSettings = () => setSettings(DEFAULT_SETTINGS);
  const announce = (msg: string) => {
    setLiveMsg("");
    setTimeout(() => setLiveMsg(msg), 20);
  };

  return (
    <AccessibilityContext.Provider value={{ settings, updateSetting, resetSettings, announce }}>
      {children}
      <div aria-live="polite" aria-atomic="true" className="sr-only">
        {liveMsg}
      </div>
    </AccessibilityContext.Provider>
  );
}

export function useAccessibility(): AccessibilityContextValue {
  const ctx = useContext(AccessibilityContext);
  if (!ctx) throw new Error("useAccessibility must be used within AccessibilityProvider");
  return ctx;
}
