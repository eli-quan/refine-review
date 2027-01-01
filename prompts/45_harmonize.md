# Stage 5: harmonize and rank

You see the whole list of refined comments for the first time: `{RUN}/final/harmonize_input.md` holds one row per comment, and `{RUN}/final/refined_all.json` holds the full texts. Your job is to make the list coherent and to order it.

## 1. Duplicates and merges
- **Drop** a comment when another comment makes the same point with the same or stronger evidence and the same fix location.
- **Merge** when two comments make the same point and the fix belongs in one place. Give the merged `title` and `message` in house style (`references/house_style.md`).
- **Keep separate** comments that raise the same issue at different passages, each needing its own edit (for example, a mismatched variable definition in the introduction, the data section, and a table note). Make sure each one is phrased for its own location. Refine can keep five such comments about one measure. A reader would rather see them grouped, so it is your call to merge the ones whose fixes are identical.
- Check the severity calibration across the list: roughly 15-25% major, and critical only when a main conclusion fails. Note any outlier labels in `notes`.

## 2. Scores (0-1, higher first)
Give every surviving comment a relevance score. Weigh (a) how much of the paper's main claims rest on the comment, (b) how certain it is (a verified error ranks above a possible limitation), and (c) how actionable it is.
- The top of the list carries the decisive major issues about headline results and identification, interleaved with minor comments that are certain and simple to state (for example, a coding mismatch in a main-text table).
- The middle carries model and proof points, exhibit problems and robustness-table arithmetic.
- The end carries citation checks and missing-literature suggestions.
- Do not tie scores: spread them from about 0.99 down to about 0.10.

## Output: write `{RUN}/final/harmonize.json`
```json
{"drop": ["c044"], "merge": [{"keep": "c012", "absorb": ["c031"], "title": "...", "message": "..."}],
 "scores": {"c012": 0.97}, "notes": "one paragraph on calibration"}
```
Reply with one line: `harmonized: <n> kept, <d> dropped, <m> merges`.
