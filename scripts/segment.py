"""Split paper.md into review segments (Refine reports failed_segment_count / total_segments).

Usage:
    python segment.py RUNDIR [--target 2000] [--max 3200]

Reads RUNDIR/paper.md; writes RUNDIR/segments.json and RUNDIR/segments/segNN.md.
Segments follow headings, never split a fenced block (tables) or a figure block, split an
over-long section at page markers, and pack consecutive small sections up to --target words.
The reference list becomes its own segment (kind "references"), which the general reviewers
skip and the citation checker reads.  Line numbers are 1-based and inclusive (Read offset/limit).
"""
import argparse
import json
import re
from pathlib import Path

HEAD = re.compile(r"^(#{1,3})\s+(.*)")
PAGE = re.compile(r"^<!--\s*page\s+(\d+)\s*-->")
REFS = re.compile(r"^(#{1,3})\s+(\d+\s+)?(References|Bibliography|Works Cited|Literature Cited)\s*$", re.I)
CAP = re.compile(r"^\s*(Appendix\s+)?(Table|Figure)\s+[A-Z]?\d+[.:][^\n]{0,80}", re.M)
MATHY = re.compile(r"[\$\\]|[∑∏∫≤≥≡∈∀∂√±×·θρνσκβδαγεΔΣ¯]")


def nwords(lines):
    return sum(len(re.findall(r"\w+", l)) for l in lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rundir")
    ap.add_argument("--target", type=int, default=2000)
    ap.add_argument("--max", type=int, default=3200)
    a = ap.parse_args()
    run = Path(a.rundir)
    lines = (run / "paper.md").read_text(encoding="utf-8").split("\n")

    # 1. headings and page markers outside fenced blocks
    heads, pages, fence = [], [], False
    for i, l in enumerate(lines):
        if l.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if HEAD.match(l):
            heads.append(i)
        elif PAGE.match(l):
            pages.append(i)

    # 2. sections between headings; split long ones at page markers
    bounds = sorted({0} | set(heads)) + [len(lines)]
    units = []  # (start, end, kind)
    in_refs = False
    for s, e in zip(bounds, bounds[1:]):
        if s == e:
            continue
        if REFS.match(lines[s]):
            in_refs = True
        elif HEAD.match(lines[s]) and in_refs:
            in_refs = False  # next real heading ends the reference list
        kind = "references" if in_refs else "body"
        if kind == "body" and nwords(lines[s:e]) > a.max:
            cut = [s] + [p for p in pages if s < p < e] + [e]
            sub_s = s
            for p in cut[1:]:
                if nwords(lines[sub_s:p]) >= a.target or p == e:
                    units.append((sub_s, p, kind))
                    sub_s = p
        else:
            units.append((s, e, kind))

    # 3. pack body units; reference units always stand alone (merged together)
    segs = []
    cur = None  # [start, end, kind, words]
    for s, e, kind in units:
        w = nwords(lines[s:e])
        if cur is None:
            cur = [s, e, kind, w]
            continue
        if kind != cur[2]:
            segs.append(cur)
            cur = [s, e, kind, w]
            continue
        if kind == "references":
            cur[1], cur[3] = e, cur[3] + w
            continue
        is_head = bool(HEAD.match(lines[s]))
        if (cur[3] >= a.target and is_head) or (cur[3] + w > a.max and cur[3] >= 0.4 * a.target):
            segs.append(cur)
            cur = [s, e, kind, w]
        else:
            cur[1], cur[3] = e, cur[3] + w
    if cur:
        segs.append(cur)

    # 4. describe and write
    page_at, pg = {}, 1
    for i, l in enumerate(lines):
        m = PAGE.match(l)
        if m:
            pg = int(m.group(1))
        page_at[i] = pg
    (run / "segments").mkdir(exist_ok=True)
    out = []
    for k, (s, e, kind, w) in enumerate(segs, start=1):
        body = lines[s:e]
        text = "\n".join(body)
        hs = [HEAD.match(l).group(2) for l in body if HEAD.match(l)]
        caps = [m.group(0).strip() for m in CAP.finditer(text)]
        sid = f"seg{k:02d}"
        out.append({
            "id": sid,
            "kind": kind,
            "start_line": s + 1,
            "end_line": e,
            "words": w,
            "pages": [page_at[s], page_at[max(s, e - 1)]],
            "title": hs[0] if hs else (caps[0] if caps else f"pages {page_at[s]}-{page_at[max(s, e - 1)]}"),
            "headings": hs[:15],
            "exhibits": caps[:20],
            "has_table": "```" in text or "\n|" in text,
            "has_figure": "![" in text,
            "math_density": round(len(MATHY.findall(text)) / max(1, w), 3),
        })
        (run / "segments" / f"{sid}.md").write_text(text, encoding="utf-8", newline="\n")
    (run / "segments.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for x in out:
        print(f"{x['id']} {x['kind'][:4]} lines {x['start_line']:>5}-{x['end_line']:<5} p{x['pages'][0]:>2}-{x['pages'][1]:<2} "
              f"{x['words']:>5}w tab={int(x['has_table'])} fig={int(x['has_figure'])} | {x['title'][:70]}")
    print(f"{len(out)} segments, {sum(x['words'] for x in out)} words")


if __name__ == "__main__":
    main()
