SET search_path TO de_w3, public;
WITH item_month AS (
    SELECT d.year_num, d.month_num, i.item_id, i.title,
           SUM(f.quantity) AS total_quantity,
           SUM(f.revenue) AS total_revenue
    FROM fact_event f
    JOIN dim_date d ON d.date_sk = f.date_sk
    JOIN dim_item i ON i.item_sk = f.item_sk
    GROUP BY d.year_num, d.month_num, i.item_id, i.title
),
ranked AS (
    SELECT *,
           DENSE_RANK() OVER (
               PARTITION BY year_num, month_num
               ORDER BY total_quantity DESC
           ) AS item_rank
    FROM item_month
)
SELECT year_num, month_num, item_id, title, total_quantity,
       ROUND(total_revenue, 2) AS total_revenue, item_rank
FROM ranked
WHERE item_rank <= 3
ORDER BY year_num, month_num, item_rank, item_id;
