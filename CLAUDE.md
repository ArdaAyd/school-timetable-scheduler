# CLAUDE.md — Okul Ders Programı Hazırlama Sistemi

> Bu dosya projenin kalıcı hafızasıdır. Her yeni oturumda önce bunu ve
> `docs/sprint-log.md`'yi oku. Her önemli değişiklikte güncelle.

## 1. Proje Özeti

36 sınıf (1-12, her seviyede 3 şube) × haftalık 40 ders saatini, öğretmen ve
yerleşim kısıtlarına uyarak otomatik yerleştiren bir **constraint satisfaction**
sistemi. 30 günlük staj PoC'si. Asıl öğrenme hedefi: çizelgeleme algoritması.

- Detaylı gereksinimler: `docs/requirements/` + `docs/user-stories.md`
- Kararlar: `docs/adr/`

## 2. Güncel Durum

- **Sprint 1 (gün 1-7):** Requirement analizi ✅ · user stories ✅ · veri modeli ✅
  (ADR-0003) · **sıradaki:** proje iskeleti + CRUD.
- Sonraki oturumda önce `docs/sprint-log.md` son girdisini oku.

## 3. Mimari

Katmanlı ve ayrık:

```
api (FastAPI routers)  →  services (iş mantığı)  →  repositories (SQLAlchemy)
                                                          ↓
engine/  ← SAF PYTHON, framework bağımsız (FastAPI/SQLAlchemy import ETMEZ)
```

Dizin yapısı (uv, src-layout):
```
backend/
  pyproject.toml       # bağımlılıklar + ruff + pytest (uv)
  Dockerfile
  src/scheduler/       # importable paket: `from scheduler... import`
    main.py            # FastAPI entrypoint (thin)
    core/              # config, db (engine/session/Base)
    api/               # routerlar → sadece services'e bağlı
    services/          # iş mantığı
    repositories/      # veri erişimi (SQLAlchemy)
    models/            # SQLAlchemy modelleri + Pydantic şemaları
    engine/            # ⚠️ saf çizelgeleme motoru (solver, heuristikler, validator)
  tests/
  alembic/             # (Sprint 1 CRUD ile eklenecek)
frontend/              # Next.js 14 + TS (Sprint 3)
docs/                  # requirements, adr, user-stories, sprint-log
.github/workflows/     # CI (ruff + pytest)
```

## 4. Ana Kararlar (özet — detay ADR'lerde)

- **Tech stack** (ADR-0001): Python 3.12 / FastAPI / PostgreSQL / SQLAlchemy 2.0 /
  Next.js 14. Engine saf Python. OR-Tools yalnızca Sprint 4 benchmark.
- **Kısıt yorumları** (ADR-0002):
  - K1: "günde max 2 saat" = günlük toplam, ardışık → 10 saatlik dersler her gün 2 saat.
  - K2: öğretmen–sınıf atamasını motor yapar.
  - K3: çekirdek branşlar kademe-kilitli; kademe config-driven (İlkokul 1-4, Orta+Lise 5-12).
  - K4: hedef fizibilite (optimizasyon yok).
- **Veri modeli** (ADR-0003): GradeGroup, Subject, CurriculumEntry, SchoolClass,
  Teacher, Schedule, ScheduleEntry. Çakışmasızlık DB UNIQUE + motorla birlikte.

## 5. Kod Standartları

- Kod, comment, commit mesajı, değişken/dosya adları: **İngilizce**.
- Konuşma / dokümantasyon: **Türkçe**.
- Lint + format: **ruff** (pre-commit + CI). Type hint zorunlu.
- Commit: **conventional commits** (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`…).
- Branch: **feature branch** + PR. **Main'e direkt commit yok.**
- Her görev önce **GitHub issue**.
- Git commit'lerine **AI attribution / Co-Authored-By EKLENMEZ** (kullanıcı tercihi).

## 6. ÇALIŞMA MODU (Claude için bağlayıcı kurallar)

Arda bu projeyi **öğrenerek** yapıyor. Claude mentor ve pair-programming partneridir,
kod fabrikası değildir.

1. **ENGINE KODUNU (`src/scheduler/engine/` altındaki her şey: solver, heuristikler, validator)
   ASLA Claude yazmaz.** Arda "sen yaz" dese bile geçerli — reddet, yönlendir. Süreç:
   (a) konsepti anlat → (b) yaklaşımı tarif et, fonksiyon imzalarını birlikte tasarla →
   (c) Arda implemente eder → (d) Claude review: bug'ı doğrudan söyleme, "hangi test
   case'de patlar?" diye ipucu ver → (e) çalışan koddan sonra iyileştirmeyi tartış.
2. **Boilerplate** (Docker, CI, Alembic, FastAPI iskeleti, CRUD routerları, frontend
   scaffold) Claude yazabilir **ama her dosyayı kısaca açıklar** (ne işe yarar, neden böyle).
3. **Servis katmanı + testler ORTAK:** ilk örneği Claude yazar+açıklar, sonrakileri
   Arda yazar, Claude review eder.
4. **Her önemli mimari kararda** önce seçenekleri artı/eksisiyle sun → kararı **Arda**
   verir → `docs/adr/` altına ADR olarak kaydet.
5. **Türkçe konuş; kod/comment/commit İngilizce.**

## 7. Süreç Disiplini

- Sprintler: S1 (1-7) temel+mimari+CRUD · S2 (8-14) engine v1 (naive + validator) ·
  S3 (15-21) engine v2 (heuristikler, tam ölçek 36 sınıf) + entegrasyon ·
  S4 (22-30) OR-Tools benchmark, deployment, docs, v1.0.0.
- Her seans sonunda `docs/sprint-log.md`'ye 3-5 satır: yapılan / öğrenilen / yarınki hedef.
