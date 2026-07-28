"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { api, type School } from "@/lib/api";

export default function Home() {
  const router = useRouter();
  const [schools, setSchools] = useState<School[]>([]);
  const [name, setName] = useState("");
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<School[]>("/schools")
      .then(setSchools)
      .catch(() => setError("Backend'e ulaşılamadı — API 8000 portunda çalışıyor mu?"));
  }, []);

  async function createSchool(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    setCreating(true);
    setError(null);
    try {
      const school = await api<School>("/schools", {
        method: "POST",
        body: JSON.stringify({ name: name.trim() }),
      });
      router.push(`/schools/${school.id}`);
    } catch (err) {
      setError((err as Error).message);
      setCreating(false);
    }
  }

  return (
    <main className="container">
      <header className="header">
        <h1>Ders Programı</h1>
        <p>Okullarınızı yönetin ve otomatik haftalık program üretin</p>
      </header>

      <section className="card">
        <h2 className="section-title">Yeni Okul</h2>
        <form className="inline-form" onSubmit={createSchool}>
          <input
            className="input"
            placeholder="Okul adı"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <button className="btn" disabled={creating}>
            {creating ? "Oluşturuluyor…" : "Oluştur"}
          </button>
        </form>
        {error && <p className="error-text">{error}</p>}
      </section>

      <section>
        <h2 className="section-title">Kayıtlı Okullar</h2>
        {schools.length === 0 ? (
          <p className="muted">Henüz okul yok. Yukarıdan bir okul oluşturun.</p>
        ) : (
          <div className="school-grid">
            {schools.map((s) => (
              <Link key={s.id} href={`/schools/${s.id}`} className="school-card">
                <span className="school-name">{s.name}</span>
                <span className="school-cta">Yönet →</span>
              </Link>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
