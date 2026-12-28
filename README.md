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
