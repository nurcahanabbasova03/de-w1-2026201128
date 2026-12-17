# Həftə 1 — Hesabat

Ad, soyad: Nurcahan Abbasova · Tələbə ID: 2026201128 · Qrup: M656a1

Data: `sales_2026201128.csv`, 1 132 632 data sətri (başlıqla 1 132 633), 47.34 MB (49 639 253 bayt).

## (a) Ən səmərəli format

| format | MB | yazma s | tam oxuma s | yalnız amount s |
|---|---|---|---|---|
| csv | 47.34 | - | 0.25 | 0.40 |
| jsonl | 114.84 | 9.03 | 12.91 | 12.48 |
| parquet (snappy) | 8.84 | 1.28 | 0.31 | 0.04 |
| parquet (zstd) | 5.50 | 1.09 | 0.19 | 0.07 |

Mənim datamda ən səmərəli format **Parquet (zstd)**-dir: 5.50 MB, yəni CSV-dən 8.6 dəfə, JSONL-dən 21 dəfə kiçikdir. Tam oxumada zstd (0.19 s) CSV-dən (0.25 s) sürətli çıxdı, snappy (0.31 s) isə CSV-dən yavaş idi. `amount` sütununu oxumaq Parquet-də 0.04-0.07 s, CSV-də 0.40 s, JSONL-də 12.48 s-dir; snappy bu ölçmədə zstd-dən sürətli idi (0.04 vs 0.07 s). JSONL CSV-dən 2.4 dəfə böyükdür (114.84 vs 47.34 MB), çünki hər sətirdə bütün sütun adları təkrarlanır. Parquet isə sütun-sütun saxlayır və eyni tipli dəyərlər yaxşı sıxılır. Müddətlər üç ölçmənin ortasıdır; kiçik fərqlər keş və sistem yükündən ola bilər.

## (b) Vergüllü `store` dəyəri

`Bakı, Nərimanov` CSV-də dırnaq içində saxlanılır. Faylımdan nümunə:

`3,aptek,"Bakı, Nərimanov",15.74,2026-03-22`

CSV parser dırnaq daxilindəki vergülü ayırıcı kimi yox, mətnin bir hissəsi kimi oxuyur, ona görə sütunlar sürüşmür (hər sətirdə 5 sütun qalır).

## (c) Ədədə çevrilməyən sətirlər

- 3 382 sətirdə məbləğ vergüllə yazılıb (məs. `12,50`); `float()` bunu oxuya bilmir.
- Onları atmadım: vergülü nöqtəyə çevirib saxladım. Düzəldildikdən sonra çevrilməyən sətir: **0**.
- Bu sətirlərin cəmi 111 509.30, ümumi cəm 37 474 624.17-dir, yəni nəticənin təxminən **0.30%-i**. Atsaydım bu qədər itərdim.
- DuckDB `DESCRIBE` `amount` sütununu `VARCHAR` təxmin etdi (`id` BIGINT, `sold_at` DATE); səbəb məhz bu sətirlərdir.

## Üç üsulun müqayisəsi

| üsul | saniyə | maks yaddaş (tracemalloc) |
|---|---|---|
| generator | 34.14 | 0.3 MB |
| pandas chunksize=100 000 | 25.98 | 7.9 MB |
| DuckDB | 1.15 | 0.0 MB* |

Üçünün də cəmi 37 474 624.17-dir. Maksimum fərq təxminən 2.4e-8-dir; bu floating point toplama sırasından qaynaqlanır, səhv deyil. *`tracemalloc` yalnız Python yaddaşını ölçür, DuckDB öz C++ yaddaşını işlətdiyi üçün 0.0 real deyil. (3-cü addımın ayrıca işləməsində generatorun maksimum yaddaşı 0.19 MB çıxdı.)

## Maraqlı məsləhətlər (sınadıqlarım)

1. **`pyarrow ParquetFile(...).metadata`:** faylın 1 132 632 sətri, 2 row group-u, ZSTD sıxışdırması və `amount` min/max (0.13 / 1779.62) olduğunu gördüm; Parquet-in içində statistika saxlanır.
2. **DuckDB `DESCRIBE`:** CSV-nin tiplərini oxumadan görmək olur və `amount`-un `VARCHAR` çıxması vergüllü sətirləri üzə çıxardı.