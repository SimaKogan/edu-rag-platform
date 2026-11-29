"use client";
import { useEffect, useState, type ChangeEvent } from "react";
import { dict, LANGS, type Dict, type Lang } from "../lib/i18n";
import { api, type AuditEvent, type Generated, type Stats, type Student } from "../lib/api";

const EMPTY: Student = { id: "", firstName: "", lastName: "", grade: "", track: "regular",
  diagnosis: "", strengths: "", difficulties: "", goals: "" };

function Dashboard({ refreshKey, t }: { refreshKey: number; t: Dict }) {
  const [stats, setStats] = useState<Stats | null>(null);
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [err, setErr] = useState("");

  useEffect(() => {
    let alive = true;
    const load = async () => {
      try {
        const [s, e] = await Promise.all([api.stats(), api.events()]);
        if (alive) { setStats(s); setEvents(e); setErr(""); }
      } catch { if (alive) setErr(t.auditDown); }
    };
    load();
    const kick = refreshKey > 0 ? setTimeout(load, 1200) : undefined; // Kafka event arrives shortly after generation
    const poll = setInterval(load, 5000);
    return () => { alive = false; clearTimeout(kick); clearInterval(poll); };
  }, [refreshKey, t]);

  const rate = stats ? stats.groundedRate : 1;
  return (
    <section className="card">
      <h2>{t.dash}</h2>
      {err && <p className="msg warn">{err}</p>}
      <div className="stats">
        <div className="stat"><b>{stats?.total ?? "–"}</b><span>{t.docs}</span></div>
        <div className="stat"><b className={rate >= 0.95 ? "ok" : "warn"}>{(rate * 100).toFixed(1)}%</b><span>{t.rate}</span></div>
        <div className="stat"><b>{stats?.ungrounded ?? "–"}</b><span>{t.ungrounded}</span></div>
      </div>
      {rate < 0.95 && <p className="warn">{t.below}</p>}
      <table>
        <thead><tr><th>{t.received}</th><th>{t.pseudo}</th><th>{t.kind}</th><th>{t.groundedCol}</th></tr></thead>
        <tbody>
          {events.map((e) => (
            <tr key={e.id}>
              <td>{new Date(e.receivedAt).toLocaleTimeString()}</td><td>{e.studentRef}</td><td>{e.kind}</td>
              <td className={e.grounded ? "ok" : "warn"}>{e.grounded ? t.yes : t.no}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

export default function Home() {
  const [student, setStudent] = useState<Student>(EMPTY);
  const [matches, setMatches] = useState<Student[]>([]);
  const [kb, setKb] = useState({ source: "", text: "" });
  const [kind, setKind] = useState("iep");
  const [language, setLanguage] = useState("English");
  const [extra, setExtra] = useState("");
  const [result, setResult] = useState<Generated | null>(null);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const [tick, setTick] = useState(0);
  const [lang, setLang] = useState<Lang>("en");
  const t = dict[lang];

  useEffect(() => {
    try { const l = localStorage.getItem("lang") as Lang | null; if (l && dict[l]) setLang(l); } catch {}
  }, []);
  useEffect(() => {
    const L = LANGS.find((x) => x.code === lang)!;
    document.documentElement.lang = lang;
    document.documentElement.dir = L.dir;   // RTL layout for Hebrew
    setLanguage(L.doc);                     // generated documents follow the UI language by default
    try { localStorage.setItem("lang", lang); } catch {}
  }, [lang]);

  const field = (k: keyof Student) => (e: ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setStudent({ ...student, [k]: e.target.value });
  const run = async (fn: () => Promise<void>) => {
    setBusy(true); setMsg("");
    try { await fn(); } catch (e) { setMsg(`${t.error}: ${e instanceof Error ? e.message : e}`); } finally { setBusy(false); }
  };
  const valid = student.id && student.firstName && student.lastName;

  return (
    <main>
      <div className="top">
        <h1>EduRAG</h1>
        <select value={lang} onChange={(e) => setLang(e.target.value as Lang)} aria-label="Language">
          {LANGS.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
        </select>
      </div>
      <p className="sub">{t.sub}</p>
      <div className="grid">
        <section className="card">
          <h2>{t.s1}</h2>
          <input placeholder={t.search} onChange={(e) => api.searchStudents(e.target.value).then(setMatches).catch(() => {})} />
          {matches.slice(0, 5).map((m) => (
            <div key={m.id} className="match" onClick={() => setStudent(m)}>{m.id} – {m.firstName} {m.lastName}</div>
          ))}
          <div className="row">
            <div><label>{t.id}</label><input value={student.id} onChange={field("id")} /></div>
            <div><label>{t.grade}</label><input value={student.grade} onChange={field("grade")} /></div>
            <div><label>{t.first}</label><input value={student.firstName} onChange={field("firstName")} /></div>
            <div><label>{t.last}</label><input value={student.lastName} onChange={field("lastName")} /></div>
          </div>
          <label>{t.track}</label>
          <select value={student.track} onChange={field("track")}>
            <option value="regular">{t.regular}</option><option value="special">{t.special}</option>
          </select>
          <label>{t.diagnosis}</label><textarea value={student.diagnosis} onChange={field("diagnosis")} />
          <label>{t.strengths}</label><textarea value={student.strengths} onChange={field("strengths")} />
          <label>{t.difficulties}</label><textarea value={student.difficulties} onChange={field("difficulties")} />
          <label>{t.goals}</label><textarea value={student.goals} onChange={field("goals")} />
          <button disabled={busy || !valid} onClick={() => run(async () => { await api.saveStudent(student); setMsg(t.saved); })}>
            {t.save}
          </button>
        </section>

        <div style={{ display: "grid", gap: 16, alignContent: "start" }}>
          <section className="card">
            <h2>{t.s2}</h2>
            <label>{t.source}</label><input value={kb.source} onChange={(e) => setKb({ ...kb, source: e.target.value })} placeholder="guidelines.md" />
            <label>{t.kbText}</label>
            <textarea value={kb.text} onChange={(e) => setKb({ ...kb, text: e.target.value })} />
            <button disabled={busy || !kb.source || !kb.text}
              onClick={() => run(async () => { const r = await api.ingest(kb.source, kb.text); setMsg(t.ingested(r.chunks)); })}>
              {t.addKb}
            </button>
            <label>{t.upload}</label>
            <input type="file" accept=".pdf,.docx,.txt,.md" disabled={busy}
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) run(async () => { const r = await api.ingestFile(f); setMsg(t.ingestedFile(r.chunks, f.name)); });
                e.target.value = "";
              }} />
          </section>

          <section className="card">
            <h2>{t.s3}</h2>
            <div className="row">
              <div><label>{t.doc}</label>
                <select value={kind} onChange={(e) => setKind(e.target.value)}>
                  <option value="iep">{t.iep}</option><option value="curriculum">{t.curriculum}</option>
                  <option value="report">{t.report}</option>
                </select></div>
              <div><label>{t.language}</label>
                <select value={language} onChange={(e) => setLanguage(e.target.value)}>
                  <option>English</option><option>Hebrew</option><option>Russian</option>
                </select></div>
            </div>
            <label>{t.extra}</label><textarea value={extra} onChange={(e) => setExtra(e.target.value)} />
            <button disabled={busy || !student.id}
              onClick={() => run(async () => { setResult(await api.generate(student.id, kind, language, extra)); setTick((t) => t + 1); })}>
              {busy ? t.working : t.generate}
            </button>
            {result && (
              <>
                <p>
                  <span className={`badge ${result.grounded ? "ok" : "warn"}`}>{result.grounded ? t.grounded : t.notGrounded}</span>{" "}
                  <small>{t.student} {result.student_ref}</small>
                </p>
                <div className="answer" dir="auto">{result.answer}</div>
                <p><small>{t.sources}: {result.sources.map((s) => `[${s.id}] ${s.source} (${s.score})`).join(", ") || t.none}</small></p>
              </>
            )}
          </section>
        </div>
      </div>
      <p className="msg">{msg}</p>
      <Dashboard refreshKey={tick} t={t} />
    </main>
  );
}
