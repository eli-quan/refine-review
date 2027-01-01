# refine-review

**Catch the errors in your paper before the referees do.**

refine-review is an open-source, multi-agent review of a research paper before you submit it. A team of AI referees reads your manuscript section by section. Each concern is checked again by an agent that tries to prove it wrong, and only the ones that survive reach you. You get a ranked report in which every comment quotes the exact sentence it is about. It runs on the LLM you already use: Claude, GPT/ChatGPT, DeepSeek, Gemini, Qwen, Kimi, Mistral or a local model.

![Works with any LLM](https://img.shields.io/badge/works%20with-any%20LLM-2ea44f)
![Agent skill](https://img.shields.io/badge/agent-skill-d97757)
![OpenAI-compatible APIs](https://img.shields.io/badge/API-OpenAI--compatible-10a37f)
![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab)

> **As good as a commercial reviewer, on your own model.** On a 25,000-word empirical paper, refine-review raised **88%** of the issues in a report from [refine.ink](https://www.refine.ink/), a commercial AI review service, including **95% of its major issues**. It also found **8 valid problems** that report missed. [Details below.](#how-well-does-it-work)

### When you need it

- **Before you submit** to a journal, or resubmit after a rejection.
- **Before a job-market paper, thesis chapter or grant proposal** goes out.
- **After a big revision**, when the numbers in the text, tables and appendix have drifted apart.
- **Before you send a draft** to coauthors, your advisor or a discussant.

### What it catches

- **Numbers that do not add up:** sums, percentage conversions and elasticities that do not follow from your tables, and text that disagrees with the cell it cites.
- **Claims that go further than the evidence:** an insignificant pre-trend read as proof of parallel trends, or a heterogeneity result read as proof of a mechanism.
- **Identification problems:** comparison groups, treatment timing, clustering, and placebos too imprecise to rule anything out.
- **Theory that overreaches:** propositions stated more strongly than the proofs show, with explicit counterexamples.
- **Exhibits and consistency:** mislabeled axes and notes, terms defined two ways, cross-references to the wrong table.
- **Citations and literature**, in agent tools with web search: miscited works, and published work your novelty claims leave out.

### Why not just ask a chatbot?

| | refine-review | One chat prompt | Commercial review service |
|---|---|---|---|
| A dedicated reviewer for every section | ✅ | ❌ one pass over the whole paper | ✅ |
| Every concern re-checked by an agent trying to disprove it | ✅ | ❌ | ✅ |
| Quotes verified verbatim against your paper, by script | ✅ | ❌ | ✅ |
| Severity, category and fix-effort labels from fixed checklists | ✅ | ❌ | ✅ |
| You choose the model | ✅ any LLM | ✅ | ❌ |
| The paper goes only to the model you choose | ✅ | ✅ | ❌ uploaded to the service |
| Open source you can read and change | ✅ Apache-2.0 | — | ❌ |
| Cost | your model usage | your model usage | paid service |

## Quick start

### 1. Install it with one prompt

Paste this into your agent tool (Claude Code, Codex or any coding agent):

```text
Install the refine-review skill from https://github.com/eli-quan/refine-review.
1. Clone it into your skills folder: ~/.claude/skills/refine-review for Claude Code,
   ~/.codex/skills/refine-review for Codex. For another tool, use the folder that tool
   loads skills from, or ask me where to put it.
2. Run: pip install pymupdf
3. Read refine-review/SKILL.md and tell me in three lines what the skill does, what a run
   costs, and the exact sentence I should type to start a review.
```

If your tool loads skills at start-up, restart it afterwards.

### 2. Run a review

Open the folder that holds your paper and ask:

```text
Run refine-review on paper/draft.pdf
```

Before any model reads the paper, the skill tells you the mode, the expected cost and the converter, and waits for your OK. The report lands in `paper/refine_runs/draft_<timestamp>/report.md`.

### No agent tool? Use any model API

```bash
git clone https://github.com/eli-quan/refine-review.git && pip install pymupdf
export DEEPSEEK_API_KEY=...        # or the key variable of your provider (table below)
python refine-review/scripts/run_pipeline.py paper/draft.pdf --provider deepseek
python refine-review/scripts/run_pipeline.py paper/draft.pdf --provider openai --model <model-name>
python refine-review/scripts/run_pipeline.py paper/draft.pdf --provider ollama --model <local-model>
```

`run_pipeline.py` runs every stage as one chat call, in parallel where it can, and writes the same run folder and report. It needs only the Python standard library plus PyMuPDF. Chat APIs have no web search, so this path skips the citation and literature passes.

<details>
<summary>Manual install</summary>

| Tool | Command |
|---|---|
| Claude Code | `git clone https://github.com/eli-quan/refine-review.git ~/.claude/skills/refine-review` |
| Codex | `git clone https://github.com/eli-quan/refine-review.git ~/.codex/skills/refine-review` |
| other agent tools | clone it anywhere, then put it in the tool's skills folder or tell the agent to follow `refine-review/SKILL.md` |

Then run `pip install pymupdf`. On Windows, replace `~` with `$env:USERPROFILE` in PowerShell. Optional: set `MATHPIX_APP_ID` and `MATHPIX_APP_KEY` for more faithful math conversion and for scanned PDFs.

</details>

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
| Verify | 1 agent per batch of candidates | Each candidate is treated as wrong until re-checked: is the premise true, does the paper already handle it, does the reasoning hold, does it matter? The verifier keeps, revises or drops it. |
| Refine and label | 1 agent per batch of comments | Rewrites in one house style and labels scope, severity, category and fix effort from fixed checklists. |
| Harmonize | 1 agent | Removes duplicates across the whole list, merges where one fix serves both, then scores and ranks. |
| Overall feedback | 1 agent | Drafts the themes, then re-reads every sentence against the paper. |
| Render | script | Writes `report.md` and `report.json`. |

## Works with any LLM

The pipeline is plain files: each stage is a Markdown prompt that reads files and writes one output file, and the glue is ordinary Python. Nothing in it depends on one vendor's model. You can run it in three ways.

| How you run it | Models | Web checks |
|---|---|---|
| **Agent tool with subagents**, e.g. Claude Code | the tool's model | yes |
| **Agent tool without subagents**, e.g. Codex, or any coding agent that can read, write and run commands | the tool's model: GPT, Claude, DeepSeek, Qwen, local models... | yes, if the tool can search the web |
| **`run_pipeline.py` on a chat API**, no agent tool | anything with an OpenAI-compatible endpoint | no |

Built-in presets of `run_pipeline.py`:

| `--provider` | Models | Key variable |
|---|---|---|
| `openai` | GPT / ChatGPT models | `OPENAI_API_KEY` |
| `anthropic` | Claude | `ANTHROPIC_API_KEY` |
| `deepseek` | DeepSeek (default model `deepseek-chat`) | `DEEPSEEK_API_KEY` |
| `gemini` | Gemini | `GEMINI_API_KEY` |
| `qwen` | Qwen (Alibaba DashScope) | `DASHSCOPE_API_KEY` |
| `kimi` | Kimi (Moonshot) | `MOONSHOT_API_KEY` |
| `mistral` | Mistral | `MISTRAL_API_KEY` |
| `openrouter` | hundreds of models through one key | `OPENROUTER_API_KEY` |
| `ollama` | local models (Llama, Qwen, DeepSeek, Gemma...) | none |

Any other OpenAI-compatible server works with `--base-url` and `--api-key-env`, for example vLLM, LM Studio, or a provider's regional endpoint. Larger models with long context windows give better reviews: every stage reads the whole paper.

## Modes and cost

In an agent tool, measured on a 25,000-word paper. Tokens count against your plan or API budget.

| Mode | Segment size | Extra passes | Subagents | Tokens | Time |
|---|---|---|---|---|---|
| `quick` | ~4,000 words | reviewers verify their own candidates | ~12 | ~3M | — |
| `standard` (default) | ~2,000 words | all stages | ~39 | ~7M | ~70 min |
| `deep` | ~1,200 words | separate skeptic reviewer, second overall pass | ~50 | ~10M | — |

The standard row was measured; the other two are scaled from it. The API runner is much lighter, because each stage is a single call: on a short test paper (700 words), a standard run with `deepseek-chat` took 11 calls, about 145k tokens and one minute.

## How well does it work?

A 25,000-word empirical social-science paper, reviewed in standard mode in Claude Code and compared against a refine.ink report on the same paper (94 comments):

| | |
|---|---|
| Comments produced (standard mode) | 114 |
| refine.ink comments also raised | 78 fully and 9 partly, out of 94: **88% recall** (same = 1, partial = 0.5) |
| Of the 19 major ones | 17 fully and 2 partly: **95% recall** |
| Same severity as refine.ink, where both raised the problem | 58 of 78 |
| Comments with no refine.ink counterpart | 25: 8 valid issues the reference missed, 15 valid minor points, 0 wrong |
| Cost | 39 subagents, 7.0M tokens, about 70 minutes |

To benchmark your own run against a refine.ink export, use `scripts/compare_reports.py` and the judge prompt in `prompts/50_judge_match.md` (see `SKILL.md`).

## Privacy

- The paper is read by the model you choose: your agent tool's model, or the API endpoint you pass to `run_pipeline.py`. No other service receives it, unless you opt into Mathpix (below).
- The default converter runs locally. Mathpix uploads the PDF, so the skill uses it only if you say yes.
- The citation and literature passes send bibliographic search queries only, never the paper's text.
- The skill never edits your manuscript. It writes only inside its run folder.

## Repository layout

```
SKILL.md              the orchestration steps your agent follows
prompts/              one prompt per agent stage (map, reviewers, verifier, refiner, harmonizer, overall, judge)
references/           house style, label checklists, file formats
scripts/              convert, segment, anchor quotes, assemble batches, render, parse, compare,
                      and run_pipeline.py (the whole pipeline on any OpenAI-compatible API)
examples/             a sample report for a fictional paper
NOTICE.md             copyright and independence statement
LICENSE               Apache License 2.0
```

## License

[Apache License 2.0](LICENSE). You may use, modify and redistribute the skill, including commercially, provided you keep the license and the [NOTICE.md](NOTICE.md) file.

refine.ink is named only for comparison and format compatibility; this project is not affiliated with it.

## Contributing

Issues and pull requests are welcome. The most useful contribution is a run on a paper from another field, with a note on what the review caught and what it missed.
