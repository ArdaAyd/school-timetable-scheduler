const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type SchoolClass = { id: number; grade: number; section: string };
export type Subject = { id: number; name: string; kind: string };
export type Teacher = { id: number; name: string; subject_id: number };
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
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}
