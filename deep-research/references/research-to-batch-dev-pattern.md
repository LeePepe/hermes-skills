# Research → Phased Batch Development Pattern

Proven pattern from PinPal WeChat Mini Program session (2026-05-12).
19 tasks, 7 dependency phases, ~10 minutes total via parallel subagents.

## Pattern

1. **Deep research** produces a report with tech stack decisions and constraints
2. **Planner subagent** consumes research conclusions → produces a detailed plan with tasks, dependencies, file lists, acceptance criteria
3. **Phased execution** groups tasks by dependency, dispatches 2-3 parallel subagents per phase

## Phase Execution Rules

- Each subagent gets explicit file scope: `git add <specific-files>` NOT `git add -A`
- Subagents share a single feature branch — specific git add prevents cross-contamination
- Each subagent commits independently with conventional commit messages
- 3 parallel subagents per batch is reliable
- Context for each subagent must be self-contained (include file paths, API contracts, style variables)

## Typical Phase Structure (WeChat Mini Program example)

```
Phase 1 (parallel): Project skeleton + Data model docs
Phase 2 (parallel): Utils/API layer + Cloud functions (user, contentCheck) + UI components
Phase 3 (parallel): Business cloud functions (pin, comment, relation)
Phase 4 (parallel): Pages (feed, publish, detail, profile, profile-edit) — split into 3+2 batches
Phase 5 (parallel): Cross-cutting integration (sharing, onboarding)
Phase 6: Polish (styles, animations, safe areas)
Phase 7: Documentation
```

## Key Learnings

- **Feed existing code context to later phases**: e.g. "read the placeholder files first, then override" helps subagents match existing conventions
- **delegate_task with `tasks` array for batch, `goal`+`context` for single** — cannot mix both
- **Combining small tasks** (e.g. T09+T10 as one subagent) reduces overhead when tasks are small and non-conflicting
- **Todo tracking** between phases keeps the orchestrator organized
- **Push + PR at the end** not after each phase — reduces GitHub API calls
