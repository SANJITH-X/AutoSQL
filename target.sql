WITH customer_totals AS (
    SELECT
        o.customer_id,
        COUNT(o.id) AS completed_orders_2026,
        ROUND(SUM(o.quantity * p.price), 2) AS total_spent
    FROM orders o
    JOIN products p ON p.id = o.product_id
    WHERE o.status = 'completed'
      AND o.order_date >= '2026-01-01'
      AND o.order_date < '2027-01-01'
    GROUP BY o.customer_id
    ORDER BY total_spent DESC, o.customer_id ASC
    LIMIT 20
)
SELECT
    c.id,
    c.name,
    c.region,
    ct.completed_orders_2026,
    ct.total_spent
FROM customer_totals ct
JOIN customers c ON c.id = ct.customer_id
ORDER BY ct.total_spent DESC, c.id ASC;