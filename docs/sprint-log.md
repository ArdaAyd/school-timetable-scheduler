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

**Öğrenilen**
- Requirement analizinde örnek çıktı ≠ kural; çelişki varsa kural otorite (ya da karar iste).
- K1 (günde toplam 2 saat) 10 saatlik dersleri deterministik hale getiriyor ve
  "3-4 blok yasak" kuralını içine yutuyor → daha az bağımsız kısıt.
- "Tek öğretmen/sınıf-ders" + "24 saat" → minimum ~66 öğretmen fizibilite tabanı.

**Sonraki hedef**
- Sprint 1 issue'larını GitHub'a aç (aşağıdaki liste).
- İlk kod işi: Alembic kurulumu + ORM modelleri (ADR-0003) + seed data.
- İlk feature branch + ilk commit akışını başlat (main'e direkt commit yok).
