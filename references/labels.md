# Comment labels

Refine's public API gives every comment four labels: `severity`, `nature`, `scope` and `fix_effort`. Its public site says that severity is set by answering the same fixed questions for every comment, not by overall impression. The value sets below are the API's documented enums. The checklists are this skill's own reconstruction, calibrated on the label shares of one sample report (about a hundred comments). Label each comment **assuming the comment is right**: how likely it is to be right is the verifier's question, not the labeller's.

The export shows severity as **Importance** and nature as **Category**. Scope is in the API only; the export does not show it.

## 1. Scope: what depends on the passage?

Answer first, because severity uses it.

| value | rests on it | examples |
|---|---|---|
| `main` | a claim in the abstract, introduction or conclusion; a headline estimate; the main identification strategy; the central mechanism or main proposition | choice of the preferred estimator, the headline estimate, clustering of the headline standard errors, the central mechanism |
| `supporting` | robustness and secondary results; appendix derivations; one main-text table that backs up a main claim; model details used for interpretation | arithmetic in appendix robustness tables, proofs of secondary propositions, a back-of-envelope welfare appendix |
| `peripheral` | background, literature, institutional history, figure styling, notes and labels that no conclusion depends on | a citation attributed to the wrong source, dates in the institutional background, a figure marker |

## 2. Severity: fixed checklist

Answer the questions in order. Stop at the first "yes".

1. **Optional?** Is the comment an improvement, not a defect, such as a citation to add, a work to distinguish, or a framing suggestion that the paper is not wrong without? → `suggestion`
2. **Fatal?** If the comment is right, does the paper's central conclusion fail, with no revision of the current evidence able to save it (for example, a coding error that reverses the headline result)? And is scope `main`? → `critical` (rare; the sample report had none)
3. **Material to a main claim?** If the comment is right, must a `main`-scope claim be withdrawn, substantially qualified, or backed by new evidence before a careful referee would accept it? → `major`
4. **Material elsewhere?** Would a `supporting` result fail outright, for example a main-text table that is mis-coded or a ratio quoted in the abstract that cannot be reproduced? → `major`
5. Otherwise → `minor`. This covers local errors, a number to recompute, a qualification of a secondary claim, missing documentation, and exhibits.

Calibration from the sample report: about 20% major, 77% minor, 3% suggestion and no critical. Expect roughly 15-25% major. An arithmetic slip in an appendix robustness table is minor even when it is clearly wrong. A coding error in a main-text table that supports a headline mechanism is major. A number quoted in the abstract that cannot be reproduced from the tables is major.

## 3. Nature: one or two values

Pick the one or two that best describe what is wrong. When you pick two, write them in the order `error`, `interpretation`, `presentation`, `more_work`.

| value | the comment says | share in sample |
|---|---|---|
| `error` | something stated is wrong: a number that does not follow from its inputs, text that contradicts a table, a mis-labelled axis or column, a misreported citation, a coding or derivation mistake, an inconsistent definition | about 30% |
| `interpretation` | a claim goes beyond its evidence or model: overstated, treats non-rejection as confirmation or an imprecise estimate as zero, leaves alternative explanations open, treats a sufficient condition as necessary, or mismatches a model quantity with its empirical proxy | about 70% |
| `presentation` | information needed to evaluate a result is missing or unclear: sample construction, units, definitions, notes, what a column includes, timing | about 40% |
| `more_work` | the concern can only be settled by new analysis, data, tests, inference or literature | about 20% |

Common pairs in the sample: interpretation alone (about a quarter), interpretation + presentation (about a fifth), then error + interpretation, interpretation + more_work and error + presentation (about a tenth each).

## 4. Fix effort

| value | export label | the fix | share in sample |
|---|---|---|---|
| `edit_in_place` | Quick fix | change wording, notes, labels, a citation or a single number; qualify a claim; add a definition. No new estimation. | about 70% |
| `rework` | Needs rework | revise an argument, a section or an exhibit; recompute several numbers; re-run an existing specification with corrected coding or sample; restate a proposition and its proof | about 23% |
| `new_work` | Needs new work | new estimation, new inference (for example a different clustering level or a bootstrap), a new test, a new sample or data, a new proof | about 6% |

Label by the smallest change that resolves the issue as the comment's thesis states it, not by the most thorough remedy the comment could suggest. A comment whose claim can be fixed by qualifying it is a quick fix, even if a new estimate would also help. Over a whole paper, expect about two thirds quick fixes. In testing, an earlier version of the refiner labelled half its comments rework, against about one in seven in the sample report for the same passages, mostly because its recommendations asked for re-estimation where a qualified claim would do.

## 5. Type: which pass produced the comment

The values are the API enums: `general` (raised by a segment reviewer), `broad` (raised by the whole-document reviewer), `skeptic` (from the adversarial lens), `external_references` (citation verification), `prior_art` (missing literature), `writing` and `reproducibility` (not used here).

## 6. Score

The score is a relevance value from 0 to 1 that sets the display order, highest first. The API documents its scale as specific to each review. In the sample report, the order mixes severities near the top: the first six comments are all major, but minor comments appear among the majors through the first 40% of the list, and the citation and literature comments come last. So the score is not a function of severity alone. Assign it after harmonizing, weighing how much the comment matters to the paper's main claims, how sure it is, and how actionable it is (see `prompts/45_harmonize.md`).
