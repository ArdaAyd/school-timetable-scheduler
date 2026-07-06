# User Stories — Okul Ders Programı Hazırlama Sistemi

> Kaynak: `docs/requirements/` (PoC İster Dokümanı)
> Kabul edilen requirement kararları: aşağıda K1–K4 (ADR olarak `docs/adr/` altında da formalize edilecek).
> Kullanıcı rolü (PoC): **Program Sorumlusu** — sistemin tek aktörü (okul yöneticisi).

## Kabul Edilen Requirement Kararları

| # | Karar | Sonuç |
|---|-------|-------|
| **K1** | "Aynı ders günde en fazla 2 saat" = günlük **TOPLAM** 2 saat, ardışık | 10 saatlik dersler her gün tam 2 saat (deterministik). "3-4 blok yasak" kuralı bunun içinde erir. |
| **K2** | Öğretmen–sınıf ataması **motor** tarafından yapılır | Motor hem (sınıf,ders)→öğretmen atamasını hem zaman yerleşimini çözer. |
| **K3** | Çekirdek branşlar tek **kademeye** kilitli; kademe config-driven | Kademeler: İlkokul(1-4), Orta+Lise(5-12). Resim/Müzik/Beden/Satranç serbest. |
| **K4** | Motor hedefi = **fizibilite** | Kurallara uyan herhangi bir geçerli program yeterli; optimizasyon yok. |

---

## Epic A — Tanımlama (CRUD)

### US-A1 · Öğretmen yönetimi
**Program sorumlusu olarak**, öğretmenleri (ad, branş, kademe, haftalık max saat) ekleyip düzenleyip silebilmek istiyorum, **ki** program bu havuzdan üretilsin.

Kabul kriterleri:
- Bir öğretmenin **tek branşı** vardır (tek branş kuralı).
- Çekirdek branş öğretmeni (Türkçe/Matematik/İngilizce/Fen/Hayat Bilgisi) **bir kademeye** atanır.
- Serbest branş öğretmeni (Resim/Müzik/Beden/Satranç) kademe belirtmez; tüm kademelerde görev alabilir.
- Varsayılan haftalık max saat = **24**; değiştirilebilir.

### US-A2 · Branş ve müfredat tanımı
**Program sorumlusu olarak**, dersleri (ad, tip: çekirdek/serbest) ve her kademe için haftalık saat dağılımını (müfredat) tanımlayabilmek istiyorum, **ki** motor her sınıfın ders yükünü bilsin.

Kabul kriterleri:
- Müfredat = (kademe, ders) → haftalık saat.
- **Hayat Bilgisi** yalnızca İlkokul; **Fen** yalnızca Orta+Lise müfredatında bulunur.
- Her kademede müfredat saatleri toplamı **40** olmalı (doğrulama).

### US-A3 · Sınıf tanımı
**Program sorumlusu olarak**, 36 sınıfı (1-12. seviye × A/B/C şube) tanımlayabilmek istiyorum, **ki** program bunlar için üretilsin.

Kabul kriterleri:
- Her sınıf tek bir kademeye düşer (seviyesinden türetilir).
- Sınıflar seed ile otomatik üretilebilir.

---

## Epic B — Program Üretimi

### US-B1 · Program oluştur
**Program sorumlusu olarak**, "Program Oluştur"a basınca sistemin 36 sınıfın tamamı için 40 saatlik haftalık programı otomatik üretmesini istiyorum.

Kabul kriterleri (teslim kriterlerinden):
- Üretilen program tüm öğretmen ve yerleşim kurallarına (ve K1–K3'e) **%100 uyar**.
- Aynı anda bir sınıf tek ders, bir öğretmen tek sınıf (**çakışma yok**).
- Hiçbir öğretmen haftada 24 saati **aşmaz**.
- Her (sınıf, ders) ikilisini **tek öğretmen** verir.

### US-B2 · Üretilememe (infeasibility) geri bildirimi
**Program sorumlusu olarak**, geçerli bir program üretilemezse (ör. öğretmen havuzu yetersiz) **anlaşılır bir neden mesajı** almak istiyorum, **ki** havuzu düzeltebileyim.

Kabul kriterleri:
- Yetersizlik nedeni belirtilir (ör. "Matematik'te en az 18 öğretmen gerekli, 12 tanımlı").
- Sistem çökmez; kısmi/geçersiz program yazmaz.

---

## Epic C — Görüntüleme

### US-C1 · Sınıf programı grid'i
**Program sorumlusu olarak**, bir sınıfın haftalık programını 8 saat × 5 gün grid'inde (ders + öğretmen) görmek istiyorum.

### US-C2 · Öğretmen programı grid'i
**Program sorumlusu olarak**, bir öğretmenin haftalık programını ve toplam ders saatini görmek istiyorum, **ki** yük dağılımını denetleyebileyim.

---

## Sprint Eşlemesi (öneri)

| Sprint | User Stories |
|--------|--------------|
| Sprint 1 (gün 1-7) | US-A1, US-A2, US-A3 — veri modeli + CRUD |
| Sprint 2 (gün 8-14) | US-B1 (naive backtracking), US-B2, validator |
| Sprint 3 (gün 15-21) | US-B1 tam ölçek (heuristikler), US-C1, US-C2 |
| Sprint 4 (gün 22-30) | OR-Tools benchmark, deployment, dokümantasyon |
