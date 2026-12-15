SET search_path TO de_w3, public;
-- SCD2: revenue attributed to the person's branch version valid at event time.
SELECT 'SCD2' AS method, b.branch_name, ROUND(SUM(f.revenue), 2) AS revenue
FROM fact_event f
JOIN dim_person p ON p.person_sk = f.person_sk
JOIN dim_branch b ON b.branch_sk = p.branch_sk
GROUP BY b.branch_name

UNION ALL

-- SCD1-style comparison: attribute all historical events to the current branch.
SELECT 'SCD1_CURRENT' AS method, b.branch_name, ROUND(SUM(f.revenue), 2) AS revenue
FROM fact_event f
JOIN dim_person p ON p.person_id = (
    SELECT p2.person_id FROM dim_person p2 WHERE p2.person_sk = f.person_sk
)
JOIN dim_person current_p ON current_p.person_id = p.person_id AND current_p.is_current = TRUE
JOIN dim_branch b ON b.branch_sk = current_p.branch_sk
GROUP BY b.branch_name
ORDER BY method, branch_name;
