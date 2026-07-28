const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type School = { id: number; name: string; created_at: string };
export type GradeGroup = { id: number; name: string; min_grade: number; max_grade: number };
export type Subject = { id: number; name: string; kind: "CORE" | "FREE" };
export type Teacher = {
  id: number;
  name: string;
  subject_id: number;
  grade_group_id: number | null;
  max_hours: number;
};
export type SchoolClass = { id: number; grade: number; section: string };
export type CurriculumEntry = {
  id: number;
  grade_group_id: number;
  subject_id: number;
  weekly_hours: number;
};
export type Schedule = { id: number; status: string; created_at: string };
export type Entry = {
  school_class_id: number;
  day: number;
  period: number;
  subject_id: number;
  teacher_id: number;
};

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}
