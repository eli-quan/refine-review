"""Parse a Refine (refine.ink) Markdown export into structured JSON.

Usage:
    python parse_report.py REPORT.md OUT.json

The export has a header block (title, Date, Domain, Taxonomy, Filter),
an "## Overall Feedback" section made of bold-titled themes, and
"## Detailed Comments (N)" made of "### k. Title" blocks, each with
Importance / Category / Fix effort / Status lines, a > Quote and a Feedback body.
"""
import json
import re
import sys
from collections import Counter


def parse(md: str) -> dict:
    head, _, rest = md.partition("## Overall Feedback")
    overall, _, detailed = rest.partition("## Detailed Comments")

    header = {"title": head.splitlines()[0].lstrip("# ").strip()}
    for key in ("Date", "Domain", "Taxonomy", "Filter"):
        m = re.search(rf"\*\*{key}\*\*:\s*(.+)", head)
        header[key.lower()] = m.group(1).strip() if m else None

    # Overall feedback themes: **Title** followed by paragraphs
    overall_body = overall.split("**Status**")[0]
    themes = []
    for m in re.finditer(r"^\*\*(.+?)\*\*\s*$", overall_body, flags=re.M):
        themes.append({"title": m.group(1), "start": m.end(), "head": m.start()})
    for i, t in enumerate(themes):
        end = themes[i + 1]["head"] if i + 1 < len(themes) else len(overall_body)
        text = overall_body[t["start"]:end].strip()
        t["text"] = text
        t["paragraphs"] = len([p for p in text.split("\n\n") if p.strip()])
        t["words"] = len(text.split())
    for t in themes:
        del t["start"], t["head"]
    intro = overall_body.split("**")[0].strip()

    n_declared = re.match(r"\s*\((\d+)\)", detailed)
    comments = []
    blocks = re.split(r"^### (\d+)\. ", detailed, flags=re.M)
    # blocks = [preamble, num, body, num, body, ...]
    for i in range(1, len(blocks), 2):
        num = int(blocks[i])
        body = blocks[i + 1]
        title = body.splitlines()[0].strip()

        def field(name):
            m = re.search(rf"\*\*{name}\*\*:\s*(.+)", body)
            return m.group(1).strip() if m else None

        quote_m = re.search(r"\*\*Quote\*\*:\s*\n(.*?)\n\s*\n\*\*Feedback\*\*:", body, flags=re.S)
        quote = ""
        if quote_m:
            quote = "\n".join(l[1:].lstrip() if l.startswith(">") else l for l in quote_m.group(1).splitlines()).strip()
        fb_m = re.search(r"\*\*Feedback\*\*:\s*\n(.*?)(?:\n---\s*$|\Z)", body, flags=re.S | re.M)
        feedback = fb_m.group(1).strip() if fb_m else ""
        bullets = re.findall(r"^\s*- (.+)$", feedback, flags=re.M)
        paras = [p for p in re.split(r"\n\s*\n", feedback) if p.strip()]
        # closing recommendation = last paragraph if it is not a bullet list
        last = paras[-1] if paras else ""
        has_reco = bool(paras) and not last.lstrip().startswith("- ") and len(paras) > 1
        bullet_labels = []
        for b in bullets:
            lm = re.match(r"(\*\*[^*]+\*\*|[^:]{2,90}):\s", b)
            bullet_labels.append(lm.group(1).strip("* ") if lm else None)
        comments.append({
            "n": num,
            "title": title,
            "importance": field("Importance"),
            "category": [c.strip() for c in (field("Category") or "").split(",") if c.strip()],
            "fix_effort": field("Fix effort"),
            "status": field("Status"),
            "quote": quote,
            "quote_words": len(quote.split()),
            "feedback": feedback,
            "feedback_words": len(feedback.split()),
            "n_paragraphs": len(paras),
            "n_bullets": len(bullets),
            "bullet_labels": bullet_labels,
            "has_closing_recommendation": has_reco,
            "first_sentence": re.split(r"(?<=[.?!])\s", paras[0].strip())[0] if paras else "",
            "closing": last if has_reco else "",
            "web_citation_artifact": bool(re.search(r"cite(turn\d+\w*)", feedback)),
        })
    return {
        "header": header,
        "overall_intro": intro,
        "overall_themes": themes,
        "declared_comment_count": int(n_declared.group(1)) if n_declared else None,
        "comments": comments,
    }


def summarize(d: dict) -> str:
    cs = d["comments"]
    out = []
    out.append(f"Header: {d['header']}")
    out.append(f"Overall intro: {d['overall_intro']!r}")
    out.append(f"Themes: {len(d['overall_themes'])}")
    for t in d["overall_themes"]:
        out.append(f"  - {t['title']}  ({t['paragraphs']} paras, {t['words']} words)")
    out.append(f"Declared comments: {d['declared_comment_count']}; parsed: {len(cs)}")
    out.append(f"Importance: {Counter(c['importance'] for c in cs)}")
    out.append(f"Category (single labels): {Counter(x for c in cs for x in c['category'])}")
    out.append(f"Category (combos): {Counter(', '.join(c['category']) for c in cs)}")
    out.append(f"Fix effort: {Counter(c['fix_effort'] for c in cs)}")
    out.append(f"Status: {Counter(c['status'] for c in cs)}")
    out.append(f"Importance x Fix: {Counter((c['importance'], c['fix_effort']) for c in cs)}")
    out.append(f"Has closing recommendation: {Counter(c['has_closing_recommendation'] for c in cs)}")
    out.append(f"Importance x has_reco: {Counter((c['importance'], c['has_closing_recommendation']) for c in cs)}")
    out.append(f"Bullets per comment: {Counter(c['n_bullets'] for c in cs)}")
    fw = sorted(c["feedback_words"] for c in cs)
    qw = sorted(c["quote_words"] for c in cs)
    out.append(f"Feedback words: min {fw[0]}, median {fw[len(fw)//2]}, max {fw[-1]}, total {sum(fw)}")
    out.append(f"Quote words: min {qw[0]}, median {qw[len(qw)//2]}, max {qw[-1]}")
    out.append(f"Web-citation artifacts in: {[c['n'] for c in cs if c['web_citation_artifact']]}")
    # where does the severity order break?
    seq = "".join("M" if c["importance"] == "Major" else ("m" if c["importance"] == "Minor" else "?") for c in cs)
    out.append(f"Importance sequence (M=Major, m=Minor): {seq}")
    return "\n".join(out)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        data = parse(f.read())
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(summarize(data))
