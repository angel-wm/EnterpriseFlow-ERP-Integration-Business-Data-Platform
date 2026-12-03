# Repository working rules

Read [REPO_CONTEXT.md](REPO_CONTEXT.md) and task-required sources before working. Use progressive loading; do not read every document indiscriminately.

## Authority and phase gates

GitHub is the technical source of truth for versioned specifications, implementation, decisions and evidence. Jira tracks planned work and issue status; it does not replace technical evidence or owner approval.

Use a phase-based lifecycle with Kanban work tracking. Do not implement a phase before its prerequisite approval. Do not claim completion without recorded evidence and owner acceptance. Phase 0 establishes the formal design and acceptance criteria. Keep proposed capabilities distinct from validated functionality.

No secrets or real customer information may be committed. Prefer local, reproducible and free tooling; validate edition and API constraints before selecting versions. Use synthetic business data.

## Documentation

Apply the locally installed [Repository Documentation Readability skill](.agents/skills/repository-documentation-readability/SKILL.md) for documentation work. It governs presentation only; project-native semantics, specifications and authority rules take precedence. Load its bundled references progressively. The complete skill was sourced from [angel-wm/repository-documentation-readability](https://github.com/angel-wm/repository-documentation-readability), licensed CC0-1.0; see that repository for license and upstream guidance.

The context map adopts [angel-wm/ai-repository-context](https://github.com/angel-wm/ai-repository-context) convention v0.1 (CC0-1.0). Update the map when source locations, authority or reading rules change, not for routine status changes.

The owner explicitly declined Codex Harness. Do not install it or create its scaffolding. Use Codex Desktop without a separate CLI, PNPM rather than npm/npx, and uv for Python. Reuse global dbt Core; keep Odoo and dbt MCP configuration specific to this repository. Read [decisions](DECISIONS.md) for confirmed choices and [environment](docs/environment.md) for setup scope. Do not treat design drafts as approved implementation instructions.
