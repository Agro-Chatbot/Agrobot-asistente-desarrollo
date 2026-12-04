---
domain: tech
type: tech-ticket
discovered_from: HANK-TECH-177
---

# HANK-TECH-178 — Corregir link roto a `docs/arquitectura_sistema.md` en el README publicado de AgroBot-Hank

## Objetivo

Que la sección "Documentación" de `export/AgroBot-Hank/README.md` no liste archivos que el
export no publica, para que un clon de `LichiReinoso/AgroBot-Hank` no tenga referencias
colgantes en su propio README.

## Contexto

Hallazgo del `code-reviewer` durante HANK-TECH-177 (publicación de AgroBot-Hank), fuera de su scope
porque ese ticket prohíbe tocar archivos del toolkit fuera de `CHANGELOG.md`.

`export/AgroBot-Hank/README.md` (overlay de HANK-TECH-176), sección "Documentación" (línea ~116),
lista:

```
- `docs/arquitectura_sistema.md` — arquitectura del sistema.
```

pero `docs/arquitectura_sistema.md` **no** está en el `MANIFEST` de `scripts/export_agrobot.py`
(HANK-TECH-175) — solo `docs/api_src_chatbot.md` y `docs/flujo_producto.md` se exportan de esa terna.
El link queda roto en el repo ya publicado.

- **Origen:** revisión de HANK-TECH-177, sesión `20260915-V25_github_agrobot_hank`.
- **`writes`:** `export/AgroBot-Hank/README.md` (en el toolkit) y, al re-exportar,
  `../AgroBot-Hank_solution/README.md` (fuera del repo).

## Prioridad

`P2 — Importante pero postergable`

## Dependencias

Ninguna (HANK-TECH-174/175/176/177 ya están `done`).

## Tareas

1. En `export/AgroBot-Hank/README.md`, decidir una de las dos correcciones:
   - quitar la línea `docs/arquitectura_sistema.md — arquitectura del sistema` de la sección
     "Documentación", o
   - agregar `("docs/arquitectura_sistema.md", None)` al `MANIFEST` de
     `scripts/export_agrobot.py` si se decide publicar también ese documento.
2. Correr `.venv/bin/python scripts/export_agrobot.py --dry-run --dest "$(mktemp -d)"` para
   validar que el export sigue saliendo 0 sin errores.
3. Propagar el fix al repo ya publicado:
   `.venv/bin/python scripts/export_agrobot.py --dest ../AgroBot-Hank_solution`, revisar el diff generado
   (debe tocar solo `README.md`, y `MANIFEST` si se eligió la segunda opción), y hacer
   commit/push en `../AgroBot-Hank_solution/` (fuera del toolkit; puede delegarse a `github-sync` si
   `GITHUB_ENABLED=true`).
4. Actualizar `CHANGELOG.md` del toolkit con la corrección.

## Criterios de aceptación

- `export/AgroBot-Hank/README.md` no menciona ningún archivo que no esté efectivamente en el
  `MANIFEST`/overlay de `scripts/export_agrobot.py`.
- El repo publicado `LichiReinoso/AgroBot-Hank` refleja el fix (README actualizado en `main`).

## Fuera de alcance

- Cualquier otro contenido del README no relacionado con este link.
- El saneamiento de HANK-ADR-021/HANK-ADR-022 (ver HANK-TECH-179).

## Tickets relacionados

- `discovered_from`: HANK-TECH-177.
- Relacionado: HANK-TECH-175 (script de export), HANK-TECH-176 (overlay README), HANK-TECH-179 (saneamiento
  de ADR de producto en el mismo repo publicado).
