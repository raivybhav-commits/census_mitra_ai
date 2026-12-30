import React, { useEffect, useState } from "react";
import {
  Award,
  BookOpen,
  CheckCircle2,
  RotateCw,
  Trophy,
  XCircle,
} from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { useLanguage } from "../context/LanguageContext";
import { pickLocalized } from "../i18n/translations";
import { apiRequest } from "../lib/api";
import type { LearningCard, Quiz, QuizSubmitResponse } from "../types";

export function LearningHubPage() {
  const { language, t } = useLanguage();
  const [cards, setCards] = useState<LearningCard[]>([]);
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [flippedIds, setFlippedIds] = useState<Record<number, boolean>>({});
  const [completedCards, setCompletedCards] = useState<Record<number, boolean>>({});
  const [activeQuiz, setActiveQuiz] = useState<Quiz | null>(null);
  const [answers, setAnswers] = useState<number[]>([]);
  const [quizResult, setQuizResult] = useState<QuizSubmitResponse | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [tab, setTab] = useState<"cards" | "quizzes">("cards");

  useEffect(() => {
    apiRequest<LearningCard[]>("/learning/cards").then(setCards).catch(() => null);
    apiRequest<Quiz[]>("/quizzes").then(setQuizzes).catch(() => null);
  }, []);

  const toggleFlip = (id: number) => {
    setFlippedIds((prev) => ({ ...prev, [id]: !prev[id] }));
    setCompletedCards((prev) => ({ ...prev, [id]: true }));
  };

  const startQuiz = (quiz: Quiz) => {
    setActiveQuiz(quiz);
    setAnswers(new Array(quiz.questions.length).fill(-1));
    setQuizResult(null);
  };

  const submitQuiz = async () => {
    if (!activeQuiz) return;
    setSubmitting(true);
    try {
      const res = await apiRequest<QuizSubmitResponse>(`/quizzes/${activeQuiz.id}/submit`, {
        method: "POST",
        body: JSON.stringify({ language, answers }),
      });
      setQuizResult(res);
    } finally {
      setSubmitting(false);
    }
  };

  const progressPct = cards.length
    ? Math.round((Object.keys(completedCards).length / cards.length) * 100)
    : 0;

  return (
    <div>
      <PageHeader
        badge="Module 4 • Interactive Education"
        badgeColor="bg-[#FFC857]/25 text-[#7A5200]"
        title={t.modules.items.learningHub.title}
        subtitle={t.modules.items.learningHub.desc}
        icon={<BookOpen className="h-3.5 w-3.5" />}
      >
        <div className="flex rounded-xl border border-[#DCE8F7] bg-[#F2F7FD] p-1">
          <button
            type="button"
            onClick={() => setTab("cards")}
            className={`rounded-lg px-4 py-2 text-xs font-bold transition-all ${
              tab === "cards" ? "bg-[#142B4A] text-white" : "text-[#425D7D]"
            }`}
          >
            Learning Cards ({cards.length})
          </button>
          <button
            type="button"
            onClick={() => setTab("quizzes")}
            className={`rounded-lg px-4 py-2 text-xs font-bold transition-all ${
              tab === "quizzes" ? "bg-[#142B4A] text-white" : "text-[#425D7D]"
            }`}
          >
            Quizzes ({quizzes.length})
          </button>
        </div>
      </PageHeader>

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
        {tab === "cards" ? (
          <div>
            {/* Progress Bar */}
            <div className="cm-card mb-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-5">
              <div>
                <div className="text-sm font-bold text-[#142B4A]">
                  Flashcard Exploration Progress
                </div>
                <p className="text-xs text-[#5A7391]">
                  Click any card to flip and reveal the verified explanation ({Object.keys(completedCards).length} / {cards.length} explored)
                </p>
              </div>
              <div className="flex items-center gap-3 min-w-[200px]">
                <div className="h-3 flex-1 overflow-hidden rounded-full bg-[#E5EFFA]">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-[#2878E5] to-[#18B6A4] transition-all duration-500"
                    style={{ width: `${progressPct}%` }}
                  />
                </div>
                <span className="text-xs font-extrabold text-[#142B4A]">{progressPct}%</span>
              </div>
            </div>

            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {cards.map((card) => {
                const isFlipped = !!flippedIds[card.id];
                return (
                  <button
                    key={card.id}
                    type="button"
                    onClick={() => toggleFlip(card.id)}
                    className="perspective-1000 h-52 sm:h-60 w-full text-left focus:outline-none"
                    aria-label={`Flip learning card ${card.front_en}`}
                  >
                    <div
                      className={`relative h-full w-full transition-transform duration-500 transform-style-3d ${
                        isFlipped ? "rotate-y-180" : ""
                      }`}
                    >
                      {/* Front */}
                      <div className="backface-hidden absolute inset-0 cm-card flex flex-col justify-between p-6 border-t-4" style={{ borderTopColor: card.accent_color }}>
                        <div className="flex items-center justify-between">
                          <span className="rounded-full bg-[#F2F7FD] px-2.5 py-1 text-[10px] font-bold uppercase text-[#2878E5]">
                            {card.category}
                          </span>
                          <span className="text-[10px] font-semibold capitalize text-[#5A7391]">
                            {card.difficulty}
                          </span>
                        </div>
                        <h3 className="text-lg font-extrabold text-[#142B4A] leading-snug">
                          {pickLocalized(card as unknown as Record<string, unknown>, "front", language)}
                        </h3>
                        <div className="flex items-center justify-between text-xs font-semibold text-[#2878E5]">
                          <span className="inline-flex items-center gap-1">
                            <RotateCw className="h-3.5 w-3.5" /> Tap to reveal
                          </span>
                          {completedCards[card.id] && (
                            <CheckCircle2 className="h-4 w-4 text-[#18B6A4]" />
                          )}
                        </div>
                      </div>

                      {/* Back */}
                      <div className="backface-hidden rotate-y-180 absolute inset-0 rounded-2xl bg-[#142B4A] p-6 text-white shadow-card flex flex-col justify-between">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-[#18B6A4]">
                          Verified Awareness Summary
                        </span>
                        <p className="text-sm leading-relaxed text-[#E7F0FB]">
                          {pickLocalized(card as unknown as Record<string, unknown>, "back", language)}
                        </p>
                        <span className="text-[11px] text-[#9BB4D1] inline-flex items-center gap-1">
                          <RotateCw className="h-3 w-3" /> Tap to flip back
                        </span>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        ) : activeQuiz ? (
          <div className="cm-card p-6 sm:p-8">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E6EFFA] pb-4">
              <div>
                <h2 className="text-2xl font-extrabold text-[#142B4A]">
                  {pickLocalized(activeQuiz as unknown as Record<string, unknown>, "title", language)}
                </h2>
                <p className="text-sm text-[#5A7391]">
                  {pickLocalized(activeQuiz as unknown as Record<string, unknown>, "description", language)}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setActiveQuiz(null)}
                className="cm-btn-secondary text-xs"
              >
                Back to Quizzes
              </button>
            </div>

            {quizResult ? (
              <div className="mt-6 space-y-6">
                <div className="rounded-2xl bg-gradient-to-r from-[#142B4A] to-[#2878E5] p-6 text-white flex flex-col sm:flex-row items-center justify-between gap-4">
                  <div className="flex items-center gap-4">
                    <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-[#FFC857] text-[#142B4A]">
                      <Trophy className="h-8 w-8" />
                    </div>
                    <div>
                      <div className="text-xs font-bold uppercase tracking-wider text-[#FFC857]">
                        Badge Earned: {quizResult.badge}
                      </div>
                      <div className="text-3xl font-extrabold">
                        {quizResult.score} / {quizResult.total_questions} ({quizResult.percentage}%)
                      </div>
                      <p className="mt-1 text-xs text-[#DCEAF9]">{quizResult.recommendation}</p>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => startQuiz(activeQuiz)}
                    className="rounded-xl bg-white px-4 py-2 text-xs font-bold text-[#142B4A]"
                  >
                    Retake Quiz
                  </button>
                </div>

                <div className="space-y-3">
                  {activeQuiz.questions.map((q, idx) => {
                    const r = quizResult.results[idx];
                    return (
                      <div
                        key={q.id}
                        className={`rounded-xl border p-4 ${
                          r.is_correct
                            ? "border-[#18B6A4]/50 bg-[#18B6A4]/5"
                            : "border-red-200 bg-red-50/50"
                        }`}
                      >
                        <div className="flex items-start gap-2.5">
                          {r.is_correct ? (
                            <CheckCircle2 className="h-5 w-5 text-[#18B6A4] shrink-0 mt-0.5" />
                          ) : (
                            <XCircle className="h-5 w-5 text-red-500 shrink-0 mt-0.5" />
                          )}
                          <div>
                            <div className="text-sm font-bold text-[#142B4A]">
                              {idx + 1}. {pickLocalized(q as unknown as Record<string, unknown>, "question", language)}
                            </div>
                            <p className="mt-1 text-xs text-[#3F5875]">{r.explanation}</p>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            ) : (
              <div className="mt-6 space-y-6">
                {activeQuiz.questions.map((q, qIdx) => {
                  const opts =
                    language === "ml"
                      ? q.options_ml
                      : language === "kn"
                      ? q.options_kn
                      : q.options_en;
                  return (
                    <div key={q.id} className="rounded-2xl border border-[#DCE8F7] bg-[#F8FBFF] p-5">
                      <h3 className="text-sm font-bold text-[#142B4A]">
                        {qIdx + 1}. {pickLocalized(q as unknown as Record<string, unknown>, "question", language)}
                      </h3>
                      <div className="mt-3 grid gap-2.5 sm:grid-cols-2">
                        {opts.map((opt, optIdx) => {
                          const selected = answers[qIdx] === optIdx;
                          return (
                            <button
                              key={optIdx}
                              type="button"
                              onClick={() =>
                                setAnswers((prev) => {
                                  const next = [...prev];
                                  next[qIdx] = optIdx;
                                  return next;
                                })
                              }
                              className={`rounded-xl border px-4 py-3 text-left text-xs font-semibold transition-all ${
                                selected
                                  ? "border-[#2878E5] bg-[#2878E5] text-white shadow-sm"
                                  : "border-[#D4E3F6] bg-white text-[#142B4A] hover:border-[#2878E5]"
                              }`}
                            >
                              {opt}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  );
                })}
                <button
                  type="button"
                  disabled={submitting || answers.some((a) => a === -1)}
                  onClick={submitQuiz}
                  className="cm-btn-primary w-full sm:w-auto px-8 py-3"
                >
                  <Award className="h-4 w-4" />
                  {submitting ? t.common.loading : "Submit Quiz & Earn Badge"}
                </button>
              </div>
            )}
          </div>
        ) : (
          <div className="grid gap-6 md:grid-cols-2">
            {quizzes.map((quiz) => (
              <div key={quiz.id} className="cm-card-hover flex flex-col p-6">
                <div className="flex items-center justify-between">
                  <span className="cm-badge bg-[#8067E8]/15 text-[#5B43C7] capitalize">
                    {quiz.difficulty}
                  </span>
                  <span className="text-xs font-semibold text-[#5A7391]">
                    {quiz.question_count} questions
                  </span>
                </div>
                <h3 className="mt-4 text-xl font-extrabold text-[#142B4A]">
                  {pickLocalized(quiz as unknown as Record<string, unknown>, "title", language)}
                </h3>
                <p className="cm-muted mt-2 flex-1 text-sm text-[#4D6684]">
                  {pickLocalized(quiz as unknown as Record<string, unknown>, "description", language)}
                </p>
                <button
                  type="button"
                  onClick={() => startQuiz(quiz)}
                  className="cm-btn-primary mt-6 w-full"
                >
                  <Award className="h-4 w-4" /> Start Multilingual Quiz
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
