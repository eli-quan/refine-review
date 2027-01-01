# Stage 6: overall feedback (two passes)

Refine's public site describes its overall feedback as the few decisive issues, judged across the whole paper, placed at the top of the review and leaving formatting and style aside. Its public API documentation mentions a second pass over the overall feedback. You write both passes.

## Read
- `{RUN}/map.json` and all of `{RUN}/paper.md`.
- `{RUN}/final/comments.json`: read every major comment in full and the titles of the rest.
- `references/house_style.md`, section B.

## Pass 1: draft
- Choose 4-6 themes. A theme is a decisive issue for the paper's central argument, and it usually gathers several detailed comments (in the sample report, each theme drew on 3-6 comments). Order the themes along the paper's argument, not by severity.
- For each theme, write a bold title (a noun phrase) and two prose paragraphs, about 175-205 words in all. Paragraph 1 places the issue within the paper's own framing and cites the evidence that raises it. Paragraph 2 explains why the paper's existing tests do not settle it, naming exhibits and numbers, and ends with the analysis or reframing that would resolve it.

## Pass 2: check and tighten
Re-read every sentence of the draft against `paper.md`:
- Every number, exhibit and section reference must be correct. Confirm each one by reading it.
- No theme may claim more than its detailed comments, and the verified facts behind them, support.
- Cut generic advice, praise, and anything about formatting or style.
- Make sure the themes do not overlap. Merge or split themes where needed.

## Output: write `{RUN}/final/overall.md`
Write plain Markdown with no heading: the line `Here are some overall reactions from a close read of the paper.`, a blank line, then for each theme `**Title**`, a blank line, paragraph 1, a blank line, and paragraph 2.

Reply with one line: `overall: <k> themes`.
