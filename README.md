# ARIEL Research

A portable research skill for Claude Code and Codex. Start with an open question, preserve independent findings and follow the strongest lead through review.

## Install

From a project root, choose one destination. GitHub access is required for a private repository.

```sh
git clone https://github.com/AUQIB92/ariel-research.git .agents/skills/ariel-research
git clone https://github.com/AUQIB92/ariel-research.git .claude/skills/ariel-research
```

Start a new session. Invoke `$ariel-research` in Codex or `/ariel-research` in Claude Code. Other hosts can read [SKILL.md](SKILL.md) directly.

> Discover unresolved questions in urban bus scheduling. Use independent agents for literature, modeling and criticism. Freeze their reports before comparing with our existing work. Derive a bound or give a counterexample for the most promising question. Report the closest prior result and what remains uncertain.

[Run a campaign](RUNBOOK.md) with the optional Python recorder. It generates five briefs, archives reports and links claims to evidence. The host supplies workers, search and reasoning. No model credentials are required by the recorder.

## Design influences

| Project | ARIEL adaptation |
| --- | --- |
| [Superpowers](https://github.com/obra/superpowers) | Separate the investigator and reviewer, then resolve objections explicitly. |
| [Anthropic Skills](https://github.com/anthropics/skills) | Keep instructions focused and load the runbook on demand. |
| [OpenAI Skills](https://github.com/openai/skills) | Package a self-contained skill with a local helper. |
| [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) | Match evidence and review methods to the field. |

Track improvement across comparable campaigns by recording unsupported claims, rediscoveries caught, unresolved objections, elapsed time and reviewer effort. Compare with a single researcher using the same sources and budget before attributing gains to parallelism.

## Evidence review

Run `python3 audit.py ../R01/campaign.json` to check evidence links, possible duplicates, missing scope and citation collisions. Exit 0 means no flags, 1 calls for review and 2 indicates an incomplete audit. The importer preserves DOI, citation key, source notes and report origins. Keep original reports for earlier ledgers.

[Superpowers #1953](https://github.com/obra/superpowers/issues/1953) reports rapid context consumption. Start with the smallest useful task and retrieve only the records needed at handoff. [Anthropic #1721](https://github.com/anthropics/skills/issues/1721) describes missing observations counted as failures. Separate incomplete checks from measured outcomes.

[OpenAI #570](https://github.com/openai/skills/issues/570) describes repeated records when pagination finishes at different times. [K-Dense #423](https://github.com/K-Dense-AI/scientific-agent-skills/issues/423) describes different papers lost to a shared citation key. Retain originals and flag uncertain identity for review. These are individual reports and establish no prevalence estimate.

## Evaluation

Compare the current and revised versions on the same blinded tasks using the same model, tool access and cost ceiling. Include a known rediscovery, conflicting sources, an interrupted search, a false conjecture and a resumed investigation. Have reviewers score claims without knowing which workflow produced them. Track unsupported conclusions, distinct sources lost, correct results, coverage, tokens and time. Report counts and denominators. A cheaper run that loses a distinct paper fails the evidence-preservation criterion.
