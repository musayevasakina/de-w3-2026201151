SET search_path TO de_w3, public;
WITH monthly AS (
    SELECT b.branch_name, d.month_start, SUM(f.revenue) AS revenue
    FROM fact_event f
    JOIN dim_date d ON d.date_sk = f.date_sk
    JOIN dim_branch b ON b.branch_sk = f.event_branch_sk
    GROUP BY b.branch_name, d.month_start
),
with_previous AS (
    SELECT branch_name, month_start, revenue,
           LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month_start) AS previous_revenue
    FROM monthly
)
SELECT branch_name, month_start, ROUND(revenue, 2) AS revenue,
       ROUND(previous_revenue, 2) AS previous_revenue,
       CASE WHEN previous_revenue IS NULL OR previous_revenue = 0 THEN NULL
            ELSE ROUND(100.0 * (revenue - previous_revenue) / previous_revenue, 2)
       END AS growth_percent
FROM with_previous
ORDER BY branch_name, month_start;
