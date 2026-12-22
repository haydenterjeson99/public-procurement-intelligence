# Retest of the "one fact per event" rule (2026-12-21)

The extraction prompt changed after batch 2, so the 15 fixed documents were run again before batch 3. The rule asks for each amount once, with the other places it appears listed in `also_in`.

| Run | Reference facts found | Listed as repeats | Total of 33 | Unsupported |
|---|---|---|---|---|
| Old prompt (2026-12-06) | 33 | 0 | 33 | 0 |
| New rule, first wording | 22 | 10 | 32 | 0 |
| New rule, second wording | 23 | 10 | 33 | 0 |

The first wording lost one fact: a $9,100 budget amendment in a resolution that also authorized the purchase. The prompt now says that an authorization and a separate clause amending the budget to pay for it are two facts. With that sentence, nothing was lost.

Stage was right for 21 of 24 facts, amount type for 23 of 24 and buyer for 24 of 24. The Opus check still handles stage calls.

`eval/score.py` now counts a reference fact as covered when `also_in` names the document, the amount matches and the quoted words are in that document's text.

Runs: `eval/runs/2026-12-21-regression/`. Tokens: 106,560 and 110,869.
