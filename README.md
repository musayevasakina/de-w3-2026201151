# DE-W3 — 2026201151

**Domain:** onlayn_kurs  
**Student ID:** 2026201151  
**Branch set from generator:** Nəsimi, Səbail, Xətai

## Project contents
- `gen_w3.py` — original individual-data generator supplied with the assignment.
- `onlayn_kurs_*_2026201151.csv` — generated personal CSV data.
- `schema.sql` — PostgreSQL star schema.
- `apply_scd2.py` — applies `changes.csv` as SCD Type 2.
- `load_data.py` — parameterized SQLAlchemy data loading.
- `queries/` — separate SQL files for each analysis task.
- `REPORT.md`, `DECISIONS.md`, `AI_USAGE.md` — coursework documentation.
- `schema_diagram/` and `screenshots/` — add your own required evidence here.

## Requirements
- Python 3.10+
- PostgreSQL 14+
- Python packages in `requirements.txt`

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Create a PostgreSQL database named `de_w3_2026201151`. Set `DATABASE_URL` in your shell (or load it from `.env`; this project does not automatically parse `.env`).

## Generate your personal data
The CSVs included here were generated using student ID `2026201151`. To reproduce them:
```bash
python gen_w3.py 2026201151
```
The generator prints the assigned domain and branch list.

## Database execution order
```bash
psql "$DATABASE_URL" -f schema.sql
python load_dimensions.py
python apply_scd2.py
python load_data.py
```
**Important:** `apply_scd2.py` expects the initial `dim_person`, `dim_branch` and branch rows to exist. Therefore, first run the initial dimension load step below.

### Initial dimension load
`load_dimensions.py` inserts branches, initial person/item dimensions, and the date dimension before SCD2 changes are applied.

## Run analytical SQL
Run each file separately:
```bash
for f in queries/*.sql; do
  echo "Running $f"
  psql "$DATABASE_URL" -f "$f"
done
```
For screenshots, make sure each terminal session shows:
```bash
whoami
date
echo 2026201151
```

## Git commit plan (at least 6 meaningful commits)
Use separate commits after each completed stage; do not make empty commits:
1. `git add gen_w3.py *.csv requirements.txt .gitignore README.md && git commit -m "Add personal data and project setup"`
2. `git add schema.sql && git commit -m "Create PostgreSQL star schema"`
3. `git add load_dimensions.py apply_scd2.py && git commit -m "Implement dimension loading and SCD2"`
4. `git add load_data.py && git commit -m "Load event facts with SQLAlchemy"`
5. `git add queries/01* queries/02* queries/03* queries/04* && git commit -m "Add core analytical queries"`
6. `git add queries/05* queries/06* queries/07* queries/08* && git commit -m "Add SCD comparison and SQL safety analysis"`
7. `git add REPORT.md DECISIONS.md AI_USAGE.md screenshots schema_diagram && git commit -m "Add report and coursework evidence"`

## Important
The hand-drawn schema photo and genuine execution screenshots must be added by you. Do not submit empty placeholder screenshots as evidence. Review every script and understand it for the 5-minute oral defence.
