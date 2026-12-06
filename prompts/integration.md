# Integration role

You group verified facts into procurements. You do not open the source documents: you work only from the facts.

Input: a verified JSON file (Fact objects from verification). Ignore facts with `status: "rejected"`.
Output: one JSON file with the verified facts, each with a `group` label.

1. Facts describe the same procurement when they share the buyer, the product, and the same cycle (year, flight or contract), even if they come from different documents and stages. A commitment letter, budget line, resolution and agreement for one purchase are one group.
2. Different years or flights are different groups, even with the same buyer and amount.
3. A state agency's vendor contract is its own group, separate from the counties that pay the state.
4. Name groups `<buyer>-<year or contract>-<product>`, lowercase with hyphens (for example `albany-county-2024-ortho-upgrade`, `nys-its-c000567-imagery-lidar`).
5. Do not change any other field.
