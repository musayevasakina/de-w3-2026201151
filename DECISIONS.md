# DECISIONS — 2026201151

## 1. Fact table grain
**Decision:** one row in `fact_event` represents one source event (`event_id`), with the event's quantity and revenue.

**Rejected alternative:** aggregate events by month during loading.  
**Reason:** aggregation would lose event-level detail and prevent flexible analysis by item, person, date, and branch.

## 2. Surrogate keys
**Decision:** dimensions use generated surrogate keys (`person_sk`, `item_sk`, `branch_sk`); source IDs remain business keys.

**Rejected alternative:** use source IDs directly as all foreign keys.  
**Reason:** `dim_person` stores multiple historical versions for one `person_id`, so a unique surrogate key is needed to identify each version.

## 3. SCD Type 2
**Decision:** changes to a person's branch or plan create a new `dim_person` version with `valid_from`, exclusive `valid_to`, and `is_current`.

**Rejected alternative:** overwrite the existing row (SCD Type 1 only).  
**Reason:** overwriting would erase historical attributes and make historical branch reporting impossible.

## 4. Ranking
**Decision:** `DENSE_RANK` is used for monthly top-3 items by quantity. Ties receive the same rank and the next rank is not skipped.

**Rejected alternative:** `ROW_NUMBER`, which forces exactly one sequence per row and splits ties.

## 5. Duplicate change rows
**Decision:** if the source has multiple changes for the same person on the same date, the last row in source-file order is retained.

**Rejected alternative:** apply all same-day rows as separate versions.  
**Reason:** zero-length validity intervals are not useful for event-time lookup; source data does not provide a more precise timestamp.
