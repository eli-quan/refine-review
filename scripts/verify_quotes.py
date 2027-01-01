"""Anchor-check comment quotes against paper.md (deterministic; Refine's API leaves the quote empty when it has no exact match).

Usage:
    python verify_quotes.py RUNDIR IN.json OUT.json [--min-share 0.85]

IN.json is a list of comment objects, or {"comments": [...]}, each with a "quote".
For every quote this tries, in order:
  exact     the quote occurs in paper.md after normalizing whitespace, quotes, dashes, ligatures
            and page markers; the stored quote is replaced by the paper's own text
  repaired  >= --min-share of the quote's words match one contiguous span of the paper;
            the quote is replaced by that span (the reviewer paraphrased or mis-copied)
  failed    no span found; quote set to "" and the comment flagged
It also records anchor.start_line / end_line / segment and the enclosing paragraph.
Other scripts import anchor() from here.
"""
import argparse
import difflib
import json
import re
from collections import defaultdict
from pathlib import Path

PAGE = re.compile(r"<!--\s*page\s+\d+\s*-->")
TRANS = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-",
         "−": "-", " ": " ", "ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl"}
WORD = re.compile(r"[0-9a-zA-Z]+")


def norm_with_index(text):
    """Normalized lowercase text plus a map from each normalized char to its source offset."""
    text = PAGE.sub(lambda m: " " * len(m.group(0)), text)
    out, idx, prev_space = [], [], True
    for i, ch in enumerate(text):
        for cc in TRANS.get(ch, ch):
            if cc.isspace():
                if prev_space:
                    continue
                cc, prev_space = " ", True
            else:
                prev_space = False
            out.append(cc.lower())
            idx.append(i)
    return "".join(out), idx


def clean_span(span):
    span = PAGE.sub("\n", span)
    return re.sub(r"\n{2,}", "\n", span).strip()


class Paper:
    def __init__(self, run: Path):
        self.md = (run / "paper.md").read_text(encoding="utf-8")
        p = run / "segments.json"
        self.segs = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
        self.nmd, self.idx = norm_with_index(self.md)
        plain = PAGE.sub(lambda m: " " * len(m.group(0)), self.md)
        self.words = [(m.group(0).lower(), m.start(), m.end()) for m in WORD.finditer(plain)]
        self.wl = [w for w, _, _ in self.words]
        self.grams = defaultdict(list)
        for i in range(len(self.wl) - 3):
            self.grams[tuple(self.wl[i:i + 4])].append(i)

    def line_of(self, off):
        return self.md.count("\n", 0, off) + 1

    def paragraph(self, s, e):
        ps = self.md.rfind("\n\n", 0, s)
        pe = self.md.find("\n\n", e)
        return clean_span(self.md[ps + 2 if ps >= 0 else 0: pe if pe >= 0 else len(self.md)])

    def segment_of(self, line):
        return next((x["id"] for x in self.segs if x["start_line"] <= line <= x["end_line"]), None)

    def locate(self, q, min_share=0.85):
        """Return (status, share, start, end) for quote q."""
        nq = norm_with_index(q)[0].strip()
        if not nq:
            return "failed", 0.0, None, None
        p = self.nmd.find(nq)
        if p < 0:
            nq2 = nq.strip(" .,;:")
            p = self.nmd.find(nq2)
            nq = nq2 if p >= 0 else nq
        if p >= 0:
            return "exact", 1.0, self.idx[p], self.idx[p + len(nq) - 1] + 1
        q_plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", PAGE.sub(" ", q))  # drop image links
        q_plain = re.sub(r"\\[a-zA-Z]+|<br>", " ", q_plain)  # drop LaTeX commands, <br>
        qw = [m.group(0).lower() for m in WORD.finditer(q_plain)]
        cand = defaultdict(int)
        for j in range(max(1, len(qw) - 3)):
            for pos in self.grams.get(tuple(qw[j:j + 4]), []):
                cand[pos - j] += 1
        best = None
        for start, _ in sorted(cand.items(), key=lambda kv: -kv[1])[:8]:
            lo, hi = max(0, start - 3), min(len(self.wl), start + len(qw) + 3)
            sm = difflib.SequenceMatcher(None, qw, self.wl[lo:hi], autojunk=False)
            blocks = [b for b in sm.get_matching_blocks() if b.size]
            if not blocks:
                continue
            share = sum(b.size for b in blocks) / max(1, len(qw))
            if best is None or share > best[0]:
                best = (share, lo + blocks[0].b, lo + blocks[-1].b + blocks[-1].size - 1)
        if best and best[0] >= min_share:
            share, wi, wj = best
            s, e = self.words[wi][1], self.words[wj][2]
            tail = re.match(r"[^\s]*", self.md[e:e + 40])
            return "repaired", share, s, e + (len(tail.group(0)) if tail else 0)
        return "failed", (best[0] if best else 0.0), None, None


def anchor(run: Path, comments: list, min_share=0.85, paper: Paper = None) -> dict:
    """Anchor every comment's quote in place; returns counts by status."""
    paper = paper or Paper(run)
    stats = defaultdict(int)
    for c in comments:
        q = c.get("quote") or ""
        status, share, s, e = paper.locate(q, min_share)
        if status == "failed":
            if q:
                c["quote_original"] = q
            c["quote"] = ""
            c["anchor"] = {"status": "failed", "best_share": round(share, 3)}
        else:
            if status == "repaired":
                c["quote_original"] = q
            c["quote"] = clean_span(paper.md[s:e])
            sl, el = paper.line_of(s), paper.line_of(e)
            c["anchor"] = {"status": status, "share": round(share, 3), "start_line": sl, "end_line": el,
                           "segment": paper.segment_of(sl)}
            c["paragraph"] = paper.paragraph(s, e)
        stats[status] += 1
    return dict(stats)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rundir")
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--min-share", type=float, default=0.85)
    a = ap.parse_args()
    raw = json.loads(Path(a.inp).read_text(encoding="utf-8"))
    comments = raw["comments"] if isinstance(raw, dict) else raw
    stats = anchor(Path(a.rundir), comments, a.min_share)
    Path(a.out).write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")
    print(stats, f"of {len(comments)}")
    for c in comments:
        if c["anchor"]["status"] != "exact":
            print(f"  [{c['anchor']['status']}] {c.get('id', '')} {c.get('title', '')[:70]}")


if __name__ == "__main__":
    main()
