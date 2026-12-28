"""Run the complete local scheduling study, preserving incomplete provider runs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from engine import save, read

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--document", action="append",default=[])
    p.add_argument("--provider")
    p.add_argument("--reviewer")
    p.add_argument("--budget-cents", type=int)
    p.add_argument("--calls",type=int,default=8)
    args = p.parse_args()
    out = args.output.resolve()
    out.mkdir(exist_ok=False,parents=True)
    root = out/"publication"
    def call(module,*params,check=True):
        return subprocess.run([sys.executable,str(HERE/module),*map(str,params)],check=check)
    call("engine.py","start",root,"--domain","Merkle Tree Certificate publication scheduling",
         "--goal","Determine the optimal uniform midpoint waiting time under a shared publisher",
         "--structure","Five issuers sharing thirteen periodic unit slots",
         "--assumptions","Uniform requests. Every publication ready. Exclude delivery, refresh and verification.",
         "--metric","Mean slots to publication")
    for source in args.document:
        call("library_ingest.py",root,source,"--title",Path(source).name,
             "--query","landmark publication frequency batches allocation active upper bound")
    save(root/"input.json",dict(slots=13,issuers=5))
    call("engine.py","run",root,"--schedule",root/"input.json")
    call("study.py",out/"comparison")
    proof = root/"proofs"/"Schedule.lean"
    shutil.copyfile(HERE/proof.name,proof)
    try:
        run = subprocess.run(["lean","+leanprover/lean4:v4.37.1",str(proof)],capture_output=True,text=True,timeout=120)
        save(root/"proofs"/"lean.log",run.stdout+run.stderr)
        verified = run.returncode==0
    except (OSError,subprocess.TimeoutExpired) as error:
        save(root/"proofs"/"lean.log",str(error))
        verified = False
    witness = read(root/"schedule.json")
    matches = witness["witness"]==[0,1,2,3,0,1,4,2,0,1,3,2,4] and witness["lower"]==witness["upper"]==341 and witness["denominator"]==130
    status = "not requested"
    if args.provider:
        opts = ["--provider",args.provider,"--calls",args.calls]
        if args.reviewer:
            opts.extend(["--reviewer",args.reviewer])
        if args.budget_cents is not None:
            opts.extend(["--budget-cents",args.budget_cents])
        result = call("engine.py","run",root,*opts,check=False)
        status = "incomplete" if result.returncode else "completed, unverified"
    report = dict(lean_accepted=verified,witness_matches=matches,provider=status,
                  study=read(out/"comparison"/"summary.json"),
                  scope="Finite cyclic gaps, no delivery or client updates. No novelty claim.")
    save(out/"report.json",report)
    # Never package raw documents, worker prompts, personal notes or provider logs.
    files = [out/"report.json",root/"input.json",root/"schedule.json",proof,
             *sorted((out/"comparison").glob("*.json"))]
    with zipfile.ZipFile(out/"reproduction.zip","x",zipfile.ZIP_DEFLATED) as bundle:
        payload = {str(f.relative_to(out)):f.read_bytes() for f in files}
        for name in ["campaign.py","study.py","engine.py","ariel.py","audit.py","library_ingest.py","RUNBOOK.md"]:
            payload["source/"+name]=(HERE/name).read_bytes()
        for name,data in payload.items():
            bundle.writestr(name,data)
        bundle.writestr("manifest.json",json.dumps({name:hashlib.sha256(data).hexdigest() for name,data in payload.items()},indent=2))
    print(json.dumps(report,indent=2))
    if not verified or not matches or status=="incomplete":
        raise SystemExit(2)


if __name__=="__main__":
    main()
