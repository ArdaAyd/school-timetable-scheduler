# engine/ — Çizelgeleme Motoru

Bu paket, constraint satisfaction çözücüsünün kalbidir: **solver, heuristikler ve
validator** burada yaşar.

## ⚠️ Çalışma modu kuralı

Bu paketteki algoritma kodunu **Arda yazar** (bkz. `CLAUDE.md` §6, kural 1).
Claude bu klasöre kod yazmaz; yalnızca:
- konsept anlatır (backtracking, MRV, forward checking, …),
- fonksiyon imzalarını birlikte tasarlar,
- yazılan kodu review eder (bug'ı doğrudan söylemeden, "hangi test case'de patlar?" diyerek).

## Tasarım ilkeleri

- **Framework bağımsız:** FastAPI / SQLAlchemy import edilmez. Girdi/çıktı saf Python
  veri yapılarıdır (dataclass / dict / list).
- **Ayrı test edilebilir:** `tests/engine/` altında birim + `hypothesis` ile property-based
  testler. Ana invariant: *üretilen program hiçbir kuralı ihlal etmez*.

## Planlanan modüller (Sprint 2+)

- `types.py` — problem girdisi ve çözüm için veri yapıları (birlikte tasarlanacak)
- `validator.py` — bir programın tüm kısıtlara uyup uymadığını denetler
- `solver.py` — naive backtracking (v1), sonra heuristikler (v2)
