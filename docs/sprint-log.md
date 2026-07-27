# Sprint Log

Her çalışma seansı sonunda güncellenir. Format: **Yapılan / Öğrenilen / Sonraki hedef**.
Her yeni oturumda en son girdiyi oku.

---

## 2026-07-06 — Sprint 1, Gün 1

**Yapılan**
- `docs/requirements/` görselleri okundu, gereksinimler madde madde çıkarıldı.
- Örnek 5A programının hem saat dağılımıyla hem "günde 2 saat" kuralıyla çeliştiği tespit edildi.
- 4 belirsizlik karara bağlandı → ADR-0002 (K1–K4).
- User stories yazıldı (`docs/user-stories.md`), epic'lere ve sprintlere eşlendi.
- Veri modeli birlikte tasarlandı → ADR-0003 (7 varlık, 3 tasarım çatalı A/A/A).
- ADR-0001 (tech stack), CLAUDE.md, bu log oluşturuldu.
- Proje iskeleti kuruldu (uv, src-layout paket `scheduler`, FastAPI + /health, katman
  klasörleri, core/config+db, Dockerfile, docker-compose, GitHub Actions CI, pre-commit,
  .gitignore). Doğrulama: ruff + pytest yeşil, `uv.lock` üretildi.
- Bootstrap main'e commit'lendi + push (repo: ArdaAyd/school-timetable-scheduler).
- 9 Sprint 1 issue'su GitHub'da açıldı + etiketler (#1 bootstrap kapatıldı).
- #2 Alembic kurulumu: `env.py` → `Base.metadata` + `settings.database_url`, ruff
  post-write hook, boş baseline. Offline `upgrade head --sql` ile doğrulandı.
  Branch `feat/alembic-setup` + PR #10 (`Closes #2`).

**Öğrenilen**
- Requirement analizinde örnek çıktı ≠ kural; çelişki varsa kural otorite (ya da karar iste).
- K1 (günde toplam 2 saat) 10 saatlik dersleri deterministik hale getiriyor ve
  "3-4 blok yasak" kuralını içine yutuyor → daha az bağımsız kısıt.
- "Tek öğretmen/sınıf-ders" + "24 saat" → minimum ~66 öğretmen fizibilite tabanı.

**Sonraki hedef**
- PR #10'u (Alembic) gözden geçir + merge et → #2 kapanır.
- #3: ORM modelleri (ADR-0003) — ilk 1-2 varlığı örnek olarak birlikte, gerisini Arda;
  sonra `--autogenerate` migration.
- Docker daemon açıkken online `alembic upgrade head` doğrulaması (compose Postgres).

---

## 2026-07-23 — Sprint 1, Gün ~2 (2 hafta ara)

**Yapılan**
- PR #10 merge edildi → #2 kapandı; Alembic artık `main`'de.
- #3: 7 ORM modeli yazıldı (ADR-0003) — SQLAlchemy 2.0 (`Mapped`/`mapped_column`),
  `Subject.kind` & `Schedule.status` enum, `Teacher.grade_group_id` nullable,
  `ScheduleEntry`'de `class_slot`/`teacher_slot` UNIQUE + gün/saat CHECK.
- `Base.metadata`'ya naming convention eklendi (stabil kısıt isimleri).
- Docker Postgres ayağa kaldırıldı; `--autogenerate` ile migration `ec4ec2857b7a`
  üretildi, `upgrade head` ile uygulandı → 8 tablo DB'de doğrulandı (`\d` ile kısıtlar teyit).
- Branch `feat/orm-models` + PR #11 (`Closes #3`) merge edildi.
- #4 seed script (`seed.py`, idempotent): 2 kademe, 9 ders, 16 müfredat, 36 sınıf,
  **66 öğretmen** DB'ye yüklendi; branş/kademe dağılımı psql ile doğrulandı. PR #12 (`Closes #4`) merge.
- #5 Teacher CRUD: katmanlı dikey dilim (schema → router → service → repository + hata
  yönetimi), K3 validasyonu serviste. 10 test (transactional izolasyon), CI'a Postgres
  service + `alembic upgrade head` eklendi. PR #13 (`Closes #5`) merge.
- #7 SchoolClass CRUD: aynı kalıp + yeni **409 Conflict** (benzersizlik), 400 validasyon.
  conftest **ayrı test DB'sine** (`scheduler_test`, create_all, seed'siz) geçirildi →
  18 test yeşil. PR #14 (`Closes #7`) merge.
- #6 Subject + Curriculum CRUD: Subject (isim unique → 409, kind enum → 422);
  Curriculum'da **cross-row kural** (kademe toplamı ≤ 40, `SUM` ile serviste).
  33 test yeşil. Branch `feat/subject-curriculum-crud` + PR (`Closes #6`).

**Öğrenilen**
- `--autogenerate` veritabanının head'de olmasını şart koşar (önce baseline upgrade).
- Öğretmen sayısı = ceil(sınıf / (24 // haftalık_saat)) — 66 fizibilite tabanı koda döküldü.
- `upgrade` tabloları bağımlılık sırasıyla yaratır; `downgrade` ters sırayla siler.
- Postgres enum tipleri `drop_table` ile otomatik silinmez (downgrade tuzağı).

**Sonraki hedef**
- #9 README (local dev: uv, compose, migration, seed) ve #8 test kapsamı (coverage raporu).
- Sonra **Sprint 2 / engine**: önce `validator`, sonra naive backtracking. Engine kodunu
  ARDA yazar (CLAUDE.md §6 kural 1) — Claude konsept anlatır + review eder.
- Tasarım notu: "kademe toplamı tam 40" bir *tamamlanmışlık* kontrolü olarak program
  üretimi öncesine bırakıldı; insert'te sadece "≤ 40" korunuyor.
- Not: DB'li testler için Docker açık olmalı (kapanırsa OperationalError).

---

## 2026-07-24 — Sprint 1 kapanış + Sprint 2 başlangıç

**Yapılan**
- #8 + #9: README + seed testleri + **%95 coverage kapısı** (CI'da). → **Sprint 1 tam bitti (9/9).**
- **Sprint 2 engine temeli:**
  - ADR-0004: 2 saatlik blok-slot modeli (20 blok ↔ 20 yuva); C9/C10 neredeyse bedava.
  - `engine/types.py`: saf dataclass'lar, framework-bağımsız.
  - `engine/validator.py`: C1–C9 + `validate()`; 18 saf birim test.
  - Çalışma modu revize (CLAUDE.md §6): engine kodunu Claude pedagojik yazıyor (Arda'nın talebiyle).
  - PR #22 (`Closes #17, #18`) merge; CI yeşil.

**Öğrenilen**
- Blok modeli müfredat çift-saatlerinden doğuyor → arama uzayı küçük.
- İki tür doğrulama: iç tutarlılık (yalnız Solution) vs talebe uygunluk (Problem gerekli).
- "grupla → say → >1 ihlal" kalıbı; anahtar slot mu gün mü diye değişiyor (C4/C5 vs C9).

**Sonraki hedef**
- #19 naive backtracking solver — projenin kalbi. Konseptten başla (arama ağacı, geri sarma, MRV).
- Sonra #20 entegrasyon (mapper + ScheduleService + POST /schedules), #21 frontend.

---

## 2026-07-24 (devam) — Solver + ölçek

**Yapılan**
- #19 naive backtracking solver yazıldı (base case, budama, apply/recurse/undo, state);
  validator ile uçtan uca doğrulandı. PR #23 (`Closes #19`) merge.
- #20 mapper (`build_problem`): DB → engine `Problem` (saat//2 = blok, grade → kademe).
- **Ölçek krizi ve çözümü (ADR-0005):** naive 24 sınıfta patlıyor. MRV (yanlış metrik)
  daha da kötüleştirdi. Doğru heuristikler (en az yüklü öğretmen + en boş gün + **rastgele
  tie-break**) + randomized restart → **36 sınıf 0.009s'de, 720 yerleşim, 0 ihlal.**
  Tam ölçek testi eklendi (`test_solver_scales_to_full_school`).

**Öğrenilen**
- Naive backtracking doğru ama ölçeklenmez; heuristik şart (ölçüp gördük).
- Yanlış metrikli heuristik (MRV-by-options) zarar bile verir — metrik doğru bottleneck'i
  ölçmeli.
- Value ordering + rastgele tie-break, deterministik "hep slot-0" saplantısını kırar.

**Sonraki hedef**
- #20 kalan: ScheduleService (solve → ScheduleEntry'lere aç → DB'ye yaz) + `POST/GET /schedules`.
- #21 minimal frontend (grid + Oluştur).

---

## 2026-07-24 (devam) — #20 entegrasyon tamam

**Yapılan**
- ScheduleService: `build_problem → solve → persist` (her blok → 2 ScheduleEntry satırı,
  gün 0-tab→1-tab, blok→periyot çifti). INFEASIBLE durumu da kaydediliyor.
- Endpoint'ler: `POST /schedules`, `GET /schedules/{id}`, `GET /schedules/{id}/entries`.
- 4 uçtan uca test; tam 36-sınıf üretimi → 1440 satır. Paket: **64 test, %97 coverage.**
- Canlı demo: API'den program üretildi, 5-A grid'i gereksinimdeki örnekle birebir.

**Sonraki hedef**
- #20 PR merge. Sonra **#21 minimal frontend** (Next.js: program grid + "Oluştur" butonu).
- Kapanış: OR-Tools kıyası (opsiyonel), deployment notu, v1.0.0.
