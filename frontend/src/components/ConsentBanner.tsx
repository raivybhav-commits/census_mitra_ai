import React, { useState } from "react";
import { ShieldCheck, X } from "lucide-react";

const CONSENT_KEY = "census_mitra_consent_ack";

export function ConsentBanner() {
  const [visible, setVisible] = useState(() => {
    try {
      return !localStorage.getItem(CONSENT_KEY);
    } catch {
      return true;
    }
  });

  if (!visible) return null;

  const accept = () => {
    try {
      localStorage.setItem(CONSENT_KEY, "accepted");
    } catch {
      // ignore
    }
    setVisible(false);
  };

  return (
    <div
      role="dialog"
      aria-label="Privacy and prototype notice"
      className="fixed bottom-20 md:bottom-4 left-3 right-3 sm:left-4 sm:right-4 z-50 mx-auto max-w-4xl rounded-2xl border border-[#2878E5]/30 bg-[#142B4A] p-3.5 sm:p-4 text-white shadow-2xl"
    >
      <div className="flex flex-col sm:flex-row items-start sm:items-center gap-3">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#18B6A4]/20 text-[#18B6A4]">
          <ShieldCheck className="h-5 w-5" />
        </div>
        <div className="flex-1 text-xs leading-snug text-[#E2EDF9]">
          <strong className="text-white">Demo Prototype:</strong> Not an official Census of India service. Zero Aadhaar, OTP, or household data collected.
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={accept}
            className="rounded-xl bg-[#18B6A4] px-4 py-1.5 text-xs font-extrabold text-[#0C2623] hover:bg-[#1FD0BC] transition-colors"
          >
            Got it
          </button>
          <button
            type="button"
            aria-label="Dismiss notice"
            onClick={accept}
            className="rounded-lg p-1 text-[#A8C1DF] hover:bg-white/10"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
