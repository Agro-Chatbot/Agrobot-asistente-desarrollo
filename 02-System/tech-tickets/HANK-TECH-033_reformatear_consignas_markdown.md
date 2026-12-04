---
domain: tech
type: tech-ticket
---

# HANK-TECH-033 — Reformatear `00-consignas_del_trabajo.md` a markdown pleno SIN cambiar palabras

## Objetivo

Dar formato markdown pleno a `docs/presentaciones/00-consignas_del_trabajo.md` sin alterar
ni una palabra del texto, solo agregando marcas de formato.

## Contexto

El documento de consignas del TP está en texto plano poco estructurado. Se quiere mejorar su
legibilidad con markdown (headings, listas, tabla de fechas) preservando el texto exacto, ya
que es material de referencia de la cátedra.

## Prioridad

`P3 — Mejora futura`

## Dependencias

- Ninguna.

## Tareas

- [ ] Aplicar headings `#`/`##` según la estructura del documento.
- [ ] Convertir enumeraciones en listas markdown.
- [ ] Representar las fechas relevantes como tabla markdown.
- [ ] No alterar ni una palabra del texto: solo agregar marcas de formato.

## Criterios de aceptación

- El diff solo agrega marcas markdown; el texto plano subyacente es idéntico al original
  (verificable comparando el texto sin marcas de formato).
- El documento renderiza correctamente como markdown.

## Fuera de alcance

- Reescribir, resumir o corregir el contenido de las consignas.

## Tickets relacionados

- Relacionado: HANK-TECH-034 (mismo trabajo sobre la primera presentación).
