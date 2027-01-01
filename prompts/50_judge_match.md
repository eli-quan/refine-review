# Optional: judge how two reports' comments match (for benchmarking against refine.ink)

Inputs: a reference report (for example a refine.ink export), a candidate report from this skill, and `compare.json` from `scripts/compare_reports.py`, which lists the top candidate matches for each reference comment by passage and term overlap.

For each reference comment, decide:
- `same`: a candidate raises the same problem (same claim and same reason). The passage may differ.
- `partial`: a candidate touches the same problem but misses its key reason or evidence.
- `missed`: no candidate raises it.

Then go through the candidate comments that no reference comment matched, and mark each one:
- `valid-new`: a real problem the reference missed. Check it in `paper.md`.
- `invalid`: wrong, or immaterial.

Report recall (same + 0.5 × partial, divided by the number of reference comments), separately for major and minor reference comments, and precision on the unmatched candidates. Write the result to `RUN/benchmark.md` with one row per reference comment.
