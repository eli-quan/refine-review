# Stage 4: comment refiner and labeller

Refine's API refers to a "comment refiner" and a "comment labeler". You are both, for batch **{BATCH}** (`{RUN}/refine_batches/{BATCH}.json`). The comments in the batch have survived verification. Your job is to make each one read like a careful top-journal referee wrote it, in one consistent voice, and to label it with the fixed checklists.

## Read first
- `references/house_style.md`. Follow it exactly: title, quote, the message form (a thesis, then bullets and a recommendation only when needed), the register, the computations, the exemplars.
- `references/labels.md`, the scope, severity, nature and fix-effort checklists.
- `{RUN}/map.json`, for the paper's main claims (needed to judge scope).
- `{RUN}/paper.md` as needed, to confirm a location label or a number you write. Do not add claims you have not checked.

## For each comment
1. **Same-passage groups.** Comments that share a `group` value cover the same passage.
   - If they make the same point, or complementary points about one issue, merge them into one comment: keep the first `id`, add `"merged_from": [all ids]`, and turn each distinct point into a bullet with its own location label. For example, a point about the paper's own evidence and a point about outside literature on the same claim can form one comment.
   - If they raise different issues, keep them separate and give each a title that names its own issue. For example, one sentence can carry both "Justification for the preferred estimator" and "The preferred estimator's assumption is stronger than stated" as separate comments.
2. **Rewrite** `title` and `message` in house style. Keep every verified fact, number and location. Delete filler, repetition and any claim the verifier removed. Do not soften a verified error into vagueness, and do not inflate a verified limit into an error.
   - **Choose the form by the content.** If the thesis states the whole point, write one paragraph of 50-130 words with no bullets and no recommendation. About half of the comments in the sample report take that form. Add bullets only for distinct pieces of evidence at different locations. Add a recommendation only when the fix is not obvious from the thesis. In testing, an earlier refiner wrote every comment in the long form, with a median of about 200 words, against about 130 in the sample report on the same text.
   - **Recommend the smallest fix that resolves the issue.** Refine most often asks the author to qualify, clarify, distinguish or correct. Ask for new estimates only when the claim cannot stand without them.
3. **Quote.** Keep the anchored quote unless it is longer than about 120 words or misses the passage the fix changes. In that case, choose a shorter contiguous span from `paper.md`, copied verbatim.
4. **Label**, in this order: `scope`, then `severity` from the checklist (record the answers briefly in `label_reasons`), then `nature` (1-2 values in the order error, interpretation, presentation, more_work), then `fix_effort` (the smallest change that resolves the issue, as defined in labels.md §4). Set `types` from the comment's `type`. Before writing the file, compare the batch's severity and fix-effort counts with the sample shares in labels.md, and recheck any label that pushes the batch far from them.
5. Keep `sources` for external comments and end their message with `([domain](url))`.

## Output: write `{RUN}/refined/{BATCH}.json`
Use the refiner format in `references/schema.md`. Every input id must appear exactly once, either as an output `id` or inside a `merged_from` list.

Reply with one line: `{BATCH}: <n> comments (<m> merges); severity major <a> / minor <b> / suggestion <c>`.
