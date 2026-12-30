import type { LanguageCode } from "../types";

export const LANGUAGE_LABELS: Record<LanguageCode, { native: string; short: string; english: string }> = {
  en: { native: "English", short: "EN", english: "English" },
  ml: { native: "മലയാളം", short: "ML", english: "Malayalam" },
  kn: { native: "ಕನ್ನಡ", short: "KN", english: "Kannada" },
};

export interface Translations {
  brandTagline: string;
  pilotBadge: string;
  disclaimerBanner: string;
  demoModeBadge: string;
  nav: {
    home: string;
    assistant: string;
    voice: string;
    mythBuster: string;
    learningHub: string;
    publicUpdates: string;
    simplifyTranslate: string;
    accessibility: string;
    about: string;
    contact: string;
    admin: string;
  };
  hero: {
    title: string;
    subtitle: string;
    ctaPrimary: string;
    ctaSecondary: string;
    ctaVoice: string;
    statsDocs: string;
    statsLangs: string;
    statsModules: string;
    statsPrivacy: string;
  };
  modules: {
    heading: string;
    subheading: string;
    openModule: string;
    items: {
      assistant: { title: string; desc: string };
      voice: { title: string; desc: string };
      mythBuster: { title: string; desc: string };
      learningHub: { title: string; desc: string };
      publicUpdates: { title: string; desc: string };
      simplifyTranslate: { title: string; desc: string };
      accessibility: { title: string; desc: string };
    };
  };
  common: {
    loading: string;
    error: string;
    sources: string;
    submit: string;
    copy: string;
    copied: string;
    listen: string;
    stop: string;
    send: string;
    clear: string;
    verifiedSource: string;
    insufficientEvidence: string;
    demoNotice: string;
    feedbackPrompt: string;
    thankYou: string;
    all: string;
    noResults: string;
  };
  footer: {
    description: string;
    quickLinks: string;
    safetyTitle: string;
    safetyBody: string;
    officialPortal: string;
    copyright: string;
  };
}

export const TRANSLATIONS: Record<LanguageCode, Translations> = {
  en: {
    brandTagline: "Your Multilingual Smart Companion for Census Awareness",
    pilotBadge: "Kasaragod Pilot • Independent Prototype",
    disclaimerBanner:
      "Independent Prototype — Not an official Census of India service unless authorised. Do NOT enter Aadhaar, OTPs, or household census responses.",
    demoModeBadge: "DEMO Mode Active",
    nav: {
      home: "Home",
      assistant: "AI Assistant",
      voice: "Voice Assistant",
      mythBuster: "Myth Buster",
      learningHub: "Learning Hub",
      publicUpdates: "Public Updates",
      simplifyTranslate: "Simplify & Translate",
      accessibility: "Accessibility",
      about: "About",
      contact: "Contact",
      admin: "Admin Portal",
    },
    hero: {
      title: "Trusted Census Awareness in Malayalam, English & Kannada",
      subtitle:
        "Ask grounded questions, verify viral myths cautiously, listen with voice support, simplify complex notices, and learn safely — designed for Kasaragod, Kerala.",
      ctaPrimary: "Ask AI Assistant",
      ctaSecondary: "Check a Myth",
      ctaVoice: "Try Voice Mode",
      statsDocs: "Approved Sources",
      statsLangs: "Languages Supported",
      statsModules: "Civic AI Modules",
      statsPrivacy: "PII Collected",
    },
    modules: {
      heading: "Seven Inclusive Civic Awareness Modules",
      subheading:
        "Built with grounded retrieval, transparent citations, strict privacy guardrails, and accessible multilingual design.",
      openModule: "Explore module",
      items: {
        assistant: {
          title: "AI Census Assistant",
          desc: "Evidence-grounded Q&A with sufficiency checks, citations, and zero fabrication.",
        },
        voice: {
          title: "Multilingual Voice Assistant",
          desc: "Speak or tap sample prompts in EN, ML, or KN with instant read-aloud responses.",
        },
        mythBuster: {
          title: "Census Myth Buster",
          desc: "Cautious 4-level checks: Supported, Contradicted, Misleading, or Unverified.",
        },
        learningHub: {
          title: "Census Learning Hub",
          desc: "Interactive flashcards and multilingual quizzes with explanations & badges.",
        },
        publicUpdates: {
          title: "Public Information Centre",
          desc: "Reviewed DEMO announcements, Kasaragod pilot updates, and official source links.",
        },
        simplifyTranslate: {
          title: "AI Simplify & Translate",
          desc: "Turn complex circulars into plain language and translate across EN, ML & KN.",
        },
        accessibility: {
          title: "Accessibility Assistant",
          desc: "Font scaling, high contrast, dyslexia-friendly fonts, reduced motion & read-aloud.",
        },
      },
    },
    common: {
      loading: "Processing...",
      error: "Something went wrong. Please try again.",
      sources: "Sources & Citations",
      submit: "Submit",
      copy: "Copy",
      copied: "Copied!",
      listen: "Listen",
      stop: "Stop",
      send: "Send",
      clear: "Clear",
      verifiedSource: "Grounded Evidence",
      insufficientEvidence: "Insufficient Evidence",
      demoNotice: "DEMO content — verify official schedules at censusindia.gov.in",
      feedbackPrompt: "Was this helpful?",
      thankYou: "Thank you for your feedback!",
      all: "All",
      noResults: "No matching items found.",
    },
    footer: {
      description:
        "An independent multilingual civic-tech awareness prototype helping communities in Kasaragod, Kerala understand census processes safely.",
      quickLinks: "Modules",
      safetyTitle: "Safety & Privacy First",
      safetyBody:
        "Never collects household census responses, Aadhaar numbers, OTPs, or confidential records. Active server & client guardrails protect users.",
      officialPortal: "Official Census Portal",
      copyright: "Census Mitra AI Prototype — Independent Educational Demonstration",
    },
  },
  ml: {
    brandTagline: "സെൻസസ് ബോധവൽക്കരണത്തിനുള്ള നിങ്ങളുടെ ബഹുഭാഷാ സ്മാർട്ട് സഹായി",
    pilotBadge: "കാസർകോട് പൈലറ്റ് • സ്വതന്ത്ര പ്രോട്ടോടൈപ്പ്",
    disclaimerBanner:
      "സ്വതന്ത്ര പ്രോട്ടോടൈപ്പ് — ഔദ്യോഗികമായി അംഗീകരിക്കാത്ത പക്ഷം ഇന്ത്യൻ സെൻസസ് സേവനമല്ല. ആധാർ, OTP, അല്ലെങ്കിൽ കുടുംബ വിവരങ്ങൾ നൽകരുത്.",
    demoModeBadge: "ഡെമോ മോഡ് സജീവം",
    nav: {
      home: "ഹോം",
      assistant: "AI അസിസ്റ്റന്റ്",
      voice: "വോയ്‌സ് അസിസ്റ്റന്റ്",
      mythBuster: "മിത്ത് ബസ്റ്റർ",
      learningHub: "ലേണിംഗ് ഹബ്",
      publicUpdates: "പൊതു അറിയിപ്പുകൾ",
      simplifyTranslate: "ലളിതമാക്കൽ & വിവർത്തനം",
      accessibility: "ആക്‌സസിബിലിറ്റി",
      about: "ഞങ്ങളെക്കുറിച്ച്",
      contact: "ബന്ധപ്പെടുക",
      admin: "അഡ്മിൻ പോർട്ടൽ",
    },
    hero: {
      title: "മലയാളം, ഇംഗ്ലീഷ്, കന്നഡ ഭാഷകളിൽ വിശ്വസനീയമായ സെൻസസ് ബോധവൽക്കരണം",
      subtitle:
        "തെളിവുകളുള്ള ഉത്തരങ്ങൾ ചോദിക്കുക, വ്യാജ സന്ദേശങ്ങൾ പരിശോധിക്കുക, ശബ്ദത്തിലൂടെ കേൾക്കുക, സങ്കീർണ്ണ രേഖകൾ ലളിതമാക്കുക — കാസർകോടിനായി രൂപകൽപ്പന ചെയ്തത്.",
      ctaPrimary: "AI അസിസ്റ്റന്റിനോട് ചോദിക്കുക",
      ctaSecondary: "മിത്ത് പരിശോധിക്കുക",
      ctaVoice: "വോയ്‌സ് മോഡ് ശ്രമിക്കുക",
      statsDocs: "അംഗീകൃത രേഖകൾ",
      statsLangs: "പിന്തുണയ്ക്കുന്ന ഭാഷകൾ",
      statsModules: "സിവിക് AI മൊഡ്യൂളുകൾ",
      statsPrivacy: "വ്യക്തിഗത വിവര ശേഖരണം",
    },
    modules: {
      heading: "ഏഴ് സമഗ്ര ബോധവൽക്കരണ മൊഡ്യൂളുകൾ",
      subheading:
        "അംഗീകൃത ഉറവിടങ്ങൾ, വ്യക്തമായ റഫറൻസുകൾ, സ്വകാര്യതാ സംരക്ഷണം, ലളിതമായ ബഹുഭാഷാ ഡിസൈൻ എന്നിവയോടെ.",
      openModule: "തുറക്കുക",
      items: {
        assistant: {
          title: "AI സെൻസസ് അസിസ്റ്റന്റ്",
          desc: "തെളിവുകളുടെ അടിസ്ഥാനത്തിലുള്ള ഉത്തരങ്ങളും ഉറവിട ലിങ്കുകളും.",
        },
        voice: {
          title: "ബഹുഭാഷാ വോയ്‌സ് അസിസ്റ്റന്റ്",
          desc: "മലയാളം, ഇംഗ്ലീഷ്, കന്നഡ ഭാഷകളിൽ സംസാരിക്കാനും കേൾക്കാനും.",
        },
        mythBuster: {
          title: "സെൻസസ് മിത്ത് ബസ്റ്റർ",
          desc: "ജാഗ്രതയോടെയുള്ള 4-തരം പരിശോധന: ശരി, തെറ്റ്, തെറ്റിദ്ധരിപ്പിക്കുന്നത്, സ്ഥിരീകരിക്കാത്തത്.",
        },
        learningHub: {
          title: "സെൻസസ് ലേണിംഗ് ഹബ്",
          desc: "ഇന്ററാക്ടീവ് കാർഡുകളും ക്വിസുകളും ബാഡ്ജുകളും.",
        },
        publicUpdates: {
          title: "പൊതു വിവര കേന്ദ്രം",
          desc: "അവലോകനം ചെയ്ത ഡെമോ അറിയിപ്പുകളും കാസർകോട് പൈലറ്റ് വിവരങ്ങളും.",
        },
        simplifyTranslate: {
          title: "AI ലളിതമാക്കൽ & വിവർത്തനം",
          desc: "സങ്കീർണ്ണ രേഖകൾ ലളിതമായ ഭാഷയിലാക്കാനും വിവർത്തനം ചെയ്യാനും.",
        },
        accessibility: {
          title: "ആക്‌സസിബിലിറ്റി അസിസ്റ്റന്റ്",
          desc: "ഫോണ്ട് വലിപ്പം, ഉയർന്ന കോൺട്രാസ്റ്റ്, ഡിസ്‌ലെക്സിയ ഫോണ്ട്, വോയ്‌സ് റീഡ്-അലൗഡ്.",
        },
      },
    },
    common: {
      loading: "തയ്യാറാക്കുന്നു...",
      error: "എന്തോ പിശക് സംഭവിച്ചു. വീണ്ടും ശ്രമിക്കുക.",
      sources: "ഉറവിടങ്ങളും റഫറൻസുകളും",
      submit: "സമർപ്പിക്കുക",
      copy: "പകർത്തുക",
      copied: "പകർത്തി!",
      listen: "കേൾക്കുക",
      stop: "നിർത്തുക",
      send: "അയക്കുക",
      clear: "മായ്ക്കുക",
      verifiedSource: "അംഗീകൃത തെളിവ്",
      insufficientEvidence: "മതിയായ തെളിവില്ല",
      demoNotice: "ഡെമോ ഉള്ളടക്കം — ഔദ്യോഗിക വിവരങ്ങൾക്ക് censusindia.gov.in കാണുക",
      feedbackPrompt: "ഇത് സഹായകരമായോ?",
      thankYou: "നിങ്ങളുടെ അഭിപ്രായത്തിന് നന്ദി!",
      all: "എല്ലാം",
      noResults: "വിവരങ്ങളൊന്നും കണ്ടെത്തിയില്ല.",
    },
    footer: {
      description:
        "കാസർകോട് ജില്ലയിലെ സമൂഹങ്ങൾക്ക് സുരക്ഷിതമായി സെൻസസ് ബോധവൽക്കരണം നൽകുന്ന സ്വതന്ത്ര പ്രോട്ടോടൈപ്പ്.",
      quickLinks: "മൊഡ്യൂളുകൾ",
      safetyTitle: "സുരക്ഷയും സ്വകാര്യതയും ആദ്യം",
      safetyBody:
        "കുടുംബ സെൻസസ് വിവരങ്ങൾ, ആധാർ നമ്പർ, OTP എന്നിവ ഒരിക്കലും ശേഖരിക്കുന്നില്ല.",
      officialPortal: "ഔദ്യോഗിക സെൻസസ് പോർട്ടൽ",
      copyright: "സെൻസസ് മിത്ര AI പ്രോട്ടോടൈപ്പ് — സ്വതന്ത്ര വിദ്യാഭ്യാസ പ്രദർശനം",
    },
  },
  kn: {
    brandTagline: "ಜನಗಣತಿ ಜಾಗೃತಿಗಾಗಿ ನಿಮ್ಮ ಬಹುಭಾಷಾ ಸ್ಮಾರ್ಟ್ ಸಂಗಾತಿ",
    pilotBadge: "ಕಾಸರಗೋಡು ಪೈಲಟ್ • ಸ್ವತಂತ್ರ ಪ್ರೋಟೋಟೈಪ್",
    disclaimerBanner:
      "ಸ್ವತಂತ್ರ ಪ್ರೋಟೋಟೈಪ್ — ಅಧಿಕೃತಗೊಳಿಸದ ಹೊರತು ಇದು ಭಾರತೀಯ ಜನಗಣತಿ ಸೇವೆಯಲ್ಲ. ಆಧಾರ್, OTP ಅಥವಾ ಕುಟುಂಬ ಮಾಹಿತಿ ನಮೂದಿಸಬೇಡಿ.",
    demoModeBadge: "ಡೆಮೊ ಮೋಡ್ ಸಕ್ರಿಯ",
    nav: {
      home: "ಮುಖಪುಟ",
      assistant: "AI ಸಹಾಯಕ",
      voice: "ಧ್ವನಿ ಸಹಾಯಕ",
      mythBuster: "ಮಿಥ್ ಬಸ್ಟರ್",
      learningHub: "ಲರ್ನಿಂಗ್ ಹಬ್",
      publicUpdates: "ಸಾರ್ವಜನಿಕ ಮಾಹಿತಿ",
      simplifyTranslate: "ಸರಳೀಕರಣ & ಅನುವಾದ",
      accessibility: "ಅಕ್ಸೆಸಿಬಿಲಿಟಿ",
      about: "ನಮ್ಮ ಬಗ್ಗೆ",
      contact: "ಸಂಪರ್ಕಿಸಿ",
      admin: "ಅಡ್ಮಿನ್ ಪೋರ್ಟಲ್",
    },
    hero: {
      title: "ಮಲಯಾಳಂ, ಇಂಗ್ಲಿಷ್ ಮತ್ತು ಕನ್ನಡದಲ್ಲಿ ವಿಶ್ವಾಸಾರ್ಹ ಜನಗಣತಿ ಜಾಗೃತಿ",
      subtitle:
        "ಪುರಾವೆ ಆಧಾರಿತ ಉತ್ತರಗಳನ್ನು ಪಡೆಯಿರಿ, ವದಂತಿಗಳನ್ನು ಜಾಗ್ರತೆಯಿಂದ ಪರಿಶೀಲಿಸಿ, ಧ್ವನಿಯ ಮೂಲಕ ಕೇಳಿ ಮತ್ತು ಸಂಕೀರ್ಣ ದಾಖಲೆಗಳನ್ನು ಸರಳಗೊಳಿಸಿ — ಕಾಸರಗೋಡಿಗಾಗಿ.",
      ctaPrimary: "AI ಸಹಾಯಕನನ್ನು ಕೇಳಿ",
      ctaSecondary: "ಮಿಥ್ಯ ಪರಿಶೀಲಿಸಿ",
      ctaVoice: "ಧ್ವನಿ ಮೋಡ್ ಪ್ರಯತ್ನಿಸಿ",
      statsDocs: "ಅನುಮೋದಿತ ಮೂಲಗಳು",
      statsLangs: "ಬೆಂಬಲಿತ ಭಾಷೆಗಳು",
      statsModules: "ಸಿವಿಕ್ AI ಮಾಡ್ಯೂಲ್‌ಗಳು",
      statsPrivacy: "ವೈಯಕ್ತಿಕ ಡೇಟಾ ಸಂಗ್ರಹ",
    },
    modules: {
      heading: "ಏಳು ಸಮಗ್ರ ಜನಗಣತಿ ಜಾಗೃತಿ ಮಾಡ್ಯೂಲ್‌ಗಳು",
      subheading:
        "ಪಾರದರ್ಶಕ ಮೂಲಗಳು, ಕಟ್ಟುನಿಟ್ಟಾದ ಗೌಪ್ಯತೆ ರಕ್ಷಣೆ ಮತ್ತು ಸುಲಭ ಬಹುಭಾಷಾ ವಿನ್ಯಾಸದೊಂದಿಗೆ ನಿರ್ಮಿಸಲಾಗಿದೆ.",
      openModule: "ತೆರೆಯಿರಿ",
      items: {
        assistant: {
          title: "AI ಜನಗಣತಿ ಸಹಾಯಕ",
          desc: "ಪುರಾವೆ ಪರಿಶೀಲನೆ ಮತ್ತು ಮೂಲ ಉಲ್ಲೇಖಗಳೊಂದಿಗೆ ಉತ್ತರಗಳು.",
        },
        voice: {
          title: "ಬಹುಭಾಷಾ ಧ್ವನಿ ಸಹಾಯಕ",
          desc: "ಮಲಯಾಳಂ, ಇಂಗ್ಲಿಷ್, ಕನ್ನಡದಲ್ಲಿ ಮಾತನಾಡಿ ಮತ್ತು ಉತ್ತರ ಕೇಳಿ.",
        },
        mythBuster: {
          title: "ಜನಗಣತಿ ಮಿಥ್ ಬಸ್ಟರ್",
          desc: "4-ಹಂತದ ಜಾಗೃತ ಪರಿಶೀಲನೆ: ಬೆಂಬಲಿತ, ವಿರುದ್ಧ, ದಾರಿ ತಪ್ಪಿಸುವ, ಪರಿಶೀಲಿಸದ.",
        },
        learningHub: {
          title: "ಜನಗಣತಿ ಲರ್ನಿಂಗ್ ಹಬ್",
          desc: "ಇಂಟರಾಕ್ಟಿವ್ ಕಾರ್ಡ್‌ಗಳು, ರಸಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಬ್ಯಾಡ್ಜ್‌ಗಳು.",
        },
        publicUpdates: {
          title: "ಸಾರ್ವಜನಿಕ ಮಾಹಿತಿ ಕೇಂದ್ರ",
          desc: "ಪರಿಶೀಲಿಸಿದ ಡೆಮೊ ಪ್ರಕಟಣೆಗಳು ಮತ್ತು ಕಾಸರಗೋಡು ಪೈಲಟ್ ನವೀಕರಣಗಳು.",
        },
        simplifyTranslate: {
          title: "AI ಸರಳೀಕರಣ & ಅನುವಾದ",
          desc: "ಸಂಕೀರ್ಣ ಸುತ್ತೋಲೆಗಳನ್ನು ಸರಳ ಭಾಷೆಗೆ ಮತ್ತು 3 ಭಾಷೆಗಳಿಗೆ ಅನುವಾದಿಸಿ.",
        },
        accessibility: {
          title: "ಅಕ್ಸೆಸಿಬಿಲಿಟಿ ಸಹಾಯಕ",
          desc: "ಅಕ್ಷರ ಗಾತ್ರ, ಹೈ ಕಾಂಟ್ರಾಸ್ಟ್, ಡಿಸ್ಲೆಕ್ಸಿಯಾ ಫಾಂಟ್ ಮತ್ತು ಓದುವ ಸಹಾಯಕ.",
        },
      },
    },
    common: {
      loading: "ಪ್ರಕ್ರಿಯೆ ನಡೆಯುತ್ತಿದೆ...",
      error: "ದೋಷ ಸಂಭವಿಸಿದೆ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
      sources: "ಮೂಲಗಳು ಮತ್ತು ಉಲ್ಲೇಖಗಳು",
      submit: "ಸಲ್ಲಿಸಿ",
      copy: "ನಕಲಿಸಿ",
      copied: "ನಕಲಿಸಲಾಗಿದೆ!",
      listen: "ಕೇಳಿ",
      stop: "ನಿಲ್ಲಿಸಿ",
      send: "ಕಳುಹಿಸಿ",
      clear: "ಅಳಿಸಿ",
      verifiedSource: "ಪುರಾವೆ ಆಧಾರಿತ",
      insufficientEvidence: "ಸಾಕಷ್ಟು ಪುರಾವೆಯಿಲ್ಲ",
      demoNotice: "ಡೆಮೊ ವಿಷಯ — ಅಧಿಕೃತ ಮಾಹಿತಿಗಾಗಿ censusindia.gov.in ಪರಿಶೀಲಿಸಿ",
      feedbackPrompt: "ಇದು ಸಹಾಯಕವಾಯಿತೇ?",
      thankYou: "ನಿಮ್ಮ ಪ್ರತಿಕ್ರಿಯೆಗೆ ಧನ್ಯವಾದಗಳು!",
      all: "ಎಲ್ಲಾ",
      noResults: "ಯಾವುದೇ ಫಲಿತಾಂಶಗಳು ಕಂಡುಬಂದಿಲ್ಲ.",
    },
    footer: {
      description:
        "ಕಾಸರಗೋಡು, ಕೇರಳದ ಸಮುದಾಯಗಳಿಗಾಗಿ ರೂಪಿಸಲಾದ ಸ್ವತಂತ್ರ ಬಹುಭಾಷಾ ಜನಗಣತಿ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್.",
      quickLinks: "ಮಾಡ್ಯೂಲ್‌ಗಳು",
      safetyTitle: "ಸುರಕ್ಷತೆ ಮತ್ತು ಗೌಪ್ಯತೆ ಮೊದಲು",
      safetyBody:
        "ಕುಟುಂಬ ಜನಗಣತಿ ಉತ್ತರಗಳು, ಆಧಾರ್ ಸಂಖ್ಯೆ ಅಥವಾ OTP ಗಳನ್ನು ಎಂದಿಗೂ ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ.",
      officialPortal: "ಅಧಿಕೃತ ಜನಗಣತಿ ಪೋರ್ಟಲ್",
      copyright: "ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ಪ್ರೋಟೋಟೈಪ್ — ಸ್ವತಂತ್ರ ಶೈಕ್ಷಣಿಕ ಪ್ರದರ್ಶನ",
    },
  },
};

export function pickLocalized<T extends Record<string, unknown>>(
  item: T,
  fieldBase: string,
  lang: LanguageCode
): string {
  const key = `${fieldBase}_${lang}`;
  const fallback = `${fieldBase}_en`;
  return String(item[key] ?? item[fallback] ?? "");
}
