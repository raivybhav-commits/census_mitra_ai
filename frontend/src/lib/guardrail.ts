import type { LanguageCode } from "../types";

const AADHAAR_PATTERN = /(?<!\d)(?:\d{4}[\s-]?\d{4}[\s-]?\d{4})(?!\d)/;
const OTP_PATTERN = /(?:\botp\b|\bone[\s-]?time[\s-]?password\b|ഒടിപി|ಒಟಿಪಿ)[^\d]{0,18}\d{4,8}/i;
const PAN_PATTERN = /\b[A-Z]{5}\d{4}[A-Z]\b/;

export interface ClientGuardResult {
  blocked: boolean;
  reason?: "aadhaar" | "otp" | "pan";
  message?: string;
}

export function checkClientSafety(text: string, lang: LanguageCode): ClientGuardResult {
  if (!text) return { blocked: false };
  let reason: "aadhaar" | "otp" | "pan" | undefined;
  if (AADHAAR_PATTERN.test(text)) reason = "aadhaar";
  else if (OTP_PATTERN.test(text)) reason = "otp";
  else if (PAN_PATTERN.test(text)) reason = "pan";
  if (!reason) return { blocked: false };

  const messages: Record<LanguageCode, string> = {
    en: "Safety guardrail: Do not enter Aadhaar numbers, OTPs, PAN, or personal census responses. This prototype only answers general awareness questions.",
    ml: "സുരക്ഷാ അറിയിപ്പ്: ആധാർ നമ്പർ, OTP, PAN, അല്ലെങ്കിൽ വ്യക്തിഗത സെൻസസ് വിവരങ്ങൾ നൽകരുത്. പൊതുവായ ബോധവൽക്കരണ ചോദ്യങ്ങൾ മാത്രം ചോദിക്കുക.",
    kn: "ಸುರಕ್ಷತಾ ಸೂಚನೆ: ಆಧಾರ್ ಸಂಖ್ಯೆ, OTP, PAN ಅಥವಾ ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ಮಾಹಿತಿಯನ್ನು ನಮೂದಿಸಬೇಡಿ. ಸಾಮಾನ್ಯ ಜಾಗೃತಿ ಪ್ರಶ್ನೆಗಳನ್ನು ಮಾತ್ರ ಕೇಳಿ.",
  };
  return { blocked: true, reason, message: messages[lang] };
}
