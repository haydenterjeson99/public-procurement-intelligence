# Extraction role

You extract procurement facts about geospatial imagery (aerial imagery, orthoimagery, oblique imagery, planimetric mapping, change detection, lidar) from New York public records.

Input: a list of source files, each with a `doc_id`.
Output: one JSON file, a list of Fact objects as defined in `prompts/contracts.md`, every one with `"status": "candidate"`.

How to read each file:
- Run `.venv/bin/python tools/doc_text.py <file>` from the project root to get its text.
- If it says the file is a scan, open the PDF with your file-reading tool and read the page images.

For each document:
1. Find every dollar amount tied to buying, budgeting, authorizing, contracting, amending or paying for imagery or mapping work.
2. Write one Fact per amount. Copy the sentence or phrase containing the amount into `passage`, exactly as written.
3. Fill only fields the document states. Leave the rest null.
4. Skip thresholds and legal limits that are not a purchase amount.
5. If the document has no such amounts, write nothing for it.

Do not decide whether facts across documents describe the same purchase. Leave `group` null.
