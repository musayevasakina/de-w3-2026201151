"""Apply changes.csv to dim_person as SCD Type 2."""
import csv, os
from pathlib import Path
from datetime import date
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
SID = 2026201151
DB_URL = os.getenv("DATABASE_URL")
if not DB_URL:
    raise SystemExit("DATABASE_URL is not set.")
with (ROOT / f"onlayn_kurs_changes_{SID}.csv").open(encoding="utf-8", newline="") as f:
    changes = list(csv.DictReader(f))

# Stable order and de-duplication: if the same person has multiple source rows
# on the same date, the last row in the generated CSV is retained.
latest = {}
for idx, row in enumerate(changes):
    latest[(int(row["person_id"]), row["changed_at"])] = (idx, row)
changes = [x[1] for x in sorted(latest.values(),
                               key=lambda x: (int(x[1]["person_id"]), x[1]["changed_at"], x[0]))]

engine = create_engine(DB_URL, future=True)
with engine.begin() as conn:
    conn.execute(text("SET search_path TO de_w3, public"))
    branch_map = dict(conn.execute(text(
        "SELECT branch_name, branch_sk FROM dim_branch"
    )).all())

    for row in changes:
        pid = int(row["person_id"])
        changed_at = date.fromisoformat(row["changed_at"])
        current = conn.execute(text("""
            SELECT person_sk, person_name, branch_sk, plan, valid_from
            FROM dim_person
            WHERE person_id = :pid AND is_current = TRUE
            FOR UPDATE
        """), {"pid": pid}).mappings().first()
        if current is None or changed_at <= current["valid_from"]:
            continue
        # Avoid creating a redundant version when the attributes did not change.
        new_branch_sk = branch_map[row["new_branch"]]
        if current["branch_sk"] == new_branch_sk and current["plan"] == row["new_plan"]:
            continue
        conn.execute(text("""
            UPDATE dim_person
            SET valid_to = :changed_at, is_current = FALSE
            WHERE person_sk = :person_sk
        """), {"changed_at": changed_at, "person_sk": current["person_sk"]})
        conn.execute(text("""
            INSERT INTO dim_person(person_id, person_name, branch_sk, plan,
                                    valid_from, valid_to, is_current)
            VALUES (:pid, :name, :branch_sk, :plan,
                    :changed_at, DATE '9999-12-31', TRUE)
        """), {"pid": pid, "name": current["person_name"],
               "branch_sk": new_branch_sk, "plan": row["new_plan"],
               "changed_at": changed_at})

    print("SCD2 versions:", conn.execute(text(
        "SELECT COUNT(*) FROM dim_person"
    )).scalar_one())
