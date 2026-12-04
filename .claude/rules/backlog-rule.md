---
domain: rules
type: rule
---

# Continuous backlog capture

The project backlog is the source of truth for pending project work.

Apply continuously during planning, implementation, code review, research, debugging, and technical analysis:

**work detected → evaluate → existing ticket or new ticket → backlog**

## Mandatory capture behavior

When concrete work is discovered that should be done later:

1. Search the existing backlog before creating anything.
2. Determine whether it:
   - already has a ticket;
   - belongs to the current ticket;
   - should update an existing ticket;
   - is a genuinely new unit of work.
3. Never create duplicate tickets.
4. Never silently expand the scope of the current ticket.
5. Persist real future work in the repository's existing Markdown ticket system; do not leave it only in conversation, review notes, or memory.
6. Creating/capturing a ticket does **not** authorize executing it.

### Suggested changes

When an actionable change is **suggested or proposed** (during planning, code review,
debugging, or technical analysis), convert it into the necessary ticket(s) before treating
the suggestion as closed — do not leave it only in conversation. A single suggestion may
require **several tickets**; decompose it when it spans independent units of work. This does
not lower the threshold in "What to capture": minor style preferences, vague ideas, and
trivial steps still do not become tickets.

Use the `backlog-manager` subagent for backlog persistence when appropriate. Give it only the discovered work, current ticket/provenance, relevant evidence, and blocking information. The backlog manager must inspect existing ticket conventions before writing.

## What to capture

Capture actionable work such as:
- features;
- bugs;
- material technical debt;
- required configuration/infrastructure;
- security improvements;
- important missing tests;
- necessary refactors;
- required documentation;
- observability;
- technical decisions needing research;
- out-of-scope implementation discoveries;
- code-review findings deferred beyond the current ticket.

Do not create tickets for:
- minor comments or style preferences;
- vague ideas with no defined action;
- work already included in the current ticket;
- trivial implementation steps;
- individual files/functions;
- speculative improvements without clear value.

## Scope and provenance

If work discovered during `TICKET-A` belongs to `TICKET-A`, keep it there.

If it is necessary but outside scope, capture it separately using the repository's existing relationship convention and preserve:

`discovered_from: TICKET-A`

If it blocks the current ticket, also preserve the equivalent of:

`blocks: TICKET-A`

If non-blocking, capture it and continue the current ticket.

## Priority

Use the existing project priority system:

- `P0 — Bloqueante`
- `P1 — Necesario para MVP`
- `P2 — Importante pero postergable`
- `P3 — Mejora futura`

Discovery time does not determine priority.

## BACKLOG vs READY

A ticket can exist before it is executable.

Treat work as `READY` only when it has sufficient:
- objective;
- scope;
- acceptance criteria;
- known dependencies;
- resolved critical decisions

for the coordinator to assign it to the coder.

Otherwise keep it in `BACKLOG` for planner refinement.

The `planner` is the principal owner of backlog organization, prioritization, decomposition, dependencies, and readiness. Coder/reviewer/coordinator should capture discoveries without doing extensive planning.

Expected lifecycle:

`detect work → backlog → planner → READY → coordinator → coder → reviewer → DONE`

## IDs and persistence

Never invent the next ticket ID without inspecting existing tickets first.

Reuse the repository's existing:
- backlog location;
- Markdown format;
- ticket prefixes/categories;
- numbering;
- relationship fields;
- status conventions.

Do not create a parallel backlog system.

## End-of-task summary

At the end of a task or analysis, report briefly:

### Backlog

**Nuevos**
- `TICKET-X` — descripción — `P#`

**Actualizados**
- `TICKET-Y` — motivo

**Detectados pero no convertidos en ticket**
- descripción — motivo

Omit empty subsections.

If there were no changes:

`Backlog: sin cambios.`

Do not interrupt ongoing non-blocking implementation merely to announce each capture; persist it and summarize at the end.
