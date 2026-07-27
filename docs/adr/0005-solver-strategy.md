# ADR-0005: Solver Stratejisi — Backtracking + Heuristik + Restart

- **Durum:** Kabul edildi
- **Tarih:** 2026-07-24
- **İlgili:** ADR-0002 (kısıtlar), ADR-0004 (blok-slot modeli)

## Bağlam

Naive backtracking (sabit sıra, sıralı öğretmen/slot denemesi) **doğru** ama ölçekte
üstel patlıyor. Ölçtük (in-memory tam ölçekli deney):

| Sınıf | Naive | Heuristik + restart |
|------:|------:|--------------------:|
| 6 | 0.004s | 0.001s |
| 9 | 5.8s | 0.002s |
| 24 | >15s (timeout) | 0.006s |
| 36 | ulaşılamadı | **0.009s** |

## Denenen ve elenen

- **MRV (en az (öğretmen,slot) seçeneği olan bloğu önce):** *daha kötü* oldu — 1 sınıfta
  bile 430k düğüm gezip patladı. Sebep: metrik erken aşamada **öğretmen sayısına**
  takılıyor, asıl sıkışık dersleri (Türkçe/Mat, 5 blok → 5 günü de kullanmalı)
  önceliklendirmiyor. Ders: *yanlış metrikli heuristik zarar verir.*

## Karar

Tek backtracking çekirdeği + üç ekleme:

1. **Sıra:** müfredat sırası (yüksek-bloklu dersler önce) — paketleme için doğru sıra.
2. **Value ordering — öğretmen:** en az yüklü uygun öğretmeni önce dene → sıkı havuz
   (66 = minimum) dengeli dağılır, sınıflar-arası backtracking azalır.
3. **Value ordering — slot:** sınıfın en boş gününü önce doldur; eşitlikte **rastgele**
   seç. Bu rastgele tie-break "hep gün-0/blok-0" saplantısını kırdı — **asıl kilit buydu.**
4. **Randomized restart:** bir deneme düğüm bütçesini aşarsa yeni seed'le baştan başla
   (güvenlik ağı; pratikte 36 sınıf ilk denemede çözülüyor).

## Sonuçlar

- (+) Tam 36 sınıf in-process, ~10 ms'de, deterministik, validator-onaylı çözülüyor.
- (+) OR-Tools (Sprint 4) artık zorunluluk değil, **kıyaslama** amaçlı.
- (−) Restart parametreleri (bütçe, deneme sayısı) sezgisel; daha zor veri setlerinde
  ayar gerekebilir.
