# refine-review

**A multi-agent, pre-submission error check for research papers, packaged as a Claude Code skill.**

![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab)
![Status: beta](https://img.shields.io/badge/status-beta-orange)

refine-review reads your paper the way a careful referee does, one section at a time, and reports what is wrong before a referee finds it:
- numbers that do not follow from your tables;
- claims that go beyond the evidence, and comparison groups that do not identify what the text says;
- propositions stated more strongly than their proofs show;
- mislabeled figures, miscited references and missing literature.

Every comment meets three rules:
- It quotes the exact passage it is about, and a script checks that the quote appears verbatim in the paper.
- It has survived a verifier agent whose only job was to disprove it.
- It carries a severity, a category and a fix-effort label, assigned from fixed checklists.

The report uses the same Markdown layout as a [refine.ink](https://www.refine.ink/) export, so you can set the two side by side.

> Independent implementation, built from public information. Not affiliated with or endorsed by refine.ink. See [NOTICE.md](NOTICE.md).

## What you get

A `report.md` with two parts:

- **Overall feedback.** 4 to 6 themes, each a decisive issue for the paper's central argument, in two paragraphs. The themes are ordered along the argument, and every number in them has been checked against the paper.
- **Detailed comments**, ranked by relevance. Each one shows **Importance** (Critical, Major, Minor, Suggestion), **Category** (Error, Interpretation, Presentation, More work) and **Fix effort** (Quick fix, Needs rework, Needs new work), followed by the quoted passage and the feedback.

Here is one comment from [`examples/sample_report.md`](examples/sample_report.md). The paper in that sample, its quotes and its numbers are all invented:

> ### 3. Appendix Table 6: elasticities do not follow from the reported coefficients
>
> **Importance**: Minor · **Category**: Error · **Fix effort**: Quick fix
>
> **Quote**: `| Implied elasticity | 0.297 | 0.412 | 0.188 | 0.254 | 0.190 |`
>
> **Feedback**: In Appendix Table 6, the reported elasticities appear inconsistent with the coefficients and sample means shown in the same table. The coefficients match Table 3, so the error most likely lies in the elasticity row, not in the estimates.
>
> - Column (2): The coefficient and means give 0.084 × 12.5 / 3.1 ≈ 0.339, not the reported 0.412.
> - Columns (4) and (5): The same calculation gives 0.210 and 0.156, not the reported 0.254 and 0.190.
>
> Please recompute the elasticities in all columns and state which means they use.

A `report.json` with the same content, and a run folder that keeps every intermediate file, come with it. Every candidate, verdict and merge can be traced.

## How it works

```
PDF ─convert─> paper.md ─segment─> segNN ─┬─ segment reviewers (one per ~2,000 words)
                     └─ map (claims, numbers,├─ whole-paper reviewer (argument, identification)
                         exhibits, terms)    ├─ citation checker (web)
                                             └─ missing-literature scout (web)
   candidates ─anchor quotes─> verify (try to disprove) ─> refine + label ─> harmonize + rank
   ─> overall feedback (draft, then check every number) ─> report.md
```

| Stage | Who | What happens |
|---|---|---|
| Convert | script | PDF to Markdown with page markers, page renders and figure images. Local PyMuPDF by default; Mathpix if you ask for it. |
| Map | 1 agent | Records the paper's claims, key numbers and all their locations, exhibits, and terms defined more than once. |
| Review | 1 agent per segment + 3 | Segment reviewers work through seven lenses: arithmetic, claims against evidence, identification, theory and proofs, exhibits, internal consistency, institutional premises. They open every figure image. A whole-paper reviewer checks the argument as a chain. A citation checker and a literature scout search the web. |
| Anchor | script | Every quote is matched verbatim in `paper.md`; failed anchors go to the verifier. |
| Verify | 1 agent per 24 candidates | Each candidate is treated as wrong until re-checked: is the premise true, does the paper already handle it, does the reasoning hold, does it matter? The verifier keeps, revises or drops it. |
| Refine and label | 1 agent per 20 comments | Rewrites in one house style and labels scope, severity, category and fix effort from fixed checklists. |
| Harmonize | 1 agent | Removes duplicates across the whole list, merges where one fix serves both, then scores and ranks. |
| Overall feedback | 1 agent | Drafts the themes, then re-reads every sentence against the paper. |
| Render | script | Writes `report.md` and `report.json`. |

## Quick start

**Requirements**
- [Claude Code](https://claude.com/claude-code), with subagents and web search available.
- Python 3.10 or later, with PyMuPDF: `pip install pymupdf`.
- Optional: a Mathpix account (`MATHPIX_APP_ID`, `MATHPIX_APP_KEY`), for more faithful math conversion or for scanned PDFs.

**Install**

```bash
git clone https://github.com/eli-quan/refine-review.git ~/.claude/skills/refine-review
```

On Windows (PowerShell):

```powershell
git clone https://github.com/eli-quan/refine-review.git "$env:USERPROFILE\.claude\skills\refine-review"
```

**Run.** Start Claude Code in the folder that holds your paper, and ask:

```
Run refine-review on paper/draft.pdf
```

Before it starts, the skill states the mode, the expected cost and the converter, and waits for your OK. The report lands in `paper/refine_runs/draft_<timestamp>/report.md`.

## Modes and cost

Measured on a 25,000-word paper. Tokens count against your Claude plan or API budget.

| Mode | Segment size | Extra passes | Subagents | Tokens | Time |
|---|---|---|---|---|---|
| `quick` | ~4,000 words | reviewers verify their own candidates | ~12 | ~3M | — |
| `standard` (default) | ~2,000 words | all stages | ~39 | ~7M | ~70 min |
| `deep` | ~1,200 words | separate skeptic reviewer, second overall pass | ~50 | ~10M | — |

The standard row was measured; the other two are scaled from it.

## Privacy

- The review runs inside your own Claude Code session. As in any session, the agents read the paper through the Claude API.
- The default converter runs locally. Mathpix uploads the PDF, so the skill uses it only if you say yes.
- The citation and literature passes send bibliographic search queries only, never the paper's text.
- The skill never edits your manuscript. It writes only inside its run folder.

## How well does it work?

So far it has been tested on one paper: a 25,000-word empirical social-science paper, compared against a refine.ink report on the same paper (94 comments).

| | |
|---|---|
| Comments produced (standard mode) | 114 |
| refine.ink comments also raised | 78 fully and 9 partly, out of 94: **88% recall** (same = 1, partial = 0.5) |
| Of the 19 major ones | 17 fully and 2 partly: **95% recall** |
| Same severity as refine.ink, where both raised the problem | 58 of 78 |
| Comments with no refine.ink counterpart | 25: 8 valid issues the reference missed, 15 valid minor points, 0 wrong |
| Cost | 39 subagents, 7.0M tokens, about 70 minutes |

Read these numbers with three caveats:
- One paper is not a benchmark.
- The run was not blind. The agents' environment contained notes on two known errors in that paper, and the review found both.
- The matching was judged by agents; a sample of their verdicts was checked against the paper.

To benchmark your own run against a refine.ink export, use `scripts/compare_reports.py` and the judge prompt in `prompts/50_judge_match.md` (see `SKILL.md`).

## Limitations

- **Early software.** It has been tested on one paper. The Mathpix path has not been tested end to end.
- **Verbose comments.** Comments run longer than refine.ink's: a median of about 170 words against about 100.
- **Not cheap.** A standard run uses millions of tokens. Start with `quick` on a long paper if your plan is tight.
- **Field.** The reviewer lenses were written for economics and neighbouring quantitative social sciences. They should carry to other quantitative fields, but this is untested.
- **Math extraction.** With the local converter, math is extracted as Unicode text. Reviewers open the page renders when an equation is garbled. Scanned PDFs need Mathpix.
- **Agents can be wrong.** Verification removes many false comments, but not all. Check each comment against your paper before acting on it.
- **Blindness.** Subagents load the project memory and `CLAUDE.md` of the folder where you start Claude Code. If those notes describe your paper's known problems, the review is not blind.

## Repository layout

```
SKILL.md              the orchestration steps Claude follows
prompts/              one prompt per agent stage (map, reviewers, verifier, refiner, harmonizer, overall, judge)
references/           house style, label checklists, file formats
scripts/              convert, segment, anchor quotes, assemble batches, render, parse, compare
examples/             a sample report for a fictional paper
NOTICE.md             provenance and independence statement
```

## Provenance

This skill was written from refine.ink's public web pages, its public API documentation, the layout of a report export, and aggregate style counts from one report. It contains no refine.ink code, prompts or report text beyond fixed format elements. It is not a product of refine.ink. [NOTICE.md](NOTICE.md) gives the details and the limits of that statement.

## Contributing

Issues and pull requests are welcome. The most useful contribution is a run on a paper from another field, with a note on what the review caught and what it missed.
