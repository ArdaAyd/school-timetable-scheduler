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
