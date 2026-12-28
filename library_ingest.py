"""Archive full text and attach query-relevant passages to an unfrozen campaign."""
import argparse
import fcntl
import hashlib
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

import ariel
from engine import save

LIMIT = 24 * 1024 * 1024


def capture(source):
    parsed = urllib.parse.urlsplit(source)
    if parsed.scheme:
        if parsed.scheme != "https" or parsed.username or parsed.password:
            raise ValueError("Supply a local path or public HTTPS document")
        with urllib.request.urlopen(source,timeout=30) as response:
            data = response.read(LIMIT+1)
    else:
        with Path(source).open("rb") as stream:
            data = stream.read(LIMIT+1)
    if len(data)>LIMIT:
        raise ValueError("Document exceeds 24 MiB")
    if data.startswith(b"%PDF"):
        text = subprocess.run(["pdftotext","-layout","-","-"],input=data,
                              capture_output=True,check=True,timeout=60).stdout.decode()
    else:
        text = data.decode("utf-8-sig")
        if re.search(r"<(?:html|!doctype html)",text[:2000],re.I):
            raise ValueError("Supply a direct PDF or UTF-8 text URL")
    if not text.strip():
        raise ValueError("Empty extraction")
    return data,text


def ingest(args):
    root, ledger = ariel.read_campaign(args.directory)
    if (root/"run.json").exists() or ledger["phase"] != "independent_discovery":
        raise ValueError("Use a new campaign for additional sources after discovery")
    terms = set(re.findall(r"\w{3,}",args.query.casefold()))
    if not terms:
        raise ValueError("Choose meaningful query terms")
    data,text = capture(args.source)
    sha = hashlib.sha256(data).hexdigest()
    archive = root/"literature"
    archive.mkdir(exist_ok=True)
    (archive/(sha+".raw")).write_bytes(data)
    (archive/(sha+".txt")).write_text(text,encoding="utf8")
    lines = text.split("\n")
    ranked = []
    for i in range(0,len(lines),8):
        body = "\n".join(lines[i:i+12])
        for offset in range(0,len(body),1400):
            block = body[offset:offset+1400]
            score = len(terms.intersection(re.findall(r"\w+",block.casefold())))
            if score:
                ranked.append((-score,i,offset,block))
    selected = []
    for _,i,offset,block in sorted(ranked):
        if any(abs(i-j)<12 and offset==o for j,o in selected):
            continue
        location = f"lines {i+1}-{min(i+12,len(lines))}, offset {offset}"
        selected.append((i,offset))
        if not any(e.get("sha256")==sha and e.get("locator")==location for e in ledger["evidence"]):
            ledger["evidence"].append(dict(id=ariel.new_id("E",ledger["evidence"]),kind="other",
                citation=args.title, url=args.source if args.source.startswith("https://") else "literature/"+sha+".txt",
                locator=location,sha256=sha,note=block,verified=False,added_at=ariel.now()))
        if len(selected)==args.limit:
            break
    ledger["updated_at"]=ariel.now()
    ledger["events"].append(dict(type="full_text",at=ledger["updated_at"],query=args.query,
                                 sha256=sha,source=args.source,matched=len(selected)))
    ariel.write_campaign(root,ledger)
    print(sha,len(selected),"passages")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("source")
    p.add_argument("--title",required=True)
    p.add_argument("--query",required=True)
    p.add_argument("--limit",type=int,choices=range(1,9),default=3)
    a=p.parse_args()
    with (a.directory.resolve().parent/".ariel.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ingest(a)
