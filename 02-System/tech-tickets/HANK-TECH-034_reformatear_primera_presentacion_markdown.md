---
domain: tech
type: tech-ticket
---

# HANK-TECH-034 — Reformatear `01-primera_presentación.md` a markdown pleno SIN cambiar palabras

## Objetivo

Dar formato markdown pleno a `docs/presentaciones/01-primera_presentación.md` sin alterar
ni una palabra del texto, solo agregando marcas de formato.

## Contexto

La primera presentación (que contiene las 6 preguntas objetivo del TP) está en texto plano.
Se quiere mejorar su legibilidad con markdown preservando el texto exacto, ya que es insumo
directo de la Propuesta (HANK-TECH-032).

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Aplicar headings `#`/`##` según la estructura del documento.
- [ ] Convertir enumeraciones en listas markdown.
- [ ] Representar las fechas relevantes como tabla markdown (si aplica).
- [ ] No alterar ni una palabra del texto: solo agregar marcas de formato.

## Criterios de aceptación

- El diff solo agrega marcas markdown; el texto plano subyacente es idéntico al original
  (verificable comparando el texto sin marcas de formato).
- El documento renderiza correctamente como markdown.

## Fuera de alcance

- Reescribir, resumir o corregir el contenido de la presentación.

## Tickets relacionados

- Relacionado: HANK-TECH-033 (mismo trabajo sobre las consignas), HANK-TECH-032 (Propuesta/PRD).
