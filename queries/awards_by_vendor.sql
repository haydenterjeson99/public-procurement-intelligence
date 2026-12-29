-- Contracts per seller or vendor named on the contract event. For county upgrades the
-- seller is the state (ITS); the imagery company behind ITS appears on ITS's own contracts.
SELECT c.state, o.name AS seller_or_vendor,
       ep.role,
       count(DISTINCT c.contract_number || '|' || c.project_id) AS contracts,
       sum(c.original_amount + c.amendment_amount) AS contract_amount_total,
       CASE WHEN count(DISTINCT c.contract_number || '|' || c.project_id) < 5 THEN 'small sample' ELSE '' END AS sample_note
FROM contracts c
JOIN events e ON e.project_id = c.project_id AND e.identifier = c.contract_number AND e.stage = 'contracted'
JOIN event_parties ep ON ep.event_id = e.event_id AND ep.role IN ('seller', 'vendor')
JOIN organizations o ON o.org_id = ep.org_id
GROUP BY c.state, o.name, ep.role
ORDER BY contract_amount_total DESC, seller_or_vendor, c.state, ep.role;
