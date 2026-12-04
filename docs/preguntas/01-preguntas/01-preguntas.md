---
domain: tech
type: tech-ticket
---

# Preguntas — segunda ronda (usuarios reales del dominio)

### Procedencia

- **Quién las formuló:** productor/asesor real del dominio agropecuario (rol; no se provee
  nombre propio).
- **Fecha de recopilación:** 2026-09-10.
- **Canal:** recopiladas directamente por el usuario del proyecto (relevamiento en
  conversación con la persona del dominio, sin formulario intermedio).
- **Fuente cruda:** [`01-preguntas_fuente.txt`](./01-preguntas_fuente.txt), texto plano tal
  como se recibió, sin normalizar.

### Intención por categoría

- **Comparación entre Lotes:** decidir a qué lote del mismo campo mandar o priorizar hacienda
  (p. ej. el rodeo de ordeñe) según cuál está creciendo mejor ahora.
- **Comparación entre Recursos Forrajeros:** decidir qué recurso forrajero del mismo campo
  conviene aprovechar o destinar en un momento dado (verdeo vs. pastura, alfalfa vs. festuca).
- **Comparación entre Campos:** decidir cómo distribuir hacienda o priorizar recursos entre
  distintos campos de la misma empresa/administración.
- **Sensibilidad Climática y Años Históricos:** entender cómo la lluvia y los años secos o
  fríos afectan el crecimiento, para anticipar el comportamiento del recurso forrajero.
- **Toma de Decisiones de Manejo y Fertilización:** decidir una acción de manejo concreta
  (cerrar un lote, destinar a reserva, dar descanso) según el estado actual de crecimiento.

## Comparación entre Lotes (Dentro del mismo campo)

- **P01** — ¿Qué diferencia de tasa de crecimiento tengo hoy entre el Lote 4 y el Lote 8 de mi campo (Il Garda)?
- **P02** — ¿Cuál es el lote con mayor crecimiento activo este mes con pastura base alfalfa para mandar el rodeo de ordeñe en Banchero?
- **P03** — Comparame la producción histórica del Lote 3c contra el Lote 4b durante la primavera en La Armonia.
- **P04** — ¿Qué lote con campo natural respondió mejor a las últimas lluvias del mes en La Familia?
- **P05** — Decime cuáles son los 3 lotes con menor tasa de crecimiento en lo que va del mes para Barbados.

## Comparación entre Recursos Forrajeros (Mismo campo)

- **P06** — ¿Qué rinde más en este momento: los verdeos de invierno o las pasturas consociadas en La Familia?
- **P07** — ¿Cómo viene la tasa de crecimiento de la alfalfa comparada con la festuca este mes?
- **P08** — Históricamente, ¿cuál recurso me da más raciones entre enero y marzo en Bunge?
- **P09** — En años secos, ¿qué recurso forrajero mantuvo mejor la producción de materia seca en Carro Quemado?
- **P10** — ¿Cuál es la brecha de crecimiento entre el campo natural y las pasturas implantadas hoy en Casco?

## Comparación entre Campos (Misma empresa / administración)

- **P11** — ¿Cuál de mis campos tiene hoy la mayor disponibilidad de raciones totales?
- **P12** — Comparame la tasa de crecimiento promedio de Bunge contra Don Julio este mes.
- **P13** — ¿En cuál de los dos campos impactó más la falta de lluvias del último trimestre (La cabrera o La escondida?
- **P14** — ¿Qué campo tiene el mejor promedio histórico de crecimiento de verdeos para el mes de octubre?
- **P15** — ¿Cómo varió la producción de raciones por hectárea entre La Paz y La Loma en los últimos 3 años?

## Sensibilidad Climática y Años Históricos

- **P16** — ¿Cómo se compara el crecimiento de este mes con el mismo mes de un año seco como el 2022/2023 para el grupo de campos?
- **P17** — En un año con más de 800 mm acumulados, ¿cuál fue la tasa máxima que alcanzaron las alfalfas?
- **P18** — ¿A partir de cuántos milímetros de lluvia en el mes empiezo a ver un salto en la tasa de crecimiento del Lote 14agropiro de Mis Hijos?
- **P19** — Comparame la producción del Lote 20b en este verano contra el verano del año pasado en Mis Hijos.
- **P20** — ¿Qué campo respondió mejor a la salida del invierno en los años fríos?

## Toma de Decisiones de Manejo y Fertilización

- **P21** — Si cierro el Lote 8a durante 20 días desde hoy, ¿cuántas raciones estimadas voy a acumular según el histórico de este mes en Mis Hijos?
- **P22** — ¿Cuál es el recurso forrajero de Los Amigos que más rápido recupera la tasa de crecimiento después de una lluvia?
- **P23** — ¿Qué pradera me conviene destinar a reserva (fardo/silaje) según las tasas de crecimiento de esta primavera?
- **P24** — ¿Qué lotes de campo natural están creciendo por debajo del promedio del campo Las gaviotas y necesitan descanso?

### Cobertura contra `data/tapalqueii.csv`

- **Columnas reales del dataset:** `Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día,
  Superficie ha`.
- **Campos ficticios:** los 16 nombres de campo mencionados en las preguntas (Il Garda,
  Banchero, La Armonia, La Familia, Barbados, Bunge, Carro Quemado, Casco, Don Julio, La
  cabrera, La escondida, La Paz, La Loma, Mis Hijos, Los Amigos, Las gaviotas) **no existen**
  como valores reales en la columna `Campo` del dataset — son nombres ficticios/anonimizados
  aportados por el productor.
- **Lotes y recursos:** sí son del mismo tipo que los valores reales de `Lote` y `Recurso` en
  el dataset (aunque los identificadores concretos usados en las preguntas puedan no
  coincidir con los del CSV).
- **Lluvia/precipitación:** el CSV no tiene columna de lluvia o precipitación, por lo que las
  preguntas que piden milímetros acumulados (P17, P18) no se pueden responder con este
  dataset tal cual.
- Ver la variante normalizada al dataset (mapeo de campos ficticios a campos reales, lotes y
  fechas de referencia resueltas) en
  [`01-preguntas_normalizadas.md`](./01-preguntas_normalizadas.md) (HANK-TECH-082).
