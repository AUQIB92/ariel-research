"""Read-only triage for ARIEL schema 1. Python 3.10+."""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


def audit(data):
    issues = []
    if data.get("schema_version") != 1:
        raise ValueError("Expected ARIEL schema 1")
    groups = defaultdict(set)
    keys = defaultdict(set)
    works = {}
    for section in ("questions", "claims", "evidence"):
        rows = data[section]
        if not isinstance(rows, list):
            raise ValueError(f"Expected a list in {section}")
        for ident, count in Counter(row["id"] for row in rows).items():
            if not isinstance(ident, str) or not ident.strip() or count > 1:
                issues.append(f"Invalid or repeated ID in {section}: {ident!r}")
    for e in data["evidence"]:
        eid = e["id"]
        url = e.get("url", "").strip()
        title = e.get("citation", "").strip()
        if not title or not (url or e.get("locator", "").strip()):
            issues.append(f"{eid}: missing citation or location")
        raw = " ".join([e.get("doi", ""), url, title])
        dois = {m.rstrip(".,") for m in
                re.findall(r"10\.\d{4,9}/[^\s?#<>]+", raw.casefold())}
        if len(dois) > 1:
            issues.append(f"{eid}: multiple DOI candidates, reconcile manually")
        work = "doi:" + next(iter(dois)) if len(dois) == 1 else url or eid
        works[eid] = work
        groups[work].add(eid)
        key = e.get("citation_key") or title
        if key:
            keys[key].add(work)
    for work, ids in groups.items():
        if len(ids) > 1:
            issues.append(f"Shared source candidate {sorted(ids)}. Preserve locators.")
    for key, identities in keys.items():
        if len(identities) > 1:
            issues.append(f"Possible citation collision: {key}")
    for section in ("claims", "questions"):
        for row in data[section]:
            refs = row.get("evidence_ids", [])
            if not isinstance(refs, list) or not all(isinstance(i, str) for i in refs):
                raise ValueError(f"Malformed evidence links in {row['id']}")
            unknown = set(refs) - works.keys()
            if unknown:
                issues.append(f"{row['id']}: unresolved links {sorted(unknown)}")
            known = [works[i] for i in refs if i in works]
            if len(set(known)) < len(known):
                issues.append(f"{row['id']}: repeated source, check independence")
            if section == "claims" and row["status"] != "hypothesis":
                if not known:
                    issues.append(f"{row['id']}: no linked evidence")
                if not row.get("limitations", "").strip():
                    issues.append(f"{row['id']}: missing scope")
    if not works:
        issues.append("No evidence available for review")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        findings = audit(json.loads(args.ledger.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
        parser.exit(2, f"Audit incomplete: {exc}\n")
    print(json.dumps({"review_items": findings}, indent=2, ensure_ascii=False))
    raise SystemExit(int(bool(findings)))
