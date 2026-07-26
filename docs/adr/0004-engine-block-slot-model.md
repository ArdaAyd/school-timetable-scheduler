# ADR-0004: Engine Değişken Modeli — Hizalı 2 Saatlik Bloklar

- **Durum:** Kabul edildi
- **Tarih:** 2026-07-24
- **Karar veren:** Arda
- **İlgili:** ADR-0002 (K1, K4)

## Bağlam

Çizelgeleme motorunun "değişkenlerini" nasıl modellediğimiz arama uzayının şeklini
belirler. Üç seçenek değerlendirildi:

- **A:** her `(sınıf, gün, saat)` hücresi bir değişken (alan: ders+öğretmen) → 1440 değişken.
- **B:** her ders-saati bir değişken (alan: bir gün/saat yuvası) → 1440 değişken.
- **C:** her 2 saatlik **blok** bir değişken (alan: bir blok-yuvası).

## Karar

**Model C.** Birim = **2 saatlik blok**, sabit hizalı yuvalara yerleştirilir.

- Gün = 4 blok-yuvası: **(1-2), (3-4), (5-6), (7-8)**.
- Hafta = 5 gün × 4 = **20 blok-yuvası**.
- Müfredattaki tüm saatler çift (10, 8, 4, 2…) → her sınıf **20 blok** ⇒ 20 blok ↔ 20 yuva, birebir.

## Gerekçe

- **K1 zaten "günde max 2 saat, ardışık" diyor** → doğal birim 2 saatlik blok.
- **C10 (ardışıklık) bedava:** blok tanımı gereği iki ardışık saat.
- **C9 basitleşir:** "aynı ders bir sınıfta bir günde en fazla **1 blok**."
- **Arama uzayı küçülür:** ~1440 yerine sınıf başına ~20 karar.

## Sonuçlar

- (+) Kısıtların yarısı model gereği otomatik sağlanır; solver daha hızlı.
- (−) **Ödünç:** hizalama bazı teorik olarak geçerli programları dışlar (ör. 2-3. saate
  oturan blok). K4 (herhangi bir geçerli program yeter) ve düzenli veri göz önüne
  alınınca kabul edilebilir bilinçli bir sadeleştirme.
- **Eşleme (mapper):** DB'ye yazarken her blok, 2 `ScheduleEntry` satırına açılır
  (bir bloğun saatleri: `block*2+1`, `block*2+2`). Bu dönüşüm entegrasyon katmanının işi;
  engine saf blok/yuva dilinde çalışır.
