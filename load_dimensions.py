"""Load initial branch, person, item, and date dimensions before SCD2/facts."""
import csv, os
from pathlib import Path
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
SID = 2026201151
DB_URL = os.getenv("DATABASE_URL")
if not DB_URL:
    raise SystemExit("DATABASE_URL is not set.")
def rows(kind):
    with (ROOT / f"onlayn_kurs_{kind}_{SID}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

people, items, events, changes = rows("people"), rows("items"), rows("events"), rows("changes")
engine = create_engine(DB_URL, future=True)
with engine.begin() as conn:
    conn.execute(text("SET search_path TO de_w3, public"))
    all_branches = sorted({r["branch"] for r in people} |
                          {r["branch"] for r in events} |
                          {r["new_branch"] for r in changes})
    conn.execute(text("""
        INSERT INTO dim_branch(branch_name) VALUES (:name)
        ON CONFLICT (branch_name) DO NOTHING
    """), [{"name": b} for b in all_branches])
    branch_map = dict(conn.execute(text("SELECT branch_name, branch_sk FROM dim_branch")).all())
    conn.execute(text("""
        INSERT INTO dim_person(person_id, person_name, branch_sk, plan, valid_from, valid_to, is_current)
        VALUES (:pid, :name, :branch_sk, :plan, DATE '1900-01-01', DATE '9999-12-31', TRUE)
        ON CONFLICT DO NOTHING
    """), [{"pid": int(r["person_id"]), "name": r["name"],
            "branch_sk": branch_map[r["branch"]], "plan": r["plan"]} for r in people])
    conn.execute(text("""
        INSERT INTO dim_item(item_id, title, category, unit_price)
        VALUES (:iid, :title, :category, :price)
        ON CONFLICT (item_id) DO NOTHING
    """), [{"iid": int(r["item_id"]), "title": r["title"],
            "category": r["category"], "price": Decimal(r["price"])} for r in items])
    dates = [date.fromisoformat(r["event_date"]) for r in events]
    d, end, date_rows = min(dates), max(dates), []
    while d <= end:
        date_rows.append({"sk": int(d.strftime("%Y%m%d")), "d": d, "y": d.year,
                          "m": d.month, "day": d.day, "ms": d.replace(day=1)})
        d += timedelta(days=1)
    conn.execute(text("""
        INSERT INTO dim_date(date_sk, full_date, year_num, month_num, day_num, month_start)
        VALUES (:sk, :d, :y, :m, :day, :ms)
        ON CONFLICT (date_sk) DO NOTHING
    """), date_rows)
    print("Initial dimensions loaded.")
