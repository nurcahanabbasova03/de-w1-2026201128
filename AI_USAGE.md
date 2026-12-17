# AI istifadəsi

Bu tapşırıqda süni intellekt köməkçisindən istifadə etdim. Onu əsasən tapşırığı və mövzunu başa düşmək, mühitin qurulması zamanı çıxan xətaları həll etmək və kodun məntiqini öyrənmək üçün işlətdim. Kod skriptlərinin ilkin şablonları və hesabat/qərar jurnalı mətnlərinin qaralaması da bu köməklə hazırlanıb. Skriptləri öz kompüterimdə işlətdim, ölçmələri apardım, ekran görüntülərini çəkdim və bütün rəqəmlər mənim `sales_2026201128.csv` datamdan və ölçmələrimdəndir.

**Düzəliş qeydi:** ilk təhvildə səhvən ID = 1 ilə işləmişdim. Sonra səhvi gördüm və bütün işi (data, ölçmələr, ekran görüntüləri, hesabat) düzgün ID 2026201128 ilə təkrar etdim.

## Başa düşdüyüm hissələr

### 0. Ümumi mənzərə: nə etdim, niyə etdim, hansı ardıcıllıqla

**Tapşırığın məqsədi:** 1 milyondan çox sətirlik satış faylını (CSV) müxtəlif üsullarla oxuyub emal etmək, hansı formatın və hansı üsulun daha səmərəli olduğunu öz ölçmələrimlə göstərmək idi.

**Addımlar sırayla:**

1. **Qovluq və mühit qurdum** (`src`, `screenshots`, virtual mühit `.venv`). *Niyə:* hər layihə öz təcrid olunmuş mühitində işləməlidir ki, kitabxanalar başqa proqramlarla qarışmasın.
2. **`pandas`, `pyarrow`, `duckdb` quraşdırdım və `requirements.txt` yaratdım.** *Niyə:* müəllim eyni mühiti təkrar qura bilsin deyə.
3. **`.gitignore` yazdım.** *Niyə:* böyük data faylları (`.csv`, `.jsonl`, `.parquet`) GitHub-a yüklənməməlidir, tapşırıq bunu qadağan edir.
4. **Git repozitoriyası açıb GitHub-a bağladım.** *Niyə:* işimin addım-addım görüldüyünü göstərən commit tarixçəsi lazım idi (ən azı 5 commit).
5. **Generatoru öz ID-mlə (2026201128) işlətdim.** Nəticə: 1 132 632 sətir, 47.34 MB. *Niyə:* data hər tələbə üçün fərdidir, müəllim eyni ID ilə yoxlayır.
6. **Faylı generator funksiyası ilə sətir-sətir oxudum** (`step3_generator.py`) və kateqoriya × mağaza üzrə cəmi hesabladım. 3 382 sətirdə məbləğ vergüllə yazılıb ədədə çevrilmirdi; vergülü nöqtəyə çevirib saxladım. *Niyə:* sətirləri atsaydım ümumi cəmin təxminən 0.30%-i itərdi. Cəm: 37 474 624.17, maksimum yaddaş 0.19 MB.
7. **Faylı üç formata çevirib ölçdüm** (`step4_formats.py`): JSONL, Parquet snappy, Parquet zstd. Ölçdüm: fayl ölçüsü, yazma vaxtı, tam oxuma vaxtı, yalnız `amount` oxuma vaxtı. *Niyə:* hansı formatın mənim datamda ən səmərəli olduğunu rəqəmlə göstərmək üçün. Nəticə: Parquet zstd ən kiçik (5.50 MB).
8. **Eyni hesablamanı üç üsulla etdim** (`step5_three_ways.py`): generator, pandas `chunksize`, DuckDB. *Niyə:* nəticələrin eyni olduğunu və sürət/yaddaş fərqini görmək üçün. Cəm hər üçündə eyni çıxdı (37 474 624.17), DuckDB ən sürətli (1.15 s).
9. **İki əlavə alət sınadım:** Parquet metadata və DuckDB `DESCRIBE`. *Niyə:* tapşırıq ən azı iki "maraqlı məsləhət" alətini sınamağı tələb edirdi; həm də faylın içini daha yaxşı başa düşdüm.
10. **Hər mərhələdə ekran görüntüsü çəkdim** (`whoami`, `date`, ID görünür). *Niyə:* işi məhz mənim etdiyimi göstərən sübut tələb olunur.
11. **Mərhələlərlə commit etdim.** *Niyə:* iş bir dəfəyə deyil, addım-addım görülsün.
12. **Axırda `REPORT.md`, `DECISIONS.md`, `AI_USAGE.md` yazdım.** *Niyə:* rəqəmləri izah etmək, hansı qərarı niyə verdiyimi göstərmək və AI istifadəsini açıq yazmaq üçün. Rəqəmlər əvvəlki addımlardan gəldiyi üçün bunları ən sona saxladım.

**Qısa nəticə:** Mənim datamda Parquet (zstd) ən kiçik formatdır və tək sütun oxumada CSV və JSONL-dən qat-qat sürətlidir, DuckDB isə böyük faylda aqreqasiya üçün ən sürətli üsuldur. Generator ən az yaddaş işlədir, amma ən yavaşdır.

### 1. Generator nədir və niyə yaddaş az işləyir

Adi funksiya işini bitirib bütün nəticəni birdən qaytarır. Generator isə `yield` ilə **hər dəfə bir dəyər** verir və dayanır; növbəti dəyər istənəndə qaldığı yerdən davam edir. `read_rows` funksiyası CSV-ni bir sətir oxuyur, `yield` edir, emal olunur, sonra növbəti sətir oxunur. Beləliklə 1 132 632 sətir heç vaxt eyni anda yaddaşda olmur. Buna görə `tracemalloc` maksimum cəmi 0.19 MB göstərdi, halbuki fayl 47.34 MB-dır. Analoji: kitabı bütöv əzbərləmək əvəzinə səhifə-səhifə oxuyub, oxuduğunu unutmaq.

### 2. Niyə bəzi məbləğlər ədədə çevrilmir

`float("68.78")` işləyir, çünki Python onluq ayırıcı kimi **nöqtə** tanıyır. `float("12,50")` isə `ValueError` verir, çünki vergül tanınmır. Mənim datamda məbləğlərin təxminən 0.3%-i vergüllə yazılıb, bu, **3 382 sətir** oldu. Kodda `try/except` var: əvvəl `float(raw)` cəhd edilir; xəta olarsa vergül nöqtə ilə əvəz olunur (`raw.replace(",", ".")`) və yenidən çevrilir. Bu sətirlərin cəmi 111 509.30 idi, ümumi cəmin (37 474 624.17) təxminən 0.30%-i. Atsaydım real satışlar itərdi, ona görə düzəltdim. Düzəldəndən sonra çevrilməyən sətir 0 qaldı.

### 3. `defaultdict` və qruplaşdırma

`totals = defaultdict(float)` lüğətdir, amma olmayan açar istənəndə səhv vermir, `0.0` ilə başlayır. Açar `(kateqoriya, mağaza)` cütüdür. Hər sətirdə `totals[(category, store)] += amt` yazıram. Beləcə 6 kateqoriya × 4 mağaza = 24 qrupun cəmi yığılır. Lüğətdə cəmi 24 element olduğu üçün yaddaş çox azdır.

### 4. `tracemalloc` nəyi ölçür

O, **yalnız Python-un ayırdığı yaddaşı** izləyir və `get_traced_memory()` ilə maksimum (peak) dəyəri verir. C/C++ ilə yazılmış kitabxanaların (məsələn DuckDB) öz yaddaşını görmür. Ona görə DuckDB üçün 0.0 MB çıxdı; bu, real yaddaş deyil, ölçü aləti onu görmür.

### 5. Niyə `"Bakı, Nərimanov"` sütunları sürüşdürmür

CSV-də sütunlar vergüllə ayrılır. Dəyərin içində vergül olarsa və dırnaq olmasa, sütun sayı artardı. Ona görə CSV standartı belə dəyəri **dırnaq içinə** alır: `3,aptek,"Bakı, Nərimanov",15.74,2026-03-22`. Parser dırnaq içindəki vergülü ayırıcı yox, mətnin hissəsi kimi görür. Nəticədə hər sətirdə 5 sütun qalır. Python-un `csv` modulu və pandas bunu avtomatik bilir.

### 6. Üç format: CSV, JSONL, Parquet

- **CSV:** sadə mətn, hər sətir bir qeyd. Mənim datamda 47.34 MB.
- **JSONL (JSON Lines):** hər sətir ayrıca JSON obyektidir və **hər sətirdə sütun adları təkrar yazılır**. Buna görə 114.84 MB oldu, yəni CSV-dən 2.4 dəfə böyük.
- **Parquet:** məlumatı **sütun-sütun** saxlayır. Eyni sütunun dəyərləri bir yerdə olduğu üçün (məsələn `store` sütununda cəmi 4 fərqli ad) çox yaxşı sıxılır. Həm də `amount` kimi bir sütunu oxumaq üçün qalan sütunlara toxunmaq lazım olmur. Mənim datamda 5.50 MB (zstd) və 8.84 MB (snappy). 
### 7. Snappy və zstd fərqi

Hər ikisi sıxışdırma alqoritmidir. Mənim datamda zstd daha kiçik fayl verdi: 5.50 MB, snappy isə 8.84 MB. Yazma vaxtı yaxın idi (1.09 s və 1.28 s). Tam oxumada zstd 0.19 s, snappy 0.31 s oldu, yalnız `amount` oxumasında isə snappy daha sürətli çıxdı (0.04 s və 0.07 s). Bu fərqlərin səbəbini ayrıca yoxlamamışam, yalnız ölçmələri yazıram.

### 8. Benchmark necə ölçülür

`avg3` funksiyası eyni işi 3 dəfə işlədir, hər dəfə `time.perf_counter()` ilə vaxtı ölçür və ortasını götürür. Bir ölçmə təsadüfən yavaş ola bilər (keş, kompüterin yükü), ortalama bunu azaldır. Mənim datamda tam oxumada zstd (0.19 s) CSV-dən (0.25 s) sürətli çıxdı, snappy (0.31 s) isə yavaş. CSV-də yalnız `amount` oxuması (0.40 s) tam oxumadan (0.25 s) uzun çəkdi; bunun səbəbini yoxlamamışam. Parquet-in üstünlüyü ölçüdə və tək sütun oxumasında görünür (`amount`: 0.04-0.07 s, CSV-də 0.40 s, JSONL-də 12.48 s).

### 9. Üç üsulun fərqi

- **Generator:** Python-da sətir-sətir döngü; ən az yaddaş (0.3 MB), amma ən yavaş (34.14 s), çünki hər sətir ayrıca emal olunur.
- **pandas `chunksize`:** fayl 100 000 sətirlik hissələrlə oxunur, hər hissədə `groupby().sum()` edilir, sonda hissələr birləşdirilib yenidən toplanır. Daha sürətli (25.98 s), yaddaş 7.9 MB.
- **DuckDB:** SQL sorğusu, C++ ilə yazılıb; ən sürətli (1.15 s).

### 10. Niyə nəticələrdə 2.4e-8 fərq var

Kompüterdə kəsr ədədlər təqribi saxlanılır (floating point). Toplama sırası dəyişəndə çox kiçik yuvarlaqlaşdırma fərqləri yaranır. Generator sətirləri ardıcıl toplayır, pandas hissə-hissə, DuckDB başqa sırada; toplama sırası fərqlidir, ona görə 1e-8 dərəcəsində fərq çıxır (2.3e-8 və 2.4e-8). Bu səhv deyil: cəmlər 2 onluq işarəyə qədər eynidir (37 474 624.17).

### 11. DuckDB `DESCRIBE` və Parquet metadata

`DESCRIBE` CSV-ni oxuyub hər sütunun tipini təxmin edir. `amount` sütununu **VARCHAR** (mətn) kimi təxmin etdi, çünki 3 382 sətirdə vergüllü dəyər var və bunlar ədəd deyil. `id` BIGINT, `sold_at` DATE çıxdı. Parquet metadata isə faylın içindəki məlumatı göstərir: 1 132 632 sətir, 2 row group (data bloku), ZSTD sıxışdırması, `amount` üçün min 0.13 və max 1779.62. Row group sayının 2 olmasının səbəbini dəqiq yoxlamamışam. Statistikalar sorğuların bəzi hissələri oxumadan keçməsinə kömək edə bilər.

## Nə öyrəndim

### Data mühəndisliyi üzrə

1. **Böyük faylı bütöv yükləmək lazım deyil.** Generator ilə 47.34 MB-lıq faylı sətir-sətir oxuyanda maksimum yaddaş cəmi 0.19 MB oldu.
2. **Data həmişə təmiz olmur.** Mənim datamda 1 132 632 sətrin 3 382-si (təxminən 0.3%) vergüllü məbləğ idi. Onları atsaydım ümumi cəmin təxminən 0.30%-ni (111 509.30) itirərdim. Əvvəl səbəbi tapıb sonra düzəltmək lazımdır.
3. **Format seçimi nəticəyə təsir edir.** Eyni data CSV-də 47.34 MB, JSONL-də 114.84 MB, Parquet (zstd)-də 5.50 MB oldu. JSONL sütun adlarını hər sətirdə təkrarladığı üçün böyükdür; Parquet sütun-sütun saxladığı üçün kiçikdir.
4. **"Ən sürətli" oxunan işdən asılıdır.** Yalnız `amount` sütununu oxumaqda Parquet 0.04-0.07 s ilə CSV-dən (0.40 s) və JSONL-dən (12.48 s) qat-qat üstün idi.
5. **Alətin seçimi işin sürətini dəyişir.** Eyni hesablama generatorla 34.14 s, pandas `chunksize` ilə 25.98 s, DuckDB ilə 1.15 s çəkdi. Üçü də eyni cəmi (37 474 624.17) verdi.
6. **Ölçü alətinin də məhdudiyyəti var.** `tracemalloc` DuckDB-nin yaddaşını görmür (0.0 MB göstərdi), ona görə bu rəqəmə real yaddaş kimi baxmaq olmaz.
7. **Float rəqəmlərdə toplama sırası kiçik fərq yaradır.** Üç üsul arasında təxminən 2.4e-8 fərq çıxdı; bu səhv deyil, cəmlər yuvarlaqlaşdırdıqda eynidir.
8. **Benchmark bir dəfə ölçülməməlidir.** Keş və kompüter yükü nəticəni dəyişə bilər, ona görə 3 ölçmənin ortasını götürmək və kiçik fərqləri ehtiyatla şərh etmək lazımdır.
9. **Faylın içinə baxmaq olar.** Parquet metadata ilə sətir sayını (1 132 632), row group sayını (2), sıxışdırmanı (ZSTD) və `amount` min/max (0.13 / 1779.62) gördüm. DuckDB `DESCRIBE` isə `amount`-u VARCHAR təxmin etdi və vergüllü sətirlərin varlığını üzə çıxardı.

### Praktik bacarıqlar

10. **Virtual mühit və `requirements.txt`:** layihənin kitabxanalarını təcrid etmək və başqasının eyni mühiti qura bilməsi üçün.
11. **Git ilə işləmək:** `add` nəyi saxlayacağımı seçir, `commit` dəyişikliyi lokal yadda saxlayır, `push` onu GitHub-a göndərir. `.gitignore` ilə böyük data fayllarının repoya düşməsinin qarşısını aldım.
12. **Windows/PowerShell xüsusiyyətləri:** `Get-Content` kodlaşdırmanı təxmin edir və UTF-8 faylda hərfləri pozur (`-Encoding utf8` ilə düzəldi); uzun Python əmrini dırnaqla yazmaq əvəzinə faylda saxlamaq daha etibarlıdır.
13. **Düzgün ID-nin vacibliyi:** data ID-dən asılıdır, ona görə səhv ID ilə bütün rəqəmlər (sətir sayı, ölçülər, müddətlər) səhv olur. Ekran görüntüsündə və hesabatda ID-ni təhvildən əvvəl yoxlamağı öyrəndim.