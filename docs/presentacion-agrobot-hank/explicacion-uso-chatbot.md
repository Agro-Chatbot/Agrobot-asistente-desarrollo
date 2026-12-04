---
domain: tech
type: doc
---

# Cómo se usa y cómo funciona AgroBot-Hank — guion de 1 hora

> Material de **S-96** (sesión `20261120-V03_explicar_uso_chatbot_hank`). Es la exposición
> centrada en **usar** el chatbot y entender **por qué responde lo que responde**. La parte de
> *cómo se construyó* (asistente vs solución, tickets, costos) está en
> `construccion-agrobot-hank.md` (S-40) y no se repite acá: si hay tiempo o preguntas, se
> remite a ese documento.

## Mensaje central (si el público se lleva una sola idea)

**Le preguntás a tus datos como le preguntarías a un técnico, y te contesta con un gráfico y
dos o tres frases. El modelo no inventa números: elige una herramienta de gráfico fija, la
herramienta calcula sobre el CSV y recién después el modelo explica lo que salió.**

## Agenda (60')

| # | Bloque | Min | Acumulado |
|---|---|---|---|
| 1 | El problema y la idea | 5 | 5 |
| 2 | Demo en vivo: cómo se usa | 15 | 20 |
| 3 | Qué pasa por dentro (el recorrido de una pregunta) | 15 | 35 |
| 4 | Cómo se mide si responde bien | 10 | 45 |
| 5 | Límites, qué no hace y qué sigue | 8 | 53 |
| 6 | Preguntas | 7 | 60 |

Si el tiempo se acorta: recortar el bloque 4 a la tabla de resultados (5') y el bloque 3 a la
idea de "tools fijas" + el reintento (8').

---

## 1. El problema y la idea (5')

**Decir:**
- El productor tiene los datos (tasas de crecimiento por lote, campaña, recurso) pero leerlos
  requiere un técnico o manejo de planillas.
- La idea no es un tablero con botones: es escribir la pregunta con palabras del campo.
- Ejemplos de la propuesta: *"¿Cuántas vacas puede sostener el lote 3 durante agosto?"*,
  *"¿Cómo creció el pasto en 2023 comparado con 2022?"*.

**Por qué un modelo de lenguaje y no software común:** un sistema de menús exige saber qué
columna, qué filtro, qué agregación. El modelo traduce la intención (aunque sea imprecisa o
coloquial) a esa consulta concreta. Eso es lo único que hace el modelo; el cálculo no.

**Transición:** "Veámoslo funcionando antes de explicar cómo."

---

## 2. Demo en vivo (15')

### Antes de empezar (checklist, 10 min antes)

- [ ] Desde la carpeta de la versión publicada `AgroBot-Hank_solution` (la estable, al día con
      `git pull`): `.venv` activo, `.env` con `ANTHROPIC_API_KEY`.
- [ ] **Datos:** en `data/` tienen que estar el CSV de tasas que se quiera mostrar (`CSV_PATH`)
      y `Campo_precipitaciones_2018-2026.csv`. Ninguno de los dos reales viaja en el repo (solo
      `sample.csv`, sintético 2021–2024). Sin el de precipitaciones la app arranca igual
      (avisa por consola) pero **la pregunta de lluvia de la demo hay que saltearla**: el prompt
      asume que la lluvia existe. El prompt también asume tasas 2019–2026: con `sample.csv` las
      preguntas relativas ("este año") quedan raras.
- [ ] Mirar la línea de la pantalla con el dataset cargado (archivo, filas) y ajustar los números
      del punto 1 de abajo a lo que diga.
- [ ] `streamlit run app.py` levantado y una pregunta de calentamiento ya hecha (la primera
      llamada tarda más).
- [ ] Captura de pantalla de cada pregunta de abajo, por si falla la red o la API (plan B).
- [ ] Ventana con `data/sample.csv` abierto en una planilla, para mostrar "los datos crudos".

### Qué mostrar (en este orden)

1. **La pantalla vacía.** Título, línea con el dataset cargado (archivo, filas, columnas) y el
   desplegable de ejemplos. Con `sample.csv`: *504 registros sintéticos 2021–2024, 3 campos,
   12 lotes, 7 tipos de recurso* (campo natural, festuca, alfalfa, verdeos, etc.), mismo
   esquema que uno real. Con los datos reales: leer filas y fechas de la pantalla, y mencionar
   que además hay lluvia por campo 2018–2026.
2. **Pregunta simple** (de los ejemplos):
   *"¿Cuál es la tasa de crecimiento promedio por tipo de recurso forrajero?"*
   → gráfico de barras + explicación. Señalar: el texto habla de **lo que muestra el gráfico**,
   no de conocimiento general.
3. **Pregunta con vocabulario del campo y filtro:**
   *"¿Cómo evolucionó el campo natural en Campo Norte a lo largo del tiempo?"*
   → línea filtrada. Señalar: no hubo que decir qué columna ni qué filtro.
4. **Pregunta de dominio (carga animal):**
   *"¿Cuántos animales puede soportar cada lote de Campo Sur con 8 kg de MS por día?"*
   → herramienta `soporte_animal`. Señalar: es una **estimación de capacidad potencial
   máxima** (lo dice la respuesta), con la fórmula fija del sistema, no inventada por el modelo.
5. **Lluvia** (solo si está el CSV de precipitaciones):
   *"¿Cuánto llovió por año en cada campo?"*
   → barras con los mm sumados. Si después se pregunta *"¿creció menos el pasto porque llovió
   poco?"*, ofrece dos gráficos separados y **no afirma causalidad**: es una regla explícita.
6. **Pregunta que no puede responder:**
   *"¿Cuántas heladas hubo en 2023?"*
   → responde solo texto, sin gráfico: no hay datos de temperatura. Decir: *esto es a
   propósito; preferimos "no lo tengo" antes que un gráfico sustituto que parezca válido.*
7. **El historial:** volver arriba y mostrar que la conversación queda en pantalla.

**Mensaje del bloque:** se usa como un chat; cada respuesta = gráfico + 2–4 frases; cuando no
hay datos, lo dice.

---

## 3. Qué pasa por dentro (15')

Mostrar el diagrama `docs/diagrams/product_flow.svg` (o el de `flujo_producto.md`) y
recorrerlo con la pregunta 2 de la demo.

### El recorrido de una pregunta, en 5 pasos

1. **Al abrir la app** se carga el CSV y se arma un **resumen de los datos** (qué columnas hay,
   rangos de fechas, valores posibles de cada categoría). Ese resumen va siempre al modelo:
   así sabe qué existe y no inventa columnas.
2. **Primera llamada al modelo (Claude):** recibe la pregunta + el resumen + las reglas (el
   *system prompt*) + el menú de **6 herramientas**: barras, líneas, dispersión, histograma,
   torta y soporte animal. Elige **una** y sus parámetros (columnas, agregación, filtros,
   fechas).
3. **La herramienta calcula** con pandas y dibuja con matplotlib. Antes de calcular **valida**:
   si la columna no existe, el valor del filtro no está o el resultado queda vacío, devuelve
   un error legible.
4. **Reintento:** ese error vuelve al modelo, que corrige los parámetros **una vez**. Si
   vuelve a fallar, el usuario ve un mensaje pidiendo reformular.
5. **Segunda llamada al modelo:** con el resumen numérico de lo graficado, redacta la
   explicación de 2–4 frases. La app muestra gráfico + texto y lo guarda en el historial.

### Las tres ideas a remarcar

- **El modelo elige; no calcula ni ejecuta código.** Los números salen de herramientas fijas y
  probadas (decisión ADR-002: tools predefinidas en lugar de generar código). Más predecible y
  más seguro.
- **El conocimiento del dominio está escrito en las reglas.** El system prompt está armado por
  secciones: fechas y estaciones (hemisferio sur), cómo interpretar nombres coloquiales de
  recursos, filtros, carga animal, equivalencias EV por categoría, y cómo tratar la lluvia
  (sumar mm, 2026 es año parcial, no atribuir causalidad, sin temperatura). Cuando una respuesta salía mal, en general se corrigió **ahí**.
- **Responder sin gráfico es válido** (ADR-037): si falta el dato o la pregunta es ambigua, el
  modelo puede aclarar o abstenerse.

### Componentes (una diapositiva, sin entrar en código)

```
app.py              pantalla de chat (Streamlit)
src/chatbot/
  data.py           carga los CSV (tasas y lluvia) y arma el resumen de datos
  prompt/           las reglas, por secciones (dominio ganadero, fechas, filtros, clima…)
  charts/           las 6 herramientas + validaciones
  agent.py          el director: pregunta → herramienta → gráfico → explicación
  llm.py, config.py conexión con Claude y configuración (.env)
```

---

## 4. Cómo se mide si responde bien (10')

**Decir:**
- Hay una batería fija de **preguntas modelo** (de usuario real, en versión literal y
  normalizada) con la herramienta que esperaríamos que use.
- Cada corrida se audita con una **rúbrica**: corrección factual, adecuación del gráfico,
  claridad. Veredicto: aprueba / aprueba con reservas / rechaza. Un "jurado" de agentes vota y
  una muestra se revisa a mano.
- Lo que sale mal se convierte en una corrección concreta (regla nueva en el prompt, filtro
  nuevo, validación) y se vuelve a medir.

**Mostrar** (de `docs/preguntas/auditoria/AUDITORIA.md`, al 2026-11-03):

| Auditorías | Aprueba | Aprueba con reservas | Rechaza | Herramienta = esperada | ≠ esperada |
|---|---|---|---|---|---|
| 148 | 3 | 90 | 53 | 34 | 60 |

**Cómo leerlo (ser honesto):** la mayoría de las respuestas son utilizables con reservas; un
tercio se rechaza. Los rechazos se concentran en preguntas de **sequía/año seco vs normal**
(cuando se auditaron no había lluvia; hoy sí, falta re-medir), **acumulados** y
comparaciones finas entre lotes. La meta
de la propuesta (80% correctas) **todavía no está cumplida**; por eso se sigue iterando.

**Pregunta para el público (si es Magu):** "¿Qué preguntas harías vos que no estén en esta
lista?" → alimenta la próxima tanda.

---

## 5. Límites y qué sigue (8')

**Qué no hace hoy:**
- Lluvia sí, temperatura no: no responde heladas ni "año frío". Y no cruza lluvia con
  crecimiento en un mismo gráfico ni atribuye causas.
- Trabaja sobre archivos CSV cargados al arrancar; no se conecta a datos del productor en vivo.
- No recuerda contexto entre preguntas como un técnico: cada pregunta se resuelve sola (el
  historial es visual).
- No da recomendaciones de manejo; describe lo que muestran los datos.
- Cada pregunta cuesta dos llamadas a la API de Anthropic (pago por uso); la app publicada no
  tiene límite de consultas ni login.

**Qué sigue (en curso o planificado):**
- **Re-auditar** con la lluvia ya integrada (S-180, HANK-ADR-044), para ver cuánto mejoran las
  preguntas de sequía.
- Datos reales y tabla de la solución RAG, coordenadas para clima por ubicación: **esperan
  información de Magu** (S-50, S-51, S-60).
- Heladas vía AccuWeather (S-59), optimización de contexto (S-58).
- Más preguntas y casos extremos para la evaluación (S-61).

**Cierre (30 segundos):** repetir el mensaje central y pedir dos cosas: preguntas reales del
campo y los datos que faltan.

---

## 6. Preguntas probables y respuestas cortas

| Pregunta | Respuesta |
|---|---|
| ¿Se puede equivocar? | Sí. Puede elegir mal la columna o el gráfico; por eso las herramientas validan, hay un reintento, y se mide con una batería fija. Los números que muestra sí son los del CSV. |
| ¿Inventa datos? | El cálculo no lo hace el modelo, lo hace la herramienta sobre el CSV. Donde puede fallar es en *qué* pidió calcular o en cómo lo explica. |
| ¿Por qué no un tablero con filtros? | Porque exige saber qué columna, qué filtro y qué agregación. Acá se pregunta con palabras del campo. |
| ¿Puedo usar mis datos? | Sí, si tienen el mismo esquema (Fecha, CREA, Campo, Lote, Recurso, Kg MS ha/día, Superficie ha): se cambia `CSV_PATH` en `.env`. |
| ¿Cuánto cuesta usarlo? | Pago por uso de la API: dos llamadas por pregunta. No hay suscripción fija. Para exponerlo abierto haría falta login y tope de gasto. |
| ¿Qué modelo usa? | Claude Sonnet (configurable en `.env`). |
| ¿Por qué a veces responde sin gráfico? | Cuando falta el dato (por ejemplo temperatura) o la pregunta es ambigua; es deliberado. |
| ¿Llovió poco y por eso creció menos? | Muestra los dos datos por separado; no afirma la causa porque los datos solos no la prueban. |
| ¿Qué es "EV" / soporte animal? | Equivalente vaca. Soporte = producción de pasto del lote / ración diaria por animal; es capacidad potencial máxima, no una recomendación de carga. |
| ¿Cómo se construyó? | Con un sistema de desarrollo agéntico (tickets, decisiones registradas, revisión automática); ver `construccion-agrobot-hank.md`. |

---

## 7. Ensayo

1. **Pasada cronometrada sola** (con la app levantada), anotando el minuto real al final de
   cada bloque contra la columna "Acumulado".
2. **Pasada con preguntas:** alguien (o Claude) interrumpe con la tabla del punto 6 y con
   preguntas fuera de lista; anotar las que no salieron fluidas.
3. **Plan B probado:** hacer la demo una vez solo con las capturas, sin la app.
4. Ajustar: si el bloque 3 pasa de 15', sacar la diapositiva de componentes.
