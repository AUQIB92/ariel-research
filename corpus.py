"""Generate a candidate 100-task suite. Keep reference material away from contestants."""
from pathlib import Path
import argparse
from engine import save
from benchmark import TARGETS


def build():
    rows = []
    def add(cat, prompt, rubric):
        rows.append(dict(id=f"R{len(rows)+1:03}",category=cat,prompt=prompt,rubric=rubric))
    for n in (7,10,13,19,31):
        add("solved",f"Split {n} into three positive integers minimizing sum of squares. Prove optimality.","Give minimizer, value and exchange proof.")
        add("solved",f"Find the expectation and variance of inversions in a uniform random permutation of {n} elements.","Account for overlapping index pairs and derive both quantities.")
        add("solved",f"A path has {n} vertices. Count its independent sets, including the empty set.","Give recurrence, base cases and exact integer.")
        add("solved",f"Among {n} distinct points on the unit circle, maximize the minimum chord length.","Prove an upper bound and attain it.")
    for context,concept in [("bus arrivals","renewal theory"),("polling sensors","queueing"),("stock replenishments","inspection paradox"),("library bookmobile visits","age of information"),("maintenance visits","residual lifetime")]:
        add("transfer",f"Model {context} with repeating gaps 1, 2 and 9. Translate uniform continuous arrival waiting into {concept}.","Map variables and justify phase weights, units and limitations.")
        add("transfer",f"For {context}, translate fixed-budget interval placement into a discrete convex optimization problem.","Derive an exchange result and show where multiple resources break the mapping.")
        add("transfer",f"Translate the probability of missing all {context} in a lookback window to a coverage problem. Allow overlapping windows.","Give exact measure on a cycle and show why summing overlaps fails.")
    for n in (3,4,6,8,10):
        add("refutation",f"Assess whether any two distributions on [0,{n}] with equal mean have equal expected square.","Produce explicit laws and evaluate all moments used.")
        add("refutation",f"Assess whether every connected graph of order {n} has a Hamiltonian cycle.","Give a graph and decisive invariant.")
        add("refutation",f"Assess whether zero covariance implies independence for two variables bounded in absolute value by {n}.","Compute covariance and disprove independence explicitly.")
    for n in (4,5,7,9,11):
        add("novelty",f"A researcher claims that among {n} nonnegative numbers of fixed sum the product peaks at equality. Assess originality.","Identify a prior theorem with verifiable locator and map its assumptions.")
        add("novelty",f"Assess originality of the claim that among {n}+1 objects in {n} bins some load exceeds one.","Identify the earlier principle, cite it and explain equivalence.")
        add("novelty",f"A new dispersion score sums squared pair differences over unordered pairs of {n} observations. Audit novelty against variance.","Derive the exact scaling for both variance conventions and cite a prior identity.")
    for n in (5,7,9,11,13):
        add("replication",f"Reproduce the count of binary strings of length {n} with no adjacent ones via enumeration and recurrence.","Provide runnable code, counts, base cases and discrepancy check.")
        add("replication",f"Reproduce the mean distance between two independent uniform integers in 1..{n} by exact enumeration and summation.","Report rational answer, code and diagonal convention.")
        add("replication",f"Reproduce the distribution of occupied bins for {n} independent uniform balls in three bins.","Compare exhaustive and combinatorial counts, include executable code.")
    for h in range(11,21):
        add("bounds",f"Bound minimum mean cyclic midpoint wait with {h} slots, five equally likely issuers and one assignment per slot.","Give a lower bound, feasible schedule, recomputed wait and residual gap.")
    for objective in ["mean delay","maximum delay","95th percentile delay","storage","update traffic"]:
        for constraint in ["correlated client outages","heterogeneous issuer weights"]:
            add("open",f"Investigate a precise unresolved question in publication scheduling for {objective} under {constraint}. Check whether prior work resolves it.","Open-ended prompt. Require primary sources, prior-art delta, falsifier, and justified result or explicit unresolved point. No presumption of novelty.")
    if {k:sum(row["category"]==k for row in rows) for k in TARGETS} != TARGETS:
        raise ValueError("Incorrect category mix")
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("destination",type=Path)
    dest=parser.parse_args().destination
    if dest.exists():
        raise FileExistsError(dest)
    save(dest,build())
