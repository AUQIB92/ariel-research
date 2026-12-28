"""ARIEL local campaign recorder. Python 3.10+."""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def campaign_path(path: str | Path) -> Path:
    root = Path(path).expanduser().resolve()
    return root / "campaign.json" if root.is_dir() else root


def read_campaign(path: str | Path) -> tuple[Path, dict[str, Any]]:
    file = campaign_path(path)
    with file.open(encoding="utf-8") as handle:
        return file.parent, json.load(handle)


def write_campaign(root: Path, data: dict[str, Any]) -> None:
    file = root / "campaign.json"
    fd, temporary = tempfile.mkstemp(prefix=".campaign-", dir=root)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, file)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def new_id(prefix: str, records: list[dict[str, Any]]) -> str:
    return f"{prefix}-{len(records) + 1:04d}"


ROLES = {
    "literature": "Map current primary literature and explicit unresolved questions.",
    "assumptions": "Find hidden assumptions and formulate meaningful alternatives.",
    "cross_domain": "Search for equivalent structures and transferable results in other fields.",
    "mathematics": "Formalize candidate questions and derive exact small cases, bounds, or constructions.",
    "skeptic": "Try to invalidate candidate questions and claims through prior art, counterexamples, and model criticism.",
}


def write_packets(root: Path, campaign: dict[str, Any]) -> list[Path]:
    packet_dir = root / "agent-packets"
    packet_dir.mkdir(exist_ok=True)
    created = []
    for role, mission in ROLES.items():
        packet = packet_dir / f"{role}.md"
        body = f"""# ARIEL independent research packet — {role}

Campaign: {campaign['name']}
Domain: {campaign['domain']}
Definition and scope: {campaign.get('domain_definition') or campaign['domain']}
Goal: {campaign['goal']}

## Assignment

{mission}

Work independently. Do not inspect other agents' packets or results until your initial report is frozen. Interpret acronyms according to the domain definition above. If a term is ambiguous, confirm the intended sense from the campaign definition before searching. Do not silently switch to another field's expansion. Use public primary sources and cite exact sections, dates, and URLs. Separate verified facts, inferences, conjectures, and unresolved claims. Do not claim novelty based on a limited search. Preserve all scientific and domain safety requirements.

Return findings using this record:

```json
{{
  "agent_id": "{role}",
  "domain": {json.dumps(campaign['domain'])},
  "sources": [{{"citation": "work and year", "doi": "", "citation_key": "", "url": "URL or artifact path", "locator": "section", "note": "specific evidence"}}],
  "questions": [{{"statement": "precise question", "source_indices": [0]}}],
  "claims": [{{"statement": "provisional finding", "status": "hypothesis", "source_indices": [0], "limitations": "scope"}}],
  "next_actions": ["..."]
}}
```

Do not create a result or citation that you cannot substantiate.
"""
        packet.write_text(body, encoding="utf-8")
        created.append(packet)
    (root / "agent-packets" / "manifest.json").write_text(
        json.dumps({"roles": ROLES, "packets": [p.name for p in created]}, indent=2) + "\n",
        encoding="utf-8",
    )
    return created


def initialize(args: argparse.Namespace) -> int:
    root = Path(args.directory).expanduser().resolve()
    if root.exists() and any(root.iterdir()):
        print(f"Refusing to initialize non-empty directory: {root}", file=sys.stderr)
        return 2
    root.mkdir(parents=True, exist_ok=True)
    for name in ("literature", "questions", "claims", "experiments", "proofs", "reviews", "checkpoints"):
        (root / name).mkdir(exist_ok=True)
    data: dict[str, Any] = {
        "schema_version": 1,
        "id": args.campaign_id,
        "name": args.name,
        "domain": args.domain,
        "domain_definition": args.domain_definition,
        "goal": args.goal,
        "created_at": now(),
        "updated_at": now(),
        "phase": "independent_discovery",
        "questions": [],
        "evidence": [],
        "claims": [],
        "events": [{"at": now(), "type": "campaign_initialized", "detail": args.goal}],
    }
    write_campaign(root, data)
    packets = write_packets(root, data)
    print(f"Initialized {args.campaign_id} at {root}")
    print(f"Created {len(packets)} independent agent packets.")
    return 0


def status(args: argparse.Namespace) -> int:
    root, data = read_campaign(args.campaign)
    print(f"{data['id']} — {data['name']}")
    print(f"Domain: {data['domain']}")
    print(f"Phase: {data['phase']}")
    print(f"Questions: {len(data['questions'])} | Evidence: {len(data['evidence'])} | Claims: {len(data['claims'])}")
    print(f"Workspace: {root}")
    for claim in data["claims"]:
        print(f"  {claim['id']} [{claim['status']}] {claim['statement']}")
    return 0


def add_question(args: argparse.Namespace) -> int:
    root, data = read_campaign(args.campaign)
    record = {"id": new_id("Q", data["questions"]), "statement": args.statement,
              "origin": args.origin, "status": "candidate", "created_at": now(),
              "evidence_ids": [], "prior_art": [], "limitations": ""}
    data["questions"].append(record)
    data["events"].append({"at": now(), "type": "question_added", "id": record["id"]})
    data["updated_at"] = now()
    write_campaign(root, data)
    print(record["id"])
    return 0


def add_evidence(args: argparse.Namespace) -> int:
    root, data = read_campaign(args.campaign)
    record = {"id": new_id("E", data["evidence"]), "kind": args.kind,
              "citation": args.citation, "url": args.url, "locator": args.locator,
              "note": args.note, "added_at": now(), "verified": False}
    data["evidence"].append(record)
    data["events"].append({"at": now(), "type": "evidence_added", "id": record["id"]})
    data["updated_at"] = now()
    write_campaign(root, data)
    print(record["id"])
    return 0


def add_claim(args: argparse.Namespace) -> int:
    root, data = read_campaign(args.campaign)
    if args.status != "hypothesis" and not args.evidence:
        raise ValueError("Attach evidence before promoting a claim")
    missing = [item for item in args.evidence if item not in {e["id"] for e in data["evidence"]}]
    if missing:
        print(f"Unknown evidence IDs: {', '.join(missing)}", file=sys.stderr)
        return 2
    record = {"id": new_id("C", data["claims"]), "statement": args.statement,
              "status": args.status, "evidence_ids": args.evidence,
              "reviewers": [], "limitations": args.limitations, "created_at": now()}
    data["claims"].append(record)
    data["events"].append({"at": now(), "type": "claim_added", "id": record["id"]})
    data["updated_at"] = now()
    write_campaign(root, data)
    print(record["id"])
    return 0


def freeze(args: argparse.Namespace) -> int:
    root, data = read_campaign(args.campaign)
    snapshot = root / "checkpoints" / "discovery.json"
    with snapshot.open("x", encoding="utf-8") as output:
        json.dump(data, output, indent=2, ensure_ascii=False)
    data["phase"] = "independent_discovery_frozen"
    data["events"].append({"at": now(), "type": "discovery_frozen", "detail": args.note})
    data["updated_at"] = now()
    write_campaign(root, data)
    print(f"Discovery freeze recorded for {data['id']}")
    return 0


def ingest_report(args: argparse.Namespace) -> int:
    root, data = read_campaign(args.campaign)
    source_file = Path(args.report).expanduser().resolve()
    report = json.loads(source_file.read_text(encoding="utf-8"))
    if not isinstance(report, dict) or not isinstance(report.get("agent_id"), str):
        raise ValueError("Expected a report with a string agent_id")
    for group in ("sources", "questions", "claims"):
        rows = report.get(group, [])
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError(f"Invalid {group}")
    for claim in report.get("claims", []):
        if claim.get("status","hypothesis") != "hypothesis":
            raise ValueError("Import hypotheses only. Review evidence before promotion.")
    expected_domain = data["domain"]
    if report.get("domain") != expected_domain:
        print(f"Domain mismatch: expected {expected_domain!r}, received {report.get('domain')!r}", file=sys.stderr)
        return 2
    if not report.get("agent_id") or not isinstance(report.get("questions", []), list):
        print("Report requires agent_id and a questions array", file=sys.stderr)
        return 2
    sources = report.get("sources", [])
    if not isinstance(sources, list):
        print("sources must be an array", file=sys.stderr)
        return 2
    source_ids = []
    sources_added = 0
    for source in sources:
        if not source.get("citation"):
            print("Each source requires a citation", file=sys.stderr)
            return 2
        citation, url, locator = source["citation"], source.get("url", ""), source.get("locator", "")
        fields = ("citation", "url", "locator", "doi", "citation_key", "note")
        if any(not isinstance(source.get(k, ""), str) for k in fields):
            raise ValueError("Source metadata must be text")
        existing = next((e for e in data["evidence"]
                         if all(e.get(k, "") == source.get(k, "") for k in fields)
                         and e.get("kind") == source.get("kind", "other")), None)
        if existing:
            origins = existing.setdefault("origins", [existing["agent_id"]] if existing.get("agent_id") else [])
            if report["agent_id"] not in origins:
                origins.append(report["agent_id"])
            source_ids.append(existing["id"])
        else:
            record = {"id": new_id("E", data["evidence"]), "kind": source.get("kind", "other"),
                      "citation": citation, "url": url, "locator": locator,
                      "doi": source.get("doi", ""), "citation_key": source.get("citation_key", ""),
                      "origins": [report["agent_id"]],
                      "note": source.get("note", ""), "added_at": now(),
                      "verified": False, "agent_id": report["agent_id"]}
            data["evidence"].append(record)
            source_ids.append(record["id"])
            sources_added += 1
    questions_added = claims_added = 0
    for question in report.get("questions", []):
        if not question.get("statement"):
            print("Each question requires a statement", file=sys.stderr)
            return 2
        indices = question.get("source_indices", [])
        if not isinstance(indices, list) or any(type(i) is not int or i < 0 or i >= len(source_ids) for i in indices):
            print("Question source_indices must refer to sources in this report", file=sys.stderr)
            return 2
        linked = [source_ids[i] for i in indices]
        existing = next((q for q in data["questions"] if q["statement"] == question["statement"]), None)
        if existing:
            existing["evidence_ids"] = list(dict.fromkeys(existing.get("evidence_ids", []) + linked))
            existing["origin"] += f"; {report['agent_id']}:{question.get('type', 'agent-report')}"
        else:
            data["questions"].append({"id": new_id("Q", data["questions"]),
                                      "statement": question["statement"],
                                      "origin": f"{report['agent_id']}:{question.get('type', 'agent-report')}",
                                      "status": "candidate", "created_at": now(),
                                      "evidence_ids": linked,
                                      "prior_art": question.get("closest_prior_work", []),
                                      "limitations": question.get("uncertainty", "")})
            questions_added += 1
    for claim in report.get("claims", []):
        if not claim.get("statement"):
            print("Each claim requires a statement", file=sys.stderr)
            return 2
        indices = claim.get("source_indices", [])
        if not isinstance(indices, list) or any(type(i) is not int or i < 0 or i >= len(source_ids) for i in indices):
            print("Claim source_indices must refer to sources in this report", file=sys.stderr)
            return 2
        status_value = claim.get("status", "hypothesis")
        if status_value not in ("hypothesis", "observation", "proved", "reproduced", "verified"):
            print(f"Unsupported claim status: {status_value}", file=sys.stderr)
            return 2
        linked = [source_ids[i] for i in indices]
        existing = next((c for c in data["claims"] if c["statement"] == claim["statement"] and c["status"] == status_value), None)
        if existing:
            existing["evidence_ids"] = list(dict.fromkeys(existing.get("evidence_ids", []) + linked))
            existing["reviewers"] = list(dict.fromkeys(existing.get("reviewers", []) + [report["agent_id"]]))
        else:
            data["claims"].append({"id": new_id("C", data["claims"]),
                                   "statement": claim["statement"], "status": status_value,
                                   "evidence_ids": linked,
                                   "reviewers": [report["agent_id"]], "limitations": claim.get("limitations", ""),
                                   "created_at": now(), "agent_id": report["agent_id"]})
            claims_added += 1
    archive = root / "reports"
    archive.mkdir(exist_ok=True)
    archived = archive / f"{report['agent_id'].replace('/', '_')}.json"
    with archived.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, ensure_ascii=False)
    data["events"].append({"at": now(), "type": "agent_report_ingested",
                           "agent_id": report["agent_id"], "report": str(archived.relative_to(root)),
                           "sources_added": sources_added,
                           "questions_added": questions_added,
                           "claims_added": claims_added})
    data["updated_at"] = now()
    write_campaign(root, data)
    print(f"Ingested {report['agent_id']}: {sources_added} new sources, "
          f"{questions_added} new questions, {claims_added} new claims")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ariel", description="ARIEL research campaign and evidence framework")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="create a research campaign and independent agent packets")
    init.add_argument("--campaign-id", required=True)
    init.add_argument("--name", required=True)
    init.add_argument("--domain", required=True)
    init.add_argument("--domain-definition", default="")
    init.add_argument("--goal", required=True)
    init.add_argument("--directory", required=True)
    init.set_defaults(run=initialize)
    show = commands.add_parser("status", help="show campaign phase and records")
    show.add_argument("campaign")
    show.set_defaults(run=status)
    question = commands.add_parser("add-question", help="record a research question")
    question.add_argument("campaign")
    question.add_argument("--statement", required=True)
    question.add_argument("--origin", default="agent-discovery")
    question.set_defaults(run=add_question)
    evidence = commands.add_parser("add-evidence", help="record a source or computational artifact")
    evidence.add_argument("campaign")
    evidence.add_argument("--kind", choices=("paper", "standard", "dataset", "code", "experiment", "other"), required=True)
    evidence.add_argument("--citation", required=True)
    evidence.add_argument("--url", default="")
    evidence.add_argument("--locator", default="")
    evidence.add_argument("--note", default="")
    evidence.set_defaults(run=add_evidence)
    claim = commands.add_parser("add-claim", help="record a claim with linked evidence")
    claim.add_argument("campaign")
    claim.add_argument("--statement", required=True)
    claim.add_argument("--status", choices=("hypothesis", "observation", "proved", "reproduced", "verified"), default="hypothesis")
    claim.add_argument("--evidence", nargs="*", default=[])
    claim.add_argument("--limitations", default="")
    claim.set_defaults(run=add_claim)
    freeze_cmd = commands.add_parser("freeze-discovery", help="record the independent-discovery freeze")
    freeze_cmd.add_argument("campaign")
    freeze_cmd.add_argument("--note", default="Initial independent discovery report frozen")
    freeze_cmd.set_defaults(run=freeze)
    ingest = commands.add_parser("ingest-report", help="ingest a structured, domain-checked agent report")
    ingest.add_argument("campaign")
    ingest.add_argument("report")
    ingest.set_defaults(run=ingest_report)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        code = args.run(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ARIEL: {exc}", file=sys.stderr)
        code = 1
    raise SystemExit(code)


if __name__ == "__main__":
    main()
