---
domain: tech
type: tech-ticket
---

# HANK-TECH-036 — Definir y documentar la fuente de datos real (reemplazar sample.csv)

## Objetivo

Identificar y documentar el dataset forrajero/ganadero real que usará el sistema, reemplazando el
`data/sample.csv` genérico de desarrollo.

## Contexto

El dominio real del proyecto (ver `docs/00-primeras_aproximaciones.md`) es análisis de datos
forrajeros/ganaderos. Hoy el sistema corre sobre un `sample.csv` sintético. Las consignas del TP
exigen datos verificados: fuente, volumen, actualización y licencia identificados, y —si son
privados o sensibles— compartir una muestra sanitizada para permitir replicabilidad. En el
anteproyecto la fuente aún está pendiente ("magdalena tira magia").

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna (habilita mejor a HANK-TECH-032, HANK-TECH-037 y HANK-TECH-040).

## Tareas

- [ ] Identificar el/los dataset(s) real(es): tasas de crecimiento de pastura, campañas/lotes,
  precipitaciones, equivalencias animales.
- [ ] Documentar fuente, volumen, frecuencia de actualización y licencia.
- [ ] Definir el procedimiento de sanitización de una muestra para replicabilidad si los datos son
  privados.
- [ ] Dejar la documentación en `docs/` (ej. `docs/datos.md`) y ajustar `CSV_PATH`/`sample.csv` de
  ejemplo si corresponde.

## Criterios de aceptación

- Existe documentación con fuente/volumen/actualización/licencia del dataset real.
- Hay una muestra sanitizada versionable o un plan explícito para obtenerla.

## Fuera de alcance

- Integración multi-tabla y cruces (eso es HANK-TECH-037).
- Cambios en el pipeline de graficado.

## Tickets relacionados

- Deriva de `docs/00-primeras_aproximaciones.md`.
- Relacionado: HANK-TECH-032 (propuesta), HANK-TECH-037 (tablas relacionadas), HANK-TECH-040 (evaluación).
