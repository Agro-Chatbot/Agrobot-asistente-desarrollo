---
domain: tech
type: tech-ticket
---

# HANK-TECH-066 — Skill `/eda`: orquestación de perfilado + informe

## Objetivo

Crear `~/.claude/commands/eda.md`: la skill que corre el perfilador sobre un dataset, lee el JSON
resultante y redacta un informe de EDA en Markdown con hallazgos priorizados.

## Contexto

La mitad interpretativa del EDA híbrido (HANK-ADR-014). El perfilador (HANK-TECH-065) produce números; la
skill define qué se hace con ellos: qué secciones tiene el informe, qué se afirma y qué no, y qué
se devuelve en terminal.

Sigue el formato de las skills existentes del toolkit (`~/.claude/commands/mapa.md`,
`project-status.md`): un documento que describe el procedimiento, el comando a ejecutar, el
formato de salida y las reglas de render. Es genérica — el dataset llega por argumento, no está
cableado.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-065 (la skill invoca `eda_profile.py`; sin el perfilador no hay qué leer).

## Tareas

- [ ] Escribir `~/.claude/commands/eda.md` con las secciones del formato del toolkit:
      título, descripción de una línea, `## Instructions`, `## Usage`, `ARGUMENTS: $ARGUMENTS`.
- [ ] Firma: `/eda <ruta-dataset> [--out <dir>]`. Sin argumento, la skill explica el uso y lista
      los datasets que encuentre en `data/` del proyecto actual, sin correr nada.
- [ ] Procedimiento que define la skill:
  1. Correr `python3 ~/.claude/scripts/eda_profile.py <ruta> --out <dir>`.
  2. Leer el JSON producido — nunca el dataset entero.
  3. Cortes adicionales con pandas vía Bash, solo para confirmar o descartar lo que el JSON
     insinúe (no para recalcular lo que ya está medido).
  4. Escribir `<dir>/eda_<slug>.md`.
  5. Devolver en terminal el resumen y los 3-5 hallazgos principales, no el informe completo.
- [ ] Esqueleto fijo del informe: Ficha del dataset · Calidad de datos · Cardinalidad y jerarquía ·
      Cobertura temporal · Consistencia interna · Distribuciones y outliers · Hallazgos ·
      Implicancias para quien consume los datos.
- [ ] Reglas de render, explícitas en la skill:
  - los números salen del JSON, no se recalculan a ojo ni se redondean a conveniencia;
  - cada hallazgo se clasifica: **invalida** un análisis, lo **matiza**, o es **anecdótico**;
  - separar lo medido de lo interpretado — la interpretación va marcada como tal;
  - `--out` por defecto `docs/eda/` del proyecto actual;
  - nunca sobrescribir un informe existente sin avisar antes.
- [ ] Referenciar el agente `data-analyst` (HANK-TECH-067) como ejecutor natural de la skill cuando el
      análisis se delega.

## Criterios de aceptación

- `/eda data/sample.csv` produce un informe legible con las ocho secciones.
- `/eda` sin argumento explica el uso y no corre el perfilador.
- Todas las rutas referenciadas en la skill existen (lo verifica `/sanity-check`).
- Auditoría manual: cada número del informe generado es rastreable a un campo del JSON.

## Validación esperada

```bash
/eda data/sample.csv --out /tmp/eda_skill
cat /tmp/eda_skill/eda_sample.md
```

## Fuera de alcance

- Implementar el perfilador (HANK-TECH-065).
- Crear el agente (HANK-TECH-067).
- El EDA del dataset real (HANK-TECH-068).

## Tickets relacionados

- Depende de: HANK-TECH-065. Bloquea: HANK-TECH-068. Relacionado: HANK-TECH-067.
- Decisiones: HANK-ADR-014.
