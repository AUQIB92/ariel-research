"""Blind matched comparisons on user-curated tasks. No model judge."""
import argparse
import json
import math
import secrets
from pathlib import Path
from engine import read, save, digest

TARGETS = dict(solved=20, transfer=15, refutation=15, novelty=15, replication=15, bounds=10, open=10)


def keyed(path):
    rows = read(path)
    index = {row["id"]:row for row in rows}
    if not rows or len(index) != len(rows):
        raise ValueError("Need unique nonempty records")
    return index


def blind(args):
    tasks, left, right = map(keyed,[args.tasks,args.left,args.right])
    if tasks.keys() != left.keys() or tasks.keys() != right.keys():
        raise ValueError("Unmatched tasks")
    labels, public = {}, []
    counts = dict.fromkeys(TARGETS,0)
    for tid,t in tasks.items():
        counts[t["category"]] += 1
        a,b = left[tid],right[tid]
        if a["budget"] != b["budget"] or a["model"] != b["model"] or a["tools"] != b["tools"]:
            raise ValueError("Unequal conditions for "+tid)
        for arm,row in enumerate([a,b]):
            if not 0 <= row["cost"] <= row["budget"] or not math.isfinite(row["budget"]):
                raise ValueError("Invalid cost")
            alias = secrets.token_hex(8)
            labels[alias] = dict(task=tid,arm=arm,cost=row["cost"],category=t["category"])
            public.append(dict(id=alias,task=t["prompt"],rubric=t["rubric"],answer=row["answer"]))
    secrets.SystemRandom().shuffle(public)
    args.out.mkdir(exist_ok=False)
    save(args.out/"private.json",dict(labels=labels,counts=counts,full=counts==TARGETS,manifest=digest(public)))
    save(args.out/"blind.json",public)
    print(counts)


def score(args):
    key = read(args.out/"private.json")
    if digest(read(args.out/"blind.json")) != key["manifest"]:
        raise ValueError("Changed blind set")
    reviews = keyed(args.reviews)
    if reviews.keys() != key["labels"].keys():
        raise ValueError("Incomplete or extra reviews")
    summary = [dict(accepted=0,unsupported=0,false_novelty=0,cost=0,unresolved=0) for _ in range(2)]
    pairs = {}
    for alias,row in key["labels"].items():
        mark = reviews[alias]
        if mark["decision"] not in ["accept","reject","unresolved"] or not mark["reason"].strip():
            raise ValueError("Missing ruling")
        arm = row["arm"]
        stats = summary[arm]
        stats["cost"] += row["cost"]
        for field in ("unsupported","false_novelty"):
            if type(mark[field]) is not bool:
                raise ValueError("Expected boolean")
            stats[field] += int(mark[field])
        ok = mark["decision"]=="accept" and not mark["unsupported"] and not mark["false_novelty"]
        stats["accepted"] += int(ok)
        stats["unresolved"] += int(mark["decision"]=="unresolved")
        pairs.setdefault(row["task"],{})[arm] = ok
    for s in summary:
        s["cost_per_acceptance"] = s["cost"]/s["accepted"] if s["accepted"] else None
    wins = sum(p[0] and not p[1] for p in pairs.values())
    losses = sum(p[1] and not p[0] for p in pairs.values())
    n = wins+losses
    pval = min(1,2*sum(math.comb(n,i) for i in range(min(wins,losses)+1))/2**n)
    result = dict(arms=summary,left_only=wins,right_only=losses,ties=len(pairs)-n,
                  paired_sign_p=pval,counts=key["counts"],full_mix=key["full"])
    save(args.out/"summary.json",result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True)
    for name,fn,fields in [("blind",blind,"tasks left right out"),("score",score,"out reviews")]:
        cmd = commands.add_parser(name)
        cmd.set_defaults(fn=fn)
        for field in fields.split():
            cmd.add_argument(field,type=Path)
    args = parser.parse_args()
    args.fn(args)
