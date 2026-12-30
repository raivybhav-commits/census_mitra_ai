export type LanguageCode = "en" | "ml" | "kn";
export type MythVerdict = "supported" | "contradicted" | "misleading" | "unverified";
export type UserRole = "super_admin" | "content_admin" | "reviewer" | "analyst";

export interface Citation {
  document_id: number;
  title: string;
  source_org: string;
  source_url?: string | null;
  version: string;
  excerpt: string;
  score: number;
  is_demo: boolean;
}

export interface AssistantAskResponse {
  answer: string;
  language: LanguageCode;
  sufficient_evidence: boolean;
  confidence: number;
  citations: Citation[];
  follow_ups: string[];
  agent_trace: string[];
  mode: "demo" | "live";
  provider: string;
  blocked_pii: boolean;
  disclaimer: string;
}

export interface VoiceQueryResponse {
  transcript: string;
  detected_language: LanguageCode;
  answer: string;
  spoken_text: string;
  citations: Citation[];
  sufficient_evidence: boolean;
  blocked_pii: boolean;
  asr_provider: string;
  tts_provider: string;
  mode: "demo" | "live";
  audio_data_url?: string | null;
  agent_trace: string[];
}

export interface MythCheckResponse {
  claim: string;
  language: LanguageCode;
  verdict: MythVerdict;
  verdict_label: string;
  explanation: string;
  evidence_summary: string;
  citations: Citation[];
  caution_note: string;
  matched_myth_id?: number | null;
  blocked_pii: boolean;
  mode: "demo" | "live";
  agent_trace: string[];
}

export interface MythEntry {
  id: number;
  category: string;
  verdict: MythVerdict;
  claim_en: string;
  explanation_en: string;
  claim_ml: string;
  explanation_ml: string;
  claim_kn: string;
  explanation_kn: string;
  evidence_summary: string;
  source_title?: string | null;
  source_url?: string | null;
  is_demo: boolean;
}

export interface FAQItem {
  id: number;
  category: string;
  question_en: string;
  answer_en: string;
  question_ml: string;
  answer_ml: string;
  question_kn: string;
  answer_kn: string;
  source_title?: string | null;
  source_url?: string | null;
  version: string;
  is_demo: boolean;
}

export interface AnnouncementItem {
  id: number;
  slug: string;
  category: string;
  jurisdiction: string;
  title_en: string;
  summary_en: string;
  body_en: string;
  title_ml: string;
  summary_ml: string;
  body_ml: string;
  title_kn: string;
  summary_kn: string;
  body_kn: string;
  source_label: string;
  source_url?: string | null;
  priority: "high" | "normal" | "info";
  version: number;
  is_demo: boolean;
  published_at?: string | null;
}

export interface LearningCard {
  id: number;
  category: string;
  difficulty: string;
  icon_name: string;
  accent_color: string;
  front_en: string;
  back_en: string;
  front_ml: string;
  back_ml: string;
  front_kn: string;
  back_kn: string;
  is_demo: boolean;
}

export interface QuizQuestion {
  id: number;
  question_en: string;
  options_en: string[];
  question_ml: string;
  options_ml: string[];
  question_kn: string;
  options_kn: string[];
}

export interface Quiz {
  id: number;
  slug: string;
  category: string;
  difficulty: string;
  title_en: string;
  description_en: string;
  title_ml: string;
  description_ml: string;
  title_kn: string;
  description_kn: string;
  is_demo: boolean;
  question_count: number;
  questions: QuizQuestion[];
}

export interface QuizSubmitResponse {
  quiz_id: number;
  score: number;
  total_questions: number;
  percentage: number;
  badge: string;
  results: {
    question_id: number;
    selected_index: number;
    correct_index: number;
    is_correct: boolean;
    explanation: string;
  }[];
  recommendation: string;
}

export interface SimplifyResponse {
  original_word_count: number;
  simplified_word_count: number;
  reading_level: string;
  simplified_text: string;
  key_points: string[];
  source_language: LanguageCode;
  target_language: LanguageCode;
  blocked_pii: boolean;
  mode: "demo" | "live";
  note: string;
}

export interface TranslateResponse {
  translated_text: string;
  source_language: LanguageCode;
  target_language: LanguageCode;
  blocked_pii: boolean;
  mode: "demo" | "live";
  note: string;
}

export interface UserPublic {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  last_login_at?: string | null;
}

export interface HealthInfo {
  status: string;
  app: string;
  version: string;
  pilot_region: string;
  mode: "demo" | "live";
  llm_provider: string;
  vector_store: string;
  asr_provider: string;
  tts_provider: string;
  n8n_enabled: boolean;
  approved_documents: number;
  disclaimer: string;
}
