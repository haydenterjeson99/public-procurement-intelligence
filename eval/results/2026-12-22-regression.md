# Retest of the background-clause rule (2026-12-22)

A resolution often states a price in its background (WHEREAS) clauses and then authorizes the purchase without repeating it. Batch 3 marked half of those amounts as approved. The extraction prompt now says: an amount that appears only in a WHEREAS clause is `planned`, unless the clause reports an earlier event, which keeps that event's stage.

The rule was tested twice before any new county was read.

| Test | Facts found | Unsupported | Stage right |
|---|---|---|---|
| 15 fixed documents, old wording (2026-12-21) | 33 of 33 | 0 | 21 of 24 |
| 15 fixed documents, new wording | 33 of 33 (26 found, 7 listed as repeats) | 0 | 25 of 27 |
| Batch 3 documents, old wording | 14 of 14 | 0 | 7 of 14 |
| Batch 3 documents, new wording | 14 of 14 | 0 | 14 of 14 |

Batch 3 is the set the rule was written from, so its 14 of 14 shows the wording works, and the fixed documents show it did no harm elsewhere. Batch 4 is the first test on documents the rule had never seen.

Runs: `eval/runs/2026-12-22-regression/`. Tokens: 115,833 and 102,530.
