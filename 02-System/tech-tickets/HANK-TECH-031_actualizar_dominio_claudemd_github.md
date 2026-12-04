---
domain: tech
type: tech-ticket
---

# HANK-TECH-031 — Actualizar la zona de dominio de CLAUDE.md al dominio real y a GitHub

## Objetivo

Reencuadrar la "zona de dominio" de `CLAUDE.md` (las secciones que describen este proyecto en
particular) para que reflejen el dominio forrajero/ganadero real y el usuario rural no técnico,
y que documenten que esta versión se versiona y comparte por GitHub.

## Contexto

`CLAUDE.md` describe hoy un "chatbot sobre un CSV genérico" y declara "Sin git por ahora". El
dominio real del proyecto —según `docs/00-primeras_aproximiaciones.md`— es análisis de datos
forrajeros/ganaderos (soporte animal por lote/campaña, comparación entre campañas, impacto de
sequía, tasas de crecimiento de pastura, clima y demanda animal) para un usuario rural NO
técnico. Además, es el Trabajo Práctico Integrador de IA Agéntica (Maestría en Explotación de
Datos, UBA), cuya entrega final requiere versionar y compartir por GitHub con historia
distribuida.

Solo se toca la "zona de dominio" y las restricciones específicas del proyecto; el routing de
agentes y la infraestructura genérica del toolkit quedan intactos.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Reencuadrar "## Objetivo del proyecto" de "CSV genérico" al dominio forrajero/ganadero y
  el usuario rural no técnico, manteniendo el alcance MVP (un CSV, Streamlit, tools
  predefinidas, matplotlib).
- [ ] Agregar una nota del contexto académico (TP Integrador de IA Agéntica, Maestría en
  Explotación de Datos, UBA) y punteros a `docs/presentaciones/` y
  `docs/00-primeras_aproximaciones.md` como contexto de dominio.
- [ ] En "## Restricciones y decisiones específicas" reemplazar "Sin git por ahora" por que
  esta versión se versiona y comparte por GitHub (repo con historia distribuida, requisito del
  TP).
- [ ] Housekeeping: renombrar `docs/00-primeras_aproximiaciones.md` →
  `docs/00-primeras_aproximaciones.md` (corregir el typo) y actualizar las referencias.
- [ ] NO tocar el routing de agentes ni la infraestructura genérica del toolkit.

## Criterios de aceptación

- `CLAUDE.md` refleja el dominio real (forrajero/ganadero, usuario rural no técnico) y que el
  proyecto se versiona/comparte por GitHub.
- El archivo `docs/00-primeras_aproximaciones.md` existe (sin typo) y no queda referencia al
  nombre viejo.
- Las secciones de routing e infraestructura genérica del toolkit quedan sin cambios.

## Fuera de alcance

- Habilitar git/`GITHUB_ENABLED` y preparar el repo para compartir (eso es HANK-TECH-035).
- Redactar la Propuesta/PRD (eso es HANK-TECH-032).

## Tickets relacionados

- Relacionado: HANK-TECH-032 (Propuesta/PRD), HANK-TECH-034, HANK-TECH-036, HANK-TECH-040.
- Relacionado: HANK-TECH-035 (preparar GitHub).
