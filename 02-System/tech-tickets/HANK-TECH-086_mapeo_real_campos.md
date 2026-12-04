---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-082
---

# HANK-TECH-086 — Mapeo real de los campos nombrados en las preguntas

## Objetivo

Reemplazar el mapeo de campos deducido en HANK-TECH-082 por la correspondencia verdadera, si es que
existe, y re-correr la variante normalizada sobre esa base.

## Contexto

Las 24 preguntas de la ronda 2 nombran 16 establecimientos (Il Garda, Bunge, Mis Hijos, La
Familia, Barbados, Don Julio, La Armonia…) que no existen en `data/tapalqueii.csv`. HANK-TECH-082
resuelve el bloqueo con un mapeo **deducido**: ancla cada campo ficticio al campo real que
contiene los lotes mencionados, y elige por criterio de volumen los que no traen lote.

Ese mapeo permite correr la ronda hoy, pero es una construcción nuestra: no sabemos si "Bunge"
es efectivamente Montenegro o si son establecimientos sin relación. Si el usuario puede aportar
la correspondencia real —o confirmar que no la hay porque las preguntas se formularon sobre
otro CREA— la variante normalizada gana sentido agronómico y el veredicto se vuelve
interpretable en términos del negocio y no solo del toolset.

**Bloqueado por insumo externo**, igual que estaba HANK-TECH-054: depende de que el usuario o el
asesor que formuló las preguntas provea el mapeo.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- HANK-TECH-082 (el mapeo deducido y la variante normalizada que este ticket reemplaza).
- **Bloqueado**: requiere que el usuario aporte la correspondencia real entre los campos
  nombrados y los del dataset (o confirme que no existe).

## Tareas

- [ ] Recibir y registrar el mapeo real, con su procedencia.
- [ ] Actualizar `01-preguntas_normalizadas.md`: nueva tabla de mapeo, marcando explícitamente
      qué cambió respecto del mapeo deducido y qué campos siguen sin correspondencia.
- [ ] Re-correr la variante normalizada de las preguntas afectadas (solo esas) y re-ensamblar
      `01-respuestas.md`.
- [ ] Revisar si el veredicto de HANK-TECH-084 cambia para alguna pregunta y anotarlo, sin reescribir
      el veredicto original (es un registro de una corrida fechada).
- [ ] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- La tabla de mapeo del doc normalizado refleja la correspondencia real y declara su origen.
- Las preguntas cuyo campo cambió fueron re-corridas y sus fragmentos actualizados.
- Queda escrito qué conclusiones del veredicto original se sostienen y cuáles no.

## Fuera de alcance

- Cambiar el dataset o incorporar datos de otros establecimientos.
- Rehacer la variante literal (no depende del mapeo).

## Tickets relacionados

- Depende de: HANK-TECH-082. Supersede su mapeo deducido.
- Relacionado: HANK-TECH-084.
