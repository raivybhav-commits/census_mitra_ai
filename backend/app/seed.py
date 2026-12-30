from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import hash_client_identifier, hash_password
from app.models import (
    Announcement,
    AnnouncementVersion,
    AuditLog,
    Document,
    FAQ,
    FeedbackEntry,
    InteractionLog,
    LearningCard,
    MythEntry,
    Quiz,
    QuizAttempt,
    QuizQuestion,
    SystemSetting,
    User,
)
from app.services.rag import index_document

DEMO_USERS = [
    ("admin@censusmitra.demo", "Meera Nair (DEMO Super Admin)", "super_admin", "Admin@2026!"),
    ("content@censusmitra.demo", "Karthik Rao (DEMO Content Admin)", "content_admin", "Content@2026!"),
    ("reviewer@censusmitra.demo", "Fathima K (DEMO Reviewer)", "reviewer", "Review@2026!"),
    ("analyst@censusmitra.demo", "Arjun Menon (DEMO Analyst)", "analyst", "Analyst@2026!"),
]

DEMO_DOCUMENTS = [
    {
        "title": "Census Act, 1948 — Confidentiality & Public Purpose Overview (DEMO Reference)",
        "source_org": "Office of the Registrar General & Census Commissioner, India (Public Summary)",
        "source_url": "https://censusindia.gov.in/census.website/node/325",
        "category": "legal_privacy",
        "language": "en",
        "jurisdiction": "India",
        "version": "1.0",
        "summary": "Overview of confidentiality protections under the Census Act, 1948.",
        "raw_content": (
            "The Census of India is conducted under the Census Act, 1948 and the Census Rules, 1990. "
            "Individual household particulars collected during the census are legally protected and kept strictly confidential.\n\n"
            "Under Section 15 of the Census Act, 1948, individual census records are not open to inspection by the public or "
            "even by courts as evidence in ordinary civil or criminal proceedings. The Office of the Registrar General releases "
            "only aggregate, anonymized statistics to support public planning such as education, healthcare, housing, transport, "
            "and local infrastructure.\n\n"
            "Because personal data is confidential, census awareness platforms like Census Mitra AI must never collect or store "
            "household survey responses, Aadhaar numbers, OTPs, or confidential identifiers."
        ),
    },
    {
        "title": "How to Verify a Census Enumerator & Avoid Scams (DEMO Guide)",
        "source_org": "Census Mitra AI Awareness Desk (DEMO)",
        "source_url": "https://censusindia.gov.in/",
        "category": "safety",
        "language": "en",
        "jurisdiction": "India / Kasaragod Pilot",
        "version": "1.1",
        "summary": "Practical citizen checklist to verify enumerators and protect against OTP or fee scams.",
        "raw_content": (
            "Official census enumerators visit households with authorized identification cards and appointment credentials "
            "issued by designated local authorities such as the district or taluk administration. Citizens have the right to "
            "politely inspect the official ID card before responding to authorized enumeration questions.\n\n"
            "Scam Prevention Notice: Census enumerators never ask citizens to share One-Time Passwords (OTPs), bank account PINs, "
            "CVV numbers, or pay any fee to participate in the census. If anyone calls or texts demanding money or OTP verification "
            "for census updates, do not respond and verify with official district administration channels.\n\n"
            "Always rely on confirmed public notifications at censusindia.gov.in rather than unverified social media forwards."
        ),
    },
    {
        "title": "About the Kasaragod Multilingual Civic Awareness Pilot (DEMO)",
        "source_org": "Census Mitra AI Prototype Team (DEMO)",
        "source_url": "https://censusindia.gov.in/",
        "category": "pilot",
        "language": "en",
        "jurisdiction": "Kasaragod, Kerala",
        "version": "1.0",
        "summary": "Why Kasaragod, Kerala was chosen for this independent trilingual awareness prototype.",
        "raw_content": (
            "Kasaragod district in northern Kerala is well known for its rich linguistic diversity, where Malayalam, Kannada, "
            "Tulu, Beary, and English are spoken across communities. This independent Census Mitra AI prototype focuses on "
            "three primary accessible interface languages: Malayalam, English, and Kannada.\n\n"
            "This prototype provides civic awareness, myth checking, plain-language document simplification, voice-friendly Q&A, "
            "and learning tools. It is NOT an official Government of India or Census of India service unless formally authorized.\n\n"
            "All pilot announcements and sample entries marked DEMO are illustrative placeholders created for software testing and demonstration."
        ),
    },
    {
        "title": "Why Census Data Matters for Community Development (DEMO Reference)",
        "source_org": "Public Census Awareness Primer (DEMO)",
        "source_url": "https://censusindia.gov.in/",
        "category": "basics",
        "language": "en",
        "jurisdiction": "India",
        "version": "1.0",
        "summary": "How anonymized aggregate census figures inform schools, healthcare, roads, and language policy.",
        "raw_content": (
            "A population census is a comprehensive statistical snapshot of a country's people, housing, amenities, literacy, "
            "migration, and linguistic composition. Aggregate census tables help planners estimate demand for primary schools, "
            "public health centres, drinking water networks, roads, public transport, and disaster preparedness.\n\n"
            "Census data is NOT used for routine income tax collection or arbitrarily cancelling welfare cards. Published reports "
            "contain grouped counts at village, town, district, state, and national levels rather than individual household profiles."
        ),
    },
    {
        "title": "Official Channels & Caution on Unverified Census Schedules (DEMO)",
        "source_org": "Census Mitra Verification Desk (DEMO)",
        "source_url": "https://censusindia.gov.in/",
        "category": "schedules",
        "language": "en",
        "jurisdiction": "India",
        "version": "1.0",
        "summary": "Guidance on checking official census dates and avoiding fabricated viral timelines.",
        "raw_content": (
            "Exact dates for houselisting, population enumeration, self-enumeration portals, and phase-wise field schedules "
            "are determined and formally notified only by the Government of India and the Office of the Registrar General & "
            "Census Commissioner, India.\n\n"
            "Viral messages claiming unannounced deadlines, automatic penalties via WhatsApp, or mandatory app downloads "
            "from unofficial links should be treated as unverified until confirmed on censusindia.gov.in or official "
            "district collectorate press releases."
        ),
    },
    {
        "title": "Accessibility & Inclusive Participation in Census Awareness (DEMO)",
        "source_org": "Census Mitra Accessibility Desk (DEMO)",
        "source_url": "https://censusindia.gov.in/",
        "category": "accessibility",
        "language": "en",
        "jurisdiction": "Kasaragod, Kerala",
        "version": "1.0",
        "summary": "Supporting senior citizens, persons with disabilities, and multilingual readers.",
        "raw_content": (
            "Inclusive civic awareness ensures senior citizens, persons with disabilities, low-literacy households, and "
            "regional language speakers can easily understand public processes. Features such as larger readable text, "
            "high contrast themes, dyslexia-friendly fonts, voice read-aloud, and plain-language summaries lower barriers "
            "to accurate public information.\n\n"
            "For accessibility accommodations during official field operations, citizens should consult official circulars "
            "and local district administration guidance."
        ),
    },
    {
        "title": "Census 2027 Digital Framework & Self-Enumeration Guide (Public Reference)",
        "source_org": "Census of India 2027 Public Reference",
        "source_url": "https://censusindia.gov.in/",
        "category": "digital_census",
        "language": "en",
        "jurisdiction": "India",
        "version": "1.0",
        "summary": "Overview of digital enumeration, mobile apps, CMMS portal, and 11-digit Self-Enumeration ID (SE ID).",
        "raw_content": (
            "Census of India 2027 is designed as a digital census exercise using dedicated mobile applications for field "
            "enumerators and a web portal for citizen self-enumeration, tracked through the Census Management & Monitoring "
            "System (CMMS) at cmms.censusindia.gov.in.\n\n"
            "Self-Enumeration Option: Citizens may complete self-enumeration online via the official portal (se.census.gov.in) "
            "during the officially notified window prior to field visits. Upon submission, an 11-digit Self-Enumeration ID (SE ID) "
            "is generated, which can be shared with the visiting enumerator for verification and matching.\n\n"
            "Two Phases: Phase I is the Houselisting and Housing Census (HLO), focusing on building structures, housing conditions, "
            "household amenities, and assets. Phase II is Population Enumeration (PE), covering individual demographic details."
        ),
    },
    {
        "title": "Phase I: Houselisting & Housing Census (HLO) 33-Item Schedule Overview",
        "source_org": "Census of India 2027 Public Reference",
        "source_url": "https://censusindia.gov.in/",
        "category": "houselisting",
        "language": "en",
        "jurisdiction": "India",
        "version": "1.0",
        "summary": "Summary of the 33 Houselisting & Housing Census items: building, materials, amenities, and assets.",
        "raw_content": (
            "The Phase I Houselisting and Housing Census (HLO) schedule covers 33 structured items across building identification, "
            "housing materials, household demographics, water/sanitation/power amenities, and asset ownership.\n\n"
            "1. Building & House Identification: Building number (municipal/local/census) and Census house number.\n"
            "2. Construction Materials & Usage: Predominant material of floor, wall, and roof; house use (residence, shop, office, vacant) and condition.\n"
            "3. Basic Household Info: Household number, normal residents count, name and sex of head of household, SC/ST/Other status, ownership status, exclusive dwelling rooms, and married couples.\n"
            "4. Amenities: Main source & availability of drinking water, main source of lighting, latrine access & type, wastewater outlet, bathing facility, kitchen, LPG/PNG connection, and main cooking fuel.\n"
            "5. Assets & Communication: Radio/transistor, television, internet access, laptop/computer, telephone/mobile/smartphone, bicycle, scooter/motorcycle/moped, car/jeep/van, main cereal consumed, and contact mobile number for census communication."
        ),
    },
]

DEMO_FAQS = [
    {
        "category": "privacy",
        "question_en": "Is my household's personal census information kept confidential?",
        "answer_en": "Yes. Under Section 15 of the Census Act, 1948, individual responses are legally confidential and cannot be inspected by the public or used as ordinary court evidence. Only combined aggregate statistics are published.",
        "question_ml": "എന്റെ കുടുംബത്തിലെ വ്യക്തിഗത സെൻസസ് വിവരങ്ങൾ രഹസ്യമായി സൂക്ഷിക്കുമോ?",
        "answer_ml": "അതെ. 1948-ലെ സെൻസസ് നിയമത്തിലെ സെക്ഷൻ 15 പ്രകാരം വ്യക്തിഗത വിവരങ്ങൾ പൂർണ്ണമായും രഹസ്യമാണ്. പൊതുജനങ്ങൾക്ക് ഇവ കാണാനോ സാധാരണ കോടതി കേസുകളിൽ തെളിവായി ഉപയോഗിക്കാനോ കഴിയില്ല.",
        "question_kn": "ನನ್ನ ಕುಟುಂಬದ ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ಮಾಹಿತಿಯನ್ನು ಗೌಪ್ಯವಾಗಿಡಲಾಗುತ್ತದೆಯೇ?",
        "answer_kn": "ಹೌದು. 1948 ರ ಜನಗಣತಿ ಕಾಯ್ದೆಯ ಸೆಕ್ಷನ್ 15 ರ ಪ್ರಕಾರ ವೈಯಕ್ತಿಕ ಉತ್ತರಗಳು ಸಂಪೂರ್ಣವಾಗಿ ಗೌಪ್ಯವಾಗಿರುತ್ತವೆ. ಕೇವಲ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳನ್ನು ಮಾತ್ರ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ.",
        "source_title": "Census Act, 1948 — Confidentiality Overview (DEMO Reference)",
        "source_url": "https://censusindia.gov.in/census.website/node/325",
    },
    {
        "category": "safety",
        "question_en": "Will a census enumerator ever ask for an OTP, bank PIN, or fee?",
        "answer_en": "No. Official census awareness guidance clearly warns that enumerators never request OTPs, bank account PINs, or payment. Report suspicious calls to official local authorities.",
        "question_ml": "സെൻസസ് എന്യൂമറേറ്റർമാർ OTP, ബാങ്ക് പിൻ, അല്ലെങ്കിൽ പണം ചോദിക്കുമോ?",
        "answer_ml": "ഇല്ല. സെൻസസ് ഉദ്യോഗസ്ഥർ ഒരിക്കലും OTP, ബാങ്ക് പിൻ, അല്ലെങ്കിൽ ഫീസ് ആവശ്യപ്പെടില്ല. സംശയാസ്പദമായ കോളുകൾ ഔദ്യോഗിക അധികൃതരെ അറിയിക്കുക.",
        "question_kn": "ಜನಗಣತಿ ಗಣತಿದಾರರು OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಶುಲ್ಕವನ್ನು ಕೇಳುತ್ತಾರೆಯೇ?",
        "answer_kn": "ಇಲ್ಲ. ಜನಗಣತಿ ಅಧಿಕಾರಿಗಳು ಎಂದಿಗೂ OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಹಣವನ್ನು ಕೇಳುವುದಿಲ್ಲ. ಅನುಮಾನಾಸ್ಪದ ಕರೆಗಳನ್ನು ಅಧಿಕೃತ ಅಧಿಕಾರಿಗಳಿಗೆ ತಿಳಿಸಿ.",
        "source_title": "How to Verify a Census Enumerator (DEMO Guide)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "verification",
        "question_en": "How can I verify that someone visiting my home is an authorized enumerator?",
        "answer_en": "Politely ask to see their official appointment identity card issued by local/district census authorities. When unsure, verify with your local taluk or district administration office.",
        "question_ml": "വീട്ടിൽ വരുന്നയാൾ അംഗീകൃത എന്യൂമറേറ്ററാണോ എന്ന് എങ്ങനെ ഉറപ്പാക്കാം?",
        "answer_ml": "ജില്ലാ/താലൂക്ക് അധികൃതർ നൽകിയ ഔദ്യോഗിക തിരിച്ചറിയൽ കാർഡ് മാന്യമായി ചോദിച്ചു പരിശോധിക്കുക. സംശയമുണ്ടെങ്കിൽ താലൂക്ക് ഓഫീസിൽ സ്ഥിരീകരിക്കുക.",
        "question_kn": "ಮನೆಗೆ ಬರುವವರು ಅಧಿಕೃತ ಗಣತಿದಾರರು ಎಂದು ಹೇಗೆ ಪರಿಶೀಲಿಸುವುದು?",
        "answer_kn": "ಸ್ಥಳೀಯ/ಜಿಲ್ಲಾ ಅಧಿಕಾರಿಗಳು ನೀಡಿದ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿಯನ್ನು ತೋರಿಸಲು ಕೇಳಿ. ಸಂದೇಹವಿದ್ದರೆ ತಾಲೂಕು ಅಥವಾ ಜಿಲ್ಲಾ ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "source_title": "How to Verify a Census Enumerator (DEMO Guide)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "pilot",
        "question_en": "Is Census Mitra AI an official Government of India website?",
        "answer_en": "No. Census Mitra AI is an independent multilingual civic-awareness prototype piloted for Kasaragod, Kerala. It does not collect census responses, Aadhaar, or OTPs.",
        "question_ml": "സെൻസസ് മിത്ര AI ഒരു ഔദ്യോഗിക സർക്കാർ വെബ്സൈറ്റാണോ?",
        "answer_ml": "അല്ല. ഇത് കാസർകോട് ജില്ലയെ കേന്ദ്രീകരിച്ച് നിർമ്മിച്ച ഒരു സ്വതന്ത്ര ബഹുഭാഷാ ബോധവൽക്കരണ പ്രോട്ടോടൈപ്പാണ്. ഇത് ആധാറോ OTP-യോ കുടുംബ വിവരങ്ങളോ ശേഖരിക്കുന്നില്ല.",
        "question_kn": "ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ಭಾರತ ಸರ್ಕಾರದ ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್ ಆಗಿದೆಯೇ?",
        "answer_kn": "ಇಲ್ಲ. ಇದು ಕಾಸರಗೋಡು ಜಿಲ್ಲೆಗಾಗಿ ರೂಪಿಸಲಾದ ಸ್ವತಂತ್ರ ಬಹುಭಾಷಾ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್ ಆಗಿದೆ. ಇದು ಜನಗಣತಿ ಮಾಹಿತಿ, ಆಧಾರ್ ಅಥವಾ OTP ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ.",
        "source_title": "About the Kasaragod Pilot (DEMO)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "basics",
        "question_en": "Can I submit my household census form on Census Mitra AI?",
        "answer_en": "No. For your privacy and safety, Census Mitra AI blocks sensitive data and never collects household census forms. Always use official government portals when notified.",
        "question_ml": "എന്റെ കുടുംബ സെൻസസ് ഫോം സെൻസസ് മിത്ര AI-ൽ സമർപ്പിക്കാൻ കഴിയുമോ?",
        "answer_ml": "കഴിയില്ല. നിങ്ങളുടെ സുരക്ഷയ്ക്കായി ഈ ആപ്പ് വ്യക്തിഗത വിവരങ്ങളോ ഫോമുകളോ ശേഖരിക്കുന്നില്ല. ഔദ്യോഗിക സർക്കാർ അറിയിപ്പുകൾ വന്നാൽ മാത്രം ഔദ്യോഗിക പോർട്ടൽ ഉപയോഗിക്കുക.",
        "question_kn": "ನನ್ನ ಕುಟುಂಬದ ಜನಗಣತಿ ಫಾರ್ಮ್ ಅನ್ನು ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ನಲ್ಲಿ ಸಲ್ಲಿಸಬಹುದೇ?",
        "answer_kn": "ಇಲ್ಲ. ನಿಮ್ಮ ಸುರಕ್ಷತೆಗಾಗಿ ಈ ಪ್ರೋಟೋಟೈಪ್ ಯಾವುದೇ ವೈಯಕ್ತಿಕ ಫಾರ್ಮ್‌ಗಳನ್ನು ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ. ಅಧಿಕೃತ ಸರ್ಕಾರಿ ಪೋರ್ಟಲ್‌ಗಳನ್ನು ಮಾತ್ರ ಬಳಸಿ.",
        "source_title": "Census Act, 1948 — Confidentiality Overview (DEMO Reference)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "basics",
        "question_en": "Why is census information useful for Kasaragod and Kerala?",
        "answer_en": "Aggregate census trends guide planning for schools, hospitals, drinking water, housing, roads, transport, and support for multilingual communities across districts.",
        "question_ml": "കാസർകോടിനും കേരളത്തിനും സെൻസസ് വിവരങ്ങൾ എങ്ങനെ സഹായകരമാണ്?",
        "answer_ml": "സ്കൂളുകൾ, ആശുപത്രികൾ, കുടിവെള്ളം, റോഡുകൾ, പാർപ്പിടം, ബഹുഭാഷാ സൗകര്യങ്ങൾ എന്നിവയുടെ ആസൂത്രണത്തിന് മൊത്തത്തിലുള്ള സെൻസസ് കണക്കുകൾ സഹായിക്കുന്നു.",
        "question_kn": "ಕಾಸರಗೋಡು ಮತ್ತು ಕೇರಳಕ್ಕೆ ಜನಗಣತಿ ಮಾಹಿತಿ ಹೇಗೆ ಉಪಯುಕ್ತವಾಗಿದೆ?",
        "answer_kn": "ಶಾಲೆಗಳು, ಆಸ್ಪತ್ರೆಗಳು, ಕುಡಿಯುವ ನೀರು, ರಸ್ತೆಗಳು, ವಸತಿ ಮತ್ತು ಬಹುಭಾಷಾ ಸೇವೆಗಳ ಯೋಜನೆಗೆ ಒಟ್ಟು ಜನಗಣತಿ ಅಂಕಿಅಂಶಗಳು ನೆರವಾಗುತ್ತವೆ.",
        "source_title": "Why Census Data Matters (DEMO Reference)",
        "source_url": "https://censusindia.gov.in/",
    },
]

DEMO_ANNOUNCEMENTS = [
    {
        "slug": "kasaragod-trilingual-awareness-pilot-demo",
        "category": "pilot_update",
        "priority": "high",
        "status": "published",
        "title_en": "DEMO: Kasaragod Trilingual Awareness Prototype Launched",
        "summary_en": "Explore Malayalam, English, and Kannada census awareness tools, myth checks, and voice Q&A in this independent pilot demo.",
        "body_en": "This DEMO notice introduces the Census Mitra AI pilot interface tailored for Kasaragod, Kerala. Residents and students can test seven awareness modules across Malayalam, English, and Kannada. Please note: no live household data, Aadhaar numbers, or OTPs are collected.",
        "title_ml": "ഡെമോ: കാസർകോട് ത്രിഭാഷാ ബോധവൽക്കരണ പ്രോട്ടോടൈപ്പ് ആരംഭിച്ചു",
        "summary_ml": "മലയാളം, ഇംഗ്ലീഷ്, കന്നഡ ഭാഷകളിൽ സെൻസസ് ബോധവൽക്കരണ ഉപകരണങ്ങൾ ഈ സ്വതന്ത്ര പൈലറ്റ് ഡെമോയിൽ പരീക്ഷിക്കാം.",
        "body_ml": "കാസർകോട് ജില്ലയ്ക്കായി രൂപകൽപ്പന ചെയ്ത സെൻസസ് മിത്ര AI പ്രോട്ടോടൈപ്പിന്റെ ഡെമോ അറിയിപ്പാണിത്. ഏഴ് മൊഡ്യൂളുകളും മൂന്ന് ഭാഷകളിലും പരിശോധിക്കാം. ആധാറോ OTP-യോ കുടുംബ വിവരങ്ങളോ ശേഖരിക്കുന്നില്ല.",
        "title_kn": "ಡೆಮೊ: ಕಾಸರಗೋಡು ತ್ರಿಭಾಷಾ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್ ಆರಂಭ",
        "summary_kn": "ಮಲಯಾಳಂ, ಇಂಗ್ಲಿಷ್ ಮತ್ತು ಕನ್ನಡದಲ್ಲಿ ಜನಗಣತಿ ಜಾಗೃತಿ ಸಾಧನಗಳನ್ನು ಈ ಸ್ವತಂತ್ರ ಡೆಮೊದಲ್ಲಿ ಪರೀಕ್ಷಿಸಿ.",
        "body_kn": "ಕಾಸರಗೋಡು ಜಿಲ್ಲೆಗಾಗಿ ವಿನ್ಯಾಸಗೊಳಿಸಲಾದ ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ಪ್ರೋಟೋಟೈಪ್‌ನ ಡೆಮೊ ಪ್ರಕಟಣೆ ಇದಾಗಿದೆ. ಇದು ಆಧಾರ್, OTP ಅಥವಾ ಕುಟುಂಬ ಮಾಹಿತಿಯನ್ನು ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ.",
    },
    {
        "slug": "otp-scam-prevention-advisory-demo",
        "category": "safety_advisory",
        "priority": "high",
        "status": "published",
        "title_en": "DEMO Safety Advisory: Never Share OTPs or Pay Fees for Census",
        "summary_en": "A reminder to verify callers and never share OTPs, bank PINs, or payments in response to unofficial census messages.",
        "body_en": "Citizens are reminded not to trust unsolicited phone calls, WhatsApp links, or SMS messages claiming immediate census penalties or demanding OTP codes. Official enumerators carry authorized ID cards and never request banking credentials. Always confirm updates on censusindia.gov.in.",
        "title_ml": "ഡെമോ സുരക്ഷാ അറിയിപ്പ്: സെൻസസിനായി OTP-യോ പണമോ നൽകരുത്",
        "summary_ml": "അനൗദ്യോഗിക സന്ദേശങ്ങൾക്ക് OTP-യോ ബാങ്ക് പിൻ നമ്പറോ പണമോ നൽകരുതെന്ന ഓർമ്മപ്പെടുത്തൽ.",
        "body_ml": "OTP ആവശ്യപ്പെടുന്നതോ ഉടൻ പിഴ അടയ്ക്കാൻ പറയുന്നതോ ആയ ഫോൺ കോളുകളോ സന്ദേശങ്ങളോ വിശ്വസിക്കരുത്. ഔദ്യോഗിക വിവരങ്ങൾ censusindia.gov.in-ൽ സ്ഥിരീകരിക്കുക.",
        "title_kn": "ಡೆಮೊ ಸುರಕ್ಷತಾ ಸೂಚನೆ: ಜನಗಣತಿಗಾಗಿ OTP ಅಥವಾ ಹಣ ನೀಡಬೇಡಿ",
        "summary_kn": "ಅನಧಿಕೃತ ಸಂದೇಶಗಳಿಗೆ OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಹಣವನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ ಎಂಬ ಜ್ಞಾಪನೆ.",
        "body_kn": "OTP ಕೇಳುವ ಅಥವಾ ದಂಡದ ಬೆದರಿಕೆ ಹಾಕುವ ಫೋನ್ ಕರೆಗಳು ಹಾಗೂ ಸಂದೇಶಗಳನ್ನು ನಂಬಬೇಡಿ. ಅಧಿಕೃತ ಮಾಹಿತಿಗಾಗಿ censusindia.gov.in ಪರಿಶೀಲಿಸಿ.",
    },
    {
        "slug": "accessibility-tools-update-demo",
        "category": "accessibility",
        "priority": "normal",
        "status": "published",
        "title_en": "DEMO Update: New High-Contrast & Dyslexia-Friendly Reading Modes",
        "summary_en": "Senior citizens and diverse learners can now customize font size, contrast, line spacing, and read-aloud helpers site-wide.",
        "body_en": "Visit the Accessibility Assistant page to adjust text size, toggle high contrast, switch to a dyslexia-friendly font style, reduce motion, or enable simplified reading mode. Settings persist locally in your browser without tracking.",
        "title_ml": "ഡെമോ അപ്ഡേറ്റ്: ഉയർന്ന കോൺട്രാസ്റ്റും എളുപ്പത്തിൽ വായിക്കാവുന്ന ഫോണ്ടുകളും",
        "summary_ml": "അക്ഷരവലിപ്പം, കോൺട്രാസ്റ്റ്, വരികൾ തമ്മിലുള്ള അകലം, വോയ്‌സ് റീഡിംഗ് എന്നിവ ഇനി ക്രമീകരിക്കാം.",
        "body_ml": "ആക്‌സസിബിലിറ്റി അസിസ്റ്റന്റ് പേജിൽ പോയി നിങ്ങൾക്ക് സൗകര്യപ്രദമായ വായനാ ക്രമീകരണങ്ങൾ തിരഞ്ഞെടുക്കാം. ഇവ വ്യക്തിഗത വിവരങ്ങൾ ശേഖരിക്കാതെ ബ്രൗസറിൽ മാത്രമായി സൂക്ഷിക്കും.",
        "title_kn": "ಡೆಮೊ ನವೀಕರಣ: ಹೈ-ಕಾಂಟ್ರಾಸ್ಟ್ ಮತ್ತು ಸುಲಭ ಓದುವ ಮೋಡ್‌ಗಳು",
        "summary_kn": "ಅಕ್ಷರದ ಗಾತ್ರ, ಕಾಂಟ್ರಾಸ್ಟ್ ಮತ್ತು ಧ್ವನಿ ಓದುವ ಸಹಾಯಕವನ್ನು ಈಗ ಸುಲಭವಾಗಿ ಹೊಂದಿಸಬಹುದು.",
        "body_kn": "ಅಕ್ಸೆಸಿಬಿಲಿಟಿ ಅಸಿಸ್ಟೆಂಟ್ ಪುಟದಲ್ಲಿ ನಿಮ್ಮ ಓದುವ ಆದ್ಯತೆಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡಿ. ಯಾವುದೇ ವೈಯಕ್ತಿಕ ಟ್ರ್ಯಾಕಿಂಗ್ ಇಲ್ಲದೆ ಸೆಟ್ಟಿಂಗ್‌ಗಳು ನಿಮ್ಮ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಉಳಿಯುತ್ತವೆ.",
    },
    {
        "slug": "verify-official-schedule-notice-demo",
        "category": "verification",
        "priority": "info",
        "status": "pending_review",
        "title_en": "DEMO Draft: How to Check Official Enumeration Schedules Safely",
        "summary_en": "Pending reviewer approval: guidance explaining why citizens should wait for formal Gazette or censusindia.gov.in notices.",
        "body_en": "This draft awaits reviewer approval before appearing publicly. It explains that unverified viral dates should not be treated as official schedules.",
        "title_ml": "ഡെമോ ഡ്രാഫ്റ്റ്: ഔദ്യോഗിക സെൻസസ് സമയക്രമം എങ്ങനെ പരിശോധിക്കാം",
        "summary_ml": "റിവ്യൂവർ അംഗീകാരത്തിനായി കാത്തിരിക്കുന്ന കരട് അറിയിപ്പ്.",
        "body_ml": "പൊതുവായി പ്രസിദ്ധീകരിക്കുന്നതിന് മുമ്പ് റിവ്യൂവർ അംഗീകാരം ആവശ്യമുള്ള കരട് കുറിപ്പ്.",
        "title_kn": "ಡೆಮೊ ಕರಡು: ಅಧಿಕೃತ ಜನಗಣತಿ ವೇಳಾಪಟ್ಟಿಯನ್ನು ಪರಿಶೀಲಿಸುವುದು ಹೇಗೆ",
        "summary_kn": "ಪರಿಶೀಲಕರ ಅನುಮೋದನೆಗಾಗಿ ಕಾಯುತ್ತಿರುವ ಕರಡು ಪ್ರಕಟಣೆ.",
        "body_kn": "ಸಾರ್ವಜನಿಕವಾಗಿ ಪ್ರಕಟಿಸುವ ಮೊದಲು ಪರಿಶೀಲಕರ ಅನುಮೋದನೆಗೆ ಕಳುಹಿಸಲಾದ ಕರಡು.",
    },
]

DEMO_MYTHS = [
    {
        "category": "legal_privacy",
        "verdict": "supported",
        "claim_en": "Individual census answers are legally confidential under the Census Act, 1948.",
        "explanation_en": "Yes. Section 15 of the Census Act, 1948 protects individual household entries from public inspection and ordinary court evidence. Only aggregate statistics are published.",
        "claim_ml": "1948-ലെ സെൻസസ് നിയമപ്രകാരം വ്യക്തിഗത സെൻസസ് ഉത്തരങ്ങൾ നിയമപരമായി രഹസ്യമാണ്.",
        "explanation_ml": "അതെ. സെൻസസ് നിയമം സെക്ഷൻ 15 പ്രകാരം വ്യക്തിഗത വിവരങ്ങൾ പൊതുജനങ്ങൾക്കോ സാധാരണ കോടതി തെളിവുകൾക്കോ തുറന്നുകൊടുക്കില്ല.",
        "claim_kn": "1948 ರ ಜನಗಣತಿ ಕಾಯ್ದೆಯ ಪ್ರಕಾರ ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ಉತ್ತರಗಳು ಕಾನೂನುಬದ್ಧವಾಗಿ ಗೌಪ್ಯವಾಗಿರುತ್ತವೆ.",
        "explanation_kn": "ಹೌದು. ಜನಗಣತಿ ಕಾಯ್ದೆ ಸೆಕ್ಷನ್ 15 ರ ಪ್ರಕಾರ ವೈಯಕ್ತಿಕ ಮಾಹಿತಿಯನ್ನು ಸಾರ್ವಜನಿಕ ಪರಿಶೀಲನೆಗೆ ನೀಡಲಾಗುವುದಿಲ್ಲ.",
        "evidence_summary": "Supported by Section 15 confidentiality summary in approved reference corpus.",
        "source_title": "Census Act, 1948 — Confidentiality Overview (DEMO Reference)",
        "source_url": "https://censusindia.gov.in/census.website/node/325",
    },
    {
        "category": "safety",
        "verdict": "contradicted",
        "claim_en": "Citizens must share their bank OTP with callers claiming to update census records.",
        "explanation_en": "False. Census enumerators never ask for OTPs, banking PINs, or payments. Any such call or message should be treated as a scam.",
        "claim_ml": "സെൻസസ് വിവരങ്ങൾ പുതുക്കാൻ വിളിക്കുന്നവർക്ക് ബാങ്ക് OTP നൽകണം.",
        "explanation_ml": "തെറ്റായ അവകാശവാദം. സെൻസസ് ഉദ്യോഗസ്ഥർ ഒരിക്കലും OTP-യോ ബാങ്ക് പിൻ നമ്പറോ പണമോ ചോദിക്കില്ല.",
        "claim_kn": "ಜನಗಣತಿ ದಾಖಲೆ ನವೀಕರಿಸಲು ಕರೆ ಮಾಡುವವರಿಗೆ ಬ್ಯಾಂಕ್ OTP ನೀಡಬೇಕು.",
        "explanation_kn": "ತಪ್ಪು ಮಾಹಿತಿ. ಜನಗಣತಿ ಅಧಿಕಾರಿಗಳು ಎಂದಿಗೂ OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಹಣವನ್ನು ಕೇಳುವುದಿಲ್ಲ.",
        "evidence_summary": "Directly contradicted by approved anti-fraud and enumerator verification guidance.",
        "source_title": "How to Verify a Census Enumerator (DEMO Guide)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "safety",
        "verdict": "contradicted",
        "claim_en": "Households have to pay a registration fee to the census enumerator during a home visit.",
        "explanation_en": "False. Participating in the official census does not involve paying cash or online fees to visiting enumerators.",
        "claim_ml": "വീട് സന്ദർശിക്കുന്ന സെൻസസ് ഉദ്യോഗസ്ഥന് രജിസ്ട്രേഷൻ ഫീസ് നൽകണം.",
        "explanation_ml": "തെറ്റ്. ഔദ്യോഗിക സെൻസസ് കണക്കെടുപ്പിൽ പങ്കെടുക്കാൻ ഉദ്യോഗസ്ഥർക്ക് പണം നൽകേണ്ടതില്ല.",
        "claim_kn": "ಮನೆಗೆ ಭೇಟಿ ನೀಡುವ ಗಣತಿದಾರರಿಗೆ ನೋಂದಣಿ ಶುಲ್ಕ ಪಾವತಿಸಬೇಕು.",
        "explanation_kn": "ತಪ್ಪು. ಅಧಿಕೃತ ಜನಗಣತಿಯಲ್ಲಿ ಭಾಗವಹಿಸಲು ಯಾವುದೇ ಶುಲ್ಕ ನೀಡಬೇಕಾಗಿಲ್ಲ.",
        "evidence_summary": "Contradicted by official public census awareness guidelines.",
        "source_title": "How to Verify a Census Enumerator (DEMO Guide)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "privacy",
        "verdict": "misleading",
        "claim_en": "Census answers are published online with your family's name for everyone to view.",
        "explanation_en": "Misleading / context missing. Census reports are published publicly, but ONLY as anonymized aggregate statistics (counts and percentages by area), never as named individual household profiles.",
        "claim_ml": "സെൻസസ് ഉത്തരങ്ങൾ നിങ്ങളുടെ കുടുംബപ്പേരോടെ എല്ലാവർക്കും കാണാവുന്ന വിധത്തിൽ ഓൺലൈനിൽ പ്രസിദ്ധീകരിക്കും.",
        "explanation_ml": "തെറ്റിദ്ധരിപ്പിക്കുന്നത്. സെൻസസ് റിപ്പോർട്ടുകൾ പൊതുവായി പ്രസിദ്ധീകരിക്കാറുണ്ടെങ്കിലും അവ വ്യക്തിഗത പേരുകളില്ലാത്ത മൊത്തം സ്ഥിതിവിവരക്കണക്കുകൾ മാത്രമാണ്.",
        "claim_kn": "ಜನಗಣತಿ ಉತ್ತರಗಳನ್ನು ನಿಮ್ಮ ಕುಟುಂಬದ ಹೆಸರಿನೊಂದಿಗೆ ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ಎಲ್ಲರಿಗೂ ಕಾಣುವಂತೆ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ.",
        "explanation_kn": "ದಾರಿ ತಪ್ಪಿಸುವ ಹೇಳಿಕೆ. ಜನಗಣತಿ ವರದಿಗಳನ್ನು ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ, ಆದರೆ ಅವು ಕೇವಲ ಅನಾಮಧೇಯ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳು ಮಾತ್ರ.",
        "evidence_summary": "Omits the key distinction between public aggregate tables and confidential individual records.",
        "source_title": "Census Act, 1948 — Confidentiality Overview (DEMO Reference)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "welfare",
        "verdict": "misleading",
        "claim_en": "Your household census answers are immediately used to calculate income tax.",
        "explanation_en": "Misleading / context missing. Individual census records are confidential and are used for statistical planning of schools, roads, and services — not as routine tax filings.",
        "claim_ml": "ആദായനികുതി കണക്കാക്കാൻ നിങ്ങളുടെ സെൻസസ് ഉത്തരങ്ങൾ ഉടൻ ഉപയോഗിക്കും.",
        "explanation_ml": "തെറ്റിദ്ധരിപ്പിക്കുന്നത് / സന്ദർഭം അപൂർണ്ണം. വ്യക്തിഗത സെൻസസ് രേഖകൾ രഹസ്യമാണ്; നികുതി കണക്കാക്കാനല്ല പൊതുവികസന ആസൂത്രണത്തിനാണ് അവ ഉപയോഗിക്കുന്നത്.",
        "claim_kn": "ಆದಾಯ ತೆರಿಗೆ ಲೆಕ್ಕಾಚಾರ ಮಾಡಲು ನಿಮ್ಮ ಜನಗಣತಿ ಉತ್ತರಗಳನ್ನು ತಕ್ಷಣ ಬಳಸಲಾಗುತ್ತದೆ.",
        "explanation_kn": "ದಾರಿ ತಪ್ಪಿಸುವ ಹೇಳಿಕೆ. ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ದಾಖಲೆಗಳು ಗೌಪ್ಯವಾಗಿರುತ್ತವೆ ಮತ್ತು ಅವುಗಳನ್ನು ಸಾರ್ವಜನಿಕ ಯೋಜನೆಗಳಿಗಾಗಿ ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ.",
        "evidence_summary": "Missing statutory purpose and confidentiality context.",
        "source_title": "Why Census Data Matters (DEMO Reference)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "schedules",
        "verdict": "unverified",
        "claim_en": "A viral message says census enumeration starts in Kasaragod next Monday with instant WhatsApp fines.",
        "explanation_en": "Unverified. No such date or WhatsApp penalty exists in approved official references here. Always check censusindia.gov.in or official district collectorate releases.",
        "claim_ml": "അടുത്ത തിങ്കളാഴ്ച കാസർകോട് സെൻസസ് തുടങ്ങുമെന്നും വാട്സാപ്പ് വഴി പിഴയീടാക്കുമെന്നും പ്രചരിക്കുന്ന സന്ദേശം.",
        "explanation_ml": "സ്ഥിരീകരിച്ചിട്ടില്ല. അംഗീകൃത രേഖകളിൽ ഇത്തരം തീയതിയോ വാട്സാപ്പ് പിഴയോ ഇല്ല. ഔദ്യോഗിക സൈറ്റ് പരിശോധിക്കുക.",
        "claim_kn": "ಮುಂದಿನ ಸೋಮವಾರ ಕಾಸರಗೋಡಿನಲ್ಲಿ ಜನಗಣತಿ ಆರಂಭವಾಗಲಿದ್ದು ವಾಟ್ಸಾಪ್ ದಂಡ ವಿಧಿಸಲಾಗುತ್ತದೆ ಎಂಬ ಸಂದೇಶ.",
        "explanation_kn": "ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ. ಅನುಮೋದಿತ ದಾಖಲೆಗಳಲ್ಲಿ ಅಂತಹ ಯಾವುದೇ ದಿನಾಂಕ ಅಥವಾ ದಂಡದ ಉಲ್ಲೇಖವಿಲ್ಲ.",
        "evidence_summary": "No approved Gazette notification or official district release confirms this viral claim.",
        "source_title": "Official Channels & Caution on Unverified Schedules (DEMO)",
        "source_url": "https://censusindia.gov.in/",
    },
    {
        "category": "verification",
        "verdict": "supported",
        "claim_en": "Citizens can ask to see an enumerator's official ID card during a census visit.",
        "explanation_en": "Supported. Verifying an authorized appointment ID card is a recommended civic safety practice before participating in any official household survey.",
        "claim_ml": "സെൻസസ് സന്ദർശന വേളയിൽ എന്യൂമറേറ്ററുടെ ഔദ്യോഗിക തിരിച്ചറിയൽ കാർഡ് കാണാൻ പൗരന്മാർക്ക് അവകാശമുണ്ട്.",
        "explanation_ml": "പിന്തുണയ്ക്കുന്ന വസ്തുത. സുരക്ഷിതമായ പങ്കാളിത്തത്തിന് ഉദ്യോഗസ്ഥരുടെ തിരിച്ചറിയൽ കാർഡ് പരിശോധിക്കുന്നത് നല്ല രീതിയാണ്.",
        "claim_kn": "ಜನಗಣತಿ ಭೇಟಿಯ ಸಮಯದಲ್ಲಿ ಗಣತಿದಾರರ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿಯನ್ನು ನೋಡಲು ನಾಗರಿಕರು ಕೇಳಬಹುದು.",
        "explanation_kn": "ಬೆಂಬಲಿತ ಮಾಹಿತಿ. ಸುರಕ್ಷತೆಗಾಗಿ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿಯನ್ನು ಪರಿಶೀಲಿಸುವುದು ಉತ್ತಮ ಅಭ್ಯಾಸ.",
        "evidence_summary": "Aligned with enumerator verification safety guide.",
        "source_title": "How to Verify a Census Enumerator (DEMO Guide)",
        "source_url": "https://censusindia.gov.in/",
    },
]

DEMO_CARDS = [
    ("basics", "beginner", "book-open", "#2878E5",
     "What is a Population Census?",
     "A census is an official, periodic statistical count of people, housing, literacy, amenities, and languages to guide public planning.",
     "ജനസംഖ്യാ സെൻസസ് എന്നാൽ എന്താണ്?",
     "പൊതു ആസൂത്രണത്തിനായി ജനങ്ങൾ, പാർപ്പിടം, സാക്ഷരത, സൗകര്യങ്ങൾ, ഭാഷകൾ എന്നിവയുടെ ഔദ്യോഗിക സ്ഥിതിവിവരക്കണക്കെടുപ്പാണ് സെൻസസ്.",
     "ಜನಗಣತಿ ಎಂದರೇನು?",
     "ಸಾರ್ವಜನಿಕ ಯೋಜನೆಗಳಿಗಾಗಿ ಜನರು, ವಸತಿ, ಸಾಕ್ಷರತೆ, ಸೌಲಭ್ಯಗಳು ಮತ್ತು ಭಾಷೆಗಳ ಅಧಿಕೃತ ಅಂಕಿಅಂಶ ಸಂಗ್ರಹವೇ ಜನಗಣತಿ."),
    ("privacy", "beginner", "shield-check", "#18B6A4",
     "How does the Census Act, 1948 protect you?",
     "Section 15 keeps individual household answers legally confidential — not open to public view or ordinary court evidence.",
     "1948 സെൻസസ് നിയമം നിങ്ങളെ എങ്ങനെ സംരക്ഷിക്കുന്നു?",
     "സെക്ഷൻ 15 വ്യക്തിഗത വിവരങ്ങൾ നിയമപരമായി രഹസ്യമായി സൂക്ഷിക്കുന്നു; പൊതുജനങ്ങൾക്കോ സാധാരണ കോടതി തെളിവുകൾക്കോ ലഭ്യമല്ല.",
     "1948 ಜನಗಣತಿ ಕಾಯ್ದೆ ನಿಮ್ಮನ್ನು ಹೇಗೆ ರಕ್ಷಿಸುತ್ತದೆ?",
     "ಸೆಕ್ಷನ್ 15 ವೈಯಕ್ತಿಕ ಕುಟುಂಬ ಉತ್ತರಗಳನ್ನು ಕಾನೂನುಬದ್ಧವಾಗಿ ಗೌಪ್ಯವಾಗಿ ಇಡುತ್ತದೆ."),
    ("safety", "beginner", "badge-check", "#8067E8",
     "Verify Every Enumerator",
     "Ask to view the official ID card issued by local authorities. Never share OTPs, bank PINs, or pay any fee.",
     "ഓരോ എന്യൂമറേറ്ററെയും സ്ഥിരീകരിക്കുക",
     "തദ്ദേശ/ജില്ലാ അധികൃതർ നൽകിയ ഔദ്യോഗിക തിരിച്ചറിയൽ കാർഡ് പരിശോധിക്കുക. OTP-യോ പണമോ നൽകരുത്.",
     "ಪ್ರತಿ ಗಣತಿದಾರರನ್ನು ಪರಿಶೀಲಿಸಿ",
     "ಸ್ಥಳೀಯ ಅಧಿಕಾರಿಗಳು ನೀಡಿದ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿ ನೋಡಿ. OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಹಣ ನೀಡಬೇಡಿ."),
    ("development", "intermediate", "bar-chart-3", "#2878E5",
     "Why Aggregate Data Matters",
     "Grouped statistics help plan schools, hospitals, drinking water, buses, housing, and disaster response for your district.",
     "മൊത്തം സ്ഥിതിവിവരക്കണക്കുകളുടെ പ്രാധാന്യം",
     "സ്കൂളുകൾ, ആശുപത്രികൾ, കുടിവെള്ളം, ഗതാഗതം, പാർപ്പിടം, ദുരന്തനിവാരണം എന്നിവ ആസൂത്രണം ചെയ്യാൻ ഇവ സഹായിക്കുന്നു.",
     "ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳ ಮಹತ್ವ",
     "ಶಾಲೆಗಳು, ಆಸ್ಪತ್ರೆಗಳು, ಕುಡಿಯುವ ನೀರು, ಸಾರಿಗೆ ಮತ್ತು ವಸತಿ ಯೋಜನೆಗಳಿಗೆ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳು ಸಹಾಯಕವಾಗಿವೆ."),
    ("pilot", "beginner", "globe", "#18B6A4",
     "Why Kasaragod Pilot?",
     "Kasaragod blends Malayalam, Kannada, Tulu, Beary, and English — making multilingual civic accessibility essential.",
     "എന്തുകൊണ്ട് കാസർകോട് പൈലറ്റ്?",
     "മലയാളം, കന്നഡ, തുളു, ബ്യാരി, ഇംഗ്ലീഷ് ഭാഷകൾ ചേർന്ന കാസർകോടിന് ബഹുഭാഷാ ബോധവൽക്കരണം വളരെ പ്രധാനമാണ്.",
     "ಕಾಸರಗೋಡು ಪೈಲಟ್ ಏಕೆ?",
     "ಕಾಸರಗೋಡು ಮಲಯಾಳಂ, ಕನ್ನಡ, ತುಳು, ಬ್ಯಾರಿ ಮತ್ತು ಇಂಗ್ಲಿಷ್ ಭಾಷೆಗಳ ಸಂಗಮವಾಗಿದ್ದು, ಬಹುಭಾಷಾ ಜಾಗೃತಿ ಮುಖ್ಯವಾಗಿದೆ."),
    ("misinfo", "intermediate", "alert-triangle", "#FFC857",
     "Spot Unverified Forwards",
     "Check dates, official URLs (censusindia.gov.in), and source context before sharing census messages on chat apps.",
     "വ്യാജ സന്ദേശങ്ങൾ തിരിച്ചറിയുക",
     "സെൻസസ് സന്ദേശങ്ങൾ ഷെയർ ചെയ്യും മുമ്പ് തീയതികളും ഔദ്യോഗിക ലിങ്കുകളും (censusindia.gov.in) പരിശോധിക്കുക.",
     "ಪರಿಶೀಲಿಸದ ಸಂದೇಶಗಳನ್ನು ಗುರುತಿಸಿ",
     "ಸಂದೇಶಗಳನ್ನು ಹಂಚಿಕೊಳ್ಳುವ ಮೊದಲು ದಿನಾಂಕ ಮತ್ತು ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್ (censusindia.gov.in) ಪರಿಶೀಲಿಸಿ."),
]

DEMO_QUIZZES = [
    {
        "slug": "census-basics-kasaragod",
        "category": "basics",
        "difficulty": "beginner",
        "title_en": "Census Basics & Privacy Check",
        "description_en": "Test your awareness of confidentiality, enumerator safety, and how census data supports communities.",
        "title_ml": "സെൻസസ് അടിസ്ഥാന അറിവും സ്വകാര്യതയും",
        "description_ml": "രഹസ്യസ്വഭാവം, എന്യൂമറേറ്റർ സുരക്ഷ, സെൻസസ് പ്രാധാന്യം എന്നിവയിലെ നിങ്ങളുടെ അറിവ് പരിശോധിക്കൂ.",
        "title_kn": "ಜನಗಣತಿ ಮೂಲಭೂತ ಮತ್ತು ಗೌಪ್ಯತೆ ಪರೀಕ್ಷೆ",
        "description_kn": "ಗೌಪ್ಯತೆ, ಗಣತಿದಾರರ ಸುರಕ್ಷತೆ ಮತ್ತು ಜನಗಣತಿ ಮಹತ್ವದ ಕುರಿತು ನಿಮ್ಮ ಜಾಗೃತಿ ಪರೀಕ್ಷಿಸಿ.",
        "questions": [
            {
                "question_en": "Which law protects the confidentiality of individual census answers in India?",
                "options_en": ["Census Act, 1948", "Traffic Rules, 2005", "Consumer Guide, 2010", "There is no law"],
                "explanation_en": "Section 15 of the Census Act, 1948 guarantees confidentiality of individual census particulars.",
                "question_ml": "ഇന്ത്യയിൽ വ്യക്തിഗത സെൻസസ് വിവരങ്ങളുടെ രഹസ്യസ്വഭാവം സംരക്ഷിക്കുന്ന നിയമം ഏതാണ്?",
                "options_ml": ["സെൻസസ് നിയമം, 1948", "ട്രാഫിക് നിയമം, 2005", "കൺസ്യൂമർ ഗൈഡ്, 2010", "നിയമമൊന്നുമില്ല"],
                "explanation_ml": "1948-ലെ സെൻസസ് നിയമത്തിലെ സെക്ഷൻ 15 വ്യക്തിഗത വിവരങ്ങളുടെ സ്വകാര്യത ഉറപ്പാക്കുന്നു.",
                "question_kn": "ಭಾರತದಲ್ಲಿ ವೈಯಕ್ತಿಕ ಜನಗಣತಿ ಉತ್ತರಗಳ ಗೌಪ್ಯತೆಯನ್ನು ಯಾವ ಕಾನೂನು ರಕ್ಷಿಸುತ್ತದೆ?",
                "options_kn": ["ಜನಗಣತಿ ಕಾಯ್ದೆ, 1948", "ಸಂಚಾರ ನಿಯಮಗಳು, 2005", "ಗ್ರಾಹಕ ಮಾರ್ಗದರ್ಶಿ, 2010", "ಯಾವುದೇ ಕಾನೂನಿಲ್ಲ"],
                "explanation_kn": "1948 ರ ಜನಗಣತಿ ಕಾಯ್ದೆಯ ಸೆಕ್ಷನ್ 15 ವೈಯಕ್ತಿಕ ಮಾಹಿತಿಯ ಗೌಪ್ಯತೆಯನ್ನು ಖಚಿತಪಡಿಸುತ್ತದೆ.",
                "correct_index": 0,
            },
            {
                "question_en": "What should you do if someone calls asking for your OTP to update census records?",
                "options_en": ["Read it aloud immediately", "Share it via SMS", "Refuse and treat it as a likely scam", "Pay a small fee"],
                "explanation_en": "Census enumerators never ask for OTPs, banking PINs, or fees.",
                "question_ml": "സെൻസസ് വിവരങ്ങൾ പുതുക്കാൻ OTP ചോദിച്ചാൽ നിങ്ങൾ എന്ത് ചെയ്യണം?",
                "options_ml": ["ഉടൻ പറഞ്ഞു കൊടുക്കുക", "SMS ആയി അയക്കുക", "നിരസിക്കുക, തട്ടിപ്പായി കരുതുക", "ചെറിയ ഫീസ് അടയ്ക്കുക"],
                "explanation_ml": "സെൻസസ് ഉദ്യോഗസ്ഥർ ഒരിക്കലും OTP-യോ ബാങ്ക് പിൻ നമ്പറോ പണമോ ചോദിക്കില്ല.",
                "question_kn": "ಜನಗಣತಿ ನವೀಕರಣಕ್ಕಾಗಿ OTP ಕೇಳಿದರೆ ನೀವು ಏನು ಮಾಡಬೇಕು?",
                "options_kn": ["ತಕ್ಷಣ ಹೇಳಬೇಕು", "SMS ಕಳುಹಿಸಬೇಕು", "ನಿರಾಕರಿಸಿ ವಂಚನೆ ಎಂದು ಪರಿಗಣಿಸಿ", "ಸಣ್ಣ ಶುಲ್ಕ ಪಾವತಿಸಿ"],
                "explanation_kn": "ಜನಗಣತಿ ಅಧಿಕಾರಿಗಳು ಎಂದಿಗೂ OTP, ಬ್ಯಾಂಕ್ ಪಿನ್ ಅಥವಾ ಶುಲ್ಕವನ್ನು ಕೇಳುವುದಿಲ್ಲ.",
                "correct_index": 2,
            },
            {
                "question_en": "What type of data is publicly released from the census?",
                "options_en": ["Individual names and salaries", "Bank account details", "Anonymized aggregate statistics", "Private phone numbers"],
                "explanation_en": "Only combined, anonymized statistics are released for public planning.",
                "question_ml": "സെൻസസിൽ നിന്ന് പൊതുവായി പ്രസിദ്ധീകരിക്കുന്നത് ഏതുതരം വിവരങ്ങളാണ്?",
                "options_ml": ["പേരും ശമ്പളവും", "ബാങ്ക് വിവരങ്ങൾ", "മൊത്തത്തിലുള്ള സ്ഥിതിവിവരക്കണക്കുകൾ", "ഫോൺ നമ്പറുകൾ"],
                "explanation_ml": "പൊതു ആസൂത്രണത്തിനായി വ്യക്തിഗത വിവരങ്ങളില്ലാത്ത മൊത്തം സ്ഥിതിവിവരക്കണക്കുകൾ മാത്രമാണ് പ്രസിദ്ധീകരിക്കുന്നത്.",
                "question_kn": "ಜನಗಣತಿಯಿಂದ ಯಾವ ರೀತಿಯ ಮಾಹಿತಿಯನ್ನು ಸಾರ್ವಜನಿಕವಾಗಿ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ?",
                "options_kn": ["ವೈಯಕ್ತಿಕ ಹೆಸರು ಮತ್ತು ಸಂಬಳ", "ಬ್ಯಾಂಕ್ ಖಾತೆ ವಿವರ", "ಅನಾಮಧೇಯ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳು", "ಫೋನ್ ಸಂಖ್ಯೆಗಳು"],
                "explanation_kn": "ಸಾರ್ವಜನಿಕ ಯೋಜನೆಗಳಿಗಾಗಿ ಕೇವಲ ಒಟ್ಟು ಅಂಕಿಅಂಶಗಳನ್ನು ಮಾತ್ರ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ.",
                "correct_index": 2,
            },
            {
                "question_en": "Should you enter your Aadhaar number or household survey responses in Census Mitra AI?",
                "options_en": ["Yes, always", "No — it is an independent awareness prototype", "Only on weekends", "Only if someone forwards a link"],
                "explanation_en": "Census Mitra AI is an independent awareness prototype and actively blocks Aadhaar, OTPs, and household submissions.",
                "question_ml": "സെൻസസ് മിത്ര AI-ൽ ആധാർ നമ്പറോ കുടുംബ വിവരങ്ങളോ നൽകാമോ?",
                "options_ml": ["അതെ, എപ്പോഴും", "ഇല്ല — ഇതൊരു സ്വതന്ത്ര ബോധവൽക്കരണ പ്രോട്ടോടൈപ്പാണ്", "വാരാന്ത്യങ്ങളിൽ മാത്രം", "ലിങ്ക് വന്നാൽ മാത്രം"],
                "explanation_ml": "സെൻസസ് മിത്ര AI ഒരു സ്വതന്ത്ര പ്രോട്ടോടൈപ്പാണ്, സ്വകാര്യ വിവരങ്ങൾ ശേഖരിക്കുന്നില്ല.",
                "question_kn": "ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ನಲ್ಲಿ ಆಧಾರ್ ಸಂಖ್ಯೆ ಅಥವಾ ಕುಟುಂಬ ಮಾಹಿತಿ ನಮೂದಿಸಬಹುದೇ?",
                "options_kn": ["ಹೌದು, ಯಾವಾಗಲೂ", "ಇಲ್ಲ — ಇದು ಸ್ವತಂತ್ರ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್", "ವಾರಾಂತ್ಯದಲ್ಲಿ ಮಾತ್ರ", "ಲಿಂಕ್ ಬಂದಾಗ ಮಾತ್ರ"],
                "explanation_kn": "ಸೆನ್ಸಸ್ ಮಿತ್ರ AI ಸ್ವತಂತ್ರ ಜಾಗೃತಿ ಪ್ರೋಟೋಟೈಪ್ ಆಗಿದ್ದು, ವೈಯಕ್ತಿಕ ಮಾಹಿತಿ ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ.",
                "correct_index": 1,
            },
        ],
    },
    {
        "slug": "myth-spotting-challenge",
        "category": "misinfo",
        "difficulty": "intermediate",
        "title_en": "Spot the Census Myth Challenge",
        "description_en": "Practice distinguishing verified facts from misleading or unverified social media forwards.",
        "title_ml": "വ്യാജ സന്ദേശങ്ങൾ തിരിച്ചറിയൽ ചലഞ്ച്",
        "description_ml": "ശരിയായ വസ്തുതകളും തെറ്റിദ്ധരിപ്പിക്കുന്ന സന്ദേശങ്ങളും വേർതിരിച്ചറിയാൻ പരിശീലിക്കൂ.",
        "title_kn": "ಜನಗಣತಿ ಮಿಥ್ಯ ಪತ್ತೆ ಸವಾಲು",
        "description_kn": "ಸತ್ಯವಾದ ಮಾಹಿತಿ ಮತ್ತು ದಾರಿ ತಪ್ಪಿಸುವ ಸಂದೇಶಗಳನ್ನು ಗುರುತಿಸುವ ಅಭ್ಯಾಸ ಮಾಡಿ.",
        "questions": [
            {
                "question_en": "A forwarded message claims a census date not shown on censusindia.gov.in. How should you label it?",
                "options_en": ["Officially confirmed", "Unverified until checked with official sources", "Mandatory immediately", "Verified by chat groups"],
                "explanation_en": "When approved official sources do not confirm a claim, treat it cautiously as unverified.",
                "question_ml": "censusindia.gov.in-ൽ ഇല്ലാത്ത തീയതി പ്രചരിക്കുന്ന സന്ദേശത്തെ എങ്ങനെ കാണണം?",
                "options_ml": ["ഔദ്യോഗികമായി സ്ഥിരീകരിച്ചത്", "ഔദ്യോഗികമായി പരിശോധിക്കുന്നതുവരെ സ്ഥിരീകരിക്കാത്തത്", "ഉടൻ നിർബന്ധിതം", "ഗ്രൂപ്പ് അംഗീകരിച്ചത്"],
                "explanation_ml": "ഔദ്യോഗിക ഉറവിടങ്ങൾ സ്ഥിരീകരിക്കാത്തവയെ ജാഗ്രതയോടെ 'സ്ഥിരീകരിക്കാത്തത്' എന്ന് കരുതുക.",
                "question_kn": "censusindia.gov.in ನಲ್ಲಿ ಇಲ್ಲದ ದಿನಾಂಕದ ಸಂದೇಶವನ್ನು ಹೇಗೆ ಪರಿಗಣಿಸಬೇಕು?",
                "options_kn": ["ಅಧಿಕೃತವಾಗಿ ದೃಢೀಕರಿಸಲಾಗಿದೆ", "ಅಧಿಕೃತ ಮೂಲಗಳಿಂದ ಪರಿಶೀಲಿಸುವವರೆಗೆ ಪರಿಶೀಲಿಸಿಲ್ಲ", "ತಕ್ಷಣ ಕಡ್ಡಾಯ", "ಗುಂಪು ದೃಢೀಕರಿಸಿದೆ"],
                "explanation_kn": "ಅಧಿಕೃತ ಮೂಲಗಳು ದೃಢೀಕರಿಸದ ಸಂದೇಶಗಳನ್ನು 'ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ' ಎಂದು ಪರಿಗಣಿಸಿ.",
                "correct_index": 1,
            },
            {
                "question_en": "How should you verify a visiting enumerator before answering official questions?",
                "options_en": ["Ask politely to inspect their official ID card", "Trust anyone wearing a blue shirt", "Send them your bank details first", "Never check IDs"],
                "explanation_en": "Checking the authorized ID card issued by local/district authorities is standard good practice.",
                "question_ml": "വീട് സന്ദർശിക്കുന്ന എന്യൂമറേറ്ററെ എങ്ങനെ തിരിച്ചറിയാം?",
                "options_ml": ["ഔദ്യോഗിക തിരിച്ചറിയൽ കാർഡ് പരിശോധിക്കുക", "നീല ഷർട്ട് ഇട്ടവരെ വിശ്വസിക്കുക", "ബാങ്ക് വിവരങ്ങൾ നൽകുക", "കാർഡ് നോക്കരുത്"],
                "explanation_ml": "ജില്ലാ/തദ്ദേശ അധികൃതർ നൽകിയ തിരിച്ചറിയൽ കാർഡ് പരിശോധിക്കുന്നത് നല്ല സുരക്ഷാ ശീലമാണ്.",
                "question_kn": "ಮನೆಗೆ ಭೇಟಿ ನೀಡುವ ಗಣತಿದಾರರನ್ನು ಹೇಗೆ ಪರಿಶೀಲಿಸಬೇಕು?",
                "options_kn": ["ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿ ಪರಿಶೀಲಿಸಿ", "ನೀಲಿ ಶರ್ಟ್ ಧರಿಸಿದವರನ್ನು ನಂಬಿ", "ಬ್ಯಾಂಕ್ ವಿವರ ಕಳುಹಿಸಿ", "ಗುರುತಿನ ಚೀಟಿ ನೋಡಬೇಡಿ"],
                "explanation_kn": "ಸ್ಥಳೀಯ/ಜಿಲ್ಲಾ ಅಧಿಕಾರಿಗಳ ಅಧಿಕೃತ ಗುರುತಿನ ಚೀಟಿ ನೋಡುವುದು ಸುರಕ್ಷಿತ ಅಭ್ಯಾಸ.",
                "correct_index": 0,
            },
            {
                "question_en": "What is the safest primary official domain for India's census information?",
                "options_en": ["random-blog.xyz", "censusindia.gov.in", "free-form-prize.com", "social-forward.net"],
                "explanation_en": "Always cross-check official updates on censusindia.gov.in and government press releases.",
                "question_ml": "ഇന്ത്യയിലെ ഔദ്യോഗിക സെൻസസ് വിവരങ്ങൾക്കുള്ള വിശ്വസനീയമായ വെബ്സൈറ്റ് ഏതാണ്?",
                "options_ml": ["random-blog.xyz", "censusindia.gov.in", "free-form-prize.com", "social-forward.net"],
                "explanation_ml": "ഔദ്യോഗിക വിവരങ്ങൾ എല്ലായ്പ്പോഴും censusindia.gov.in-ൽ പരിശോധിക്കുക.",
                "question_kn": "ಭಾರತದ ಅಧಿಕೃತ ಜನಗಣತಿ ಮಾಹಿತಿಗೆ ಸುರಕ್ಷಿತ ವೆಬ್‌ಸೈಟ್ ಯಾವುದು?",
                "options_kn": ["random-blog.xyz", "censusindia.gov.in", "free-form-prize.com", "social-forward.net"],
                "explanation_kn": "ಯಾವಾಗಲೂ censusindia.gov.in ಮತ್ತು ಅಧಿಕೃತ ಪ್ರಕಟಣೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
                "correct_index": 1,
            },
        ],
    },
]

DEMO_SETTINGS = [
    ("retention_days", "90", "Number of days to retain anonymized interaction logs and feedback."),
    ("consent_banner_enabled", "true", "Display privacy consent & independent prototype disclaimer banner."),
    ("pilot_region", "Kasaragod, Kerala", "Target pilot region for Census Mitra AI prototype."),
    ("demo_data_banner", "true", "Clearly label seeded prototype records as DEMO."),
]


def seed_database(db: Session) -> None:
    """Idempotently seed clearly labelled DEMO data for Census Mitra AI."""
    # 1. Users
    super_admin = db.query(User).filter(User.email == "admin@censusmitra.demo").first()
    if not super_admin:
        for email, name, role, password in DEMO_USERS:
            user = User(
                email=email,
                full_name=name,
                role=role,
                password_hash=hash_password(password),
                is_active=True,
            )
            db.add(user)
        db.flush()
        super_admin = db.query(User).filter(User.email == "admin@censusmitra.demo").first()

    # 2. Documents + RAG Chunks (insert any missing reference docs by title)
    existing_titles = {row[0] for row in db.query(Document.title).all()}
    for d in DEMO_DOCUMENTS:
        if d["title"] in existing_titles:
            continue
        doc = Document(
            title=d["title"],
            source_org=d["source_org"],
            source_url=d["source_url"],
            category=d["category"],
            language=d["language"],
            jurisdiction=d["jurisdiction"],
            version=d["version"],
            status="approved",
            is_demo=True,
            raw_content=d["raw_content"],
            summary=d["summary"],
            uploaded_by=super_admin.id if super_admin else None,
            approved_by=super_admin.id if super_admin else None,
        )
        db.add(doc)
        db.flush()
        index_document(db, doc)

    # 3. FAQs
    if db.query(FAQ).count() == 0:
        for i, f in enumerate(DEMO_FAQS):
            db.add(FAQ(**f, status="approved", is_demo=True, version="1.0", display_order=i))

    # 4. Announcements + version history
    if db.query(Announcement).count() == 0:
        now = datetime.now(timezone.utc)
        for idx, a in enumerate(DEMO_ANNOUNCEMENTS):
            ann = Announcement(
                slug=a["slug"],
                category=a["category"],
                jurisdiction="Kasaragod, Kerala",
                title_en=a["title_en"],
                summary_en=a["summary_en"],
                body_en=a["body_en"],
                title_ml=a["title_ml"],
                summary_ml=a["summary_ml"],
                body_ml=a["body_ml"],
                title_kn=a["title_kn"],
                summary_kn=a["summary_kn"],
                body_kn=a["body_kn"],
                source_label="DEMO Pilot Notice",
                source_url="https://censusindia.gov.in/",
                status=a["status"],
                priority=a["priority"],
                is_demo=True,
                version=1,
                created_by=super_admin.id if super_admin else None,
                approved_by=super_admin.id if (super_admin and a["status"] == "published") else None,
                published_at=(now - timedelta(days=idx * 2)) if a["status"] == "published" else None,
            )
            db.add(ann)
            db.flush()
            db.add(
                AnnouncementVersion(
                    announcement_id=ann.id,
                    version=1,
                    status=ann.status,
                    title_en=ann.title_en,
                    note="Initial DEMO seed version.",
                    changed_by=super_admin.id if super_admin else None,
                )
            )

    # 5. Myths
    if db.query(MythEntry).count() == 0:
        for m in DEMO_MYTHS:
            db.add(MythEntry(**m, status="approved", is_demo=True))

    # 6. Learning Cards
    if db.query(LearningCard).count() == 0:
        for i, (cat, diff, icon, color, fe, be, fm, bm, fk, bk) in enumerate(DEMO_CARDS):
            db.add(
                LearningCard(
                    category=cat,
                    difficulty=diff,
                    icon_name=icon,
                    accent_color=color,
                    front_en=fe,
                    back_en=be,
                    front_ml=fm,
                    back_ml=bm,
                    front_kn=fk,
                    back_kn=bk,
                    display_order=i,
                    is_demo=True,
                )
            )

    # 7. Quizzes & Questions
    if db.query(Quiz).count() == 0:
        for qd in DEMO_QUIZZES:
            quiz = Quiz(
                slug=qd["slug"],
                category=qd["category"],
                difficulty=qd["difficulty"],
                title_en=qd["title_en"],
                description_en=qd["description_en"],
                title_ml=qd["title_ml"],
                description_ml=qd["description_ml"],
                title_kn=qd["title_kn"],
                description_kn=qd["description_kn"],
                is_published=True,
                is_demo=True,
            )
            db.add(quiz)
            db.flush()
            for idx, q in enumerate(qd["questions"]):
                db.add(
                    QuizQuestion(
                        quiz_id=quiz.id,
                        question_en=q["question_en"],
                        options_en_json=json.dumps(q["options_en"], ensure_ascii=False),
                        explanation_en=q["explanation_en"],
                        question_ml=q["question_ml"],
                        options_ml_json=json.dumps(q["options_ml"], ensure_ascii=False),
                        explanation_ml=q["explanation_ml"],
                        question_kn=q["question_kn"],
                        options_kn_json=json.dumps(q["options_kn"], ensure_ascii=False),
                        explanation_kn=q["explanation_kn"],
                        correct_index=q["correct_index"],
                        display_order=idx,
                    )
                )

    # 8. Aggregate DEMO telemetry & feedback (privacy-safe, zero PII)
    if db.query(InteractionLog).count() == 0:
        rng = random.Random(42)
        now = datetime.now(timezone.utc)
        modules = [
            ("assistant", "InformationAgent", ["ok", "ok", "ok", "insufficient_evidence"]),
            ("voice", "VoiceAgent", ["ok", "ok", "ok"]),
            ("myth_buster", "VerificationAgent", ["supported", "contradicted", "misleading", "unverified"]),
            ("simplify_translate", "LanguageAgent", ["ok", "ok"]),
            ("learning_hub", "EducationAgent", ["ok"]),
        ]
        langs = ["en", "en", "ml", "ml", "ml", "kn", "kn"]
        for day_offset in range(13, -1, -1):
            count = rng.randint(6, 14)
            for _ in range(count):
                mod, agent, outcomes = rng.choice(modules)
                db.add(
                    InteractionLog(
                        module=mod,
                        agent_name=agent,
                        language=rng.choice(langs),
                        outcome=rng.choice(outcomes),
                        provider_mode="demo",
                        latency_ms=rng.randint(14, 95),
                        client_hash=hash_client_identifier(f"demo-{rng.randint(1, 30)}"),
                        created_at=now - timedelta(days=day_offset, hours=rng.randint(0, 12)),
                    )
                )

    if db.query(QuizAttempt).count() == 0:
        quizzes = db.query(Quiz).all()
        if quizzes:
            for score, total, lang in [(4, 4, "ml"), (3, 4, "en"), (4, 4, "kn"), (2, 4, "en"), (3, 3, "ml"), (2, 3, "kn")]:
                quiz = quizzes[0] if total == 4 else quizzes[-1]
                db.add(
                    QuizAttempt(
                        quiz_id=quiz.id,
                        language=lang,
                        score=score,
                        total_questions=total,
                        percentage=round(score / total * 100.0, 1),
                        client_hash=hash_client_identifier(f"quiz-{lang}-{score}"),
                    )
                )

    if db.query(FeedbackEntry).count() == 0:
        demo_fb = [
            ("assistant", "ml", 5, "DEMO: മലയാളത്തിലുള്ള ഉത്തരങ്ങൾ വളരെ വ്യക്തമായിരുന്നു."),
            ("myth_buster", "en", 5, "DEMO: Clear cautious verdict and source link helped debunk a forward."),
            ("voice", "kn", 4, "DEMO: Kannada read-aloud feature is very useful for elders."),
            ("simplify_translate", "en", 4, "DEMO: Plain-language mode made legal text easy to understand."),
            ("accessibility", "ml", 5, "DEMO: High contrast mode works smoothly."),
        ]
        for mod, lang, rating, comment in demo_fb:
            db.add(
                FeedbackEntry(
                    module=mod,
                    language=lang,
                    rating=rating,
                    comment=comment,
                    status="reviewed" if rating == 5 else "new",
                    client_hash=hash_client_identifier(f"fb-{mod}"),
                )
            )

    # 9. System Settings & Initial Audit Log
    for key, val, desc in DEMO_SETTINGS:
        if not db.query(SystemSetting).filter(SystemSetting.key == key).first():
            db.add(SystemSetting(key=key, value=val, description=desc))

    if db.query(AuditLog).count() == 0:
        db.add(
            AuditLog(
                actor_user_id=super_admin.id if super_admin else None,
                actor_email="system@censusmitra.demo",
                actor_role="system",
                action="seed_initialized",
                resource_type="system",
                resource_id="v1",
                details="Seeded DEMO corpus, trilingual FAQs, myths, learning cards, quizzes, and Kasaragod pilot notices.",
            )
        )

    db.commit()
