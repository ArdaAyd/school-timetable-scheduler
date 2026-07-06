# ADR-0003: Veri Modeli

- **Durum:** Kabul edildi
- **Tarih:** 2026-07-06
- **Karar veren:** Arda
- **İlgili:** ADR-0002 (kısıt yorumları)

## Bağlam

Çizelgeleme problemi için hem girdi (öğretmen/ders/sınıf/müfredat) hem çıktı
(üretilen program) kalıcı olmalı. K2 gereği öğretmen atamaları motorun çıktısıdır.

## Varlıklar

| Varlık | Amaç | Anahtar alanlar |
|--------|------|-----------------|
| **GradeGroup** (Kademe) | K3 config-driven kademe | name, min_grade, max_grade |
| **Subject** (Ders) | Branş | name, kind {CORE, FREE} |
| **CurriculumEntry** (Müfredat) | (kademe, ders) → haftalık saat | grade_group_id, subject_id, weekly_hours |
| **SchoolClass** (Sınıf) | Şube | grade (1-12), section (A/B/C) |
| **Teacher** (Öğretmen) | Öğretmen havuzu | name, subject_id, grade_group_id (nullable), max_hours=24 |
| **Schedule** | Üretilen program koşusu | created_at, status {OK, INFEASIBLE} |
| **ScheduleEntry** | Programın tek hücresi | schedule_id, school_class_id, day (1-5), period (1-8), subject_id, teacher_id |

**İlişkiler:** GradeGroup 1—N CurriculumEntry/Teacher · Subject 1—N CurriculumEntry/Teacher/ScheduleEntry ·
Schedule 1—N ScheduleEntry · SchoolClass 1—N ScheduleEntry.
**Türetim:** SchoolClass.kademe, `grade ∈ [min_grade, max_grade]` ile bulunur (ayrı FK yok).

## Kararlar (tasarım çatalları)

### Çatal 1 — Ders yükü CurriculumEntry'de (kademe bazlı)
Müfredat kademe başına tek yerde tutulur; motor solve anında sınıfa açar.
**Reddedilen:** her sınıf için materyalize `CourseRequirement` satırı (tekrar + tutarsızlık riski).

### Çatal 2 — day/period integer kolon + CHECK
ScheduleEntry içinde `day` (CHECK 1-5) ve `period` (CHECK 1-8) integer kolonları.
**Reddedilen:** ayrı `TimeSlot` tablosu (PoC için gereksiz join yükü).

### Çatal 3 — Çakışmasızlık motor + DB ile birlikte zorlanır
Motorun garantisine ek olarak DB'de:
- `UNIQUE(schedule_id, school_class_id, day, period)` → sınıf aynı anda tek ders
- `UNIQUE(schedule_id, teacher_id, day, period)` → öğretmen aynı anda tek sınıf

Motorda bug olursa DB yakalar (bedava güvenlik ağı + öğretici).
**Reddedilen:** yalnızca uygulama katmanı doğrulaması.

## Sonuçlar

- (+) DRY müfredat, sade zaman modeli, DB düzeyinde çakışma güvencesi.
- (+) Başarısız koşular da (INFEASIBLE) kayıt altında (US-B2).
- (−) 24 saat / branş-kademe eşleşmesi gibi kısıtlar DB UNIQUE ile ifade edilemez;
  bunlar service/engine katmanında doğrulanır.
