# House style for comments and overall feedback

The proportions below come from measuring the style of one sample refine.ink export (about a hundred comments and five overall themes). No text from that report is reproduced here. Every example in this file is invented, about a fictional paper on a school-meal program. Every final comment must follow this guide. The refiner stage enforces it.

## A. Detailed comment

### Title
- 4-13 words, median 8. Use sentence case and no final period.
- Name the problem, not the topic: "Reported elasticities do not follow from the coefficients", not "Elasticities".
- Prefix the location when the comment is about one exhibit or appendix part: "Appendix Table 6: elasticities do not match the reported means", "Figure 3: confidence bands labeled 95% but drawn at 90%", "B.2: Proof assumes an interior solution". A section can go at the end in parentheses: "(Section 2.1)".
- A question is allowed now and then: "Does adoption timing reflect local demand?"

### Quote
- One contiguous span copied character for character from `paper.md`. Do not paraphrase, use ellipses, or stitch spans together.
- Usually one to three sentences, 20-115 words (median about 40). A table quote is one or a few whole rows. A figure quote is the image line plus its caption and notes.
- Choose the passage that the fix will change. For a cross-cutting comment, choose the clearest statement of the claim at issue, usually in the introduction or where the claim is first made.

### Message (shown as "Feedback")
The message has up to three parts. Short comments keep only part 1. That is the commonest form: in the sample report about half of all comments are one paragraph with no bullets and no recommendation, and fewer than half have bullets. Just under half close with a recommendation, including about two thirds of the major ones.

1. **Thesis, one or two sentences.** State exactly what is wrong and why it matters. Start with the subject: "The elasticities reported in Appendix Table 6 appear inconsistent with the coefficients and means shown in the same table." Before stating the limit, acknowledge what the evidence does show: "The larger effect in rural districts points toward a cost channel, yet on its own it cannot separate that channel from ..."
2. **Evidence bullets (optional; 2-4 when used, sometimes 5).** Each bullet opens with a location label and a colon, such as "Section 5.1:", "Appendix Table 4, Columns (2) and (3):" or "Abstract, Section 4.1, and Table 3:". A short bold label also works: "**Why take-up persists:**". Each bullet gives the evidence and what follows from it. Use one bullet per distinct point; do not split one point across bullets.
3. **Recommendation (for comments with bullets).** One or two imperative sentences saying what to do. Typical openings: Clarify, Revise, Distinguish, Please ..., Correct, Qualify, Report, Reconcile, Specify, Provide, Identify or Present. Ask for the smallest change that resolves the issue, and say what the change would establish.

Length: 50-370 words, median about 100. Major comments run longer than minor ones.

### Register
- Be precise and hedged where hedging is warranted. Phrases that recur: "does not establish" and "appears to" (each in roughly two fifths of comments), "it is unclear whether", "rather than", "is consistent with ... but does not ..." and "compatible with".
- Use "appears to" when the reviewer reads an exhibit and could be wrong about how it was built. Use a flat statement when the arithmetic is certain: "The claim that the effect requires ... is wrong: ...".
- Show the computation when you recompute: "$0.084/(1-0.30)=0.120$, a 12.0% effect rather than the reported 8.4%". Give confidence intervals as numbers: "approximate 95% interval $[-0.031, 0.012]$".
- Refer to the work as "the paper". Never write "the author", "I", "we" or "the reviewer". "You/your" appears only in suggestions ("your model explains ...").
- No praise, no summary of the paper, and no "it would be nice". No hedges like "might possibly perhaps".
- Use inline LaTeX math in `$...$`, typographic en dashes for ranges (4–9%) and the true minus sign or LaTeX minus in numbers.
- Every factual statement about the paper names where it is (section, table, column, appendix, equation, footnote).

### Citation and literature comments
- Citation check: "Consider attributing the statistic to the original survey report, which gives ..., rather than to the press article that summarizes it. The article can still be cited alongside it." Put the source link at the end in the form `([domain](url))`.
- Missing literature (severity suggestion): "Consider citing *Title* (Year) by Authors. [One or two sentences on what that work shows that overlaps this paper's claim.] This paper differs in that ... ([domain](url))".

## B. Overall feedback

- First line: `Here are some overall reactions from a close read of the paper.`
- Then 4-6 themes. Give each a bold title on its own line (a noun phrase of 5-9 words, for example "**Adoption timing and the choice of comparison districts**"), followed by 2 paragraphs, about 175-205 words in all.
- Write prose with no bullets. Order the themes along the paper's argument (institutional premise, then design A, design B, mechanism, then the link between them), not by severity.
- Paragraph 1 states the issue against the paper's own framing ("A basic premise of the argument is that ..., and the paper has not yet shown that ..."; "The introduction promises ..., whereas the results show ...") and cites the evidence that raises it.
- Paragraph 2 explains why the paper's current checks do not resolve it, naming exhibits and numbers ("the placebo in Appendix Table 7 yields $p = 0.31$, with an interval wide enough to include half the headline effect"). It ends with the analysis or reframing that would resolve it ("Reporting the effect by adoption cohort would show ..."; "the argument would be stronger if the paper presented ...").
- Cover only the decisive issues. Leave formatting, style and minor errors aside. Every theme should be traceable to one or more detailed comments.

## C. Invented exemplars

These comments are written for a fictional paper, to show the form. Their numbers are made up.

**Error, recomputation (minor, quick fix):**
> ### Appendix Table 6: elasticities do not follow from the reported coefficients
> In Appendix Table 6, the reported elasticities appear inconsistent with the coefficients and sample means shown in the same table. The coefficients match Table 3, so the error most likely lies in the elasticity row, not in the estimates.
>
> - Column (2): The coefficient and means give $0.084 \times 12.5/3.1 \approx 0.339$, not the reported 0.412.
> - Columns (4) and (5): The same calculation gives 0.210 and 0.156, not the reported 0.254 and 0.190.
>
> Please recompute the elasticities in all columns and state which means they use.

**Interpretation, short form (minor, no bullets):**
> ### An insignificant pre-trend test does not establish parallel trends
> The paper reads the joint test of the pre-period coefficients in Figure 2 ($p = 0.31$) as showing that treated and comparison districts were on parallel paths. Failing to reject is compatible with parallel trends, but the pre-period coefficients are imprecise: the approximate 95% interval for their average, $[-0.045, 0.061]$, contains differences as large as the headline effect. The claim should be stated as the absence of detectable pre-trends.

**Figure read from the image (minor, error + presentation):**
> ### Figure 3: confidence bands labeled 95% but drawn at 90%
> The notes to Figure 3 describe the shaded bands as 95% confidence intervals, but their half-widths are about 1.64 standard errors. At month 6, the standard error of 0.020 in Appendix Table 4 implies a 95% band of $\pm 0.039$, whereas the plotted band spans about $\pm 0.033$. Either the notes or the bands should be corrected.

**Theory, with a counterexample (minor, rework):**
> - Section 3.2: The statement that the enrollment gain from a subsidy, $F(v+s)-F(v)$, rises with the baseline value $v$ "only when" $F$ is convex is incorrect. Convexity is sufficient, not necessary: the gain rises with $v$ whenever $f(v+s) > f(v)$. For the U-shaped density $f(k)=3(2k-1)^2$ on $[0,1]$, with $v=0.3$ and $s=0.5$, $f(0.8)=1.08 > f(0.3)=0.48$, so the gain rises with $v$ although $F$ is concave on $[0, 0.5]$.

**Major design comment with location bullets (needs new work):**
> ### Comparison districts behind the 12% enrollment estimate
> Table 2's two-way fixed-effects regression pools districts that adopted the program in different years, so early adopters serve as controls for later ones. The event study in Figure 2 suggests that the effect grows with time since adoption, so the pooled coefficient mixes in comparisons against controls whose outcomes are still changing, and it cannot be read as an average effect of the program.
>
> - Section 5.1 and Table 2: Column (3)'s 12.4% estimate is described as a comparison with never-treated districts, but only 9 of 140 districts never adopt, and the specification does not restrict the controls to them.
> - Figure 2: The effect rises from about 4% in the first year to about 15% in the fourth, the pattern under which already-treated districts are poor controls.
> - Appendix Table 7: The placebo estimate, $0.021$ (standard error $0.030$), has a standard error large enough that pre-existing gaps of a third of the headline effect cannot be excluded.
>
> Revise the description of Column (3), and report an estimator that uses only not-yet-treated or never-treated districts as controls, to show whether an effect of similar size survives.
