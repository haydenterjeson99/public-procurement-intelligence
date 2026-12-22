-- Unit prices only where a source documents both the price and the area it covers.
-- Empty until a source states an area (see docs/data-dictionary.md).
SELECT state, project_id, title, contract_number, total_amount, area_value, area_unit,
       round(price_per_area_unit, 2) AS price_per_area_unit
FROM comparable_prices
ORDER BY price_per_area_unit;
