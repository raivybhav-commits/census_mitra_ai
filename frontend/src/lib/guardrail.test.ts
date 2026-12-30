import { describe, expect, it } from "vitest";
import { checkClientSafety } from "./guardrail";
import { TRANSLATIONS } from "../i18n/translations";

describe("client PII safety guardrails", () => {
  it("blocks Aadhaar 12-digit numbers", () => {
    const res = checkClientSafety("My number is 1234 5678 9012", "en");
    expect(res.blocked).toBe(true);
    expect(res.reason).toBe("aadhaar");
  });

  it("blocks OTP patterns in English and Indic scripts", () => {
    expect(checkClientSafety("OTP is 482913", "en").blocked).toBe(true);
    expect(checkClientSafety("ഒടിപി 123456", "ml").blocked).toBe(true);
  });

  it("allows safe census awareness questions", () => {
    expect(checkClientSafety("Is census data kept confidential?", "en").blocked).toBe(false);
  });
});

describe("trilingual i18n completeness", () => {
  it("provides nav labels in en, ml, and kn", () => {
    for (const lang of ["en", "ml", "kn"] as const) {
      expect(TRANSLATIONS[lang].nav.home.length).toBeGreaterThan(0);
      expect(TRANSLATIONS[lang].nav.assistant.length).toBeGreaterThan(0);
      expect(TRANSLATIONS[lang].nav.mythBuster.length).toBeGreaterThan(0);
      expect(TRANSLATIONS[lang].disclaimerBanner.length).toBeGreaterThan(10);
    }
  });
});
