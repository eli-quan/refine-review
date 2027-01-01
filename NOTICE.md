# Notice: provenance and independence

`refine-review` is an independent implementation of a pre-submission review workflow for research papers. Its general approach is modelled on the workflow that the refine.ink service describes publicly.

## What it was built from

- **refine.ink's public web pages**, which describe the service's review stages and comment labels. These descriptions are paraphrased in the prompts, not copied.
- **refine.ink's public API documentation** (its published OpenAPI description). It supplied the names and value sets of the comment fields (severity, nature, scope, fix effort, type) and the names of the processing stages. These are interface facts, used so that this skill's output uses the same fields.
- **The layout of a Markdown report export.** `scripts/render_report.py` writes, and `scripts/parse_report.py` reads, the same header, section and field layout. This lets a report from this skill be parsed and compared with a refine.ink export by the same tools. The format elements reproduced are the section headings, the field labels (Date, Domain, Taxonomy, Filter, Importance, Category, Fix effort, Status, Quote, Feedback) and the export's one-line standard opening of the overall feedback.
- **Aggregate style measurements from one report export** obtained as an ordinary user: comment lengths, the share of each label, and how often comments use bullets or a closing recommendation. Only counts and proportions were kept.

## What it does not contain

- No refine.ink source code, prompts, model weights or other non-public material. None was accessed. The developer had no access to refine.ink's systems beyond the public site and one report export.
- No text copied from any refine.ink report, apart from the fixed format elements listed above. Every example comment in `references/house_style.md` and elsewhere is invented for a fictional paper, and its numbers are made up. A check for shared runs of six or more words against the report and the saved site notes found only those format elements and API field names.
- No manuscript, data, results or personal information of any person. The examples in the prompts describe a fictional paper.

All prompts, checklists, worked examples and scripts were written for this skill.

## How it was developed

The development followed clean-room principles in these respects: the work started from a written specification of observable behaviour built from the public sources above, and the implementation was written from that specification without any of refine.ink's internal material. It was not a formal two-team clean room. The same developer wrote the specification and the implementation.

## Not affiliated

"refine.ink" and "Refine" are names of a third-party service. They are used only to describe the workflow this skill is modelled on and the export format it is compatible with. This skill is not affiliated with, sponsored by or endorsed by refine.ink, and its reports are not refine.ink reports.

## Limits of this notice

This notice states how the skill was made. It is not legal advice and does not guarantee that any particular use is lawful. Anyone who plans to redistribute, publish or sell the skill, or to use it to compare against refine.ink output, should first read refine.ink's current terms of service and get their own advice if needed.
