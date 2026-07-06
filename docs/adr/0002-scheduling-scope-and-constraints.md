# ADR-0002: Çizelgeleme Kapsamı ve Kısıt Yorumları

- **Durum:** Kabul edildi
- **Tarih:** 2026-07-06
- **Karar veren:** Arda

## Bağlam

İster dokümanındaki (`docs/requirements/`) bazı kurallar belirsiz ve verilen örnek
program (5A) hem saat dağılımıyla hem "günde max 2 saat" kuralıyla çelişiyor.
Ne inşa edeceğimizi netleştirmek için 4 karar alındı.

## Kararlar

### K1 — "Aynı ders günde en fazla 2 saat" = günlük TOPLAM 2 saat (ardışık)
Bir ders bir günde en fazla 2 saat olur ve bu 2 saat ardışıktır.
- **Sonuç (determinizm):** 10 saatlik dersler (Türkçe, Matematik) 5 güne max 2/gün ile
  ancak **her gün tam 2 saat** olarak sığar → günlük dağılımları tümüyle belirli.
- **Sonuç:** "3-4 saatlik blok yasak" kuralı bu yorumun içinde erir; ayrı bir kısıt
  olarak modellenmez (validator'da yine de test edilir).
- Verilen 5A örneği bu kuralı ihlal ettiği için **illüstratif** kabul edildi, otorite değil.

### K2 — Öğretmen–sınıf atamasını motor yapar
Kullanıcı yalnızca öğretmen havuzunu tanımlar. Motor hem (sınıf, ders) → öğretmen
atamasını hem de zaman yerleşimini çözer. (Strateji olarak atama→yerleşim iki
aşamaya bölünebilir; bu bir uygulama detayı.)

### K3 — Çekirdek branşlar kademeye kilitli; kademe config-driven
- Çekirdek branşlar (Türkçe, Matematik, İngilizce, Fen, Hayat Bilgisi) öğretmeni
  **tek bir kademede** ders verir.
- Serbest branşlar (Resim, Müzik, Beden Eğitimi, Satranç) öğretmeni **tüm kademelerde**
  ders verebilir.
- Kademe yapısı **veriyle** tanımlanır (kod değil). Başlangıç: İlkokul (1-4),
  Orta+Lise (5-12). İleride 5-8 / 9-12 ayrımı gerekirse yalnızca veri değişir.

### K4 — Motor hedefi: fizibilite
Kurallara %100 uyan **herhangi bir** geçerli program yeterlidir. Yumuşak hedef /
optimizasyon (boşluk azaltma, yük dengeleme) v1 kapsamı dışındadır.

## Türetilen fizibilite notu

"Tek (sınıf+ders) = tek öğretmen" + "max 24 saat/hafta" birlikte, bir 10 saatlik
branş öğretmeninin en fazla 2 tam sınıf alabilmesine yol açar. Tüm branşlara
uygulanınca **minimum ~66 öğretmen** gerekir (naif 1440/24=60'tan fazla).
→ Seed data ve infeasibility raporu (US-B2) bunu dikkate almalı.

## Sonuçlar

- (+) K1 arama uzayını küçültür ve kısıt sayısını azaltır.
- (+) K3'ün config-driven olması ileriye dönük esneklik sağlar.
- (−) K2 problemi büyütür (atama + yerleşim birlikte); Sprint 2 naif çözümde dikkat.
