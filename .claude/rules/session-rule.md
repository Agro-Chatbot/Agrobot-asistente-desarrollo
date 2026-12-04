---
domain: rules
type: rule
---

# Session start protocol

Every session's first turn establishes durable context: which session is active (or being
created), what its objective is, and where its record lives. This is Layer 2 of the 3-layer
hybrid architecture decided in molde-personal:ADR-002: the `SessionStart` hook (`~/.claude/hooks/session_start.py`,
TECH-010) injects objective data as `additionalContext`; this rule concentrates the full protocol
that consumes that data and drives the resume/create decision; `~/.claude/CLAUDE.md` is the
universal minimum that keeps the flow bootstrapped even if the other two layers are absent or a
project has no rule referencing this one.

Apply once per session, before any other task:

**a session begins → evaluate the anti-ceremony exceptions → run the session start protocol**

## Mandatory behavior

### Protocol order

1. Check the anti-ceremony exceptions below first — most turns should resolve there before
   reaching the full sequence.
2. Read the objective data the `SessionStart` hook injected as `additionalContext` (project, root,
   ticket counts, changelog status, recent sessions, alerts — see molde-personal:ADR-002 / TECH-010).
   **Fallback:** if that block is absent (TECH-010 not yet implemented in this environment, or the
   hook failed silently), run `python3 scripts/list_sessions.py` as the deterministic replacement
   for the data the hook would have provided.
3. Present the session list to the user and ask whether to resume an existing session or start a
   new one.
4. **Resuming:** read `docs/sessions/{alias}.md` to restore full context. Do not create a new
   entry; do not modify the index or the session file just to resume.
5. **Starting new:** elicit the structured objective (see below), derive the alias, create the
   session file and the index row (see "What gets written" below).
6. Emit the output block (≤12 lines, see below) as the first thing the user sees. Do not run any
   other task before this.

### Output (≤12 lines)

The first thing shown in a session is a compact block, not the full narrative of the protocol:

```
Sesión: {alias}                     (o "Sesión activa: {alias}" al retomar)
Objetivo: <una línea>
Entregable: <una línea>
[Fuera de alcance: <una línea>]      (solo si está definido)
<2-4 líneas de contexto relevante: pendientes, blockers, última decisión>
```

Point to `docs/sessions/{alias}.md` for the full record instead of pasting its contents.

### Structured objective (new sessions)

When creating a new session, capture exactly three fields:

- **Objetivo** — verb + concrete result (e.g. "Implementar TECH-011 en el molde maestro").
- **Entregable** — what exists once the session closes (a file, a ticket state, a decision
  recorded).
- **Fuera de alcance** — optional; state it only when ambiguity about scope is likely.

If the objective doesn't come from the user's first message, ask for it directly — but check
exception (ii) below before asking the full protocol sequence.

### What gets written

- `docs/sessions/{alias}.md` — created from `docs/sessions/_TEMPLATE.md`: frontmatter
  (`alias`, `session_id`, `fecha_inicio`, `fecha_fin`, `estado: activa`, `descripcion`) plus the
  `## Objetivo` section filled with the three structured fields above.
- `docs/sessions.md` — one new row appended to the index table (alias, session ID, start time,
  status, short description).

Both are create/append operations for a **new** session only. Resuming an existing session never
rewrites either file as part of this protocol (closing a session is a separate step — see "Al
cerrar una sesión" in `toolkit-rule.md`).

## Anti-ceremony exceptions

The full protocol above is the default, not a sequence to apply unconditionally. Four exceptions
skip or shorten it:

1. **Ticket-driven runs.** If the first message matches `^#\s*[A-Z]+(-[A-Z]+)?-\d+` (the shape used by
   `run-ticket.sh` / `run-parallel.sh` runs; the ID may carry the project prefix, e.g. `COORD-TECH-012`), skip the entire protocol. **Requires TECH-020**:
   today `run-ticket.sh` prepends a preamble to the prompt ahead of the ticket's own content, so
   this pattern does not actually match the first real line of the message yet — this exception is
   dead letter until TECH-020 fixes that.
2. **Objective already clear.** If the user's first message already states a clear objective and
   deliverable, skip the full question sequence: propose a derived alias and ask for a single
   confirmation ("¿sí, o cambiá X?") instead of running the whole protocol.
3. **Resume / compact.** When `session_start_reason` is `resume` or `compact`, show only the line
   `Sesión activa: {alias}` and continue — do not re-ask anything.
4. **Once per session.** The protocol runs once per session and does not repeat after a `/clear`
   within the same already-established session.

## Session closing — how, not just what

When filling `## Trabajo realizado`, each bullet names the mechanism: `what — how (file / script /
pattern / intermediate decision)`. A closed session must let a reader reconstruct how each item was
solved without opening the code. `/salir` applies this.

## Session closing — `docs/MEMORY.md`

Episodic session closing (updating `Próximos pasos`/`Descripción` in
`docs/sessions/{alias}.md`, hook-driven metadata) stays documented in `toolkit-rule.md` (see
"Al cerrar una sesión"). This section documents only the `docs/MEMORY.md` step: it belongs to session
closing, but is defined here — a directory managed and overwritten on every `--update-agents` —
so that it propagates to every project generated from this template without needing to be
re-added by hand (`molde-personal:ADR-007`).

`docs/MEMORY.md` holds only entries; the admission threshold, format and promotion rules live here.
The `SessionStart` hook injects its entries as `additionalContext` (so they are actually read at
the start of every session), and `/salir` runs this step at close (molde-personal:ADR-031).

### Admission threshold

An entry is written only if it meets all **three** conditions:

a) it was explicitly declared or corrected by the user during the session, or it is a convention
   discovered while working whose impact goes beyond one session;
b) it is not already covered by `CLAUDE.md`, a `.claude/rules/*.md` file, or an existing ADR —
   the file is not a fourth copy of the same content;
c) it has plausible future relevance (it will matter in a later session, not only this one).

Boundaries: the narrative of what happened in a session goes to the session log; norms and
settled decisions go to `CLAUDE.md`/rules/ADR; `docs/MEMORY.md` keeps stable facts, confirmed
preferences, discovered conventions and behavior corrections with no canonical home yet. Rule of
thumb: if it would still be true and relevant after deleting every older session log, it is a
candidate.

### Format

One bullet (or short block) per entry, ending in a single date marker — `/project-status`
counts entries by that marker:

```
- <entry text> _(actualizado: YYYY-MM-DD)_
```

Behavior corrections (`## Correcciones de comportamiento`) also carry how many sessions it was
seen in and where it came from:

```
- <what to do / not to do, in imperative> — visto: N — origen: <alias>[, <alias>] _(actualizado: YYYY-MM-DD)_
```

### Close-time step

**Default behavior: write nothing.** Most sessions produce nothing that meets the threshold and
close with the line `MEMORY: sin cambios`. Otherwise:

1. A user correction of *how the assistant works* ("no hagas X", "así no", "así sí") goes to
   `## Correcciones de comportamiento`. If an entry with the same meaning already exists, bump
   `visto`, append the alias to `origen` and refresh the date instead of adding a new one.
2. Anything else that meets the threshold goes to `Preferencias` / `Hechos estables del
   proyecto` / `Convenciones descubiertas`.
3. **Promotion.** When a correction reaches `visto: 2` or more, it is a norm, not an observation:
   propose (with confirmation) the concrete edit to `CLAUDE.md` or the matching rule, and once it
   is applied delete the entry from `docs/MEMORY.md`. If the user declines, keep the entry.
4. Report one line: `MEMORY: sin cambios`, or `MEMORY: +1 <section>` / `MEMORY: <entry> visto N`.

Pruning a stale or mistaken entry is a direct in-place edit by whichever agent detects it, with
no dedicated versioning (it is not an ADR).

### Boundary with `/salir` and the `Stop`/`SessionEnd` hooks

To avoid duplicating or contradicting these mechanisms:

- The `Stop`/`SessionEnd` hook (`.claude/hooks/close_session.py`) only touches **session
  metadata**: `fecha_fin` and `estado` in the frontmatter of `docs/sessions/{alias}.md` and in
  `docs/sessions.md`. It never touches thematic content — neither the session log nor
  `docs/MEMORY.md`.
- The `/salir` command (`~/.claude/commands/salir.md`, a global user-level command that does not
  travel with this template) updates the **content** of `docs/sessions/{alias}.md` (Trabajo
  realizado, Próximos pasos, etc.): episodic, the narrative of this particular session. It also
  runs the close-time step above, which is the only writer of `docs/MEMORY.md`.
- That step writes only when the threshold is met: semantic memory meant to survive the specific session in which it was
  detected, not the log of what happened in it. The three mechanisms write to different targets
  and do not overlap.

## What this rule does not define

This rule does not duplicate conventions that stay documented in `toolkit-rule.md`: the alias
format (`YYYYMMDD-VNN_nombre`), the project timezone, episodic session-closing steps (updating
`Próximos pasos`/`Descripción`), recovery commands, or the file structure under
`docs/sessions`. The exception is the `docs/MEMORY.md` conditional step, which is part of
session closing but is documented in this rule instead — see "Session closing —
`docs/MEMORY.md`" above. Otherwise, this rule only defines the protocol that decides *when* and
*how* those conventions get applied at the start of a session — see "Convención de nombres y
gestión de sesiones" in `toolkit-rule.md` for the conventions themselves.

## No git dependency

This mechanism does not rely on git or git hooks. The session record is maintained explicitly as
project files, so it survives regardless of version control.
