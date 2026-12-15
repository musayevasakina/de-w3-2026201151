SET search_path TO de_w3, public;
WITH monthly AS (
    SELECT b.branch_name,
           d.year_num,
           d.month_num,
           d.month_start,
           COUNT(*) AS event_count,
           SUM(f.revenue) AS revenue
    FROM fact_event f
    JOIN dim_date d ON d.date_sk = f.date_sk
    JOIN dim_branch b ON b.branch_sk = f.event_branch_sk
    GROUP BY b.branch_name, d.year_num, d.month_num, d.month_start
)
SELECT branch_name, year_num, month_num, event_count, ROUND(revenue, 2) AS revenue
FROM monthly
ORDER BY year_num, month_num, branch_name;
