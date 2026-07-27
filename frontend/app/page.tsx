"use client";

import { useEffect, useMemo, useState } from "react";

import { api, type Entry, type Schedule, type SchoolClass, type Subject, type Teacher } from "@/lib/api";

const DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"];
const PERIODS = [1, 2, 3, 4, 5, 6, 7, 8];

function subjectColor(id: number): React.CSSProperties {
  const hue = (id * 47) % 360;
  return {
    background: `hsl(${hue} 70% 95%)`,
    color: `hsl(${hue} 55% 32%)`,
    borderColor: `hsl(${hue} 60% 88%)`,
  };
}

export default function Home() {
  const [classes, setClasses] = useState<SchoolClass[]>([]);
  const [subjects, setSubjects] = useState<Record<number, string>>({});
  const [teachers, setTeachers] = useState<Record<number, string>>({});
  const [schedule, setSchedule] = useState<Schedule | null>(null);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [selectedClass, setSelectedClass] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const [cls, subs, teas] = await Promise.all([
          api<SchoolClass[]>("/school-classes"),
          api<Subject[]>("/subjects"),
          api<Teacher[]>("/teachers"),
        ]);
        cls.sort((a, b) => a.grade - b.grade || a.section.localeCompare(b.section));
        setClasses(cls);
        setSubjects(Object.fromEntries(subs.map((s) => [s.id, s.name])));
        setTeachers(Object.fromEntries(teas.map((t) => [t.id, t.name])));
        if (cls.length) setSelectedClass(cls[0].id);
      } catch {
        setError("Backend'e ulaşılamadı — API 8000 portunda çalışıyor mu?");
      }
    })();
  }, []);

  async function generate() {
    setLoading(true);
    setError(null);
    try {
      const created = await api<Schedule>("/schedules", { method: "POST" });
      setSchedule(created);
      setEntries(created.status === "OK" ? await api<Entry[]>(`/schedules/${created.id}/entries`) : []);
    } catch {
      setError("Program üretilemedi.");
    } finally {
      setLoading(false);
    }
  }

  const grid = useMemo(() => {
    const map: Record<string, Entry> = {};
    for (const e of entries) {
      if (e.school_class_id === selectedClass) map[`${e.period}-${e.day}`] = e;
    }
    return map;
  }, [entries, selectedClass]);

  return (
    <main className="container">
      <header className="header">
        <h1>Ders Programı</h1>
        <p>Otomatik haftalık okul ders programı oluşturucu</p>
      </header>

      <section className="toolbar card">
        <button className="btn" onClick={generate} disabled={loading}>
          {loading ? "Oluşturuluyor…" : "Program Oluştur"}
        </button>
        {schedule && (
          <span className={`badge ${schedule.status === "OK" ? "ok" : "bad"}`}>
            {schedule.status === "OK"
              ? `Program #${schedule.id} hazır`
              : "Üretilemedi — öğretmen havuzu yetersiz"}
          </span>
        )}
        <div className="spacer" />
        {schedule?.status === "OK" && classes.length > 0 && (
          <label className="select-wrap">
            Sınıf
            <select
              value={selectedClass ?? ""}
              onChange={(e) => setSelectedClass(Number(e.target.value))}
            >
              {classes.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.grade}-{c.section}
                </option>
              ))}
            </select>
          </label>
        )}
      </section>

      {error && <div className="card error">{error}</div>}

      {schedule?.status === "OK" ? (
        <section className="card grid-card">
          <table className="grid">
            <thead>
              <tr>
                <th className="corner">Saat</th>
                {DAYS.map((d) => (
                  <th key={d}>{d}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {PERIODS.map((p) => (
                <tr key={p}>
                  <th className="period">{p}</th>
                  {DAYS.map((_, di) => {
                    const e = grid[`${p}-${di + 1}`];
                    return (
                      <td key={di}>
                        {e && (
                          <div className="cell" style={subjectColor(e.subject_id)}>
                            <span className="subj">{subjects[e.subject_id]}</span>
                            <span className="teacher">{teachers[e.teacher_id]}</span>
                          </div>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ) : (
        !error && (
          <section className="card empty">
            <p>
              Henüz program yok. <strong>Program Oluştur</strong>&apos;a basın.
            </p>
          </section>
        )
      )}
    </main>
  );
}
