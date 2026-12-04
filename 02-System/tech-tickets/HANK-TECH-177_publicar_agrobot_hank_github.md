---
domain: tech
type: tech-ticket
discovered_from: 20260915-V25_github_agrobot_hank
---

# HANK-TECH-177 — Crear el repo privado `LichiReinoso/AgroBot-Hank`, exportar, publicar y verificar

## Objetivo

Que `https://github.com/LichiReinoso/AgroBot-Hank` exista (privado), contenga el export de la
solución en `main`, y que un clon limpio instale y pase los tests siguiendo solo el README.

## Contexto

HANK-ADR-039. Depende de que la config apunte al repo (HANK-TECH-174), el script de export exista
(HANK-TECH-175) y el overlay esté escrito (HANK-TECH-176). Hechos del entorno verificados en el
refinamiento: `gh 2.98.0` con cuenta `LichiReinoso` pero **token inválido al momento de
refinar** (el usuario debe correr `gh auth login -h github.com -p https -w` antes de la ola 2);
`gh config get git_protocol` = `https` y **no hay clave SSH** cargada para GitHub (`Permission
denied (publickey)`), así que todo va por HTTPS; git **no tiene `credential.helper`** configurado,
por lo que el push HTTPS requiere `gh auth setup-git` (deja a `gh` como helper de credenciales).
El clon local vive en `~/Asistente/04-Proyectos/AgroBot-Hank/` (hermano, prefijo `../` como en
HANK-ADR-029); todo lo que este ticket escribe fuera de `CHANGELOG.md` está fuera del repo del toolkit.

- **Origen:** sesión `20260915-V25_github_agrobot_hank`, HANK-ADR-039.
- **Esfuerzo estimado:** M.
- **`writes`:** `CHANGELOG.md` (en el toolkit); `../AgroBot-Hank/**` (fuera del repo).

## Prioridad

`P1 — Necesario para MVP`

## Dependencias

- HANK-TECH-174 (config `GITHUB_REPO`), HANK-TECH-175 (script de export), HANK-TECH-176 (overlay).

## Tareas

1. Precondiciones (fail-fast: si alguna falla, terminar en BLOCKED con el motivo, sin crear nada):
   - **Autenticación por token del entorno, no por keyring.** `run-parallel.sh` se lanza con
     `GH_TOKEN` ya exportado (Main lo lee de `.env`, variable `AGRO_CHATBOT_HANK_TOKEN`, que está
     fuera de git). Verificar con `gh auth status -h github.com` que aparece
     `Logged in to github.com account LichiReinoso (GH_TOKEN)`. **Nunca** imprimir, ecoar ni
     escribir el valor del token en un archivo, log, mensaje de commit o `.git/config`; no correr
     `gh auth login`; no modificar `.env`. Si `GH_TOKEN` no está en el entorno, terminar en
     BLOCKED pidiendo que Main relance la ola con la variable.
   - `gh repo view LichiReinoso/AgroBot-Hank` **falla** (el repo no existe). Si existe, detenerse e
     informar: no reutilizar ni borrar.
   - `../AgroBot-Hank` no existe (si existe, detenerse e informar).
   - `.venv/bin/python scripts/export_agrobot.py --dry-run --dest "$(mktemp -d)"` sale 0 y
     `test -d export/AgroBot-Hank` (salidas de HANK-TECH-175/176 presentes).
   - `gh auth setup-git -h github.com` (idempotente): configura el credential helper
     `gh auth git-credential`, que toma el token de `GH_TOKEN` del entorno — así el `git push` por
     HTTPS no queda colgado pidiendo usuario/contraseña ni embebe el token en la URL del remote.
     Es un token fine-grained: si `gh repo create` falla por permisos, terminar en BLOCKED
     indicando que el PAT necesita *Administration: Read and write* sobre la cuenta.
2. Preparar el repo local: `git init -b main ../AgroBot-Hank`, y fijar la identidad **solo en ese
   repo**: `git -C ../AgroBot-Hank config user.name "Lisandro Reinoso"` y `user.email` con el
   `git -C ../AgroBot-Hank config user.email "44451638+LichiReinoso@users.noreply.github.com"`
   (decisión del usuario, 2026-09-15: noreply de GitHub; el id `44451638` se verificó contra
   `https://api.github.com/users/LichiReinoso`). No usar el global el email global corporativo.
3. `.venv/bin/python scripts/export_agrobot.py --dest ../AgroBot-Hank`. Revisar el resumen; un
   `--dry-run` posterior con el mismo `--dest` debe reportar `0/0/0` (sin cambios).
4. En `../AgroBot-Hank/`: `git add -A`, `git status --short` (revisar que no aparezca `.env`,
   `tapalqueii`, `.claude/`, `02-System/`), `git commit -m "Publicación inicial de AgroBot-Hank"`.
5. Crear el remoto y publicar en un paso:
   `gh repo create LichiReinoso/AgroBot-Hank --private --source ../AgroBot-Hank --remote origin --push --description "Chatbot de análisis forrajero/ganadero: consultas en lenguaje natural sobre tasas de crecimiento de pasturas, respondidas con gráfico + explicación (TP Integrador IA Agéntica, UBA)"`.
   (`--source` + `--push` evita clonar un repo vacío y fija `main` como rama por defecto a partir
   de la local.)
6. Verificación en clon fresco: `gh repo clone LichiReinoso/AgroBot-Hank "$TMP/AgroBot-Hank"`
   (HTTPS, credenciales de `gh`); venv nuevo con `~/.pyenv/versions/3.11.13/bin/python3.11 -m venv`,
   `pip install -r requirements.txt` (trae `-e .` y `pytest`), `cp .env.example .env` (sin key:
   los tests no llaman a la API), `pytest -q` en verde, y
   `python -c "from chatbot.data import load_csv; print(len(load_csv('data/sample.csv')))"` > 0.
7. Chequeo de fugas en el clon fresco: `grep -rn "sk-ant" . --exclude-dir=.venv --exclude-dir=.git`
   vacío; no existen `.env` versionado (`git ls-files | grep -c "^\.env$"` = 0),
   `data/tapalqueii*`, `history/`, `.claude/`, `02-System/`, `docs/sessions/`;
   `git ls-files | wc -l` entre 60 y 150 (estimado del manifest: ~75).
8. `gh repo view LichiReinoso/AgroBot-Hank --json visibility,defaultBranchRef` → `PRIVATE`, `main`.
9. Borrar el directorio temporal. Entrada en `CHANGELOG.md` con la URL del repo y el hash del
   commit inicial.

## Criterios de aceptación

- `gh repo view LichiReinoso/AgroBot-Hank --json visibility -q .visibility` = `PRIVATE` y
  `--json defaultBranchRef -q .defaultBranchRef.name` = `main`.
- `git -C ../AgroBot-Hank log --oneline | wc -l` = 1, `git -C ../AgroBot-Hank status --short`
  vacío, `git -C ../AgroBot-Hank remote get-url origin` =
  `https://github.com/LichiReinoso/AgroBot-Hank.git`.
- `git -C ../AgroBot-Hank log -1 --format=%ae` = el email decidido (no el corporativo).
- Tests verdes en el clon fresco (tarea 6) y chequeo de fugas (tarea 7) sin hallazgos.
- `.venv/bin/python scripts/export_agrobot.py --dry-run --dest ../AgroBot-Hank` → `0/0/0`.
- El repo del toolkit sigue sin remote: `git -C . remote -v` vacío en `2026Q3_Chatbot`.

## Fuera de alcance

- Hacer el repo público, invitar colaboradores, configurar branch protection o CI.
- Agregar un remote al repo del toolkit.
- Cambiar código de producto: si los tests fallan en el clon por algo del export, detenerse,
  reportar y capturar al backlog.

## Reglas comunes

- Agregar la entrada de este ticket en `CHANGELOG.md` bajo `## [Sin publicar]` en una línea con el
  id del ticket, insertando con `Edit`.
- No modificar archivos del toolkit fuera de `CHANGELOG.md`; todo lo demás ocurre en
  `../AgroBot-Hank/` o en un directorio temporal.
- No invocar `claude` ni la API de Anthropic. `gh` y `git` sí, solo sobre `AgroBot-Hank`
  (nunca `git remote add` ni `git push` en `2026Q3_Chatbot`; nunca `--public`, `repo delete`
  ni `--force`).
- La ejecución es headless (coordinator → coder): ningún paso puede pedir input interactivo.
  Por eso la autenticación de `gh` es precondición del usuario y no una tarea.

## Tickets relacionados

- Depende de: HANK-TECH-174, HANK-TECH-175, HANK-TECH-176.
- Relacionado: HANK-ADR-039, HANK-TECH-035 (cancelado).

## Precisiones de la revisión

Revisión del 2026-09-15 (fork headless de la sesión `20260915-V25_github_agrobot_hank`):

- **Verificado:** `gh 2.98.0`; `gh repo create` soporta `--private`, `--description`,
  `--source`, `--remote`, `--push` y `--clone`. `gh config get git_protocol` = `https`. SSH a
  GitHub falla (`Permission denied (publickey)`): se elimina la variante `git@github.com:` del
  ticket. No hay `credential.helper` global → se agrega `gh auth setup-git` a las precondiciones
  (sin eso, el push HTTPS falla en headless por pedir usuario/contraseña).
- **Verificado:** el token de `gh` sigue inválido al refinar. Es precondición de entorno (la
  resuelve el usuario con `gh auth login -h github.com -p https -w`), no una tarea del coder;
  el ticket arranca con fail-fast para no dejar estado a medias.
- **Cambiado el flujo** de "clonar repo vacío → export → push" a "`git init -b main` → export →
  commit → `gh repo create --source --push`": menos pasos, sin el warning de clonar un repo vacío,
  y la rama por defecto queda `main` sin renombrar.
- **Alineado con HANK-TECH-175 refinado:** el script no crea `--dest` (por eso el `git init` previo),
  `--dry-run` reporta un diff (`nuevos/actualizados/borrados`) y la idempotencia se verifica como
  `0/0/0`. `docs/arquitectura_sistema.md` ya no se exporta; las 18 ADR de producto van a
  `docs/decisiones/`. Estimación de archivos publicados: ~75 (`src/chatbot` 25, tests 8, docs 31,
  raíz 7, overlay 4) → rango 60–150 en el chequeo.
- **Alineado con HANK-TECH-176 refinado:** el `data/sample.csv` del overlay lo genera
  `scripts/make_agrobot_sample.py` (toolkit), no el template; HANK-TECH-177 solo consume el overlay.
- **Verificado:** `pyproject.toml` tiene `pythonpath = ["src"]` y `requires-python >= 3.10`;
  `requirements.txt` = `-e .` + `pytest`; `~/.pyenv/versions/3.11.13` existe; `chatbot.data`
  expone `load_csv` (no `load_dataset`). Los 8 tests de producto no llaman a la API
  (precisiones de HANK-TECH-175).
- **Nota para Main (no bloquea):** `docs/flujo_producto.md` (2026-09-08) cita `charts.py`
  monolítico dos veces; `./run-docs.sh` es acción Main-only (CLAUDE.md) y conviene correrla
  entre la ola 1 y este ticket para publicar docs al día. Si no se corre, se publican igual.
- `writes` y `depends_on` sin cambios.

## Decisión resuelta

- **Email de autor para los commits de `AgroBot-Hank`.** Resuelto por el usuario el 2026-09-15:
  se usa el noreply de GitHub, `44451638+LichiReinoso@users.noreply.github.com`, fijado **solo**
  en el repo `../AgroBot-Hank` (`git -C ... config user.email`). No expone ningún email real y
  GitHub atribuye igual los commits a la cuenta `LichiReinoso`. El `user.email` global del
  toolkit (corporativo) queda intacto.
