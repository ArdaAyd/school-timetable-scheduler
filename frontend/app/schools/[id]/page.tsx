"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState, type CSSProperties, type ReactNode } from "react";

import {
  api,
  type CurriculumEntry,
  type Entry,
  type GradeGroup,
  type Schedule,
  type School,
  type SchoolClass,
  type Subject,
  type Teacher,
} from "@/lib/api";

const TABS = ["Dersler", "Öğretmenler", "Sınıflar", "Müfredat", "Program"] as const;
type Tab = (typeof TABS)[number];

const DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"];
const PERIODS = [1, 2, 3, 4, 5, 6, 7, 8];
const SECTIONS = ["A", "B", "C"];
const GRADES = Array.from({ length: 12 }, (_, i) => i + 1);

function subjectColor(id: number): CSSProperties {
  const hue = (id * 47) % 360;
  return {
    background: `hsl(${hue} 70% 95%)`,
    color: `hsl(${hue} 55% 32%)`,
    borderColor: `hsl(${hue} 60% 88%)`,
  };
}

export default function SchoolWorkspace() {
  const params = useParams<{ id: string }>();
  const schoolId = Number(params.id);
  const base = `/schools/${schoolId}`;

  const [school, setSchool] = useState<School | null>(null);
  const [tab, setTab] = useState<Tab>("Dersler");
  const [gradeGroups, setGradeGroups] = useState<GradeGroup[]>([]);
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [classes, setClasses] = useState<SchoolClass[]>([]);
  const [curriculum, setCurriculum] = useState<CurriculumEntry[]>([]);
  const [error, setError] = useState<string | null>(null);

  const subjectName = (id: number) => subjects.find((s) => s.id === id)?.name ?? `#${id}`;
  const teacherName = (id: number) => teachers.find((t) => t.id === id)?.name ?? `#${id}`;
  const groupName = (id: number | null) =>
    id == null ? "—" : (gradeGroups.find((g) => g.id === id)?.name ?? `#${id}`);

  async function loadAll() {
    try {
      const [sc, gg, sub, tea, cls, cur] = await Promise.all([
        api<School>(base),
        api<GradeGroup[]>("/grade-groups"),
        api<Subject[]>(`${base}/subjects`),
        api<Teacher[]>(`${base}/teachers`),
        api<SchoolClass[]>(`${base}/school-classes`),
        api<CurriculumEntry[]>(`${base}/curriculum-entries`),
      ]);
      setSchool(sc);
      setGradeGroups(gg);
      setSubjects(sub);
      setTeachers(tea);
      setClasses([...cls].sort((a, b) => a.grade - b.grade || a.section.localeCompare(b.section)));
      setCurriculum(cur);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [schoolId]);

  async function add(path: string, body: unknown): Promise<boolean> {
    setError(null);
    try {
      await api(path, { method: "POST", body: JSON.stringify(body) });
      await loadAll();
      return true;
    } catch (e) {
      setError((e as Error).message);
      return false;
    }
  }

  async function remove(path: string) {
    setError(null);
    try {
      await api(path, { method: "DELETE" });
      await loadAll();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <main className="container">
      <div className="crumb">
        <Link href="/">← Okullar</Link>
      </div>
      <header className="header">
        <h1>{school?.name ?? "…"}</h1>
        <p>Okul verilerini yönetin ve haftalık program üretin</p>
      </header>

      <nav className="tabs">
        {TABS.map((t) => (
          <button key={t} className={`tab ${tab === t ? "active" : ""}`} onClick={() => setTab(t)}>
            {t}
          </button>
        ))}
      </nav>

      {error && <div className="card error">{error}</div>}

      {tab === "Dersler" && (
        <div className="stack">
          <SubjectForm onAdd={(body) => add(`${base}/subjects`, body)} />
          <List items={subjects} empty="Henüz ders yok.">
            {(s) => (
              <Row key={s.id} onDelete={() => remove(`${base}/subjects/${s.id}`)}>
                <strong>{s.name}</strong>
                <span className="pill">{s.kind === "CORE" ? "Çekirdek" : "Serbest"}</span>
              </Row>
            )}
          </List>
        </div>
      )}

      {tab === "Öğretmenler" && (
        <div className="stack">
          {subjects.length === 0 ? (
            <div className="card hint">
              Önce <strong>Dersler</strong> sekmesinden ders ekleyin — öğretmenin branşı bu
              derslerden seçilir.
            </div>
          ) : (
            <TeacherForm
              subjects={subjects}
              gradeGroups={gradeGroups}
              onAdd={(body) => add(`${base}/teachers`, body)}
            />
          )}
          <List items={teachers} empty="Henüz öğretmen yok. Önce ders eklemelisiniz.">
            {(t) => (
              <Row key={t.id} onDelete={() => remove(`${base}/teachers/${t.id}`)}>
                <strong>{t.name}</strong>
                <span className="muted">{subjectName(t.subject_id)}</span>
                <span className="pill">{groupName(t.grade_group_id)}</span>
              </Row>
            )}
          </List>
        </div>
      )}

      {tab === "Sınıflar" && (
        <div className="stack">
          <ClassForm onAdd={(body) => add(`${base}/school-classes`, body)} />
          <List items={classes} empty="Henüz sınıf yok.">
            {(c) => (
              <Row key={c.id} onDelete={() => remove(`${base}/school-classes/${c.id}`)}>
                <strong>
                  {c.grade}-{c.section}
                </strong>
              </Row>
            )}
          </List>
        </div>
      )}

      {tab === "Müfredat" && (
        <div className="stack">
          {subjects.length === 0 ? (
            <div className="card hint">
              Önce <strong>Dersler</strong> sekmesinden ders ekleyin — müfredat bu derslerden
              oluşur.
            </div>
          ) : (
            <CurriculumForm
              subjects={subjects}
              gradeGroups={gradeGroups}
              onAdd={(body) => add(`${base}/curriculum-entries`, body)}
            />
          )}
          <List items={curriculum} empty="Henüz müfredat yok. Önce ders eklemelisiniz.">
            {(e) => (
              <Row key={e.id} onDelete={() => remove(`${base}/curriculum-entries/${e.id}`)}>
                <span className="pill">{groupName(e.grade_group_id)}</span>
                <strong>{subjectName(e.subject_id)}</strong>
                <span className="muted">{e.weekly_hours} saat/hafta</span>
              </Row>
            )}
          </List>
        </div>
      )}

      {tab === "Program" && (
        <ScheduleTab
          base={base}
          classes={classes}
          subjectName={subjectName}
          teacherName={teacherName}
        />
      )}
    </main>
  );
}

function List<T>({
  items,
  empty,
  children,
}: {
  items: T[];
  empty: string;
  children: (item: T) => ReactNode;
}) {
  if (items.length === 0) return <p className="muted">{empty}</p>;
  return <div className="rows">{items.map(children)}</div>;
}

function Row({ children, onDelete }: { children: ReactNode; onDelete: () => void }) {
  return (
    <div className="row">
      <div className="row-main">{children}</div>
      <button className="row-delete" onClick={onDelete} aria-label="Sil">
        ×
      </button>
    </div>
  );
}

function SubjectForm({ onAdd }: { onAdd: (body: unknown) => Promise<boolean> }) {
  const [name, setName] = useState("");
  const [kind, setKind] = useState("CORE");
  return (
    <form
      className="inline-form"
      onSubmit={async (e) => {
        e.preventDefault();
        if (!name.trim()) return;
        if (await onAdd({ name: name.trim(), kind })) setName("");
      }}
    >
      <input
        className="input"
        placeholder="Ders adı (ör. Matematik)"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />
      <select className="input" value={kind} onChange={(e) => setKind(e.target.value)}>
        <option value="CORE">Çekirdek (kademeye bağlı)</option>
        <option value="FREE">Serbest (tüm kademeler)</option>
      </select>
      <button className="btn">Ekle</button>
    </form>
  );
}

function TeacherForm({
  subjects,
  gradeGroups,
  onAdd,
}: {
  subjects: Subject[];
  gradeGroups: GradeGroup[];
  onAdd: (body: unknown) => Promise<boolean>;
}) {
  const [name, setName] = useState("");
  const [subjectId, setSubjectId] = useState<number | "">("");
  const [gradeGroupId, setGradeGroupId] = useState<number | "">("");
  const [maxHours, setMaxHours] = useState(24);
  const selected = subjects.find((s) => s.id === subjectId);
  const needsGroup = selected?.kind === "CORE";

  return (
    <form
      className="inline-form"
      onSubmit={async (e) => {
        e.preventDefault();
        if (!name.trim() || subjectId === "") return;
        const body = {
          name: name.trim(),
          subject_id: subjectId,
          grade_group_id: needsGroup ? (gradeGroupId === "" ? null : gradeGroupId) : null,
          max_hours: maxHours,
        };
        if (await onAdd(body)) setName("");
      }}
    >
      <input
        className="input"
        placeholder="Öğretmen adı"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />
      <select
        className="input"
        value={subjectId}
        onChange={(e) => setSubjectId(e.target.value === "" ? "" : Number(e.target.value))}
      >
        <option value="">Branş…</option>
        {subjects.map((s) => (
          <option key={s.id} value={s.id}>
            {s.name}
          </option>
        ))}
      </select>
      {needsGroup && (
        <select
          className="input"
          value={gradeGroupId}
          onChange={(e) => setGradeGroupId(e.target.value === "" ? "" : Number(e.target.value))}
        >
          <option value="">Kademe…</option>
          {gradeGroups.map((g) => (
            <option key={g.id} value={g.id}>
              {g.name}
            </option>
          ))}
        </select>
      )}
      <input
        className="input input-sm"
        type="number"
        min={1}
        value={maxHours}
        onChange={(e) => setMaxHours(Number(e.target.value))}
        title="Haftalık max saat"
      />
      <button className="btn">Ekle</button>
    </form>
  );
}

function ClassForm({ onAdd }: { onAdd: (body: unknown) => Promise<boolean> }) {
  const [grade, setGrade] = useState(1);
  const [section, setSection] = useState("A");
  return (
    <form
      className="inline-form"
      onSubmit={async (e) => {
        e.preventDefault();
        await onAdd({ grade, section });
      }}
    >
      <select className="input" value={grade} onChange={(e) => setGrade(Number(e.target.value))}>
        {GRADES.map((g) => (
          <option key={g} value={g}>
            {g}. sınıf
          </option>
        ))}
      </select>
      <select className="input" value={section} onChange={(e) => setSection(e.target.value)}>
        {SECTIONS.map((s) => (
          <option key={s} value={s}>
            {s} şubesi
          </option>
        ))}
      </select>
      <button className="btn">Ekle</button>
    </form>
  );
}

function CurriculumForm({
  subjects,
  gradeGroups,
  onAdd,
}: {
  subjects: Subject[];
  gradeGroups: GradeGroup[];
  onAdd: (body: unknown) => Promise<boolean>;
}) {
  const [gradeGroupId, setGradeGroupId] = useState<number | "">("");
  const [subjectId, setSubjectId] = useState<number | "">("");
  const [hours, setHours] = useState(2);
  return (
    <form
      className="inline-form"
      onSubmit={async (e) => {
        e.preventDefault();
        if (gradeGroupId === "" || subjectId === "") return;
        await onAdd({ grade_group_id: gradeGroupId, subject_id: subjectId, weekly_hours: hours });
      }}
    >
      <select
        className="input"
        value={gradeGroupId}
        onChange={(e) => setGradeGroupId(e.target.value === "" ? "" : Number(e.target.value))}
      >
        <option value="">Kademe…</option>
        {gradeGroups.map((g) => (
          <option key={g.id} value={g.id}>
            {g.name}
          </option>
        ))}
      </select>
      <select
        className="input"
        value={subjectId}
        onChange={(e) => setSubjectId(e.target.value === "" ? "" : Number(e.target.value))}
      >
        <option value="">Ders…</option>
        {subjects.map((s) => (
          <option key={s.id} value={s.id}>
            {s.name}
          </option>
        ))}
      </select>
      <input
        className="input input-sm"
        type="number"
        min={1}
        value={hours}
        onChange={(e) => setHours(Number(e.target.value))}
        title="Haftalık saat"
      />
      <button className="btn">Ekle</button>
    </form>
  );
}

function ScheduleTab({
  base,
  classes,
  subjectName,
  teacherName,
}: {
  base: string;
  classes: SchoolClass[];
  subjectName: (id: number) => string;
  teacherName: (id: number) => string;
}) {
  const [schedule, setSchedule] = useState<Schedule | null>(null);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [selectedClass, setSelectedClass] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (classes.length && selectedClass == null) setSelectedClass(classes[0].id);
  }, [classes, selectedClass]);

  async function generate() {
    setLoading(true);
    setError(null);
    try {
      const created = await api<Schedule>(`${base}/schedules`, { method: "POST" });
      setSchedule(created);
      setEntries(
        created.status === "OK" ? await api<Entry[]>(`${base}/schedules/${created.id}/entries`) : [],
      );
    } catch (e) {
      setError((e as Error).message);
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
    <div className="stack">
      <div className="toolbar card">
        <button className="btn" onClick={generate} disabled={loading}>
          {loading ? "Oluşturuluyor…" : "Program Oluştur"}
        </button>
        {schedule && (
          <span className={`badge ${schedule.status === "OK" ? "ok" : "bad"}`}>
            {schedule.status === "OK"
              ? `Program #${schedule.id} hazır`
              : "Üretilemedi — veriler eksik veya öğretmen yetersiz"}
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
      </div>

      {error && <div className="card error">{error}</div>}

      {schedule?.status === "OK" ? (
        <div className="card grid-card">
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
                            <span className="subj">{subjectName(e.subject_id)}</span>
                            <span className="teacher">{teacherName(e.teacher_id)}</span>
                          </div>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        !error && (
          <div className="card empty">
            <p>
              Program üretmek için <strong>Program Oluştur</strong>&apos;a basın.
            </p>
          </div>
        )
      )}
    </div>
  );
}
