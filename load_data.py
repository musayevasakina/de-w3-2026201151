"""Load the generated CSV files into PostgreSQL using SQLAlchemy parameter binding."""
import csv
import os
from pathlib import Path
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
SID = 2026201151
PREFIX = f"onlayn_kurs"
DB_URL = os.getenv("DATABASE_URL")
if not DB_URL:
    raise SystemExit("DATABASE_URL is not set. Copy .env.example to .env and export DATABASE_URL.")

engine = create_engine(DB_URL, future=True)

def read_csv(kind):
    path = ROOT / f"{PREFIX}_{kind}_{SID}.csv"
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

people = read_csv("people")
items = read_csv("items")
events = read_csv("events")
changes = read_csv("changes")

with engine.begin() as conn:
    conn.execute(text("SET search_path TO de_w3, public"))

    branch_names = sorted({r["branch"] for r in people} |
                          {r["branch"] for r in events} |
                          {r["new_branch"] for r in changes})
    conn.execute(text("""
        INSERT INTO dim_branch(branch_name)
        VALUES (:name) ON CONFLICT (branch_name) DO NOTHING
    """), [{"name": b} for b in branch_names])

    branch_map = dict(conn.execute(text(
        "SELECT branch_name, branch_sk FROM dim_branch"
    )).all())

    conn.execute(text("""
        INSERT INTO dim_person(person_id, person_name, branch_sk, plan,
                               valid_from, valid_to, is_current)
        VALUES (:person_id, :person_name, :branch_sk, :plan,
                DATE '1900-01-01', DATE '9999-12-31', TRUE)
        ON CONFLICT DO NOTHING
    """), [{
        "person_id": int(r["person_id"]), "person_name": r["name"],
        "branch_sk": branch_map[r["branch"]], "plan": r["plan"]
    } for r in people])

    conn.execute(text("""
        INSERT INTO dim_item(item_id, title, category, unit_price)
        VALUES (:item_id, :title, :category, :unit_price)
        ON CONFLICT (item_id) DO NOTHING
    """), [{
        "item_id": int(r["item_id"]), "title": r["title"],
        "category": r["category"], "unit_price": Decimal(r["price"])
    } for r in items])

    event_dates = [date.fromisoformat(r["event_date"]) for r in events]
    start, end = min(event_dates), max(event_dates)
    date_rows = []
    d = start
    while d <= end:
        date_rows.append({
            "date_sk": int(d.strftime("%Y%m%d")), "full_date": d,
            "year_num": d.year, "month_num": d.month, "day_num": d.day,
            "month_start": d.replace(day=1)
        })
        d += timedelta(days=1)
    conn.execute(text("""
        INSERT INTO dim_date(date_sk, full_date, year_num, month_num, day_num, month_start)
        VALUES (:date_sk, :full_date, :year_num, :month_num, :day_num, :month_start)
        ON CONFLICT (date_sk) DO NOTHING
    """), date_rows)

    # Facts are loaded after SCD2 is applied. Each event is linked to the
    # person version valid on event_date.
    event_sql = text("""
        INSERT INTO fact_event(event_id, person_sk, item_sk, event_branch_sk,
                               date_sk, quantity, unit_price, revenue)
        SELECT :event_id, p.person_sk, i.item_sk, b.branch_sk,
               CAST(REPLACE(CAST(:event_date AS TEXT), '-', '') AS INTEGER),
               :quantity, i.unit_price, :quantity * i.unit_price
        FROM dim_person p
        JOIN dim_item i ON i.item_id = :item_id
        JOIN dim_branch b ON b.branch_name = :branch_name
        WHERE p.person_id = :person_id
          AND CAST(:event_date AS DATE) >= p.valid_from
          AND CAST(:event_date AS DATE) < p.valid_to
        ON CONFLICT (event_id) DO NOTHING
    """)
    conn.execute(event_sql, [{
        "event_id": int(r["event_id"]), "person_id": int(r["person_id"]),
        "item_id": int(r["item_id"]), "branch_name": r["branch"],
        "event_date": date.fromisoformat(r["event_date"]),
        "quantity": int(r["quantity"])
    } for r in events])

    counts = conn.execute(text("""
        SELECT 'dim_branch' AS table_name, COUNT(*) AS row_count FROM dim_branch
        UNION ALL SELECT 'dim_person', COUNT(*) FROM dim_person
        UNION ALL SELECT 'dim_item', COUNT(*) FROM dim_item
        UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date
        UNION ALL SELECT 'fact_event', COUNT(*) FROM fact_event
    """)).all()
    print("Loaded table counts:")
    for name, count in counts:
        print(f"{name}: {count}")
