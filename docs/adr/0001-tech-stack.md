# ADR-0001: Teknoloji Yığını (Tech Stack)

- **Durum:** Kabul edildi
- **Tarih:** 2026-07-06
- **Karar veren:** Arda (mentor eşliğinde)

## Bağlam

30 günlük staj kapsamında, otomatik okul ders programı üreten bir PoC geliştirilecek.
Öğrenme hedefleri: constraint satisfaction / çizelgeleme algoritmaları, veritabanı
modelleme, katmanlı mimari ve yazılım mühendisliği süreç disiplini. Teknoloji seçimi
serbest bırakıldı (istere göre).

## Karar

| Katman | Seçim |
|--------|-------|
| Backend dili | Python 3.12 |
| Web framework | FastAPI + Pydantic |
| Veritabanı | PostgreSQL |
| ORM / migration | SQLAlchemy 2.0 + Alembic |
| Scheduling engine | Saf Python modülü — framework bağımsız, ayrı test edilebilir |
| Frontend | Next.js 14 + TypeScript (minimal: grid + CRUD formları) |
| Test | pytest + coverage; engine için ayrıca hypothesis (property-based) |
| Kalite | ruff (lint + format), pre-commit |
| CI | GitHub Actions (ruff + pytest) |
| Paketleme | Docker Compose (api + db + frontend) |

**Mimari:** Katmanlı ve ayrık — `api (routers)` → `services` → `repositories`,
ve bunlardan **tamamen bağımsız** `engine`. Engine hiçbir FastAPI/SQLAlchemy
import'u içermez; sadece saf Python veri yapıları alır/verir.

## Gerekçe

- **FastAPI**: async, tip-güvenli, Pydantic ile otomatik validasyon ve OpenAPI dokümanı.
- **SQLAlchemy 2.0 + Alembic**: olgun ORM + sürümlenebilir şema geçişleri.
- **Engine'in ayrık olması**: constraint çözücü, HTTP/DB'den bağımsız olarak birim
  ve property-based testlerle sınanabilir; asıl öğrenme hedefi burada.
- **hypothesis**: rastgele senaryolarla "üretilen program hiçbir kuralı ihlal etmiyor"
  invariant'ını test etmek için ideal.

## Alternatifler

- **Django**: batteries-included ama bu ölçek için ağır; FastAPI daha ince ve öğretici.
- **OR-Tools ile başlamak**: hazır CP-SAT çözücü. Reddedildi — asıl hedef algoritmayı
  kendi yazıp öğrenmek. OR-Tools **Sprint 4'te benchmark** olarak kullanılacak.
- **SQLite**: daha kolay kurulum ama PostgreSQL üretim-benzeri ve CHECK/UNIQUE
  kısıtları için daha güçlü.

## Sonuçlar

- (+) Her katman ayrı test edilebilir; engine izole.
- (+) CI'da lint+test zorunlu → kalite kapısı.
- (−) Monorepo (backend + frontend) yönetim yükü; Docker Compose ile hafifletilecek.
