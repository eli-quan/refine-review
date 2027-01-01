"""Align the comments of two Refine-format reports (e.g. a refine.ink export vs a report from this skill).

Usage:
    python compare_reports.py REFERENCE.md CANDIDATE.md OUT.json [--top 3]

For every reference comment it lists the --top candidate comments ranked by
  0.55 * quote overlap (word 3-gram containment, i.e. same passage)
+ 0.25 * feedback term overlap (same issue argued with the same evidence)
+ 0.20 * title term overlap,
and proposes a one-to-one matching (greedy, score >= 0.25).  Same-issue matches
anchored at different passages score low on the first term, so treat the output as
candidates for a human or LLM judge (see prompts/50_judge_match.md), not as a verdict.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_report import parse  # noqa: E402

STOP = set("""a an the of in on at to for from by with and or but not no is are was were be been being this that
these those it its as than then there their they which who whom whose what when where why how does do did done
can could may might should would will shall must also only more most less least very such into over under about
after before between within without across per each both either neither whether if so because while although
paper table appendix section column figure""".split())


def toks(s):
    return [w for w in re.findall(r"[a-z][a-z0-9\-]+", s.lower()) if w not in STOP]


def grams(s, n=3):
    w = re.findall(r"[a-z0-9]+", re.sub(r"\\[a-zA-Z]+|<br>|!\[[^\]]*\]\([^)]*\)", " ", s.lower()))
    return {tuple(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def contain(a, b):
    return len(a & b) / max(1, min(len(a), len(b))) if a and b else 0.0


def jacc(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(1, len(a | b)) if a and b else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("candidate")
    ap.add_argument("out")
    ap.add_argument("--top", type=int, default=3)
    a = ap.parse_args()
    R = parse(Path(a.reference).read_text(encoding="utf-8"))["comments"]
    C = parse(Path(a.candidate).read_text(encoding="utf-8"))["comments"]
    feat = lambda c: (grams(c["quote"]), toks(c["feedback"]), toks(c["title"]))
    FR, FC = [feat(c) for c in R], [feat(c) for c in C]
    # weight feedback terms by rarity across both reports
    df = Counter(t for f in FR + FC for t in set(f[1]))

    def tf(ts):
        return {t for t in ts if df[t] <= max(3, len(FR + FC) // 8)}

    pairs, rows = [], []
    for i, fr in enumerate(FR):
        scored = []
        for j, fc in enumerate(FC):
            s = 0.55 * contain(fr[0], fc[0]) + 0.25 * jacc(tf(fr[1]), tf(fc[1])) + 0.20 * jacc(fr[2], fc[2])
            scored.append((round(s, 3), j))
            pairs.append((s, i, j))
        scored.sort(reverse=True)
        rows.append({"ref_n": R[i]["n"], "ref_title": R[i]["title"], "ref_importance": R[i]["importance"],
                     "candidates": [{"cand_n": C[j]["n"], "title": C[j]["title"], "score": s} for s, j in scored[:a.top]]})
    pairs.sort(reverse=True)
    used_r, used_c, match = set(), set(), []
    for s, i, j in pairs:
        if s < 0.25:
            break
        if i in used_r or j in used_c:
            continue
        used_r.add(i)
        used_c.add(j)
        match.append({"ref_n": R[i]["n"], "cand_n": C[j]["n"], "score": round(s, 3),
                      "ref_title": R[i]["title"], "cand_title": C[j]["title"]})
    out = {"reference_count": len(R), "candidate_count": len(C), "proposed_matches": sorted(match, key=lambda m: m["ref_n"]),
           "unmatched_reference": [R[i]["n"] for i in range(len(R)) if i not in used_r],
           "unmatched_candidate": [C[j]["n"] for j in range(len(C)) if j not in used_c], "per_reference": rows}
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"reference {len(R)}, candidate {len(C)}, proposed matches {len(match)} "
          f"(reference recall by passage/term overlap {len(match)/max(1,len(R)):.0%})")


if __name__ == "__main__":
    main()
