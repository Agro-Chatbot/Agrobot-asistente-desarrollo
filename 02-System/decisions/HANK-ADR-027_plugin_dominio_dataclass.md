---
domain: tech
type: decision
---

# HANK-ADR-027 — Mecanismo de plugin de dominio en el template: dataclass `Domain` + `load_domain()` por nombre o dotted path

## Estado

`Aceptada`

(El estado vive en `02-System/decisions.json`; acá se refleja para lectura.)

## Fecha

2026-09-14

## Contexto

El conocimiento forrajero está en tres lugares del core: el system prompt, la tool `soporte_animal`
(columnas literales `Lote`, `Kg MS ha/día`, `Superficie ha`) y `enrich_temporal` (columna `Fecha`,
estaciones del hemisferio sur). Un template reusable necesita que el core no conozca ninguna columna
literal y que un dominio nuevo sea un módulo.

## Opciones consideradas

### Opción A — Dataclass Python `Domain` cargada por `CHATBOT_DOMAIN`

- Pros: las tools de dominio son funciones Python con validación (HANK-ADR-002) — se expresan naturalmente;
  un dominio = un módulo; builtin (`generic`, `forrajero`) o `pkg.mod:ATTR` sin reinstalar.
- Contras: el contrato de `Domain` es API pública del template.

### Opción B — Entry points de setuptools

- Pros: descubrimiento automático.
- Contras: exige reinstalar el paquete por cada dominio.

### Opción C — YAML/JSON declarativo

- Pros: sin código.
- Contras: las tools con validación no se expresan en YAML.

## Decisión

Opción A. `Domain(name, description, icon, date_column, enrich, tools, prompt_extra, example_questions,
audit_context)`; `load_domain(spec=None)` resuelve `None → config.CHATBOT_DOMAIN`, builtin por
`importlib`, o `pkg.mod:ATTR`. `charts` expone `apply_filters`, `require_column`, `require_numeric`,
`new_figure` como API estable para tools de dominio; `build_tools(domain)` = tools base (con
`date_column` inyectado) ∪ `domain.tools`. `date_column=None` → `ChartError` explícito si se piden
filtros por fecha.

## Consecuencias

- Positivas: el core no conoce columnas literales; `generic` funciona con cualquier CSV.
- Deuda / costo asumido: cambio de firma de `tool_schemas(tools)` / `run_tool(tools, ...)`.
- Habilita: `audit_context` como fuente de `evaluacion/DOMINIO.md` (HANK-ADR-030).

## Relacionadas

- Relacionada con: HANK-ADR-002, HANK-ADR-006, HANK-ADR-007, HANK-ADR-010, HANK-ADR-026; HANK-TECH-134, HANK-TECH-135, HANK-TECH-140.
