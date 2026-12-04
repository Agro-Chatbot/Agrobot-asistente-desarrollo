---
domain: rules
type: rule
---

# Continuous technical decision logging

The project's decision log (`02-System/decisions/`) is the durable record of *why* the project is
built the way it is. It complements the changelog (what changed) and the backlog (what is pending):
this log captures the **reasoning** behind technical and technological choices, so the rationale
survives the conversation in which it was made.

Apply continuously during planning, ticket refinement, implementation, review, and technical analysis:

**technical/technological decision made → evaluate → record an ADR in `02-System/decisions/`**

## Mandatory logging behavior

Whenever a decision is made that shapes the project's technology, architecture, data model, scope, or
a hard-to-reverse convention:

1. Copy `02-System/decisions/_TEMPLATE.md` to `02-System/decisions/[PREF-]ADR-NNN_slug.md` (`PREF` = `TICKET_PREFIX` of the project, omitted when empty; NNN
   incremental, never reused; inspect existing files before assigning the next number).
2. Fill in context, options considered, the decision, and its consequences.
3. Add a row to `02-System/decisions.json` with status `accepted` (or `proposed` if still under
   discussion). `02-System/decisions.json` is the source of truth for each ADR's lifecycle state;
   do not duplicate `status` in the ADR frontmatter.
4. Cross-reference the originating ticket or session in the ADR, and reference the `[PREF-]ADR-NNN` back
   from that ticket when relevant.
5. Record the decision in the repository files — not only in conversation, session notes, or memory.

The agent (or main loop) that made or confirmed the decision is responsible for recording it. When a
decision resolves an open question raised during ticket refinement, the resolved answer is persisted
as an ADR before the ticket is marked READY.

## What to record

Record decisions that are consequential or hard to reverse:

- technology or dependency choices (a library, a storage format, a runtime);
- architectural decisions (module boundaries, data flow, agent/loop design);
- data-model or interface conventions;
- scope decisions that change what the project will or will not do;
- resolutions of open definition questions raised during planning or refinement;
- superseding a previous decision (mark the old ADR `superseded` in `02-System/decisions.json` and
  reference it from the new ADR).

## What NOT to record

- trivial or obvious implementation choices with no lasting effect;
- decisions already fully captured by a ticket's scope and acceptance criteria;
- pure style or formatting preferences with no structural impact;
- speculative options that were never acted on;
- routine restatements of existing documented decisions.

## Format

Each ADR follows `02-System/decisions/_TEMPLATE.md`: frontmatter (`domain: tech`, `type:
decision`) + title + status reflection + date + `Contexto`, `Opciones consideradas`, `Decisión`,
`Consecuencias`, `Relacionadas`. Keep each ADR short — one decision per file.

Naming: `[PREF-]ADR-NNN_slug.md`. Never invent the next number without inspecting the existing files in
`02-System/decisions/` first.

ADRs are **append-only**: a decision that changes is not edited — a new ADR is created that
supersedes the previous one. Update `02-System/decisions.json` to reflect the new status.

## When

- Record the ADR as part of making the decision, before the dependent ticket is marked READY or the
  dependent work is considered done.
- Ensure the log is current before closing a session.

## No git dependency

This mechanism does not rely on git or git hooks. The decision log is maintained explicitly as
project files, so the rationale survives regardless of version control.
