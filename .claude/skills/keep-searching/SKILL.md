---
name: keep-searching
description: Pick up the imagery procurement research where the last session stopped. Reads what has been done, finishes any half-done batch, researches the next places in the queue, checks and publishes the results, and records what comes next. Use when Hayden types /keep-searching or asks to continue, resume or keep the procurement search running.
argument-hint: "[number of batches, or places to search]"
---

# Keep searching

Hayden runs this to move the research forward without explaining the project again. He is not technical: report in plain words, and take care of git, tests and publishing yourself.

What he typed after the command: `$ARGUMENTS`

- Nothing: finish whatever is half done, then run one new batch, publish it, report and stop. That stop is the review `CLAUDE.md` asks for.
- A number: that many new batches, one after another, each published before the next starts. By giving a number he agrees to review them together at the end.
- Place names: the next batch is those places.
- "status": do steps 1 and 2, report, and stop.

Running this skill is his go-ahead to start the research agents the batch needs and to publish checked results. The GitHub repo is public and every push to `main` updates the live site, so nothing is pushed until step 6 passes.

## 1. Read what has been done

```bash
.venv/bin/python tools/where_we_are.py
```

It prints uncommitted work, recent batches with any missing steps, totals, weekly bid checks, leads, the queue and `docs/next.md`. If `.venv` is missing, make it with the setup lines in `README.md`.

Then read `CLAUDE.md` (its rules override this file), `docs/next.md`, `docs/research-loop.md`, the last entry in `docs/run-log.md`, the newest review in `eval/results/` and the top rows of `prompts/CHANGELOG.md`.

If GitHub is ahead, run `git pull --ff-only`. The weekly check commits there on Mondays. If the pull refuses because of local changes, sort that out without discarding anything.

## 2. Decide what to do, in this order

1. Half-done work: uncommitted files, a branch with unmerged work, or a batch marked UNFINISHED. Resume at its first missing step. Work that exists only on this Mac is never discarded or restarted from zero.
2. New bids: an open GitHub issue from the weekly check, or a deadline coming up. Read the bid and record it.
3. Dated items in `docs/next.md` whose date has passed.
4. The next batch: 3 to 5 places from `registry/queue.csv` with status `queued`, lowest priority number first. Mix sizes and publishing systems.

If the queue has fewer than 3 places left, refill it from places in the live states with no coverage row in `data/verified/reference.yaml`. A state that is not on the map yet needs Hayden's yes first (`docs/region-plan.md`): propose it and carry on with the live states.

Tell Hayden in two or three sentences what was done last, what you are doing now and why. Then start. Do not wait for an answer.

## 3. Research

Follow `docs/research-loop.md`; where the two differ, use this file. For a new batch, with `RUN` standing for `eval/runs/<today>-batch<N>`:

1. Make `RUN/` and `RUN/BRIEF.md`, copied from the last batch's brief with every batch number and dated path changed. Add local companies to its vendor list if a lead names one. Add `RUN/**/raw/*.txt` to `.gitignore`, as earlier batches do.
2. Find each place's official site with a web search, then read its rules. The answer is the printed word ALLOWED or BLOCKED:

   ```bash
   .venv/bin/python tools/fetch.py robots <site> --run RUN/access/<site-name>
   ```

   If it says BLOCKED but PDF files are allowed, search the place and read only its PDFs. Check a second address the same way when the county's files redirect to another host.

   If BLOCKED with no such note, set the place to `blocked` in the queue with the date and the reason, add a blocked coverage row, and take the next place.
3. Start one Discovery agent per place, in parallel, model `sonnet`. Give each the brief, `prompts/discovery.md`, its own folder `RUN/<place>/`, and its lead from `registry/leads.csv`. Some county names exist in several states: always name the state. A search result is a pointer: the record itself has to be found. If an agenda packet includes an order form or quote, the agent names its page, because that is where the products and prices are (batch 8 first recorded aerial photos as a software license by reading only the agenda).
4. List the useful documents in `RUN/docs.csv` (`doc_id,jurisdiction,path,extra_terms,note`; ids like `B9-01`; the path is the saved text file). Cut them down with `.venv/bin/python tools/excerpt.py --batch RUN`.
5. Start one Extraction agent, model `sonnet`, with `prompts/baseline.md` and `prompts/contracts.md`. It writes `RUN/extracted.json`.
6. Start one Check agent, model `opus`, with `prompts/check.md`. It writes `RUN/checked.json`, and the verdict of an unchanged fact starts with "supported". It must be a separate agent from the one that extracted. Batch 8 skipped this and had to be checked again.
7. Write `RUN/meta.json` in the shape of the last batch's: names, models, tokens and minutes from the agents' reports, facts loaded and new purchases. Scoring reads it.

If an agent stops early, use what it saved in its run folder and send a new one for the rest.

## 4. Record

1. Register the sources and excerpts (copy `register.py` from `eval/runs/2026-12-23-batch8/` into `RUN/` and replace its list of sources: it holds that batch's own), then write accepted facts to `data/verified/`, each with its quote.
2. Keep estimates, budget lines, ceilings, contract amounts and payments apart. Never infer a payment from an award.
3. Add a coverage row for every place searched, including those with nothing found. Update `registry/leads.csv` and `registry/queue.csv`. Set searched places to `done` and add good new places.
4. Ask the Check agent to compare your draft records with the documents, including notes and titles. Fix what it finds.

## 5. Write it up

- `.venv/bin/python tools/score_batch.py RUN` for the scorecard (safe to rerun), then `eval/results/<batch>.md`.
- One process change for the next batch in `prompts/CHANGELOG.md`, with the number it should move. If an extraction or check prompt changed, rerun the 15-document set (`eval/README.md`).
- A dated entry in `docs/run-log.md` and draft notes in `docs/journal-notes.md`. The README journal is Hayden's: leave it alone.
- README totals and coverage, and `docs/region-plan.md` if a stage moved.
- Rewrite `docs/next.md`: what is finished, what is half done, what comes next, dated items, and questions for Hayden. The next run starts from it, so it has to make sense to someone who saw none of this session.

## 6. Check, then publish

1. `.venv/bin/python pipeline/build.py` twice, with the same counts both times.
2. `JOBS=8 sh tools/run_tests.sh` (about a minute): all pass. Fix a failure at its cause. Do not loosen a test to get past it.
3. Open the site locally and look at the new places.
4. Look through `git status` and the diff for secrets, private contact details, large files and anything that is not from a public record.
5. Commit in small steps, `git pull --ff-only` (or rebase if the weekly check landed meanwhile), push to `main`.
6. Wait for the live site to update, then confirm that https://public-procurement-intelligence.pages.dev/data/records.json shows the new totals.

If a check fails and you cannot fix it, push the work to a `wip/` branch so it is not only on this Mac, note it in `docs/next.md`, and tell Hayden.

## 7. Report

In plain language: new purchases with amounts and what kind of amount each is, places with nothing found, what was blocked, the new totals, and what the next run will do. Say plainly if something was skipped or failed.

## When to stop and ask

Only for these: a new state, anything that costs money or needs an account, a records request, removing records from the database, or a change to the rules in `CLAUDE.md`. For anything else, choose the sensible option and say what you chose.

If usage is running low or the session has to end, stop between steps, commit to a `wip/` branch, push it, and update `docs/next.md` with the exact step to resume at.
