"""Render final comments + overall feedback into Refine's Markdown export (and an API-like JSON).

Usage:
    python render_report.py RUNDIR [--comments final/comments.json] [--overall final/overall.md]
                                   [--meta meta.json] [--out report.md] [--date "1/15/2026, 3:05:00 PM"]

comments.json: list of {title, quote, message, severity, nature[], fix_effort, types[], score,
               scope, is_dismissed, is_addressed}; ordered by score (highest first) if present.
overall.md:    the overall feedback body: optional opening sentence, then "**Theme title**"
               lines each followed by paragraphs (no "## Overall Feedback" heading).
meta.json:     {title, domain, taxonomy}.
The layout follows the Markdown export format of refine.ink, line for line, so that reports can be
compared and parsed by the same tools (interoperability). No refine.ink code is used.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

SEVERITY = {"critical": "Critical", "major": "Major", "minor": "Minor", "suggestion": "Suggestion"}
NATURE_ORDER = ["error", "interpretation", "presentation", "more_work"]
NATURE = {"error": "Error", "interpretation": "Interpretation", "presentation": "Presentation", "more_work": "More work"}
FIX = {"edit_in_place": "Quick fix", "rework": "Needs rework", "new_work": "Needs new work"}
OPENING = "Here are some overall reactions from a close read of the paper."


def us_date(t: dt.datetime) -> str:
    h = t.hour % 12 or 12
    return f"{t.month}/{t.day}/{t.year}, {h}:{t.minute:02d}:{t.second:02d} {'AM' if t.hour < 12 else 'PM'}"


def domain_label(d: str) -> str:
    if not d:
        return "General"
    last = d.split("/")[-1]
    return last.replace("_", " ").title() if last == last.lower() else last


def status(c) -> str:
    if c.get("is_addressed"):
        return "[Addressed]"
    if c.get("is_dismissed"):
        return "[Dismissed]"
    return "[Pending]"


def render(meta, overall, comments, date, filt="Active comments") -> str:
    active = [c for c in comments if not c.get("is_dismissed") and not c.get("is_addressed")] \
        if filt == "Active comments" else comments
    L = [f"# {meta['title']}", "",
         f"**Date**: {date}",
         f"**Domain**: {domain_label(meta.get('domain', ''))}",
         f"**Taxonomy**: {meta.get('taxonomy', 'academic/research_paper')}",
         f"**Filter**: {filt}", "", "---", "", "## Overall Feedback", ""]
    body = overall.strip()
    if not body.startswith(OPENING):
        body = OPENING + "\n\n" + body
    L += [body, "", "**Status**: [Pending]", "", "---", "", f"## Detailed Comments ({len(active)})", ""]
    for i, c in enumerate(active, start=1):
        nat = sorted((n for n in c.get("nature", []) if n in NATURE), key=NATURE_ORDER.index)
        L += [f"### {i}. {c['title'].strip()}", "",
              f"**Importance**: {SEVERITY.get(c.get('severity', 'minor'), 'Minor')}",
              f"**Category**: {', '.join(NATURE[n] for n in nat)}",
              f"**Fix effort**: {FIX.get(c.get('fix_effort', 'edit_in_place'), 'Quick fix')}",
              f"**Status**: {status(c)}", "",
              "**Quote**:", "> " + (c.get("quote") or "").strip(), "",
              "**Feedback**:", c["message"].strip(), "", "---", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rundir")
    ap.add_argument("--comments", default="final/comments.json")
    ap.add_argument("--overall", default="final/overall.md")
    ap.add_argument("--meta", default="meta.json")
    ap.add_argument("--out", default="report.md")
    ap.add_argument("--date", default=None)
    ap.add_argument("--keep-order", action="store_true", help="do not sort by score")
    a = ap.parse_args()
    run = Path(a.rundir)
    p = lambda x: Path(x) if Path(x).is_absolute() else run / x
    meta = json.loads(p(a.meta).read_text(encoding="utf-8"))
    overall = p(a.overall).read_text(encoding="utf-8")
    comments = json.loads(p(a.comments).read_text(encoding="utf-8"))
    if isinstance(comments, dict):
        comments = comments["comments"]
    if not a.keep_order and any("score" in c for c in comments):
        comments = sorted(comments, key=lambda c: -float(c.get("score", 0)))
    date = a.date or us_date(dt.datetime.now())
    md = render(meta, overall, comments, date)
    p(a.out).write_text(md, encoding="utf-8", newline="\n")
    api = {"title": meta["title"], "domain": meta.get("domain"), "taxonomy": meta.get("taxonomy"), "date": date,
           "feedback": {"overall": {"id": "overall-feedback", "content": overall.strip()},
                        "detailed": {"comments": comments, "comments_count": len(comments), "withheld_count": 0}}}
    p(a.out).with_suffix(".json").write_text(json.dumps(api, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {p(a.out)} ({len(comments)} comments)")


if __name__ == "__main__":
    main()
