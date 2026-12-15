# REPORT — Həftə 3 fərdi tapşırıq

- **Tələbə ID:** 2026201151
- **Domen:** onlayn_kurs
- **Filiallar:** Nəsimi, Səbail, Xətai
- **Fakt cədvəlinin dənəvərliyi:** `fact_event` cədvəlində hər sətir mənbə `event_id` üzrə bir hadisəni ifadə edir.

## Biznes prosesinin təsviri
Bu layihə onlayn kurs domenində tələbələrin kurslara qeydiyyat hadisələrini analitik məqsədlə modelləşdirir. Hər hadisə tələbə, kurs, filial, tarix və qeydiyyat miqdarı ilə əlaqələndirilir. Tələbənin filialı və planı dəyişdikdə əvvəlki versiya saxlanılır və yeni versiya yaradılır. Bu, tarixi dövrlər üzrə filial gəlirlərini cari vəziyyətlə müqayisə etməyə imkan verir.

## Mənbə məlumatları
Generator `gen_w3.py` müəllimin verdiyi qayda ilə ID əsasında 4 CSV yaradır:
- `people`: 800 tələbə
- `items`: 300 kurs
- `events`: 25,000 qeydiyyat hadisəsi
- `changes`: ID-dən asılı olaraq 40–69 dəyişiklik sətri

## Yükləmə və nəticələr
`schema.sql` ilə cədvəlləri yaradın, `apply_scd2.py` ilə dəyişiklikləri tətbiq edin, sonra `load_data.py` ilə faktları yükləyin. `load_data.py` sonunda cədvəl sətir saylarını çap edir. Real icra nəticələrini aşağıdakı cədvələ əlavə edin.

| Cədvəl | Gözlənilən / faktiki sətir sayı |
|---|---:|
| dim_branch | 3 və event/change filialları ilə birgə unikal say |
| dim_person | 800 + yaradılmış əlavə SCD2 versiyaları |
| dim_item | 300 |
| dim_date | event tarixlərinin min və max aralığındakı gün sayı |
| fact_event | 25,000 |

## Analitik sorğular
`queries/` qovluğunda aylıq filial gəliri, aylıq top-3 kurs, LAG ilə artım faizi, istifadə olunmamış kurslar, SCD1/SCD2 müqayisəsi, EXPLAIN ANALYZE və ən çox versiyası olan tələbə sorğuları yerləşir. Hər sorğunu PostgreSQL-də icra edib nəticənin ilk sətirlərini və real EXPLAIN planını əlavə edin.

## SQL injection
`queries/08_sql_injection_demo.sql` təhlükəli string concatenation nümunəsini və parametrli sorğunun təhlükəsiz yanaşmasını izah edir. Yalnız lokal test bazasında nümayiş etdirin.

## Performans
`queries/06_slowest_query.sql` sorğusunu indeksdən əvvəl və sonra `EXPLAIN (ANALYZE, BUFFERS)` ilə icra edin. Faktiki plan, execution time və buffers nəticələrini buraya əlavə edin.

## Əlavə alətlər
- Git: mərhələlər üzrə mənalı commit tarixçəsi yaratmaq.
- SQLAlchemy: Python-dan parametrli SQL icrası və PostgreSQL bağlantısı.

## Sübutlar
Əl ilə çəkilmiş ulduz sxeminin fotosunu və terminal/SQL nəticələrinin screenshot-larını `schema_diagram/` və `screenshots/` qovluqlarına əlavə edin. Screenshot-larda `whoami`, `date` və tələbə ID-si görünməlidir.
