"""Run paired CLI campaigns with equal wall-clock ceilings and elapsed-time accounting."""
import argparse
from pathlib import Path
import subprocess
import os
import signal
import sys
import time
from benchmark import keyed
from engine import save

HERE = Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("--provider",required=True)
    p.add_argument("--tasks",type=Path,default=HERE/"research-tasks.json")
    p.add_argument("--count",type=int,required=True)
    p.add_argument("--seconds",type=int,default=600)
    args=p.parse_args()
    tasks=list(keyed(args.tasks).values())
    if not 1<=args.count<=len(tasks) or args.seconds<1:
        p.error("Invalid count or seconds")
    folder=args.directory.resolve()
    folder.mkdir(exist_ok=False,parents=True)
    chosen=tasks[:args.count]
    save(folder/"tasks.json",chosen)
    results={"baseline":[],"ariel":[]}
    for i,t in enumerate(chosen):
        for arm in (["baseline","ariel"] if i%2==0 else ["ariel","baseline"]):
            work=folder/f"{i:03}-{arm}"
            work.mkdir()
            base=[sys.executable,str(HERE/"engine.py")]
            item=work/"campaign"
            command=([args.provider,"headless","--permission-mode","read-only","--approval-policy","never","-"]
                     if args.provider=="dsh" else None)
            if arm=="ariel":
                subprocess.run(base+["start",str(item),"--domain","Quantitative research",
                    "--goal",t["prompt"],"--structure",t["category"],"--assumptions","As given",
                    "--metric","Defensible answer"],check=True)
                command=base+["run",str(item),"--provider",args.provider,"--calls","8",
                              "--timeout",str(args.seconds),"--workers","1"]
            elif command is None:
                p.error("Paired CLI pilot currently requires dsh")
            start=time.monotonic()
            try:
                with subprocess.Popen(command,cwd=work,start_new_session=True,text=True,
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as proc:
                    try:
                        output,_=proc.communicate("Use no tools. Answer with a reasoned result. "+t["prompt"]
                            if arm=="baseline" else "",timeout=args.seconds)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid,signal.SIGKILL)
                        proc.communicate()
                        raise
                    if proc.returncode:
                        raise ValueError("Incomplete run")
                answer=output if arm=="baseline" else (item/"RESULTS.md").read_text()
                if not answer.strip():
                    raise ValueError("Empty response")
            except (subprocess.SubprocessError,OSError,ValueError) as exc:
                save(work/"incomplete.json",dict(reason=type(exc).__name__))
                raise SystemExit(f"Incomplete {arm} for {t['id']}. No score produced.")
            results[arm].append(dict(id=t["id"],model=args.provider,tools="no tools requested",
                budget=args.seconds,cost=min(args.seconds,time.monotonic()-start),answer=answer))
            save(folder/(arm+".json"),results[arm])
    print("Remove identifying style and metadata from both arms before blinding. Costs are elapsed seconds.")


if __name__=="__main__":
    main()
