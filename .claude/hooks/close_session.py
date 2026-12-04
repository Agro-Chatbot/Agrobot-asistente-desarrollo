#!/usr/bin/env python3
"""
Claude Code hooks: Stop and SessionEnd
Updates the session record in <SESSIONS_DIR>/{alias}.md (frontmatter) and the index
<SESSIONS_INDEX>. Registered for both hook events (see settings.json), which this script
tells apart via the `hook_event_name` field of the JSON payload:

  - Stop fires on every assistant turn, not at the end of the conversation. It only
    refreshes `fecha_fin` (last-activity marker) and never touches `estado` — otherwise a
    session would read as `cerrada` after its very first turn (TECH-023).
  - SessionEnd fires once, when the conversation actually ends. It refreshes `fecha_fin`
    and flips `estado: activa` -> `cerrada`. Then, in a detached process, it commits only the
    session doc and the index and pushes them (ADR-027): those writes land after `/salir`
    already pushed, so without this the other machine would always be one step behind.

Only acts on the project whose PROJECT_ROOT contains the payload's cwd. Falls back to
matching PROJECT_SLUG against transcript_path when the payload has no cwd (retrocompatibilidad);
this fallback concerns the project matching, not how PROJECT_ROOT itself is resolved.

When no pre-existing session doc is found, auto-registers a new session document if the
transcript has enough activity (>= UMBRAL assistant turns). The new doc's `estado` reflects
which hook triggered the registration: `activa` from Stop (the conversation is still going),
`cerrada` from SessionEnd (it just ended).

Config via env vars (set by the toolkit init in settings.json):
  PROJECT_SLUG     slug used to match the transcript path (required)
  PROJECT_ROOT     absolute path to the project root (default: derived from the script
                   location, <root>/.claude/hooks/)
  SESSIONS_DIR     sessions dir relative to PROJECT_ROOT (default: docs/sessions)
  SESSIONS_INDEX   index file relative to PROJECT_ROOT (default: docs/sessions.md)
  TZ_OFFSET_HOURS  timezone offset in hours (default: -3)
  TZ_LABEL         timezone label shown in timestamps (default: ART)
"""
import json
import os
import re
import subprocess
import sys
import unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path

PROJECT_SLUG = os.environ.get('PROJECT_SLUG', '')
PROJECT_ROOT = Path(os.environ.get('PROJECT_ROOT', '') or str(Path(__file__).resolve().parent.parent.parent))
SESSIONS_DIR = PROJECT_ROOT / os.environ.get('SESSIONS_DIR', 'docs/sessions')
INDEX_MD = PROJECT_ROOT / os.environ.get('SESSIONS_INDEX', 'docs/sessions.md')
TZ = timezone(timedelta(hours=float(os.environ.get('TZ_OFFSET_HOURS', '-3'))))
TZ_LABEL = os.environ.get('TZ_LABEL', 'ART')

UMBRAL = 3
GENERIC_WORDS = {'sesion', 'sesión', 'trabajo', 'cosas', 'tarea', 'tareas', 'tema', 'temas'}


def now_str():
    return f"{datetime.now(TZ).strftime('%Y-%m-%d %H:%M')} {TZ_LABEL}".strip()


def dt_to_str(dt):
    return f"{dt.strftime('%Y-%m-%d %H:%M')} {TZ_LABEL}".strip()


def update_frontmatter(text, fecha_fin=None, estado=None):
    """Updates fecha_fin and/or estado in the frontmatter block.
    fecha_fin (last-activity marker) refreshes whenever given, from either hook.
    estado only transitions `activa` -> the given value, and only when explicitly
    passed (i.e. from SessionEnd) — Stop must never touch it."""
    fm_match = re.match(r'^(---\n)(.*?)(\n---)', text, re.DOTALL)
    if not fm_match:
        return text
    fm = fm_match.group(2)
    if fecha_fin is not None:
        fm = re.sub(r'(fecha_fin:\s*).*', lambda m: m.group(1) + fecha_fin, fm)
    if estado is not None:
        fm = re.sub(r'(estado:\s*)activa\b', lambda m: m.group(1) + estado, fm)
    return text[:fm_match.start(2)] + fm + text[fm_match.end(2):]


def find_session_file(session_id):
    """Return the active session file for this session_id.
    Prefers files with estado: activa to handle same-id edge cases."""
    if not SESSIONS_DIR.exists():
        return None
    candidates = []
    for path in SESSIONS_DIR.glob('*.md'):
        if path.name.startswith('_'):
            continue  # plantillas (_TEMPLATE.md), no son sesiones
        content = path.read_text(encoding='utf-8')
        if session_id in content:
            is_active = bool(re.search(r'^estado:\s*activa\b', content, re.MULTILINE))
            candidates.append((path, is_active))
    if not candidates:
        return None
    # Active file first; if tie, return any
    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[0][0]


def _set_table_cell(line, col_index, value):
    """Replace the content of the 0-indexed column of a markdown table row
    (`| a | b | c |` -> cells = ['', ' a ', ' b ', ' c ', ''])."""
    cells = line.split('|')
    idx = col_index + 1
    if idx >= len(cells) - 1:
        return line
    cells[idx] = f' {value} '
    return '|'.join(cells)


# Índice de columnas de la tabla principal de docs/sessions.md:
# | Alias | Session ID | Inicio | Fin | Estado | Descripción |
_COL_FIN = 3
_COL_ESTADO = 4


def update_index(session_id, fecha_fin=None, estado=None):
    """Refreshes a session's row in the index: fecha_fin (Fin column) whenever given
    (Stop or SessionEnd); estado (Estado column) only when given (SessionEnd)."""
    if not INDEX_MD.exists():
        return
    content = INDEX_MD.read_text(encoding='utf-8')
    short_id = session_id[:8]
    if short_id not in content and session_id not in content:
        return
    lines = content.splitlines()
    updated = []
    for line in lines:
        if (short_id in line or session_id in line) and '|' in line:
            if fecha_fin is not None:
                line = _set_table_cell(line, _COL_FIN, fecha_fin)
            if estado is not None:
                line = _set_table_cell(line, _COL_ESTADO, estado)
        updated.append(line)
    INDEX_MD.write_text('\n'.join(updated), encoding='utf-8')


def add_to_index(alias, session_id, fecha_inicio, fecha_fin, descripcion, estado='cerrada'):
    """Insert new rows into both tables of the index for a newly auto-registered session."""
    if not INDEX_MD.exists():
        return
    content = INDEX_MD.read_text(encoding='utf-8')
    short_id = session_id[:8]

    # Skip if already present (idempotence)
    if short_id in content or session_id in content:
        return

    desc_short = descripcion[:60].replace('|', '-') if descripcion else ''
    lines = content.splitlines()

    # Insert into main table after its header separator line
    new_main_row = f'| {alias} | {short_id} | {fecha_inicio} | {fecha_fin} | {estado} | {desc_short} |'
    lines = _insert_after_separator(lines, new_main_row, table_marker='| Alias | Session ID | Inicio |')

    # Insert into Session IDs completos table after its header separator
    new_full_row = f'| {alias} | {session_id} |'
    lines = _insert_after_separator(lines, new_full_row, table_marker='| Alias | Session ID completo |')

    INDEX_MD.write_text('\n'.join(lines), encoding='utf-8')


def _insert_after_separator(lines, new_row, table_marker):
    """Insert new_row after the separator line (|---|...) of the table identified by table_marker."""
    result = []
    in_target_table = False
    inserted = False
    for line in lines:
        result.append(line)
        if not inserted:
            if table_marker in line:
                in_target_table = True
            elif in_target_table and re.match(r'^\|[-| ]+\|$', line.strip()):
                result.append(new_row)
                inserted = True
                in_target_table = False
    return result


_COMMAND_BLOCK_RE = re.compile(
    r'<(local-command-caveat|command-name|command-message|command-args|local-command-stdout)>.*?</\1>',
    re.DOTALL,
)


def _strip_command_blocks(text):
    """Remove slash-command wrapper blocks (caveat, command-name, stdout...) from a user message."""
    return _COMMAND_BLOCK_RE.sub('', text).strip()


def parse_transcript(transcript_path):
    """Read JSONL transcript and extract primer_mensaje, fecha_inicio, actividad count."""
    primer_mensaje = None
    fecha_inicio = None
    actividad = 0

    try:
        with open(transcript_path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                entry_type = entry.get('type', '')
                ts = entry.get('timestamp', '')

                if fecha_inicio is None and ts:
                    try:
                        # Parse ISO 8601 UTC timestamp
                        ts_clean = ts.rstrip('Z')
                        if '.' in ts_clean:
                            dt_utc = datetime.strptime(ts_clean, '%Y-%m-%dT%H:%M:%S.%f')
                        else:
                            dt_utc = datetime.strptime(ts_clean, '%Y-%m-%dT%H:%M:%S')
                        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
                        fecha_inicio = dt_utc.astimezone(TZ)
                    except ValueError:
                        pass

                if entry_type == 'user' and primer_mensaje is None:
                    content = entry.get('message', {}).get('content', '')
                    if isinstance(content, str):
                        texto = content
                    elif isinstance(content, list):
                        partes = []
                        for block in content:
                            if isinstance(block, dict):
                                partes.append(block.get('text', '') or '')
                            elif isinstance(block, str):
                                partes.append(block)
                        texto = '\n'.join(partes)
                    else:
                        texto = ''
                    texto = _strip_command_blocks(texto)
                    if texto:
                        primer_mensaje = texto

                if entry_type == 'assistant':
                    actividad += 1

    except (FileNotFoundError, PermissionError):
        pass

    return primer_mensaje, fecha_inicio, actividad


def is_relative_to(path, other):
    """Path.is_relative_to() equivalent (stdlib only adds it in Python 3.9+)."""
    try:
        path.relative_to(other)
        return True
    except ValueError:
        return False


def strip_accents(text):
    return ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )


def derive_slug_and_origen(primer_mensaje):
    """Return (slug, origen) from the first user message."""
    if not primer_mensaje:
        return 'sesion_sin_objetivo', 'interactiva'

    ticket_match = re.match(r'^#\s*((?:[A-Z]+-)?[A-Z]+-\d+)', primer_mensaje.strip())
    if ticket_match:
        ticket_id = ticket_match.group(1).lower().replace('-', '_')
        return ticket_id, 'automatica'

    # Generate slug from natural text
    normalized = strip_accents(primer_mensaje.lower())
    words_raw = re.sub(r'[^a-z0-9\s]', ' ', normalized).split()
    words = [w for w in words_raw if w not in GENERIC_WORDS and len(w) > 1]
    slug = '_'.join(words[:5]) if words else 'sin_titulo'
    return slug, 'interactiva'


def vnn_base():
    """Offset de VNN de esta máquina (`vnn_base` en ~/.claude/machine.json, no versionado; default 0).
    Cada máquina numera en su propio rango (base+1 .. base+49) para que dos máquinas trabajando el
    mismo repo el mismo día no generen el mismo alias."""
    try:
        return int(json.loads((Path.home() / '.claude' / 'machine.json').read_text(encoding='utf-8'))['vnn_base'])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def next_vnn(sessions_dir, fecha_str):
    """Return next VNN integer for the given date (YYYYMMDD string), within this machine's range."""
    prefix = f'{fecha_str}-V'
    base = vnn_base()
    max_vnn = base
    if sessions_dir.exists():
        for path in sessions_dir.glob(f'{prefix}*.md'):
            if path.name.startswith('_'):
                continue
            m = re.match(rf'^{re.escape(fecha_str)}-V(\d+)_', path.name)
            if m:
                n = int(m.group(1))
                if base < n < base + 50:
                    max_vnn = max(max_vnn, n)
    return max_vnn + 1


def portable_cd(project_root):
    """Línea `cd` portable entre máquinas: ~/ruta relativa a $HOME si project_root está bajo home."""
    root = Path(project_root)
    try:
        rel = root.resolve().relative_to(Path.home().resolve()).as_posix()
    except (OSError, ValueError):
        return f'cd "{root.as_posix()}"'
    if rel == '.':
        return 'cd ~'
    return f'cd ~/"{rel}"' if ' ' in rel else f'cd ~/{rel}'


def build_doc(alias, session_id, fecha_inicio_str, fecha_fin_str, descripcion, origen, primer_mensaje, project_root, estado='cerrada'):
    """Build the markdown content for a new session doc."""
    template_path = SESSIONS_DIR / '_TEMPLATE.md'
    # Use template if available, otherwise minimal fallback
    if template_path.exists():
        template = template_path.read_text(encoding='utf-8')
    else:
        template = (
            '---\n'
            'alias: YYYYMMDD-VNN_nombre_corto\n'
            'session_id:\n'
            'fecha_inicio:\n'
            'fecha_fin: (activa)\n'
            'estado: activa\n'
            'descripcion:\n'
            '---\n\n'
            '## Objetivo\n\n'
            '## Decisiones principales\n\n'
            '## Trabajo realizado\n\n'
            '## Pendientes al cerrar\n\n'
            '## Próximos pasos\n\n'
            '## Archivos relevantes\n\n'
            '## Tickets relacionados\n\n'
            '## Blockers\n'
        )

    # Fill frontmatter fields
    doc = template
    doc = re.sub(r'^(alias:\s*).*$', f'alias: {alias}', doc, flags=re.MULTILINE)
    doc = re.sub(r'^(session_id:\s*).*$', f'session_id: {session_id}', doc, flags=re.MULTILINE)
    doc = re.sub(r'^(fecha_inicio:\s*).*$', f'fecha_inicio: {fecha_inicio_str}', doc, flags=re.MULTILINE)
    doc = re.sub(r'^(fecha_fin:\s*).*$', f'fecha_fin: {fecha_fin_str}', doc, flags=re.MULTILINE)
    doc = re.sub(r'^(estado:\s*).*$', f'estado: {estado}', doc, flags=re.MULTILINE)
    doc = re.sub(
        r'^(descripcion:)[ \t]*.*$',
        lambda m: m.group(1) + ' ' + descripcion,
        doc,
        flags=re.MULTILINE,
    )

    # Add origen field after descripcion in frontmatter
    doc = re.sub(
        r'^(descripcion:.*)$',
        lambda m: m.group(1) + '\norigen: ' + origen,
        doc,
        count=1,
        flags=re.MULTILINE,
    )

    # Fill ## Objetivo section
    nota = 'Bitácora autogenerada al cerrar.' if estado == 'cerrada' \
        else 'Bitácora autogenerada automáticamente (sesión en curso).'
    objetivo_note = f'{descripcion}\n\n> {nota}'
    doc = re.sub(
        r'(## Objetivo\n)',
        lambda m: m.group(1) + '\n' + objetivo_note + '\n',
        doc,
        count=1,
    )

    # Update the resume block with real session_id
    doc = doc.replace('<session_id>', session_id)
    cd_line = portable_cd(project_root)
    doc = re.sub(
        r'(## Retomar\n+```bash\n)cd [^\n]*',
        lambda m: m.group(1) + cd_line,
        doc,
        count=1,
    )

    return doc


def auto_register(transcript_path, session_id, now, estado='cerrada'):
    """Auto-create session doc and update index. Returns alias or None on failure.
    estado reflects which hook triggered the registration (activa from Stop, since the
    conversation is still going; cerrada from SessionEnd)."""
    primer_mensaje, fecha_inicio_dt, actividad = parse_transcript(transcript_path)

    if actividad < UMBRAL:
        return None

    slug, origen = derive_slug_and_origen(primer_mensaje)

    fecha_inicio_dt = fecha_inicio_dt or datetime.now(TZ)
    fecha_str = fecha_inicio_dt.strftime('%Y%m%d')
    fecha_inicio_str = dt_to_str(fecha_inicio_dt)
    # split() sin argumentos también corta en '\r': un '\r' suelto parte la fila del índice
    # (add_to_index usa splitlines()).
    descripcion = ' '.join((primer_mensaje or '(sin objetivo)')[:120].split())

    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    # Concurrency-safe creation: try VNN values until open(path, 'x') succeeds
    doc_path = None
    alias = None
    for attempt in range(50):
        vnn = next_vnn(SESSIONS_DIR, fecha_str)
        alias = f'{fecha_str}-V{vnn:02d}_{slug}'
        candidate = SESSIONS_DIR / f'{alias}.md'
        try:
            doc_content = build_doc(alias, session_id, fecha_inicio_str, now, descripcion, origen, primer_mensaje, PROJECT_ROOT, estado)
            with open(candidate, 'x', encoding='utf-8') as fh:
                fh.write(doc_content)
            doc_path = candidate
            break
        except FileExistsError:
            continue

    if doc_path is None:
        return None

    add_to_index(alias, session_id, fecha_inicio_str, now, descripcion, estado)
    return alias


def _git_sync(mensaje, paths):
    """commit (solo `paths`) + fetch + merge sin autostash + push (ADR-051). Nunca saca del
    árbol el trabajo sin commitear de otras conversaciones. Con un rebase o merge en curso no
    commitea, aborta ni borra nada. Sin remoto o sin cambios no hace nada; si falla el fetch, git se
    niega a mergear (lo entrante pisa un archivo sucio o hay algo staged) o hay conflicto, pospone:
    el commit queda local y lo empuja un sync posterior."""
    cwd = str(Path(paths[0]).parent)
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never')

    # timeout solo en las operaciones de red: matar a la mitad un comando que escribe el árbol lo
    # deja a medio actualizar.
    def git(*args, timeout=None):
        return subprocess.run(['git', '-C', cwd, *args], stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, encoding='utf-8', errors='replace', env=env, timeout=timeout)

    def existe_en_git_dir(nombre):
        return (Path(cwd) / git('rev-parse', '--git-path', nombre).stdout.strip()).exists()

    def operacion_en_curso():
        return any(existe_en_git_dir(n) for n in ('rebase-merge', 'rebase-apply', 'MERGE_HEAD'))

    try:
        if git('remote', 'get-url', 'origin').returncode != 0 or operacion_en_curso():
            return
        git('add', '--', *paths)
        if git('diff', '--cached', '--quiet', '--', *paths).returncode == 0:
            return
        # `commit -- paths`: nunca arrastra lo que otra sesión haya dejado en el index del monorepo.
        if git('commit', '-m', mensaje, '--', *paths).returncode != 0:
            return
        # Se vuelve a mirar tras el fetch: otra conversación pudo empezar un rebase o merge mientras.
        if git('fetch', timeout=60).returncode != 0 or operacion_en_curso():
            return
        # Flags explícitos: merge.autoStash y merge.ff del usuario no cambian el comportamiento.
        merge = git('merge', '--no-autostash', '--no-edit', '--ff', '@{u}')
        if merge.returncode != 0:
            # Código 1 con MERGE_HEAD: el merge quedó abierto por este proceso. Si otro lo abrió
            # antes, git sale con 128 y no se toca.
            if merge.returncode == 1 and existe_en_git_dir('MERGE_HEAD'):
                git('merge', '--abort')
            return
        git('push', timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        pass


def sync_git(alias, paths):
    """Lanza _git_sync desacoplado, para no demorar el cierre de Claude Code."""
    if os.name == 'nt':
        kw = {'creationflags': subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
    else:
        kw = {'start_new_session': True}
    try:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--sync',
                          f'sync: fin de {alias}', *map(str, paths)],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, **kw)
    except OSError:
        pass


def main():
    if sys.argv[1:2] == ['--sync']:
        _git_sync(sys.argv[2], sys.argv[3:])
        return

    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
    except Exception:
        sys.exit(0)

    transcript_path = payload.get('transcript_path', '')
    if not transcript_path:
        sys.exit(0)

    cwd = payload.get('cwd', '')
    if cwd:
        try:
            if not is_relative_to(Path(cwd).resolve(), Path(PROJECT_ROOT).resolve()):
                sys.exit(0)
        except (OSError, ValueError):
            sys.exit(0)
    else:
        # Fallback for payloads without cwd (retrocompatibilidad)
        if not PROJECT_SLUG or PROJECT_SLUG not in transcript_path:
            sys.exit(0)

    session_id = Path(transcript_path).stem
    now = now_str()

    # SessionEnd closes the session (estado -> cerrada). Stop fires every turn, not at the
    # end of the conversation, so it must only refresh fecha_fin and leave estado alone
    # (TECH-023). An unrecognized/missing hook_event_name is treated as Stop (safe default:
    # never closes a session it shouldn't).
    is_closing = payload.get('hook_event_name') == 'SessionEnd'
    estado = 'cerrada' if is_closing else None

    session_file = find_session_file(session_id)
    if session_file:
        # Existing session doc: refresh fecha_fin always, estado only when closing.
        content = session_file.read_text(encoding='utf-8')
        updated = update_frontmatter(content, fecha_fin=now, estado=estado)
        if updated != content:
            session_file.write_text(updated, encoding='utf-8')
        update_index(session_id, fecha_fin=now, estado=estado)
        label = 'cerrada' if is_closing else 'actividad registrada'
        print(f'[session] {session_id[:8]}... → {label} {now}')
        if is_closing:
            sync_git(session_file.stem, [session_file, INDEX_MD])
        return

    # Corridas headless de run-ticket.sh: no se registran como sesión (su registro es history/).
    headless = os.environ.get('CLAUDE_HEADLESS_TICKET')
    if headless:
        print(f'[session] {session_id[:8]}... → corrida headless ({headless}), no se registra')
        return

    # No pre-existing doc: attempt auto-registration
    try:
        alias = auto_register(transcript_path, session_id, now, estado='cerrada' if is_closing else 'activa')
        if alias:
            label = 'cerrada' if is_closing else 'activa'
            print(f'[session] {session_id[:8]}... → auto-registrada como {alias}, {label} {now}')
            if is_closing:
                sync_git(alias, [SESSIONS_DIR / f'{alias}.md', INDEX_MD])
        else:
            print(f'[session] {session_id[:8]}... → actividad insuficiente, omitida')
    except Exception:
        sys.exit(0)


if __name__ == '__main__':
    main()
