---
domain: rules
type: rule
---

# Continuous changelog maintenance

The project's `CHANGELOG.md` is the human-readable record of what changed and when. It is
the primary change history for this project and does not depend on git — it works the same
whether or not the project uses version control.

Apply continuously during implementation, refactors, configuration/infrastructure changes,
and ticket execution:

**significant change made → evaluate → add or update a CHANGELOG entry**

## Mandatory maintenance behavior

Whenever a change lands that alters the project's behavior, structure, or interface:

1. Open `CHANGELOG.md` at the project root.
2. Add or update an entry under the `## [Sin publicar]` section (see format below).
3. Keep it accurate: describe what changed from the user's perspective, not the diff.
4. Never leave a completed, behavior-changing ticket without a changelog entry.
5. Record the change in the repository file — not only in conversation, session notes, or
   memory.

The agent (or main loop) that made the change is responsible for recording it. The
`architect` agent verifies the changelog is current during structural analysis and flags
drift, but does not write entries itself.

## What to record

Record user-visible or structurally significant changes:

- new features or capabilities;
- changed or removed behavior;
- bug fixes with observable effect;
- configuration, infrastructure, or dependency changes;
- breaking changes (mark them explicitly);
- notable performance or security changes.

## Non-code artifacts

Creating a trackable artifact is itself a significant change, even when no production code is
touched. Record it in the CHANGELOG when it is created or materially changed:

- a new ticket (tech-ticket, story, or backlog entry);
- a new or materially changed rule (`.claude/rules/*.md`);
- a new or materially changed agent (`.claude/agents/*.md`);
- a new or materially changed script (`scripts/*`, `run-*.sh`, hooks);
- a new or materially changed docs artifact (ADRs, diagrams, `README.md` sections, etc.).

This applies whether or not production code changed in the same unit of work.

## What NOT to record

- pure formatting, whitespace, or comment edits;
- work-in-progress **on production code** that does not yet change observable behavior (the
  creation of a trackable artifact — see "Non-code artifacts" above — is recorded even when no
  production code changes);
- internal renames with no external effect;
- trivial or speculative changes.

## Format

Follow a Keep a Changelog style, grouped by date (no semantic versioning required).
Accumulate ongoing work under `## [Sin publicar]`; when a set of changes is consolidated,
promote it to a dated heading `## YYYY-MM-DD`.

Within a section, group entries under these categories (omit empty ones):

```markdown
## [Sin publicar]

### Added
- <nueva capacidad, en una línea, desde la perspectiva del usuario>

### Changed
- <comportamiento modificado>

### Fixed
- <bug corregido con efecto observable>

### Removed
- <capacidad eliminada>
```

Mark breaking changes with a leading `**BREAKING:**` on the entry.

## When

- Update `CHANGELOG.md` as part of completing a ticket or task that changed behavior.
- Ensure it is current before closing a session.
- Promoting `[Sin publicar]` to a dated `## YYYY-MM-DD` heading is a closing step, done when the
  session or batch closes (by hand or from `/salir`, user-level). Entries in
  `[Sin publicar]` are expected and are not drift by themselves (they carry no date).

## Git is optional (supported, not required)

This mechanism does not rely on git or git hooks: the changelog is maintained explicitly as a
project file, so the history survives regardless of version control. The default project mode
is **no-git**.

Git and GitHub are **optional and supported**: a project can opt in via `GITHUB_ENABLED=true`
(see `VARIABLES.md`), which adds git bootstrap and GitHub flows through the `github-sync` agent.
Even then, the `CHANGELOG.md` remains the human-readable source of truth and is maintained the
same way — commits and PRs do not replace changelog entries.
