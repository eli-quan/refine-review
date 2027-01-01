# Run folder and file formats

Each review runs in its own folder, `RUN = <paper folder>/refine_runs/<paper-stem>_<YYYYMMDD-HHMM>/`. Every stage reads files and writes files. Each stage (a subagent in an agent tool, or one model call made by `scripts/run_pipeline.py`) writes its own output file.

```
RUN/
  paper.md  images/  pages/  convert.json       stage 0 convert      (scripts/convert.py)
  segments.json  segments/segNN.md              stage 1 segment      (scripts/segment.py)
  map.json  meta.json                           stage 1 analyze      (prompts/00_map.md)
  candidates/segNN.json                         stage 2 review       (prompts/10_segment_reviewer.md)
  candidates/broad.json                         stage 2 review       (prompts/11_broad_reviewer.md)
  candidates/references.json                    stage 2 review       (prompts/12_reference_checker.md)
  candidates/prior_art.json                     stage 2 review       (prompts/13_prior_art.md)
  candidates_all.json  verify_batches/vbNN.json glue                 (assemble.py collect)
  verified/vbNN.json                            stage 3 verify       (prompts/20_verifier.md)
  verified_all.json  dropped.json  refine_batches/rbNN.json  glue    (assemble.py verified)
  refined/rbNN.json                             stage 4 refine+label (prompts/30_refiner.md)
  final/refined_all.json  final/harmonize_input.md           glue    (assemble.py final)
  final/harmonize.json                          stage 5 harmonize    (prompts/45_harmonize.md)
  final/comments.json                           glue                 (assemble.py rank)
  final/overall.md                              stage 6 overall      (prompts/40_overall.md)
  report.md  report.json                        stage 7 render       (scripts/render_report.py)
```

## meta.json
```json
{"title": "Full paper title", "domain": "social_sciences/economics", "taxonomy": "academic/research_paper"}
```

## Candidate file (`candidates/<name>.json`)
```json
{
  "reviewer": "seg04",
  "type": "general",
  "comments": [
    {
      "quote": "verbatim span copied from paper.md (one contiguous passage, 15-120 words)",
      "title": "Problem-stating title, 4-13 words",
      "message": "Draft feedback: thesis, evidence, recommendation",
      "evidence": ["Appendix Table 6, Col (2), line 412: coefficient 0.084, mean enrollment 12.5, mean price 3.1",
                   "Section 5.2, line 233: 'the implied elasticity is 0.412'"],
      "check": "Recomputed 0.084 * 12.5 / 3.1 = 0.339 vs reported 0.412 (python)",
      "lens": "numbers",
      "confidence": 0.8,
      "sources": [{"title": "...", "url": "https://..."}]
    }
  ]
}
```
`type` is one of `general`, `broad`, `skeptic`, `external_references` or `prior_art`. A broad file may set `type` on each comment to tell `broad` and `skeptic` apart. Keep `sources` empty unless a web source backs the comment.

## Verifier output (`verified/vbNN.json`)
```json
{"batch": "vb03", "results": [
  {"id": "c017", "verdict": "keep", "reason": "Recomputed: holds."},
  {"id": "c018", "verdict": "revise", "reason": "Premise half wrong: Col (6) does include the income control.",
   "message": "corrected draft ...", "quote": "better verbatim span (optional)", "title": "(optional)"},
  {"id": "c019", "verdict": "drop", "reason": "Footnote 7 already addresses this."}
]}
```

## Refiner output (`refined/rbNN.json`)
```json
{"batch": "rb02", "comments": [
  {"id": "c017", "types": ["general"], "title": "...", "quote": "verbatim span", "message": "final house-style text",
   "severity": "minor", "nature": ["error", "presentation"], "scope": "supporting", "fix_effort": "rework",
   "label_reasons": "Q1 no; Q2 no; Q3 no (supporting); Q4 no -> minor"}
]}
```
When the refiner merges several same-passage comments into one, its `id` is the first input id and `merged_from` lists every id it replaces.

## Harmonizer output (`final/harmonize.json`)
```json
{
  "drop": ["c044"],
  "merge": [{"keep": "c012", "absorb": ["c031"], "title": "optional new title", "message": "optional merged text"}],
  "scores": {"c012": 0.97, "c017": 0.55}
}
```

## Final comment (`final/comments.json` and `report.json`)
These fields mirror Refine's public `CommentSchema`: `id`, `title`, `quote`, `paragraph`, `message`, `score`, `types`, `severity`, `nature`, `scope`, `fix_effort`, plus `anchor` (`status`, `start_line`, `end_line`, `segment`).
