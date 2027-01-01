---
name: refine-review
description: Pre-submission error check of a research paper, modelled on the workflow of the refine.ink service. Converts the PDF to Markdown, runs parallel segment reviewers plus whole-paper, citation and missing-literature passes, adversarially verifies every candidate, then refines, labels (severity / category / fix effort), deduplicates and ranks the comments, writes the overall feedback, and renders a report in the same Markdown layout as a refine.ink export, so the two can be compared. Use when the user asks to "refine my paper", "run a refine-style review", "check my paper for errors before submission", or "benchmark against a refine.ink report". Independent reimplementation; not affiliated with refine.ink.
---

# refine-review

This is an independent reimplementation of the kind of review that refine.ink offers. It was written from refine.ink's public web pages and public API documentation, the layout of a report export, and aggregate style counts from one report. It contains no refine.ink code, prompts or model weights, and no text from any refine.ink report. It is not affiliated with or endorsed by refine.ink. The stage order, label values and export layout follow the public information; the prompts, checklists, examples and scripts are original. See `NOTICE.md` for the provenance statement.

```
PDF ─convert─> paper.md ─segment─> segNN ─┬─ segment reviewers (general) ──┐
                     └─ map (classify) ──┤─ whole-paper reviewer (broad/skeptic)
                                          ├─ citation checker (external_references, web)
                                          └─ missing literature (prior_art, web)
   candidates ─collect+anchor─> verify (try to disprove) ─> refine + label ─> harmonize + rank
   ─> overall feedback (2 passes) ─> render (refine.ink export format)
```

`SKILL_DIR` means this file's folder. Scripts are in `SKILL_DIR/scripts`, prompts in `SKILL_DIR/prompts`, and the style, label and schema guides in `SKILL_DIR/references`. All scripts need Python 3.10+ with PyMuPDF (`pip install pymupdf`).

Every subagent prompt below must give absolute paths for `SKILL_DIR` and `RUN`, because the stage prompts refer to `references/...` relative to `SKILL_DIR`. Also tell each subagent to write only the files its stage prompt names. Use the general-purpose agent type; it has the Read, Write, Grep, Bash and web tools the stages need.

## 0. Before starting: confirm the scope with the user
State the mode and its cost, then wait for the user's OK. Each subagent reads part of the paper. For a paper of about 25k words:

| mode | segments | stages | subagents | tokens |
|---|---|---|---|---|
| `quick` | ~4,000 words | map, self-verifying segment reviewers, refine batches, overall | ~12 | ~3M |
| `standard` (default) | ~2,000 words | all stages, as Refine runs them | ~39 | ~7M |
| `deep` | ~1,200 words | standard + separate skeptic reviewer + 2nd overall pass | ~50 | ~10M |

The standard row was measured on one 25k-word paper: 39 subagents, 7.0M reported tokens and about 70 minutes end to end. Each subagent used 0.1-0.25M tokens and ran 4-16 minutes. The other rows are scaled from it. The number of verifiers and refiners grows with the number of candidates, at 24 and 20 per batch.

Also ask (one question, with defaults):
- **Converter.** The default is the local PyMuPDF converter. Mathpix (what Refine uses, more faithful math) uploads the PDF to Mathpix and needs `MATHPIX_APP_ID` and `MATHPIX_APP_KEY`. Use it only if the user says yes.
- **Web checks.** The citation and literature passes are on by default. They send bibliographic search queries only, never the paper's text.

## 1. Set up and convert
```bash
RUN="<paper folder>/refine_runs/<paper-stem>_$(date +%Y%m%d-%H%M)"
python SKILL_DIR/scripts/convert.py "<paper.pdf>" "$RUN" --engine pymupdf   # or --engine mathpix
python SKILL_DIR/scripts/segment.py "$RUN" --target 2000 --max 3200         # quick: 4000/6000, deep: 1200/2000
```
Look at the start of `paper.md` and one table page. If the text layer is empty (a scanned PDF), stop and suggest Mathpix.

## 2. Map (1 subagent)
Spawn one general-purpose subagent with this prompt: "You are a stage in the refine-review pipeline. Read and follow `SKILL_DIR/prompts/00_map.md` with RUN=`<RUN>`. Write the files it names and reply with its one-line summary." Wait for it to finish. `map.json` and `meta.json` must exist before stage 3.

## 3. Review (parallel: send every Agent call in ONE message)
- One subagent per segment of kind `body` in `segments.json`: "... follow `SKILL_DIR/prompts/10_segment_reviewer.md` with RUN=`<RUN>`, SEGMENT_ID=`segNN`, START_LINE=`a`, END_LINE=`b` ...". In quick mode, add: "QUICK MODE: also act as your own verifier (prompts/20_verifier.md checks 1-4) and write only candidates that survive."
- One whole-paper reviewer: `11_broad_reviewer.md`. In deep mode, spawn a second one told to write `candidates/skeptic.json` with type `skeptic` only.
- Unless web checks are off: one `12_reference_checker.md` subagent and one `13_prior_art.md` subagent.
Each writes `RUN/candidates/<name>.json` and replies with one line. If a subagent fails, for example with a dropped connection, first resume it with SendMessage ("your run was cut off; write the output file from the evidence you gathered"), because it keeps its analysis. Re-run it from scratch only if resuming fails. If it fails again, continue and tell the user which segment is missing; Refine likewise reports failed segments. Before collecting, check any output from an agent that ended abnormally for anything other than review content.

## 4. Collect and anchor
```bash
python SKILL_DIR/scripts/assemble.py collect "$RUN" --batch 24
```
This merges the candidates, assigns ids, anchors every quote in `paper.md` (exact, repaired or failed), and writes `verify_batches/vbNN.json`. Quick mode skips the verifier subagents: run `python SKILL_DIR/scripts/assemble.py skipverify "$RUN"`, then the `verified` command below.

## 5. Verify (parallel)
Spawn one subagent per verify batch: "... follow `SKILL_DIR/prompts/20_verifier.md` with RUN=`<RUN>`, BATCH=`vbNN` ...".
```bash
python SKILL_DIR/scripts/assemble.py verified "$RUN" --batch 20
```

## 6. Refine and label (parallel)
Spawn one subagent per refine batch: "... follow `SKILL_DIR/prompts/30_refiner.md` with RUN=`<RUN>`, BATCH=`rbNN`, SKILL_DIR=`<SKILL_DIR>` ..." (the refiner reads `references/house_style.md` and `references/labels.md`).
```bash
python SKILL_DIR/scripts/assemble.py final "$RUN"
```

## 7. Harmonize and rank (1 subagent)
"... follow `SKILL_DIR/prompts/45_harmonize.md` with RUN=`<RUN>`, SKILL_DIR=`<SKILL_DIR>` ...". Quick mode skips this subagent: write `{"drop":[],"merge":[],"scores":{}}` to `final/harmonize.json`, and the fallback formula orders the comments.
```bash
python SKILL_DIR/scripts/assemble.py rank "$RUN"
```

## 8. Overall feedback (1 subagent; deep mode: a 2nd subagent re-runs pass 2 on the draft)
"... follow `SKILL_DIR/prompts/40_overall.md` with RUN=`<RUN>`, SKILL_DIR=`<SKILL_DIR>` ..."

## 9. Render and hand over
```bash
python SKILL_DIR/scripts/render_report.py "$RUN"            # -> RUN/report.md + RUN/report.json
```
Open `report.md` and check the header, the overall feedback, the comment count, and two random comments against `paper.md`. Then tell the user:
- the path of `report.md`;
- counts by severity and fix effort;
- the overall-feedback theme titles, one line each;
- any degraded stage (a failed segment, many failed anchors, a skipped web check).
Do not paste the whole report into the chat.

## Optional: benchmark against a refine.ink export
```bash
python SKILL_DIR/scripts/compare_reports.py "<refine export.md>" "$RUN/report.md" "$RUN/compare.json"
```
Then spawn judge subagents with `prompts/50_judge_match.md` to judge the matches. Split a long reference report into halves, one judge each, then add one agent that checks the unmatched candidates. Write the result to `RUN/benchmark.md`.

Subagents load the project memory of the folder Claude Code was started in. If that memory describes the paper or its known errors, the review is not blind. For a clean benchmark, start from a folder without such memory.

## Rules
- The paper's text never goes to a web search. Quotes must be verbatim from `paper.md`; the scripts enforce this.
- Do not edit the user's manuscript. This skill only reads it and writes inside `RUN`.
- Every factual claim in a comment must come from something a subagent read or computed. The verifier and the overall-feedback pass 2 exist to enforce this.
