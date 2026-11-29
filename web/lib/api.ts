export type Student = {
  id: string; firstName: string; lastName: string; grade: string; track: "regular" | "special";
  diagnosis: string; strengths: string; difficulties: string; goals: string;
};
export type Source = { id: number; source: string; score: number };
export type Generated = { answer: string; grounded: boolean; sources: Source[]; student_ref: string };
export type AuditEvent = { id: number; eventId: string; studentRef: string; kind: string; grounded: boolean; receivedAt: string };
export type Stats = { total: number; ungrounded: number; groundedRate: number };

async function call<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, { ...init, headers: { "content-type": "application/json" }, cache: "no-store" });
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  return res.json();
}
const post = <T,>(url: string, body: unknown) => call<T>(url, { method: "POST", body: JSON.stringify(body) });

export const api = {
  saveStudent: (s: Student) => post<{ ok: boolean }>("/api/ai/students", s),
  searchStudents: (q: string) => call<Student[]>(`/api/ai/students/search?q=${encodeURIComponent(q)}`),
  ingest: (source: string, text: string) => post<{ chunks: number }>("/api/ai/ingest", { source, text }),
  generate: (student_id: string, kind: string, language: string, extra: string) =>
    post<Generated>("/api/ai/generate", { student_id, kind, language, extra }),
  ingestFile: async (file: File) => {
    const body = new FormData();
    body.append("file", file);
    const res = await fetch("/api/ai/ingest/file", { method: "POST", body });
    if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
    return (await res.json()) as { chunks: number };
  },
  stats: () => call<Stats>("/api/audit/stats"),
  events: () => call<AuditEvent[]>("/api/audit?limit=10"),
};
