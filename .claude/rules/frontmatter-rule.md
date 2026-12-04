---
domain: rules
type: rule
---

# Frontmatter classification convention

Every managed Markdown document in this project carries a small YAML frontmatter block that
**classifies** it by area and kind, so documents are uniformly filterable and parseable by
tooling. This rule defines the convention and where it applies.

## Fields

| Field | Required | Values (controlled vocabulary) | Meaning |
|---|---|---|---|
| `domain` | yes | `agents` \| `rules` \| `skills` \| `stories` \| `tech` \| `sessions` | Functional area the doc belongs to. |
| `type` | yes | `agent` \| `rule` \| `skill` \| `story` \| `tech-ticket` \| `decision` \| `session` \| `work-session` | Kind of document. |
| `status` | no | ticket vocab: `done` \| `ready` \| `not_ready` \| `blocked` \| `pending` \| `cancelled` | Lifecycle state, **only where it applies**. Omit otherwise. |
| `owner` | no | free text (role/agent) | Responsible role/agent. Optional. |

Rules of thumb:

- `domain` and `type` are always present.
- `status` is **not** duplicated for tickets: the ticket registry (`02-System/tickets.json`) remains the
  source of truth for ticket status. Use `status` in frontmatter only for docs whose lifecycle
  is not tracked elsewhere.
- Sessions keep their existing `estado` (activa/cerrada) field; the classification `status` is
  omitted there to avoid two competing state axes.

## Placement

- **Docs that already have frontmatter** (agents, sessions): add the classification fields to
  the **existing** block, after the functional keys, without reordering or removing them
  (agents keep `name`/`description`/`model`/`tools`/`maxTurns`; sessions keep
  `alias`/`session_id`/`fecha_inicio`/`fecha_fin`/`estado`/`descripcion`).
- **Docs without frontmatter** (rules, stories, tech-tickets): prepend a new `---` block before
  the first heading.

## Where it applies

- Agents: `.claude/agents/*.md` → `domain: agents`, `type: agent`.
- Rules: `.claude/rules/*.md` → `domain: rules`, `type: rule`.
- Skills (if any): `.claude/skills/**` → `domain: skills`, `type: skill`.
- User stories: `01-Stories/*` (incl. `_TEMPLATE.md`) → `domain: stories`, `type: story`.
- Tech tickets: `02-System/tech-tickets/*` (incl. `_TEMPLATE.md`) → `domain: tech`,
  `type: tech-ticket`.
- Decisions (ADR): `02-System/decisions/*` (incl. `_TEMPLATE.md`) → `domain: tech`,
  `type: decision`. As with tickets, `status` is **not** duplicated in frontmatter — the
  decisions registry (`02-System/decisions.json`) is the source of truth for a decision's
  lifecycle state.
- Sessions: `docs/sessions/*` → `domain: sessions`, `type: session`.
- Planned sessions: `03-Sesiones/sesiones/*` (incl. `_TEMPLATE.md`) → `domain: sessions`,
  `type: work-session`. `estado` is kept; `status` is omitted.

## Compatibility

- The classification keys are metadata: the Claude Code agent loader ignores unknown frontmatter
  keys, so agents keep loading normally.
- `init.py` substitutes placeholders as plain text and does not parse YAML; the frontmatter is
  preserved. Do **not** put scaffolding placeholder tokens (the double-curly-brace form listed
  in `VARIABLES.md`) in a value that must survive as a literal, or they will be substituted or
  flagged as unresolved.
- Root reports (`SANITY.md`, `README.md`, `CHANGELOG.md`) are out of scope for this convention.
