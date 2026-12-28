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

## Engine workflow

Run from the checkout with Python 3.10+ on macOS or Linux. Keep campaign directories outside the checkout. The engine uses a Unix advisory lock per parent folder. Use one coordinator per memory file and avoid simultaneous manual ledger changes.

```sh
python3 engine.py start ../queue01 --domain 'Publication scheduling' --goal 'Bound mean waiting time' --structure 'Cyclic unit-capacity scheduling' --assumptions 'Five issuers, uniform midpoint arrivals, thirteen slots, no delivery delay' --metric 'Mean slot wait'
printf '%s\n' '{"slots":13,"issuers":5}' > ../queue01/input.json
python3 engine.py run ../queue01 --schedule ../queue01/input.json
```

The local solver requires one issuer per slot and at least one publication per issuer. Independent uniform issuer and slot choices measure waiting from the midpoint to the end of the next assigned slot, counting the current slot if applicable. It computes a lower bound, constructs a witness and searches for an optimal balanced cover for up to 24 slots with a finite search budget. Small spaces also allow exhaustive enumeration up to rotation. An unfinished search leaves both bounds. The optional forward scan checks the witness for up to 256 slots.

For a gap of g slots the possible waits sum to g²/2. With H slots and m issuers divide the sum of squared gaps by 2Hm. For n publications by one issuer, balancing integer gaps minimizes that sum because moving a unit from a longer gap to a shorter one improves any difference of at least two. With a = floor(H/n), its minimum is (2a+1)H − a(a+1)n. This is the maximum over nonnegative integer a of these affine expressions, hence convex in n. Balancing publication counts therefore gives a valid lower bound even if placements conflict. A witness attaining it proves optimality.

## Literature and model runs

```sh
python3 engine.py start ../study02 --domain 'Scheduling' --structure 'Cyclic broadcast' --assumptions 'Finite slots and heterogeneous demand' --metric 'Mean wait' --goal 'Identify a tractable research gap'
python3 engine.py observe ../study02 'cyclic data broadcast scheduling' --include-metadata
python3 ariel.py add-evidence ../study02 --kind other --citation 'Local scheduling derivation' --locator 'RUNBOOK.md, Engine workflow' --note 'Under uniform midpoint arrivals a gap of g slots contributes g squared over two to summed waits.'
python3 engine.py run ../study02 --provider dsh --reviewer codex --workers 2 --calls 8 --timeout 180
```

Observation queries Crossref once and archives the first eight metadata hits at most. Repeat for new queries. Omit --include-metadata to keep observations separate. Add source extracts or verified notes before starting. Workers receive ledger evidence and the stated scope, without automatic full text access. Freeze inputs on first run. For a changed question or corpus create another directory. Use the same run command to resume and raise the cumulative call ceiling only if needed. A new discovery takes three calls, solving and reviews take three more, and objections can trigger two further calls.

Provider names are dsh, codex, claude, gemini and ollama:MODEL. Each uses an installed, authenticated CLI in a temporary working directory. Check local permissions and provider policies. Each selected provider receives prompts including evidence and potentially earlier project findings. Isolate sensitive projects in separate parent directories or use --memory with a dedicated JSON path. The call limit covers reservations including failures. It cannot cap vendor billing, internal model actions or tokens. --characters caps the input length of each prompt. Exit 2 can indicate unfinished roles. Inspect run.json before resuming. Provider failures remain incomplete.

Review RESULTS.md, NEXT.md, graph.json, review-ledger.json and evidence-review.json. The original ledger remains the source of manually reviewed claims. Requests and run.json retain prompts and accepted structured responses. Use independent.json to reconstruct the initial discovery. The engine memory selects up to four related cases by term overlap after discovery. It ranks approaches using observed acceptance and an exploration bonus. To contribute a decision, copy candidate_digest from candidate.json into reviews/decision.json alongside outcome (accepted or rejected) and reason. Re-run without a provider to record the decision. This is reviewer feedback, without a machine-checked proof or a novelty guarantee.

## Blinded evaluation

Use three JSON arrays with matching unique string IDs. A task row contains id, category, prompt and rubric. Each submission contains id, budget, cost, model, tools and answer. Use a common monetary unit. Remove identifying text from answers. Scope the comparison to matched conditions. The planned mix is 20 solved, 15 transfer, 15 refutation, 15 novelty, 15 replication, 10 bounds and 10 open. Smaller pilots are supported.

```sh
python3 benchmark.py blind tasks.json baseline.json ariel-results.json ../comparison
python3 benchmark.py score ../comparison reviews.json
```

Give reviewers only blind.json. Keep private.json with the coordinator. Return one adjudicated review per blinded id with decision (accept, reject or unresolved), reason, unsupported and false_novelty (both JSON booleans). A flagged answer cannot earn acceptance. summary.json reports costs, acceptance counts, unresolved cases and a two-sided paired sign test on discordant acceptances. Treat unresolved as unaccepted. Interpret the p-value only for prespecified independent pairs. full_mix checks counts alone. Verify task quality, contamination and reviewer agreement separately.

## Integrated study

Run python3 campaign.py ../publication-run in a fresh output directory. Add repeated --document arguments for public HTTPS documents or local text and PDF files. PDF extraction requires pdftotext. The default is local. Optional --provider dsh runs the model stages too. An incomplete provider run returns exit 2 and preserves the local results. Use engine.py run on the publication subdirectory to resume. Credentials come from the relevant CLI profile. Never store API keys in research documents.

To import a single document into any fresh campaign use the following command.

```sh
python3 library_ingest.py ../study02 ./paper.pdf --title 'Primary paper' --query 'publication allocation' --limit 3
```

The archive retains original bytes, extracted text and a digest. The prompt receives ranked passages. Confirm their relevance and context manually. Direct text and PDF downloads are limited to 24 MiB. The archive and prompts can include sensitive material. The local reproduction ZIP excludes those inputs and reproduces the mathematical study only.

## Budget controls

For Claude Code use --provider claude --budget-cents 200 --calls 8 for a two-dollar ceiling on the sum of requested CLI caps. The engine reserves integer cents before launching each job and never refunds failed attempts. Actual charges and enforcement depend on Claude Code's --max-budget-usd implementation. This is a reservation ledger. Other adapters reject dollar-limited execution. Call limits and timeouts remain available without monetary accounting.

## Mixed research pilot

research-tasks.json contains the candidate task bank generated by corpus.py. Use a curated subset with independent questions and a fixed literature packet where appropriate. The bundled prompts include repeated parameter variants and are unsuitable for treating all 100 outcomes as independent samples. The ten open prompts require investigation of whether a gap exists. They have no established open status.

```sh
python3 compare.py ../paired --provider dsh --count 2 --seconds 600
python3 benchmark.py blind ../paired/tasks.json ../paired/baseline.json ../paired/ariel.json ../blinded
python3 benchmark.py score ../blinded reviews.json
```

The first command invokes the selected CLI directly and through ARIEL in alternating order. Use the same fixed model profile for both. One direct call and up to eight coordinated calls receive the same elapsed-time ceiling per arm. The recorded cost unit here is seconds. No dollar ceiling applies. An incomplete arm stops the pilot and preserves the failure. Before the second command manually remove identifying formatting and agent names from both outputs. Human reviewers supply the final reviews. This pilot measures orchestration with the supplied prompts only. Supply third-party outputs in the same schema for other comparisons.

## Agent-independent operation

A campaign can switch workers between phases. The recorder and local computations need no agent credentials. Use the same provider selectors for engine.py, campaign.py and compare.py with any built-in CLI, or supply an executable adapter such as --provider exec:/absolute/path/my-worker. Select --reviewer separately in engine.py or campaign.py. Executables run with the caller's permissions in a temporary directory. Use trusted adapters only. They read a plain prompt from stdin and write a single answer to stdout, with diagnostics on stderr. The baseline in compare.py requests prose. The engine asks for JSON with finding, sources (supplied ID strings), limitation, next, and verdict (supported, disputed or unknown). Do not place credentials in arguments. Dollar reservations remain Claude-specific.

For an interactive agent or human use the file exchange with engine.py after start and evidence ingestion.

```sh
python3 engine.py run ../study02 --provider exchange
```

Read exchange/ROLE.request.json. Save exchange/ROLE.response.json with the exact request_id, an author label and the five answer fields above. Run the same command to advance. Exit 3 indicates outstanding work. Inspect run.json for rejected responses and call limits. Waiting alone consumes no calls. Hashes bind replies to prompt content and do not authenticate authors. File exchange cannot measure timed CLI baselines. The paired runner accepts executable adapters and built-in CLI names.

## First-cover performance study

Run `python3 eligibility.py 24 6 4 3/5` for the model in [MTC.md](MTC.md).
