# Agent Memory Landscape (May 2026)

Research conducted 2026-05-11 via 3-agent parallel pipeline (web + GitHub + news).

## Tier 1 — Established (multi-source verified, HIGH confidence)

### Mem0 (mem0ai/mem0)
- 55.4k stars, Apache-2.0, active development
- Architecture: vector DB (Qdrant/Chroma/Pinecone) + knowledge graph (Neo4j) hybrid
- Three-layer scoping: user / session / agent
- Features: memory decay, deduplication, proactive memory, memory simulation testing
- SDKs: Python, TypeScript, REST API
- Plugins: Claude Code, Cursor, Codex, MCP
- Hermes integration: built-in plugin (cloud API only, needs `MEM0_API_KEY`)

### Letta/MemGPT (letta-ai/letta)
- 22.6k stars, Apache-2.0
- Architecture: MemFS (git-backed markdown filesystem), OS virtual memory metaphor
- Layers: core memory (registers) → archival (disk, vector search) → recall (conversation history)
- Agent self-edits memory via tool calls; "dreaming" (reflection) mechanism
- Key releases 2025-2026: Context Constitution (Apr 2026), Letta Code (Dec 2025), Agent File (.af) format, Sleep-time Compute
- Best for: deep cognitive architecture, coding agents

### Zep (getzep/zep)
- ~3k stars (open source), commercial cloud primary
- Architecture: temporal knowledge graph (Graph RAG), PostgreSQL+pgvector
- P95 retrieval <200ms, auto conversation summary + fact extraction
- Pivoted to "Context Engineering" framing: Context Templates, Provenance, 5 context types
- Related: Graphiti (Zep team's temporal graph project)

### Cognee (cognee-ai/cognee)
- ~17k stars, 5.3M SDK runs/month
- Architecture: knowledge graph + custom ontology, ECL pipeline (Extract-Cognify-Load)
- Storage: Neo4j/NetworkX + vector (Qdrant/Weaviate)
- Integrates with Claude Code, Codex, Cursor, LangGraph, CrewAI, MCP

## Tier 2 — Established ecosystem (MEDIUM confidence)

### LangChain Memory
- Part of langchain (105k stars)
- Multiple types: ConversationBuffer, Summary, VectorStore, Entity
- Migrating to LangGraph checkpoint/state persistence (newer approach)

### ChromaDB
- 18k stars, lightweight embedding DB
- Not a memory framework itself but common backend for Mem0/others

## Tier 3 — Emerging (LOW confidence, single-source)

| Project | Key idea | Source |
|---------|----------|--------|
| Cortex | Rust, local-first, AES-256 encrypted, 4-layer memory, LoCoMo 73.7% vs Mem0 66.9% | HN |
| Always On Memory Agent | Google PM open-source, SQLite+LLM replaces vector DB, 30min consolidation | VentureBeat Mar 2026 |
| Stash | Open-source memory layer (HN 185 pts) | HN Apr 2026 |
| Beads (Steve Yegge) | Coding-agent-specific memory | HN/GitHub |
| TraceMem | Agent decision audit trail memory | HN Jan 2026 |
| SuperMemory | Personal knowledge management + AI memory | GitHub |
| MemoryScope (Alibaba) | Long-term conversation memory | GitHub |

## Key Trends (2025-2026)

1. **Architecture evolution**: simple RAG/vector → vector+graph+temporal decay → LLM-native structured (Always On) → multi-layer (Cortex)
2. **Context Engineering**: memory is not just storage — when to consolidate, how to inject into prompt equally important (Letta Context Constitution, Zep Context Templates)
3. **Privacy-first**: local-encrypted options growing (Cortex, Always On)
4. **MCP as integration standard**: becoming default way to expose memory to agents
5. **Unsolved problem**: all solutions store facts, none truly learn behavioral patterns from user interactions

## Hermes Memory Provider Comparison

| Provider | Local? | Architecture | Tools added |
|----------|--------|-------------|-------------|
| Built-in | Yes | MEMORY.md (2200 chars) + USER.md (1375 chars), markdown flat files | `memory` |
| Holographic | Yes (SQLite) | FTS5 + trust scoring + HRR compositional retrieval + entity resolution | `fact_store` (9 actions), `fact_feedback` |
| Mem0 | No (cloud API) | Server-side LLM extraction + semantic search + reranking | `mem0_profile`, `mem0_search`, `mem0_conclude` |
| Honcho | Either | Two-layer dialectic context injection | 5 dedicated tools |

Recommendation for Hermes users:
- Personal/light → built-in MEMORY.md sufficient
- Need deep recall/entity queries → holographic (zero config)
- Cross-device/team → Mem0 cloud (needs API key)
- Knowledge-intensive domain → consider Cognee MCP server alongside Hermes
