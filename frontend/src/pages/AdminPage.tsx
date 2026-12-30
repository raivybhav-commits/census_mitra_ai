import React, { useCallback, useEffect, useState } from "react";
import {
  Activity,
  BarChart3,
  BellRing,
  CheckCircle2,
  Database,
  FileText,
  HelpCircle,
  Lock,
  LogOut,
  MessageSquare,
  RefreshCw,
  Settings,
  ShieldCheck,
  Trash2,
  Upload,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useAuth } from "../context/AuthContext";
import { apiRequest } from "../lib/api";

const CHART_COLORS = ["#2878E5", "#18B6A4", "#8067E8", "#FFC857", "#142B4A"];

const DEMO_ACCOUNTS = [
  { role: "Super Admin", email: "admin@censusmitra.demo", pass: "Admin@2026!", desc: "Full access, retention & settings" },
  { role: "Content Admin", email: "content@censusmitra.demo", pass: "Content@2026!", desc: "Drafts, uploads, FAQs" },
  { role: "Reviewer", email: "reviewer@censusmitra.demo", pass: "Review@2026!", desc: "Approve/publish docs & notices" },
  { role: "Analyst", email: "analyst@censusmitra.demo", pass: "Analyst@2026!", desc: "Read-only analytics & audits" },
];

interface AnalyticsData {
  totals: Record<string, number>;
  by_language: { name: string; count: number }[];
  by_module: { name: string; count: number }[];
  myth_verdicts: { name: string; count: number }[];
  daily_trend: { date: string; count: number }[];
  privacy_note: string;
}

interface AdminDoc {
  id: number;
  title: string;
  source_org: string;
  category: string;
  version: string;
  status: string;
  chunk_count: number;
  is_demo: boolean;
  updated_at?: string;
}

interface AdminAnnouncement {
  id: number;
  title_en: string;
  category: string;
  status: string;
  priority: string;
  version: number;
  reviewer_note?: string | null;
  history: { version: number; status: string; note?: string | null }[];
}

interface AdminFAQ {
  id: number;
  category: string;
  question_en: string;
  answer_en: string;
  status: string;
  version: string;
}

interface FeedbackBundle {
  feedback: { id: number; module: string; language: string; rating: number; comment?: string; status: string }[];
  inquiries: { id: number; topic: string; language: string; message: string; status: string }[];
}

interface AuditEntry {
  id: number;
  actor_email: string;
  actor_role: string;
  action: string;
  resource_type: string;
  details: string;
  created_at: string;
}

interface SettingsBundle {
  settings: { key: string; value: string; description: string }[];
  runtime: Record<string, unknown>;
}

export function AdminPage() {
  const { user, loading: authLoading, login, logout } = useAuth();
  const [email, setEmail] = useState("admin@censusmitra.demo");
  const [password, setPassword] = useState("Admin@2026!");
  const [loginErr, setLoginErr] = useState<string | null>(null);
  const [tab, setTab] = useState<"overview" | "docs" | "announcements" | "faqs" | "feedback" | "audit">("overview");
  const [msg, setMsg] = useState<string | null>(null);

  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [docs, setDocs] = useState<AdminDoc[]>([]);
  const [anns, setAnns] = useState<AdminAnnouncement[]>([]);
  const [faqs, setFaqs] = useState<AdminFAQ[]>([]);
  const [fbBundle, setFbBundle] = useState<FeedbackBundle | null>(null);
  const [audits, setAudits] = useState<AuditEntry[]>([]);
  const [settingsBundle, setSettingsBundle] = useState<SettingsBundle | null>(null);

  // Forms
  const [docForm, setDocForm] = useState({ title: "", source_org: "Census Reference (DEMO)", category: "basics", version: "1.0", raw_content: "" });
  const [pdfFile, setPdfFile] = useState<File | null>(null);
  const [pdfTitle, setPdfTitle] = useState("");
  const [uploadingPdf, setUploadingPdf] = useState(false);
  const [annTitle, setAnnTitle] = useState("");
  const [annSummary, setAnnSummary] = useState("");
  const [faqQ, setFaqQ] = useState("");
  const [faqA, setFaqA] = useState("");
  const [retentionDays, setRetentionDays] = useState("90");

  const loadAll = useCallback(async () => {
    if (!user) return;
    try {
      const [a, d, an, f, fb] = await Promise.all([
        apiRequest<AnalyticsData>("/admin/analytics", {}, true),
        apiRequest<AdminDoc[]>("/admin/documents", {}, true),
        apiRequest<AdminAnnouncement[]>("/admin/announcements", {}, true),
        apiRequest<AdminFAQ[]>("/admin/faqs", {}, true),
        apiRequest<FeedbackBundle>("/admin/feedback", {}, true),
      ]);
      setAnalytics(a);
      setDocs(d);
      setAnns(an);
      setFaqs(f);
      setFbBundle(fb);
      if (user.role !== "content_admin") {
        const [au, sb] = await Promise.all([
          apiRequest<AuditEntry[]>("/admin/audit-logs", {}, true),
          apiRequest<SettingsBundle>("/admin/settings", {}, true),
        ]);
        setAudits(au);
        setSettingsBundle(sb);
        const rd = sb.settings.find((s) => s.key === "retention_days");
        if (rd) setRetentionDays(rd.value);
      }
    } catch {
      // handled per tab
    }
  }, [user]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const notify = (text: string) => {
    setMsg(text);
    setTimeout(() => setMsg(null), 3500);
  };

  if (authLoading) {
    return <div className="p-16 text-center text-sm text-[#5A7391]">Checking session...</div>;
  }

  if (!user) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-8 lg:grid-cols-2 items-start">
          <div className="cm-card p-8">
            <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-[#142B4A] text-[#18B6A4]">
              <Lock className="h-6 w-6" />
            </div>
            <h1 className="mt-4 text-2xl font-extrabold text-[#142B4A]">
              Admin Portal Sign In
            </h1>
            <p className="cm-muted mt-1 text-sm text-[#5A7391]">
              Role-Based Access Control (RBAC) for content moderation, RAG ingestion, and aggregate analytics.
            </p>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                setLoginErr(null);
                try {
                  await login(email, password);
                } catch (err) {
                  setLoginErr(err instanceof Error ? err.message : "Login failed");
                }
              }}
              className="mt-6 space-y-4"
            >
              <div>
                <label className="block text-xs font-bold text-[#142B4A] mb-1">Email</label>
                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="cm-input" required />
              </div>
              <div>
                <label className="block text-xs font-bold text-[#142B4A] mb-1">Password</label>
                <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} className="cm-input" required />
              </div>
              {loginErr && (
                <div className="rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-xs font-semibold text-red-700">
                  {loginErr}
                </div>
              )}
              <button type="submit" className="cm-btn-navy w-full py-3">
                <ShieldCheck className="h-4 w-4 text-[#18B6A4]" /> Sign In to Admin Console
              </button>
            </form>
          </div>

          <div className="cm-card p-6 bg-[#F8FBFF]">
            <span className="cm-badge bg-[#FFC857]/30 text-[#7A5200]">DEMO Credentials</span>
            <h2 className="mt-3 text-lg font-bold text-[#142B4A]">Quick-fill Role Accounts</h2>
            <p className="text-xs text-[#5A7391] mt-1">
              Click any DEMO account below to test RBAC permissions across roles.
            </p>
            <div className="mt-4 space-y-2.5">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.email}
                  type="button"
                  onClick={() => {
                    setEmail(acc.email);
                    setPassword(acc.pass);
                  }}
                  className="w-full rounded-xl border border-[#DCE8F7] bg-white p-3.5 text-left hover:border-[#2878E5] transition-all"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold text-[#142B4A]">{acc.role}</span>
                    <span className="text-[11px] font-mono text-[#2878E5]">{acc.email}</span>
                  </div>
                  <div className="mt-0.5 text-xs text-[#5A7391]">{acc.desc} • Password: <code>{acc.pass}</code></div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  const canWriteContent = user.role === "super_admin" || user.role === "content_admin";
  const canReview = user.role === "super_admin" || user.role === "reviewer";
  const isSuperAdmin = user.role === "super_admin";

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-6">
      {/* Header Bar */}
      <div className="cm-card flex flex-wrap items-center justify-between gap-4 p-5 bg-[#142B4A] text-white border-none">
        <div>
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-[#18B6A4]" />
            <h1 className="text-xl font-extrabold">Census Mitra AI — Admin Console</h1>
            <span className="rounded-full bg-[#18B6A4]/20 px-2.5 py-0.5 text-[10px] font-bold uppercase text-[#18B6A4]">
              {user.role.replace("_", " ")}
            </span>
          </div>
          <p className="mt-1 text-xs text-[#B9CEE6]">{user.full_name} • {user.email}</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={loadAll}
            className="rounded-xl bg-white/10 px-3 py-2 text-xs font-semibold hover:bg-white/20 inline-flex items-center gap-1.5"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </button>
          <button
            type="button"
            onClick={logout}
            className="rounded-xl bg-red-500/20 px-3 py-2 text-xs font-semibold text-red-100 hover:bg-red-500/30 inline-flex items-center gap-1.5"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </div>

      {msg && (
        <div className="rounded-xl border border-[#18B6A4]/40 bg-[#18B6A4]/15 px-4 py-2.5 text-sm font-semibold text-[#0F7B6E] flex items-center gap-2">
          <CheckCircle2 className="h-4 w-4" /> {msg}
        </div>
      )}

      {/* Navigation Tabs — Scrollable Strip on Mobile */}
      <div className="flex gap-2 overflow-x-auto pb-1 sm:flex-wrap sm:overflow-visible">
        {[
          { id: "overview", label: "Analytics", icon: BarChart3 },
          { id: "docs", label: "Documents & RAG", icon: Database },
          { id: "announcements", label: "Announcements", icon: BellRing },
          { id: "faqs", label: "FAQs", icon: HelpCircle },
          { id: "feedback", label: "Feedback", icon: MessageSquare },
          ...(user.role !== "content_admin" ? [{ id: "audit", label: "Audit & Privacy", icon: Settings }] : []),
        ].map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id as typeof tab)}
              className={`inline-flex shrink-0 whitespace-nowrap items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-bold transition-all ${
                tab === t.id
                  ? "bg-[#2878E5] text-white shadow-soft"
                  : "bg-white border border-[#DCE8F7] text-[#354E6E] hover:bg-[#EBF3FC]"
              }`}
            >
              <Icon className="h-3.5 w-3.5" /> {t.label}
            </button>
          );
        })}
      </div>

      {/* OVERVIEW / ANALYTICS */}
      {tab === "overview" && analytics && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { label: "Total Interactions", value: analytics.totals.interactions, color: "#2878E5" },
              { label: "Approved Docs / Chunks", value: `${analytics.totals.approved_documents} / ${analytics.totals.total_chunks}`, color: "#18B6A4" },
              { label: "Avg Quiz Score", value: `${analytics.totals.avg_quiz_score_pct}%`, color: "#8067E8" },
              { label: "PII Events Blocked", value: analytics.totals.blocked_pii_events, color: "#FFC857" },
            ].map((k) => (
              <div key={k.label} className="cm-card p-5 border-t-4" style={{ borderTopColor: k.color }}>
                <div className="text-xs font-semibold text-[#5A7391]">{k.label}</div>
                <div className="mt-2 text-3xl font-extrabold text-[#142B4A]">{k.value}</div>
              </div>
            ))}
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="cm-card p-5">
              <h2 className="text-sm font-bold text-[#142B4A] mb-4 flex items-center gap-2">
                <Activity className="h-4 w-4 text-[#2878E5]" /> 14-Day Aggregate Usage Trend
              </h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={analytics.daily_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5EFFA" />
                    <XAxis dataKey="date" tickFormatter={(v) => v.slice(5)} fontSize={11} />
                    <YAxis fontSize={11} />
                    <Tooltip />
                    <Area type="monotone" dataKey="count" stroke="#2878E5" fill="#2878E5" fillOpacity={0.18} strokeWidth={2.5} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="cm-card p-5">
              <h2 className="text-sm font-bold text-[#142B4A] mb-4">Usage by Module</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.by_module}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5EFFA" />
                    <XAxis dataKey="name" fontSize={11} />
                    <YAxis fontSize={11} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#18B6A4" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="cm-card p-5">
              <h2 className="text-sm font-bold text-[#142B4A] mb-3">Queries by Language (EN / ML / KN)</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={analytics.by_language} dataKey="count" nameKey="name" outerRadius={80} label>
                      {analytics.by_language.map((_, idx) => (
                        <Cell key={idx} fill={CHART_COLORS[idx % CHART_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="cm-card p-5">
              <h2 className="text-sm font-bold text-[#142B4A] mb-3">Myth-Check Verdict Breakdown</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.myth_verdicts} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5EFFA" />
                    <XAxis type="number" fontSize={11} />
                    <YAxis dataKey="name" type="category" width={90} fontSize={11} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#8067E8" radius={[0, 8, 8, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
          <p className="text-xs text-[#5A7391]">{analytics.privacy_note}</p>
        </div>
      )}

      {/* DOCUMENTS & RAG */}
      {tab === "docs" && (
        <div className="space-y-6">
          {canWriteContent && (
            <div className="cm-card p-6">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
                <h2 className="text-base font-bold text-[#142B4A] flex items-center gap-2">
                  <Upload className="h-4 w-4 text-[#2878E5]" /> Ingest Approved Reference Document
                </h2>
                <button
                  type="button"
                  onClick={async () => {
                    const r = await apiRequest<{ total_chunks: number }>("/admin/documents/reindex", { method: "POST" }, true);
                    notify(`Re-indexed ${r.total_chunks} chunks across vector store.`);
                    loadAll();
                  }}
                  className="cm-btn-secondary text-xs py-1.5"
                >
                  <RefreshCw className="h-3.5 w-3.5" /> Re-index All
                </button>
              </div>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  try {
                    await apiRequest("/admin/documents", {
                      method: "POST",
                      body: JSON.stringify({ ...docForm, status: isSuperAdmin ? "approved" : "draft", is_demo: true }),
                    }, true);
                    setDocForm({ title: "", source_org: "Census Reference (DEMO)", category: "basics", version: "1.0", raw_content: "" });
                    notify("Document ingested & chunked into RAG store.");
                    loadAll();
                  } catch (err) {
                    notify(err instanceof Error ? err.message : "Failed to ingest");
                  }
                }}
                className="grid gap-3 md:grid-cols-2"
              >
                <input className="cm-input" placeholder="Document Title" required value={docForm.title} onChange={(e) => setDocForm({ ...docForm, title: e.target.value })} />
                <input className="cm-input" placeholder="Version (e.g. 1.0)" value={docForm.version} onChange={(e) => setDocForm({ ...docForm, version: e.target.value })} />
                <textarea className="cm-input md:col-span-2" rows={3} placeholder="Paste clean public census awareness text (no PII)..." required minLength={20} value={docForm.raw_content} onChange={(e) => setDocForm({ ...docForm, raw_content: e.target.value })} />
                <button type="submit" className="cm-btn-primary md:w-fit">Ingest &amp; Chunk Document</button>
              </form>

              <div className="mt-6 border-t border-[#E6EFFA] pt-5">
                <h3 className="text-sm font-bold text-[#142B4A] mb-2">
                  Upload PDF / TXT / MD Manual into Chatbot Knowledge Base
                </h3>
                <form
                  onSubmit={async (e) => {
                    e.preventDefault();
                    if (!pdfFile) return;
                    setUploadingPdf(true);
                    try {
                      const fd = new FormData();
                      fd.append("title", pdfTitle.trim() || pdfFile.name.replace(/\.[^.]+$/, ""));
                      fd.append("source_org", "Uploaded Census Manual");
                      fd.append("category", "manual");
                      fd.append("language", "en");
                      fd.append("version", "2027.1");
                      fd.append("status", isSuperAdmin || canReview ? "approved" : "draft");
                      fd.append("file", pdfFile);
                      const res = await apiRequest<{ chunk_count: number; status: string }>(
                        "/admin/documents/upload",
                        { method: "POST", body: fd },
                        true
                      );
                      setPdfFile(null);
                      setPdfTitle("");
                      notify(`Uploaded & indexed ${res.chunk_count} chunks (${res.status}).`);
                      loadAll();
                    } catch (err) {
                      notify(err instanceof Error ? err.message : "Upload failed");
                    } finally {
                      setUploadingPdf(false);
                    }
                  }}
                  className="grid gap-3 md:grid-cols-3 items-center"
                >
                  <input
                    className="cm-input"
                    placeholder="Manual Title (e.g. English Census Manual 2027)"
                    value={pdfTitle}
                    onChange={(e) => setPdfTitle(e.target.value)}
                  />
                  <input
                    type="file"
                    accept=".pdf,.txt,.md"
                    required
                    onChange={(e) => setPdfFile(e.target.files?.[0] || null)}
                    className="text-xs text-[#47607E] file:mr-3 file:rounded-xl file:border-0 file:bg-[#EBF3FC] file:px-3 file:py-2 file:text-xs file:font-bold file:text-[#2878E5]"
                  />
                  <button type="submit" disabled={uploadingPdf || !pdfFile} className="cm-btn-navy md:w-fit">
                    <Upload className="h-4 w-4" />
                    {uploadingPdf ? "Indexing PDF..." : "Upload & Train RAG"}
                  </button>
                </form>
              </div>
            </div>
          )}

          <div className="cm-card overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-[#DCE8F7] bg-[#F7FAFE] text-[#47607E]">
                <tr>
                  <th className="p-3 font-bold">Title</th>
                  <th className="p-3 font-bold">Ver</th>
                  <th className="p-3 font-bold">Chunks</th>
                  <th className="p-3 font-bold">Status</th>
                  {canReview && <th className="p-3 font-bold">Actions</th>}
                </tr>
              </thead>
              <tbody className="divide-y divide-[#EDF3FA]">
                {docs.map((d) => (
                  <tr key={d.id}>
                    <td className="p-3 font-semibold text-[#142B4A]">
                      <div className="flex items-center gap-2"><FileText className="h-3.5 w-3.5 text-[#2878E5]" />{d.title}</div>
                    </td>
                    <td className="p-3">v{d.version}</td>
                    <td className="p-3">{d.chunk_count}</td>
                    <td className="p-3">
                      <span className={`rounded-full px-2.5 py-0.5 font-bold capitalize ${
                        d.status === "approved" ? "bg-[#18B6A4]/15 text-[#0F7B6E]" : "bg-[#FFC857]/25 text-[#7A5200]"
                      }`}>{d.status}</span>
                    </td>
                    {canReview && (
                      <td className="p-3 space-x-2 whitespace-nowrap">
                        {d.status !== "approved" && (
                          <button type="button" onClick={async () => {
                            await apiRequest(`/admin/documents/${d.id}/status`, { method: "PATCH", body: JSON.stringify({ status: "approved" }) }, true);
                            notify("Document approved for RAG.");
                            loadAll();
                          }} className="font-bold text-[#18B6A4] hover:underline">Approve</button>
                        )}
                        {d.status !== "archived" && (
                          <button type="button" onClick={async () => {
                            await apiRequest(`/admin/documents/${d.id}/status`, { method: "PATCH", body: JSON.stringify({ status: "archived" }) }, true);
                            notify("Document archived.");
                            loadAll();
                          }} className="font-bold text-[#5A7391] hover:underline">Archive</button>
                        )}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ANNOUNCEMENTS WORKFLOW */}
      {tab === "announcements" && (
        <div className="space-y-6">
          {canWriteContent && (
            <div className="cm-card p-6">
              <h2 className="text-base font-bold text-[#142B4A] mb-3">Create Announcement Draft (DEMO)</h2>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  await apiRequest("/admin/announcements", {
                    method: "POST",
                    body: JSON.stringify({
                      title_en: annTitle,
                      summary_en: annSummary,
                      body_en: annSummary,
                      title_ml: `[ML] ${annTitle}`,
                      summary_ml: annSummary,
                      body_ml: annSummary,
                      title_kn: `[KN] ${annTitle}`,
                      summary_kn: annSummary,
                      body_kn: annSummary,
                    }),
                  }, true);
                  setAnnTitle("");
                  setAnnSummary("");
                  notify("Draft created. Submit for Reviewer approval.");
                  loadAll();
                }}
                className="grid gap-3 md:grid-cols-2"
              >
                <input className="cm-input" placeholder="Announcement Title (EN)" required value={annTitle} onChange={(e) => setAnnTitle(e.target.value)} />
                <input className="cm-input" placeholder="Summary / Body" required value={annSummary} onChange={(e) => setAnnSummary(e.target.value)} />
                <button type="submit" className="cm-btn-primary md:w-fit">Save Draft</button>
              </form>
            </div>
          )}

          <div className="space-y-3">
            {anns.map((a) => (
              <div key={a.id} className="cm-card p-5 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <div className="flex items-center gap-2 text-xs">
                    <span className={`rounded-full px-2.5 py-0.5 font-bold capitalize ${
                      a.status === "published" ? "bg-[#18B6A4]/15 text-[#0F7B6E]" :
                      a.status === "pending_review" ? "bg-[#FFC857]/30 text-[#7A5200]" : "bg-[#EBF3FC] text-[#2878E5]"
                    }`}>{a.status.replace("_", " ")}</span>
                    <span className="text-[#5A7391]">v{a.version} • {a.history.length} revisions</span>
                  </div>
                  <h3 className="mt-1.5 text-sm font-bold text-[#142B4A]">{a.title_en}</h3>
                </div>
                <div className="flex flex-wrap gap-2 text-xs font-bold">
                  {canWriteContent && a.status === "draft" && (
                    <button type="button" onClick={async () => {
                      await apiRequest(`/admin/announcements/${a.id}/review`, { method: "POST", body: JSON.stringify({ action: "submit" }) }, true);
                      notify("Submitted for review.");
                      loadAll();
                    }} className="cm-btn-secondary py-1.5 text-xs">Submit for Review</button>
                  )}
                  {canReview && a.status !== "published" && (
                    <button type="button" onClick={async () => {
                      await apiRequest(`/admin/announcements/${a.id}/review`, { method: "POST", body: JSON.stringify({ action: "approve", reviewer_note: "Approved in admin console." }) }, true);
                      notify("Announcement published.");
                      loadAll();
                    }} className="cm-btn-primary py-1.5 text-xs">Approve &amp; Publish</button>
                  )}
                  {canReview && a.status === "published" && (
                    <button type="button" onClick={async () => {
                      await apiRequest(`/admin/announcements/${a.id}/review`, { method: "POST", body: JSON.stringify({ action: "archive" }) }, true);
                      notify("Announcement archived.");
                      loadAll();
                    }} className="cm-btn-secondary py-1.5 text-xs">Archive</button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* FAQS */}
      {tab === "faqs" && (
        <div className="space-y-6">
          {canWriteContent && (
            <div className="cm-card p-6">
              <h2 className="text-base font-bold text-[#142B4A] mb-3">Add Multilingual FAQ</h2>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  await apiRequest("/admin/faqs", {
                    method: "POST",
                    body: JSON.stringify({
                      category: "general",
                      question_en: faqQ, answer_en: faqA,
                      question_ml: faqQ, answer_ml: faqA,
                      question_kn: faqQ, answer_kn: faqA,
                    }),
                  }, true);
                  setFaqQ("");
                  setFaqA("");
                  notify("FAQ added.");
                  loadAll();
                }}
                className="grid gap-3 md:grid-cols-2"
              >
                <input className="cm-input" placeholder="Question" required value={faqQ} onChange={(e) => setFaqQ(e.target.value)} />
                <input className="cm-input" placeholder="Grounded Answer" required value={faqA} onChange={(e) => setFaqA(e.target.value)} />
                <button type="submit" className="cm-btn-primary md:w-fit">Add FAQ</button>
              </form>
            </div>
          )}
          <div className="space-y-2.5">
            {faqs.map((f) => (
              <div key={f.id} className="cm-card p-4 flex items-start justify-between gap-4">
                <div>
                  <div className="text-sm font-bold text-[#142B4A]">{f.question_en}</div>
                  <p className="mt-1 text-xs text-[#4D6684]">{f.answer_en}</p>
                </div>
                {canWriteContent && (
                  <button
                    type="button"
                    onClick={async () => {
                      await apiRequest(`/admin/faqs/${f.id}`, { method: "DELETE" }, true);
                      notify("FAQ removed.");
                      loadAll();
                    }}
                    className="rounded-lg p-2 text-red-600 hover:bg-red-50"
                    aria-label="Delete FAQ"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* FEEDBACK */}
      {tab === "feedback" && fbBundle && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="cm-card p-5 space-y-3">
            <h2 className="text-sm font-bold text-[#142B4A]">User Ratings &amp; Feedback ({fbBundle.feedback.length})</h2>
            {fbBundle.feedback.map((f) => (
              <div key={f.id} className="rounded-xl border border-[#E6EFFA] bg-[#F8FBFF] p-3 text-xs">
                <div className="flex items-center justify-between font-bold text-[#142B4A]">
                  <span>{f.module} ({f.language.toUpperCase()}) • {"★".repeat(f.rating)}</span>
                  {f.status !== "reviewed" && (canReview || canWriteContent) ? (
                    <button
                      type="button"
                      onClick={async () => {
                        await apiRequest(`/admin/feedback/${f.id}/review`, { method: "PATCH" }, true);
                        loadAll();
                      }}
                      className="text-[#2878E5] hover:underline"
                    >
                      Mark reviewed
                    </button>
                  ) : (
                    <span className="text-[#18B6A4] capitalize">{f.status}</span>
                  )}
                </div>
                {f.comment && <p className="mt-1 text-[#47607E]">{f.comment}</p>}
              </div>
            ))}
          </div>
          <div className="cm-card p-5 space-y-3">
            <h2 className="text-sm font-bold text-[#142B4A]">Safe Contact Inquiries ({fbBundle.inquiries.length})</h2>
            {fbBundle.inquiries.length === 0 ? (
              <p className="text-xs text-[#5A7391]">No contact inquiries yet.</p>
            ) : (
              fbBundle.inquiries.map((i) => (
                <div key={i.id} className="rounded-xl border border-[#E6EFFA] bg-[#F8FBFF] p-3 text-xs">
                  <div className="font-bold text-[#142B4A]">{i.topic} ({i.language.toUpperCase()})</div>
                  <p className="mt-1 text-[#47607E]">{i.message}</p>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* AUDIT & PRIVACY SETTINGS */}
      {tab === "audit" && (
        <div className="space-y-6">
          {settingsBundle && (
            <div className="cm-card p-6">
              <h2 className="text-base font-bold text-[#142B4A] mb-3">Runtime Providers &amp; Retention Policy</h2>
              <div className="grid gap-3 sm:grid-cols-3 text-xs mb-5">
                {Object.entries(settingsBundle.runtime).map(([k, v]) => (
                  <div key={k} className="rounded-xl bg-[#F2F7FD] p-3">
                    <div className="text-[#5A7391] uppercase font-bold text-[10px]">{k}</div>
                    <div className="mt-0.5 font-mono font-bold text-[#142B4A]">{String(v)}</div>
                  </div>
                ))}
              </div>
              {isSuperAdmin && (
                <div className="flex flex-wrap items-center gap-3 border-t border-[#E6EFFA] pt-4">
                  <label className="text-xs font-bold text-[#142B4A]">Log Retention (days):</label>
                  <input value={retentionDays} onChange={(e) => setRetentionDays(e.target.value)} className="cm-input w-24 py-1.5" type="number" min={7} max={365} />
                  <button
                    type="button"
                    onClick={async () => {
                      await apiRequest("/admin/settings/retention_days", { method: "PUT", body: JSON.stringify({ value: retentionDays }) }, true);
                      notify("Retention policy updated.");
                    }}
                    className="cm-btn-secondary py-1.5 text-xs"
                  >
                    Save Policy
                  </button>
                  <button
                    type="button"
                    onClick={async () => {
                      const r = await apiRequest<{ purged_records: number }>("/admin/retention/purge", { method: "POST" }, true);
                      notify(`Purged ${r.purged_records} expired logs.`);
                    }}
                    className="cm-btn-navy py-1.5 text-xs"
                  >
                    Run Retention Purge
                  </button>
                </div>
              )}
            </div>
          )}

          <div className="cm-card overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-[#DCE8F7] bg-[#F7FAFE] text-[#47607E]">
                <tr>
                  <th className="p-3 font-bold">Actor</th>
                  <th className="p-3 font-bold">Role</th>
                  <th className="p-3 font-bold">Action</th>
                  <th className="p-3 font-bold">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#EDF3FA]">
                {audits.map((l) => (
                  <tr key={l.id}>
                    <td className="p-3 font-mono">{l.actor_email}</td>
                    <td className="p-3 capitalize">{l.actor_role}</td>
                    <td className="p-3 font-bold text-[#2878E5]">{l.action}</td>
                    <td className="p-3 text-[#47607E]">{l.details}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
