# Qərar jurnalı

## 1. Vergüllü məbləği atmaq əvəzinə düzəltdim

- **Seçdim:** `12,50` kimi məbləğləri vergülü nöqtəyə çevirib hesaba qatdım.
- **Rədd etdim:** bu sətirləri atmağı.
- **Niyə:** mənim datamda 3 382 sətir vergüllü idi, cəmi 111 509.30 məbləğ, yəni ümumi cəmin (37 474 624.17) təxminən 0.30%-i. Atsaydım real satışlar itərdi. Düzəldəndən sonra çevrilməyən sətir 0 qaldı.

## 2. Saxlama formatı: Parquet (zstd)

- **Seçdim:** Parquet (zstd).
- **Rədd etdim:** CSV, JSONL və Parquet (snappy).
- **Niyə:** ölçmələrimdə zstd 5.50 MB idi, snappy 8.84 MB, CSV 47.34 MB, JSONL 114.84 MB. Tam oxuma zstd-də 0.19 s, CSV-də 0.25 s idi. `amount` sütununu oxumaq zstd-də 0.07 s idi (CSV-də 0.40 s, JSONL-də 12.48 s). Snappy `amount` oxumasında daha sürətli çıxdı (0.04 s), amma 3.3 MB böyükdür və tam oxumada yavaşdır (0.31 s); bu datada ölçünü üstün tutdum.

## 3. Böyük faylda aqreqasiya üçün DuckDB

- **Seçdim:** DuckDB (SQL ilə).
- **Rədd etdim:** sətir-sətir generator və pandas `chunksize`.
- **Niyə:** eyni cəmi (37 474 624.17) DuckDB 1.15 s-də, pandas 25.98 s-də, generator 34.14 s-də hesabladı. Generator ən az Python yaddaşı işlətdi (0.3 MB), ona görə yaddaş kritik olsa, onu seçərdim, amma bu datada (47 MB) yaddaş problem deyil.

## 4. `chunksize=100 000`

- **Seçdim:** 100 000 sətirlik hissələr.
- **Rədd etdim:** bütün faylı birdən oxumağı.
- **Niyə:** 1 132 632 sətir 12 hissəyə bölünür (11 tam, 1 natamam), tracemalloc ilə maksimum Python yaddaşı 7.9 MB oldu.