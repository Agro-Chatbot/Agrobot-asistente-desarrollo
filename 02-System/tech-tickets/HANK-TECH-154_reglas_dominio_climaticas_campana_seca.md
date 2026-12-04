---
domain: tech
type: tech-ticket
discovered_from: auditoria:20260914-185756
---

# HANK-TECH-154 — Reglas de dominio climáticas: campaña seca/fría, salida del invierno, evento de lluvia y proxy sin dato pluviométrico

## Objetivo

Definir y documentar (ADR + guía de dominio del system prompt) los criterios que el agente
necesita para responder preguntas de clima de forma verificable: qué campaña se considera
"seca" o "fría", qué meses son "salida del invierno", qué constituye un evento de lluvia y su
ventana de respuesta, y cuál es el proxy declarado cuando no hay dato pluviométrico.

## Contexto

El caso de uso "impacto de sequía/clima" es uno de los cinco principales (`CLAUDE.md`).
HANK-TECH-120 cubre conseguir datos de lluvia/temperatura; aun con esos datos, la auditoría de
completitud (corrida `20260914-185756`) señala que faltan las **reglas** para usarlos:

- `definicion-anio-seco` (M011, M013, M038) y `umbral-anio-seco` (M012): sin regla, elegir
  2022 como año seco es arbitrario y no se explica; falta el criterio (lluvia < X% de la
  media, o, sin lluvia, la campaña de menor crecimiento anual como proxy declarado) y el
  umbral de caída (%) que califica como impacto.
- `umbral-anio-frio` (M060) y `definicion-salida-invierno` (M059): "año frío" sin umbral;
  "salida del invierno" mapeada a `Estacion=Primavera` (sep–nov) cuando el uso agronómico es
  ago–sep (hemisferio sur, HANK-ADR-007).
- `umbral-lluvia-salto-crecimiento` (M055) y `definicion-recuperacion-post-lluvia` (M064):
  falta umbral de lluvia efectiva, rezago típico y métrica de velocidad de recuperación.
- `proxy-sequia-sin-lluvia` (M046) y `respuesta-a-lluvia-sin-dato` (M028): sin lluvia, el
  impacto climático solo puede estimarse como caída relativa de crecimiento respecto del mismo
  período en otras campañas (o quincena vs. quincena anterior), siempre declarado como proxy
  sin atribución causal.

Evidencia: `docs/preguntas/auditoria/FALTANTES.md` y
`docs/preguntas/modelo/_fragmentos/20260914-185756/M###.json` de los ids listados.

Estas definiciones son decisiones de dominio (`decisiones-rule.md`): corresponde registrarlas
como ADR antes de que el ticket pase a `ready`, y validarlas con el usuario (productor /
referente agronómico) porque el sistema no puede inventarlas.

## Decisión resuelta (refinamiento 2026-09-15)

> **Precedencia:** esta sección tiene prioridad sobre `## Objetivo`, `## Tareas`,
> `## Criterios de aceptación` y `## Fuera de alcance` de abajo, que reflejan el estado del ticket
> antes del refinamiento. Ante contradicción, vale lo de acá.

- **Decisión: este ticket queda `cancelled`** por **HANK-ADR-033** (decisión del usuario: sin datos
  climáticos y **sin proxy**). Sin lluvia ni temperatura no hay umbral de "año seco/frío", ni de
  evento de lluvia, ni de recuperación post-lluvia: esos criterios quedan **no determinables** y así
  se registra en el ADR.
- Lo único con contenido vigente —**"salida del invierno" = 1-ago a 30-sep**— se mueve a
  **HANK-TECH-148**. El comportamiento ante preguntas climáticas es **HANK-TECH-150**.
- El archivo se conserva para trazabilidad de las 10 preguntas que lo respaldaban.

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Decisión de dominio pendiente (ADR) — requiere refinamiento del planner con el usuario.
- Relacionado (no bloqueante): HANK-TECH-120 (datos de clima), HANK-TECH-150 (abstenerse de tool sin
  variable climática), HANK-TECH-157 (desvío contra la base estacional, si se adopta como métrica).

## Tareas

- [ ] Relevar con el usuario los criterios: campaña seca/fría (umbral absoluto o relativo al
  histórico; qué campañas del dataset califican, p. ej. 2022–2023 en la región pampeana),
  "salida del invierno" (ago–sep), evento de lluvia (mm efectivos) y ventana/rezago de
  respuesta, métrica de recuperación.
- [ ] Registrar la ADR (`02-System/decisions/`) con las opciones consideradas.
- [ ] Incorporar las reglas a la guía de dominio del system prompt (o a un mapeo de dominio
  cargado desde configuración), incluyendo la regla de proxy sin lluvia y la salvedad de no
  atribución causal.
- [ ] Verificación manual contra M011, M012, M046, M059.

## Criterios de aceptación

- Existe una ADR aceptada con los criterios (o con la decisión explícita de "no
  determinable", en cuyo caso el agente debe declararlo así).
- Ante "¿cuánto cayó el crecimiento en los años secos?", la explicación nombra el criterio
  usado para elegir las campañas y el período de referencia.
- Ante "salida del invierno", la tool call acota a ago–sep y la explicación lo dice.

## Fuera de alcance

- Incorporar columnas de clima (HANK-TECH-120).
- Cálculo de anomalía estacional como tool (HANK-TECH-157).

## Tickets relacionados

- Descubierto en: auditoría `20260914-185756` (HANK-TECH-132).
- Relacionado: HANK-TECH-120, HANK-TECH-150, HANK-TECH-157, HANK-ADR-006, HANK-ADR-007.
