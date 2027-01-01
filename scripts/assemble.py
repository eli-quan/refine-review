"""Deterministic glue between the LLM stages (collect -> verified -> final -> rank).

Usage:
    python assemble.py collect  RUNDIR [--batch 24]   candidates/*.json -> candidates_all.json + verify_batches/
    python assemble.py verified RUNDIR [--batch 20]   verified/*.json   -> verified_all.json  + refine_batches/
    python assemble.py final    RUNDIR                refined/*.json    -> final/refined_all.json + final/harmonize_input.md
    python assemble.py rank     RUNDIR                final/harmonize.json -> final/comments.json (sorted by score)

File formats are documented in references/schema.md.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_quotes import Paper, anchor, norm_with_index  # noqa: E402

SEVERITIES = ["critical", "major", "minor", "suggestion"]
NATURES = ["error", "interpretation", "presentation", "more_work"]
SCOPES = ["main", "supporting", "peripheral"]
FIXES = ["edit_in_place", "rework", "new_work"]
TYPES = ["general", "broad", "external_references", "prior_art", "writing", "skeptic", "reproducibility"]


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def dump(obj, p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")


def seg_order(run):
    segs = load(run / "segments.json")
    return {s["id"]: i for i, s in enumerate(segs)}


def batches_by_segment(comments, size, order, keep_together=None):
    """Group comments by anchor segment (external/broad types separately), cut into batches."""
    keep_together = keep_together or {}

    def bucket_key(c):
        t = c.get("type", "general")
        return t if t in ("external_references", "prior_art") else (c.get("anchor", {}).get("segment") or c.get("reviewer") or "zz")

    # a same-passage group goes to the bucket of its first member, so that a citation or
    # literature comment and a segment comment on one passage reach the same refiner
    group_key = {}
    for c in comments:
        g = keep_together.get(c["id"])
        if g is not None and g not in group_key:
            group_key[g] = bucket_key(c)
    buckets = defaultdict(list)
    for c in comments:
        g = keep_together.get(c["id"])
        buckets[group_key[g] if g is not None else bucket_key(c)].append(c)
    keys = sorted(buckets, key=lambda k: (order.get(k, 999), k))
    out, cur = [], []
    for k in keys:
        items = sorted(buckets[k], key=lambda c: c.get("anchor", {}).get("start_line", 0))
        # do not split a merge group across batches
        groups = defaultdict(list)
        for c in items:
            groups[keep_together.get(c["id"], c["id"])].append(c)
        for g in groups.values():
            if cur and len(cur) + len(g) > size:
                out.append(cur)
                cur = []
            cur.extend(g)
        if len(cur) >= size * 0.6:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def cmd_collect(run, a):
    comments = []
    for f in sorted((run / "candidates").glob("*.json")):
        d = load(f)
        items = d.get("comments", d) if isinstance(d, dict) else d
        for c in items:
            c.setdefault("type", d.get("type", "general") if isinstance(d, dict) else "general")
            c.setdefault("reviewer", d.get("reviewer", f.stem) if isinstance(d, dict) else f.stem)
            comments.append(c)
    for i, c in enumerate(comments, start=1):
        c["id"] = f"c{i:03d}"
    stats = anchor(run, comments)
    dump(comments, run / "candidates_all.json")
    bs = batches_by_segment(comments, a.batch, seg_order(run))
    vb = run / "verify_batches"
    vb.mkdir(exist_ok=True)
    for old in vb.glob("vb*.json"):
        old.unlink()
    for i, b in enumerate(bs, start=1):
        segs = sorted({c.get("anchor", {}).get("segment") or "-" for c in b})
        dump({"batch": f"vb{i:02d}", "segments": segs, "comments": b}, vb / f"vb{i:02d}.json")
    print(f"candidates: {len(comments)}  anchors: {stats}")
    print("by type:", dict(Counter(c["type"] for c in comments)))
    print("by reviewer:", dict(Counter(c["reviewer"] for c in comments)))
    print(f"verify batches: {len(bs)} ->", ", ".join(f"vb{i:02d}({len(b)})" for i, b in enumerate(bs, start=1)))


def cmd_skipverify(run, a):
    """Quick mode: accept every collected candidate as verified (reviewers verified themselves)."""
    cands = load(run / "candidates_all.json")
    dump({"batch": "auto", "results": [{"id": c["id"], "verdict": "keep", "reason": "quick mode: self-verified by reviewer"}
                                       for c in cands if c.get("anchor", {}).get("status") != "failed"]},
         run / "verified" / "auto.json")
    print(f"auto-verified {len(cands)} candidates (failed anchors left without verdict)")


def overlap_groups(comments):
    """Union-find over comments whose quotes cover the same passage."""
    parent = {c["id"]: c["id"] for c in comments}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def words(c):
        return set(re.findall(r"[a-z0-9]+", norm_with_index(c.get("quote", ""))[0]))

    W = {c["id"]: words(c) for c in comments}
    an = [c for c in comments if c.get("anchor", {}).get("status") in ("exact", "repaired")]
    for i, x in enumerate(an):
        for y in an[i + 1:]:
            ax, ay = x["anchor"], y["anchor"]
            if ax["start_line"] <= ay["end_line"] and ay["start_line"] <= ax["end_line"]:
                wx, wy = W[x["id"]], W[y["id"]]
                if wx and wy and len(wx & wy) / min(len(wx), len(wy)) >= 0.5:
                    parent[find(x["id"])] = find(y["id"])
    groups = defaultdict(list)
    for c in comments:
        groups[find(c["id"])].append(c["id"])
    return {cid: root for root, ids in groups.items() if len(ids) > 1 for cid in ids}


def cmd_verified(run, a):
    cands = {c["id"]: c for c in load(run / "candidates_all.json")}
    kept, dropped, missing = [], [], set(cands)
    for f in sorted((run / "verified").glob("*.json")):
        d = load(f)
        for r in d.get("results", []):
            cid = r.get("id")
            if cid not in cands:
                continue
            missing.discard(cid)
            c = dict(cands[cid])
            c["verdict"], c["verifier_reason"] = r.get("verdict", "keep"), r.get("reason", "")
            if c["verdict"] == "drop":
                dropped.append(c)
                continue
            for k in ("quote", "title", "message", "evidence", "check", "sources", "confidence"):
                if r.get(k):
                    c[k] = r[k]
            kept.append(c)
    if missing:
        print(f"WARNING: {len(missing)} candidates have no verdict (kept unverified): {sorted(missing)[:12]}")
        for cid in sorted(missing):
            c = dict(cands[cid])
            c["verdict"] = "unverified"
            kept.append(c)
    stats = anchor(run, kept)
    groups = overlap_groups(kept)
    for c in kept:
        c["group"] = groups.get(c["id"])
    dump(kept, run / "verified_all.json")
    dump(dropped, run / "dropped.json")
    bs = batches_by_segment(kept, a.batch, seg_order(run), keep_together=groups)
    rb = run / "refine_batches"
    rb.mkdir(exist_ok=True)
    for old in rb.glob("rb*.json"):
        old.unlink()
    for i, b in enumerate(bs, start=1):
        dump({"batch": f"rb{i:02d}", "comments": b}, rb / f"rb{i:02d}.json")
    print(f"kept {len(kept)}, dropped {len(dropped)}; verdicts: {dict(Counter(c['verdict'] for c in kept + dropped))}")
    print(f"anchors after verification: {stats}; same-passage groups: {len(set(groups.values()))}")
    print(f"refine batches: {len(bs)} ->", ", ".join(f"rb{i:02d}({len(b)})" for i, b in enumerate(bs, start=1)))


def validate(c, problems):
    def fix(field, allowed, default, multi=False):
        v = c.get(field)
        if multi:
            v = [x for x in (v if isinstance(v, list) else [v]) if x in allowed][:2]
            if not v:
                problems.append(f"{c.get('id')}: {field} missing -> {default}")
                v = [default]
            c[field] = sorted(v, key=allowed.index)
        elif v not in allowed:
            problems.append(f"{c.get('id')}: {field}={v!r} -> {default}")
            c[field] = default

    fix("severity", SEVERITIES, "minor")
    fix("nature", NATURES, "interpretation", multi=True)
    fix("scope", SCOPES, "supporting")
    fix("fix_effort", FIXES, "edit_in_place")
    c["types"] = [t for t in c.get("types", [c.get("type", "general")]) if t in TYPES] or ["general"]


def cmd_final(run, a):
    out, problems = [], []
    for f in sorted((run / "refined").glob("*.json")):
        d = load(f)
        for c in d.get("comments", []):
            validate(c, problems)
            out.append(c)
    stats = anchor(run, out)
    dump(out, run / "final" / "refined_all.json")
    lines = ["| id | sev | nature | scope | seg | line | title | opening sentence |", "|---|---|---|---|---|---|---|---|"]
    for c in sorted(out, key=lambda c: (c.get("anchor", {}).get("start_line", 0))):
        first = re.split(r"(?<=[.?!])\s", c["message"].strip(), maxsplit=1)[0][:220]
        an = c.get("anchor", {})
        lines.append(f"| {c['id']} | {c['severity']} | {'+'.join(c['nature'])} | {c['scope']} | {an.get('segment', '-')} | "
                     f"{an.get('start_line', '-')} | {c['title']} | {first} |")
    (run / "final" / "harmonize_input.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"refined comments: {len(out)}; anchors {stats}")
    print("severity:", dict(Counter(c["severity"] for c in out)), " fix:", dict(Counter(c["fix_effort"] for c in out)))
    for p in problems[:20]:
        print("  label fix:", p)


def cmd_rank(run, a):
    comments = {c["id"]: c for c in load(run / "final" / "refined_all.json")}
    h = load(run / "final" / "harmonize.json")
    for cid in h.get("drop", []):
        comments.pop(cid, None)
    for m in h.get("merge", []):
        keep = m["keep"]
        if keep not in comments:
            continue
        for cid in m.get("absorb", []):
            comments.pop(cid, None)
        for k in ("title", "message", "quote", "severity", "nature", "scope", "fix_effort"):
            if m.get(k):
                comments[keep][k] = m[k]
    base = {"critical": 0.95, "major": 0.8, "minor": 0.5, "suggestion": 0.2}
    adj = {"main": 0.08, "supporting": 0.0, "peripheral": -0.08}
    scores = h.get("scores", {})
    final = list(comments.values())
    for c in final:
        validate(c, [])
        s = scores.get(c["id"])
        if s is None:  # fallback formula
            s = base[c["severity"]] + adj[c["scope"]] - (0.15 if set(c["types"]) & {"external_references", "prior_art"} else 0)
        c["score"] = round(max(0.0, min(1.0, float(s))), 3)
    anchor(run, final)
    final.sort(key=lambda c: -c["score"])
    dump(final, run / "final" / "comments.json")
    print(f"final comments: {len(final)}  severity: {dict(Counter(c['severity'] for c in final))}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["collect", "skipverify", "verified", "final", "rank"])
    ap.add_argument("rundir")
    ap.add_argument("--batch", type=int, default=None)
    a = ap.parse_args()
    run = Path(a.rundir)
    if a.batch is None:
        a.batch = 24 if a.cmd == "collect" else 20
    {"collect": cmd_collect, "skipverify": cmd_skipverify, "verified": cmd_verified,
     "final": cmd_final, "rank": cmd_rank}[a.cmd](run, a)


if __name__ == "__main__":
    main()
