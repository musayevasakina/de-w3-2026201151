SET search_path TO de_w3, public;
-- Run once before creating ix_fact_event_date and once after it exists.
EXPLAIN (ANALYZE, BUFFERS)
SELECT d.month_start, b.branch_name, SUM(f.revenue) AS revenue
FROM fact_event f
JOIN dim_date d ON d.date_sk = f.date_sk
JOIN dim_branch b ON b.branch_sk = f.event_branch_sk
WHERE d.full_date BETWEEN DATE '2026-01-01' AND DATE '2026-11-30'
GROUP BY d.month_start, b.branch_name
ORDER BY d.month_start, b.branch_name;

-- For a meaningful before/after comparison, temporarily run:
-- DROP INDEX IF EXISTS de_w3.ix_fact_event_date;
-- EXPLAIN (ANALYZE, BUFFERS) ... (query above)
-- Then recreate:
-- CREATE INDEX ix_fact_event_date ON de_w3.fact_event(date_sk);
