---
domain: tech
type: tech-ticket
---

# HANK-TECH-081 — Estructurar `01-preguntas.md` como markdown parseable

## Objetivo

Convertir el archivo de preguntas de la segunda ronda —hoy texto plano— en un markdown con
estructura, IDs estables y procedencia, para que pueda leerlo tanto una persona como un script.

## Contexto

El usuario recopiló 24 preguntas reales formuladas por un productor/asesor del dominio y las
dejó en `docs/preguntas/01-preguntas/01-preguntas.md`. El archivo es texto plano: el título y
las 5 categorías son líneas sueltas sin `#`, las preguntas están entre comillas (algunas
tipográficas `‘ '`) y no hay identificadores. Ningún script puede consumirlo así.

Este es exactamente el insumo que **HANK-TECH-054** esperaba (`blocked` — "requiere que el usuario
recopile preguntas reales"). Su criterio de aceptación pedía registrar las preguntas "con su
origen (quién/rol) y, si es posible, la intención detrás de cada una": la procedencia se
completa acá, y con eso HANK-TECH-054 se puede cerrar.

Los IDs estables `P01…P24` son la clave del resto de la ronda: los usan la variante
normalizada (HANK-TECH-082), los fragmentos de corrida (HANK-TECH-083) y el
veredicto del jurado (HANK-TECH-085) para cruzar las cuatro vistas de una misma pregunta.

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- Ninguna.

## Tareas

- [ ] Preservar el archivo crudo como `docs/preguntas/01-preguntas/01-preguntas_fuente.txt`
      (evidencia de cómo llegó el insumo, sin retoques).
- [ ] Reescribir `docs/preguntas/01-preguntas/01-preguntas.md` con:
      - `#` de título y `##` por cada una de las 5 categorías, en el orden original;
      - una entrada por pregunta con ID estable `P01`…`P24` (numeración global y contigua,
        no reiniciada por categoría), en el formato `- **P07** — <texto de la pregunta>`;
      - el texto sin comillas envolventes y con las comillas tipográficas normalizadas
        (`‘Bunge'` → `Bunge`).
- [ ] Agregar un encabezado de **procedencia**: quién las formuló (productor/asesor real del
      dominio), fecha de recopilación (2026-09-10) y canal, más una línea de **intención**
      por categoría (qué decisión de manejo busca resolver ese grupo).
- [ ] Agregar la nota de cobertura que surge del cruce contra `data/tapalqueii.csv`: los 16
      nombres de campo mencionados no existen en el dataset, los lotes y recursos sí, y no hay
      columna de lluvia. Enlazar a `01-preguntas_normalizadas.md` (HANK-TECH-082).
- [ ] Cerrar HANK-TECH-054 **solo en el registro**: `python3 scripts/update_ticket_status.py
      HANK-TECH-054 done`. No editar el cuerpo de `HANK-TECH-054_*.md` — HANK-TECH-087 lo edita en la misma
      ola y se pisarían; el puntero al archivo que lo satisface lo agrega HANK-TECH-087.
- [ ] Entrada en `CHANGELOG.md` bajo `## [Sin publicar]`.

## Criterios de aceptación

- `docs/preguntas/01-preguntas/01-preguntas.md` tiene exactamente 24 preguntas con IDs
  `P01`…`P24`, únicos y contiguos, agrupadas en las 5 categorías originales.
- El archivo crudo original queda versionado como `01-preguntas_fuente.txt` sin cambios.
- No queda ninguna comilla tipográfica ni comilla envolvente en el texto de las preguntas.
- El encabezado declara origen (rol de quién las formuló), fecha e intención por categoría.
- HANK-TECH-054 figura como `done` en `02-System/tickets.json`.

## Validación esperada

```bash
grep -c '^- \*\*P' docs/preguntas/01-preguntas/01-preguntas.md   # 24
grep -o 'P[0-9][0-9]' docs/preguntas/01-preguntas/01-preguntas.md | sort -u | wc -l   # 24
grep -c '^## ' docs/preguntas/01-preguntas/01-preguntas.md       # 5
python3 -c "import json;d=json.load(open('02-System/tickets.json'));print([t['status'] for t in d['tickets'] if t['ticket_id']=='HANK-TECH-054'])"
```

## Fuera de alcance

- Reescribir las preguntas para que apunten a entidades del dataset (eso es HANK-TECH-082).
- Declarar qué respuesta sería correcta para cada una (se pre-registra en HANK-TECH-084).
- Correrlas contra la API (HANK-TECH-083/HANK-TECH-084).
- Actualizar las referencias viejas a `docs/preguntas_*.md` en el resto del repo (HANK-TECH-087).

## Tickets relacionados

- Cierra: HANK-TECH-054.
- Bloquea: HANK-TECH-082, HANK-TECH-083.
- Relacionado: HANK-TECH-049 (v1 de preguntas curadas), HANK-TECH-055 (v2 a partir de las reales).
