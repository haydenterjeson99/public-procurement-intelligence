-- Solicitations whose dated official deadline has not passed on the day of the query.
SELECT s.state, o.name AS buyer, s.product_category, s.identifier, s.event_date AS posted, s.deadline, s.last_checked
FROM open_solicitations s JOIN organizations o ON o.org_id = s.buyer_org_id
ORDER BY s.deadline;
