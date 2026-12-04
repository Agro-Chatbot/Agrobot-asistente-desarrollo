---
domain: tech
type: tech-ticket
discovered_from: sanity-2026-09-03
---

# HANK-TECH-020 — Separar `RuntimeError` interno de `ChartError` en la UI

## Objetivo

Que la UI muestre mensajes acotados y seguros, distinguiendo los `ChartError` (mensajes
técnicos de charts.py pensados para que Claude corrija, no para el usuario) de los
`RuntimeError` internos (que no deben exponerse con detalle al usuario).

## Contexto

`app.py` línea 62 captura `(ChartError, RuntimeError)` en el mismo `except` y ejecuta
`st.error(str(e))` para ambos. Esto expone al usuario:

- `RuntimeError("Falta ANTHROPIC_API_KEY en el .env.")` — nombra el archivo de
  configuración y confirma qué credencial falta.
- Los mensajes de `ChartError` incluyen el esquema completo de columnas
  (`"Columnas disponibles: ..."`) porque están diseñados para que Claude los use,
  no para mostrárselos al usuario final.

El bloque `except Exception` de la línea 64 ya maneja errores inesperados de forma segura
(log a `stderr`, mensaje genérico). Solo falta separar la rama de `ChartError` de la de
`RuntimeError`.

Refina lo hecho en HANK-TECH-010 (que acotó parte de la exposición pero no separó estos dos tipos).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- Ninguna.

## Alcance

Únicamente el bloque `except` en `app.py` (~línea 62). Sin cambios en `agent.py`,
`charts.py` ni ningún otro módulo.

## Tareas

- [ ] Reemplazar el `except (ChartError, RuntimeError) as e: st.error(str(e))` por dos
      ramas separadas:

  ```python
  except ChartError:
      st.error("No se pudo generar el gráfico con los parámetros solicitados. Intentá reformular la pregunta.")
  except RuntimeError:
      traceback.print_exc(file=sys.stderr)
      st.error("Ocurrió un error al procesar tu consulta. Intentá de nuevo.")
  ```

  El mensaje de `ChartError` debe ser informativo para el usuario pero no volcar el
  esquema de columnas. El mensaje de `RuntimeError` debe ser genérico, sin mencionar
  `.env`, credenciales ni rutas internas.

- [ ] Verificar que `traceback` ya está importado en `app.py` (sí lo está, línea 3).
- [ ] Correr la app manualmente y probar ambos casos (o documentar cómo reproducirlos).

## Criterios de aceptación

- Un `RuntimeError` lanzado desde `answer()` (por ejemplo, por credencial ausente)
  muestra un mensaje genérico en la UI; el detalle queda solo en `stderr`.
- Un `ChartError` mostrado en la UI no incluye la lista completa de columnas del esquema
  (`"Columnas disponibles: ..."` no aparece en pantalla).
- El bloque `except Exception` existente (línea 64) para errores inesperados no cambia.

## Validación esperada

Para verificar el criterio de `ChartError`:
```python
# En tests o interactivo: forzar un ChartError con columna inexistente
# y confirmar que el output de la UI no contiene "Columnas disponibles:"
```

Para verificar el criterio de `RuntimeError`:
Simular ausencia de API key y confirmar que `stderr` tiene el traceback y la UI muestra
solo el mensaje genérico.

## Fuera de alcance

- Convertir errores de runtime a `ChartError` en `charts.py` (ver HANK-TECH-019).
- Cambios en el manejo de errores dentro de `answer()` o `agent.py`.
