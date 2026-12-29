-- Contracts per buyer. Each contract counted once (contracts view), whatever number of
-- documents mention it. Amounts are contract amounts (ceilings), never payments.
SELECT c.state, o.name AS buyer,
       count(*) AS contracts,
       sum(c.original_amount + c.amendment_amount) AS contract_amount_total,
       min(c.term_start) AS first_term_start,
       max(c.term_start) AS last_term_start,
       CASE WHEN count(*) < 5 THEN 'small sample' ELSE '' END AS sample_note
FROM contracts c JOIN organizations o ON o.org_id = c.buyer_org_id
GROUP BY c.state, o.name
ORDER BY contract_amount_total DESC, buyer, c.state;
