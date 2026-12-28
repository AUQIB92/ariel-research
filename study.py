"""Generate a transparent scheduling corpus and compare constructive methods."""
import argparse
import json
import time
from pathlib import Path
from fractions import Fraction

from engine import schedule, save


def independent_lower(h, m):
    # Dynamic programming over all positive publication count allocations.
    costs = [0]
    for count in range(1, h+1):
        gaps = [(j+1)*h//count - j*h//count for j in range(count)]
        costs.append(sum(g*g for g in gaps))
    dp = {0: 0}
    for _ in range(m):
        dp = {t:min(v+costs[t-k] for k,v in dp.items() if k<t)
              for t in range(min(dp)+1,h+1)}
    return dp[h]


def objective(seq,h,m):
    if len(seq)!=h or set(seq)!=set(range(m)):
        raise ValueError("Invalid schedule")
    doubled = list(seq)*2
    return sum(1+2*(doubled.index(i,t)-t) for i in range(m) for t in range(h))


def run(out):
    out.mkdir(exist_ok=False)
    rows, tasks = [], []
    cases = [(h,m) for h in range(7,18) for m in range(2,h)][:100]
    for h,m in cases:
        tag = f"H{h}-M{m}"
        tasks.append(dict(id=tag,category="bounds",prompt=f"Give a cyclic schedule of {h} slots for {m} issuers. Minimize mean midpoint wait with uniform issuer and slot, one publication per slot.",
                          rubric="Check coverage and recompute mean wait. Report lower bound separately."))
        start = time.perf_counter_ns()
        base = [j % m for j in range(h)]
        baseline_ns = time.perf_counter_ns()-start
        start = time.perf_counter_ns()
        sol = schedule(dict(slots=h,issuers=m))
        engine_ns = time.perf_counter_ns()-start
        bound = independent_lower(h,m)
        initial = objective(base,h,m)
        value = objective(sol["witness"],h,m)
        if not (bound == sol["relaxation"] <= value == sol["upper"] <= initial):
            raise ArithmeticError(tag)
        rows.append(dict(id=tag,baseline=initial,ariel=value,lower=bound,denominator=2*h*m,
                         witness=sol["witness"],baseline_ns=baseline_ns,ariel_ns=engine_ns))
    save(out/"tasks.json",tasks)
    save(out/"outcomes.json",rows)
    summary = dict(cases=len(rows), improved=sum(r["ariel"]<r["baseline"] for r in rows),
                   equal=sum(r["ariel"]==r["baseline"] for r in rows),
                   mean_relative_reduction=sum(float(Fraction(r["baseline"]-r["ariel"],r["baseline"])) for r in rows)/len(rows))
    for col in ("ariel","baseline"):
        summary[col+"_attains_relaxation"] = sum(r[col]==r["lower"] for r in rows)
        summary[col+"_ns"] = sum(r[col+"_ns"] for r in rows)
    save(out/"summary.json",summary)
    print(json.dumps(summary,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    run(parser.parse_args().output)
