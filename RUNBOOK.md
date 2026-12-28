# Running a campaign

Use Python 3.10+ from the skill folder. Choose a new directory outside the skill checkout. With no Python, keep equivalent notes using question, evidence and claim IDs.

```sh
python3 ariel.py init --campaign-id R01 --name 'Queue study' --domain 'Queueing theory' --domain-definition 'Single server, unit service time' --goal 'Bound waiting time under burst arrivals' --directory ../R01
python3 ariel.py status ../R01
```

Give each worker its file from ../R01/agent-packets. Return plain JSON following the embedded example. Use the exact domain string, unique agent_id per submission and zero-based source_indices into that report. Empty arrays are valid. Replace all sample data. Save each incoming file outside reports/, which holds archived copies. Review before importing. Use a single writer.

```sh
python3 ariel.py ingest-report ../R01 ../R01/literature.json
python3 ariel.py freeze-discovery ../R01 --note 'Initial search complete'
```

Freeze once after collecting the independent reports. checkpoints/discovery.json preserves the initial ledger. The working ledger can evolve. Keep original reports alongside it. Back up the whole campaign together.

## Recording a result

Write the derivation in proofs/wait.md. In reviews/wait.md record the claim ID, reviewer, objection, resolution, closest source, difference, remaining uncertainty and date. Link both files with add-evidence. Substitute the returned IDs in the final command.

```sh
python3 ariel.py add-evidence ../R01 --kind other --citation 'Derivation' --locator proofs/wait.md
python3 ariel.py add-evidence ../R01 --kind other --citation 'Review' --locator reviews/wait.md
python3 ariel.py add-claim ../R01 --statement 'For n simultaneous jobs in an empty FIFO queue the last starts after n-1 time units' --status proved --evidence E-0001 E-0002 --limitations 'Unit service, one work-conserving server, n positive'
```

In this illustrative case the last job has exactly n−1 predecessors, each consuming one unit. For n=1 waiting time is zero. Removing the empty-queue premise permits arbitrary prior backlog. This elementary result carries no originality claim.

Record a reviewed claim as a new entry referencing the original ID in its limitations. The recorder checks links to evidence IDs. Reviewers must check content. Save the current question, best bound, unresolved objection and next calculation in NEXT.md before a handoff.
