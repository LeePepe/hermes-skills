# Hermes Skills

A collection of reusable [Hermes Agent](https://hermes-agent.nousresearch.com/docs) skills.

## Skills

| Skill | Description |
|-------|-------------|
| **deep-research** | Multi-agent deep research pipeline — decomposes questions into sub-queries, dispatches parallel research agents (web/GitHub/news/academic), runs cross-validation and roundtable discussion, produces a cited report. |
| **teamwork** | Structured multi-agent teamwork pipeline — team-lead orchestrates planning, execution, verification, code review, and shipping with gated quality gates at each stage. |
| **helix** | Figma-to-code toolkit — compare designs vs code (fit-finish), generate code from Figma, and initialize design-system guides. |

## Installation

Copy a skill directory into `~/.hermes/skills/` (or a subdirectory for categorization):

```bash
# Example: install deep-research
cp -R deep-research ~/.hermes/skills/research/deep-research

# Example: install teamwork
cp -R teamwork ~/.hermes/skills/teamwork

# Example: install helix
cp -R helix ~/.hermes/skills/helix
```

Skills are automatically discovered by Hermes Agent on the next message.

## License

MIT
