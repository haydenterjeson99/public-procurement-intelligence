# Role contracts

Four roles, each a separate subagent with its own model so cost and quality can be measured per role. The single-pass baseline does extraction, checking and grouping in one agent.

Since 2026-12-06 the research batches use Sonnet for discovery, one Sonnet pass over the documents (`baseline.md`, written to `extracted.json`) and an Opus check (`check.md`, written to `checked.json`). The table below is the Session 2 comparison setup.

| Role | Default model | Reads | Writes |
|---|---|---|---|
| Discovery | Haiku | a jurisdiction and the vocabulary in docs/pilot.md | `sources.jsonl`, `searches.jsonl` |
| Extraction | Haiku | source files | `candidates.json` (Fact objects with `status: "candidate"`) |
| Verification | Opus | source files + `candidates.json` | `verified.json` (Fact objects with a verdict) |
| Integration | Sonnet | `verified.json` only, never the documents | `integrated.json` (Facts with a `group` label) |
| Baseline (single pass) | Sonnet | source files | `baseline.json` (Facts with a `group` label) |

## Fact object

Every role reads and writes the same shape. Unknown fields are omitted or null; never guessed.

```json
{
  "doc_id": "D06",
  "stage": "approved",
  "buyer": "Albany County",
  "seller": "NYS ITS",
  "vendor": null,
  "contributor": "Town of Bethlehem",
  "product": "aerial imagery upgrade",
  "amount": 9700,
  "amount_type": "contribution_ceiling",
  "date": "2021-03-08",
  "date_type": "introduced",
  "identifier": "Resolution 80 of 2021",
  "passage": "up to the amount of $9,700 with the Town of Bethlehem",
  "status": "candidate",
  "verdict": null,
  "group": null
}
```

- `stage`: planned, budgeted, solicited, approved, awarded, contracted, amended, paid, delivered.
- `amount_type`: estimate, appropriation, budget_amendment, authorization_ceiling, contract_amount, amendment, payment, contribution_ceiling, other.
- `amount`: a number, no $ or commas. One Fact per event; the same money printed again elsewhere is not a new Fact (see `also_in`).
- `also_in` (optional): other places the same money appears, as a list of `{"doc_id", "passage_start"}`. Added 2026-12-07.
- `passage`: exact text copied from the document that contains the amount. The scorer checks that it is in the document.
- `status`: `candidate` (extraction), `verified` or `rejected` (verification).
- `verdict`: verification's one-line reason ("supported", "amount is a threshold, not a purchase", "stage corrected from paid to approved").
- `group`: integration's label for one procurement (for example `albany-county-2021-ortho-upgrade`). Facts in different documents about the same purchase share a group.

## Rules every role follows

- Only public records. Nothing from Hayden's former employer that is not public.
- A payment is a `paid` fact only when the document records money actually paid. An award, contract or authorization is never a payment.
- Thresholds, legal limits and unrelated numbers (for example "approval required above $25,000") are not facts.
- A document with no imagery procurement in it yields no facts.
