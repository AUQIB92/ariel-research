"""First-cover eligibility under periodic polling. Durations use a common unit."""
from fractions import Fraction as F
import argparse
import json


def bounds(D,T,R,p):
    D,T,R,p = map(F,(D,T,R,p))
    if min(D,T,R)<=0 or not 0<=p<=1:
        raise ValueError("Need positive durations and probability in [0,1]")
    if D/R > 10000:
        raise ValueError("At most 10000 polling intervals for exact arithmetic")
    def weight(a):
        return min(T,D-a)/(T*D)
    # At integer ages the chance of at least one successful poll
    # follows the lower, independent, and upper laws respectively.
    def at(n):
        return (p if n else F(0), 1-(1-p)**n, min(F(1),n*p))
    def values(a):
        n = a//R
        f = a/R-n
        return [F(1)]+[(1-f)*x+f*y for x,y in zip(at(n),at(n+1))]
    knots=sorted({D,max(F(0),D-T)} | {i*R for i in range(D//R+1)})
    totals=[F(0)]*4
    for a,b in zip(knots,knots[1:]):
        for i,(x,y) in enumerate(zip(values(a),values(b))):
            # Exact integral of two linear interpolants.
            totals[i]+=(b-a)*((2*x+y)*weight(a)+(x+2*y)*weight(b))/6
    return dict(zip(("published","lower","independent","upper"),totals))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("D","T","R","p"):
        parser.add_argument(name,type=F)
    args=parser.parse_args()
    result=bounds(**vars(args))
    print(json.dumps({"parameters":{k:str(v) for k,v in vars(args).items()},
        "probabilities":{k:dict(exact=str(v),percent=round(100*float(v),6)) for k,v in result.items()}},indent=2))
