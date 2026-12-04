---
domain: tech
type: tech-ticket
discovered_from: sesion:20261204-V01_comparar_agrobot_vs_repo_daniel
---

# HANK-TECH-220 — Tabla `campos` en el warehouse DuckDB

## Objetivo

Cargar la tabla de campos (nombre, lat/lon, superficie) como tercera tabla del warehouse para que
el modelo pueda cruzar campos con lotes, tasas y precipitaciones.

## Contexto

Hoy el warehouse tiene `tasas` y `precipitaciones`. El fork de Daniel suma `campos` desde un
archivo `Tabla_campos_latlon.*` (CSV o XLSX, gana el más reciente).
Referencia de implementación: https://github.com/danielkolod/AgroBot-Hank (fork que ya lo resolvió): `src/chatbot/warehouse.py` (`DEFAULT_SOURCES`, `find_source`, `from_dir`).

**Bloqueado**: el archivo no está en `data/` ni en el repo del fork (los datos no se versionan).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

- **Bloqueado**: conseguir `Tabla_campos_latlon` (pedírsela a Daniel).

## Tareas

- [ ] Agregar el archivo a `data/` y su path a la config (si falta, el warehouse sigue con 2 tablas).
- [ ] Cargarlo en `Warehouse` y documentar sus columnas y la clave de cruce en `prompt/sql.py`.
- [ ] Tests: carga con y sin el archivo; cruce campo ↔ tasas en una consulta.
- [ ] Entrada en `CHANGELOG.md`.

## Criterios de aceptación

- Con el archivo presente, `consultar_sql` puede hacer JOIN entre `campos` y `tasas`.
- Sin el archivo, el chatbot funciona igual que hoy.

## Fuera de alcance

- Mapas o uso geográfico de lat/lon.

## Tickets relacionados

- Relacionado: HANK-TECH-086 (mapeo de campos nombrados en preguntas); sesión planificada "Coordenadas".
