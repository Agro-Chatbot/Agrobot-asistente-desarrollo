---
domain: rules
type: rule
---

# Parallel batch execution of tickets

Ticket execution is, by default, a **parallel batch by waves** through `run-parallel.sh`, after
all the tickets for the objective have been generated and are `ready`. Running tickets one at a
time is the exception, not the default.

This rule governs **how** execution happens once the user has explicitly asked for it. It does not
authorize implicit execution: the "Protección contra ejecución implícita" policy still applies —
execution requires explicit user intent.

## Mandatory behavior

When the user intends to execute planned work:

1. **Wait for full generation.** Do not start executing until the planner has generated *all* the
   tickets for the objective and they are `ready` with `depends_on` set. Executing a partial subset
   breaks the dependency ordering the waves rely on.
2. **Execute by waves.** Use `run-parallel.sh` — `--wave` (current wave) or `--auto` (successive
   waves until none remain). Preview first with `--dry-run`. A ticket enters a wave only if its
   `status == ready` and all its `depends_on` are `done`.
   **Pass the objective's ticket IDs** (`run-parallel.sh --auto <PREF>-TECH-a <PREF>-TECH-b …`,
   also `--wave`): they become the run's universe, so a `ready` ticket from another concurrent
   session is never picked up and is listed as `skip … fuera del universo de esta corrida`
   (`COORD-PLAN-003`). Without IDs, `--wave`/`--auto` take every `ready` ticket (and warn on
   stderr when they come from more than one `origen`).
3. **`run-ticket.sh` is the internal unit.** Single-ticket execution (`run-ticket.sh TICKET-X` /
   "ejecutá TICKET-X") is the atomic unit that `run-parallel.sh` invokes — not the default
   entrypoint for executing a plan.

## Exceptions (explicit single-ticket)

Single-ticket execution is valid, but only as a deliberate exception. Say that it is the exception
and why:

- a one-off hotfix the user explicitly asks to run alone;
- re-running a single `blocked` ticket after its blocker was resolved;
- there is only one `ready` ticket for the objective.

## When executing

- Show the computed wave first with `run-parallel.sh --dry-run` (`--wave` or the ticket IDs).
  Prefer `--auto <IDs del objetivo>` over a bare `--auto` when other sessions share the registry.
- After running, report which waves ran and what was `skipped` or left pending due to unmet
  `depends_on`.

## Declaring write scope

`run-parallel.sh` runs a best-effort disjoint-scope check before launching a wave, to flag
tickets that look like they will write to the same path. It supports an optional `writes` field
in the ticket registry (`02-System/tickets.json`), same pattern as `depends_on`:

```json
{ "ticket_id": "[PREF-]TECH-010", "writes": ["scripts/foo.py", "scripts/bar.py"], ... }
```

- **Declared (`writes` present):** authoritative for that ticket — the check uses exactly that
  path list and does not scan the ticket body at all.
- **Heuristic (no `writes`):** falls back to scanning the ticket's body text for path-shaped
  strings (`src|data|tests|scripts/...`). This is a weak signal — a path can appear in a read, a
  reference, or a quote, not necessarily a write.

The check reports two distinct severities, comparing every pair of claimants on a path (not just
against the first one registered), so the order in which tickets are processed does not affect
detection:

- `conflicto de scope declarado` — both tickets declare `writes` on the same path (strong
  signal).
- `posible conflicto de scope (coincidencia en texto, no declarada)` — at least one side is
  heuristic (weak signal, may be a false positive).

Neither severity blocks the wave — both are warnings surfaced on stderr. Declaring `writes` on a
ticket is optional but recommended when a ticket's scope is well known ahead of time: it avoids
heuristic false positives (e.g. a ticket that only reads a shared script) and turns real
conflicts into the stronger, more trustworthy message.

## Relationship to other rules

- Complements the execution routing (Main → Coordinator) and the `planner → coordinator` flow: the
  planner must finish generating the ticket set before execution begins.
- Pairs with the `depends_on` field in the ticket registry (`02-System/tickets.json`), which is
  what `run-parallel.sh` uses to order the waves.
