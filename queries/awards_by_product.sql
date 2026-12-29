-- Contracts per product category, each contract counted once.
SELECT c.state, c.product_category,
       count(*) AS contracts,
       sum(c.original_amount + c.amendment_amount) AS contract_amount_total,
       CASE WHEN count(*) < 5 THEN 'small sample' ELSE '' END AS sample_note
FROM contracts c
GROUP BY c.state, c.product_category
ORDER BY contracts DESC, c.product_category, c.state;
