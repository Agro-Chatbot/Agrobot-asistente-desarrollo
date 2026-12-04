#!/usr/bin/env python3
"""
Register a new ticket in the ticket registry (REGISTRY).
Usage: python3 scripts/register_ticket.py <ticket_id> <title> <type> <priority> <path> [status]
       python3 scripts/register_ticket.py --next <title> <type> <priority> <path> [status]

--next reserves the next free [PREF-]TECH-NNN (max NNN over the registry and the
*TECH-NNN_*.md files in 02-System/tech-tickets/, +1), replaces the literal "{id}" in
<path> with it, and prints only the ID on stdout.

Appends the entry at the end of the registry (keeping ascending ID order when
tickets are created in sequence). Idempotent: fails if <ticket_id> already exists
instead of creating a duplicate.

If TICKET_PREFIX is set (env var or .claude/settings.json env), <ticket_id> must be
<PREFIX>-TYPE-NNN (e.g. COORD-TECH-012); IDs without the prefix are rejected.

Valid statuses: done | ready | not_ready | blocked | pending | cancelled
[status] defaults to "pending".
"""
try:
    import fcntl
except ImportError:  # Windows: shim mínimo de flock sobre msvcrt.locking
    import msvcrt

    class fcntl:
        LOCK_EX, LOCK_NB, LOCK_UN = 2, 4, 8

        @staticmethod
        def flock(f, op):
            fd = f if isinstance(f, int) else f.fileno()
            import os as _os
            _os.lseek(fd, 0, 0)
            if op & fcntl.LOCK_UN:
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                msvcrt.locking(fd, msvcrt.LK_NBLCK if op & fcntl.LOCK_NB else msvcrt.LK_LOCK, 1)
import json
import os
import sys
import re
import tempfile
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY = REPO_ROOT / '02-System/tickets.json'
LOCK_FILE = REPO_ROOT / '.locks/tickets.lock'
TICKETS_DIR = REPO_ROOT / '02-System' / 'tech-tickets'
VALID_STATUSES = {'done', 'ready', 'not_ready', 'blocked', 'pending', 'cancelled'}


def ticket_prefix():
    """env.TICKET_PREFIX de .claude/settings.json del repo; si la clave no está, la env var ('' = sin prefijo).

    El settings gana a la env var: una sesión de Claude Code abierta en otro proyecto la exporta (COORD-TECH-192).
    """
    val = None
    try:
        env = json.loads((REPO_ROOT / '.claude' / 'settings.json').read_text(encoding='utf-8')).get('env', {})
        val = env.get('TICKET_PREFIX')
    except (OSError, ValueError):
        pass
    if val is None:
        val = os.environ.get('TICKET_PREFIX', '')
    return val.strip().upper()


def next_ticket_id(data, prefix):
    pat = rf'(?:{re.escape(prefix)}-)?TECH-(\d+)' if prefix else r'TECH-(\d+)'
    nums = []
    for t in data['tickets']:
        m = re.fullmatch(pat, t['ticket_id'])
        if m:
            nums.append(int(m.group(1)))
    if TICKETS_DIR.is_dir():
        for f in TICKETS_DIR.iterdir():
            m = re.match(pat + r'_.*\.md$', f.name)
            if m:
                nums.append(int(m.group(1)))
    return f"{prefix + '-' if prefix else ''}TECH-{max(nums, default=0) + 1:03d}"


def main():
    next_mode = len(sys.argv) > 1 and sys.argv[1] == '--next'
    if '--next' in sys.argv[2:] or (next_mode and len(sys.argv) > 2 and re.fullmatch(r'[A-Za-z]+(-[A-Za-z]+)*-\d+', sys.argv[2])):
        print('Error: --next no se combina con un ticket_id explícito.', file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) not in (6, 7):
        print(f'Uso: python3 {sys.argv[0]} <ticket_id> <title> <type> <priority> <path> [status]', file=sys.stderr)
        print(f'     python3 {sys.argv[0]} --next <title> <type> <priority> <path> [status]', file=sys.stderr)
        print(f'Estados válidos: {", ".join(sorted(VALID_STATUSES))} (default: pending)', file=sys.stderr)
        sys.exit(1)

    prefix = ticket_prefix()
    ticket_id = None if next_mode else sys.argv[1].upper()
    title, ttype, priority, path = sys.argv[2:6]
    status = sys.argv[6].lower() if len(sys.argv) == 7 else 'pending'

    if prefix and ticket_id and not re.fullmatch(rf'{re.escape(prefix)}-(TECH|US|ADR|PLAN)-\d+', ticket_id):
        print(f'Error: con TICKET_PREFIX={prefix} el ID debe ser {prefix}-TIPO-NNN '
              f'(ej: {prefix}-TECH-001); recibido "{ticket_id}".', file=sys.stderr)
        sys.exit(1)

    if status not in VALID_STATUSES:
        print(f'Error: estado "{status}" no válido.', file=sys.stderr)
        print(f'Estados válidos: {", ".join(sorted(VALID_STATUSES))}', file=sys.stderr)
        sys.exit(1)

    if not REGISTRY.exists():
        print(f'Error: no se encontró {REGISTRY}', file=sys.stderr)
        sys.exit(1)

    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    lock_fd = open(LOCK_FILE, 'a')
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)

        data = json.loads(REGISTRY.read_text(encoding='utf-8'))

        if next_mode:
            ticket_id = next_ticket_id(data, prefix)
            path = path.replace('{id}', ticket_id)

        if any(t['ticket_id'] == ticket_id for t in data['tickets']):
            print(f'Error: ticket "{ticket_id}" ya existe en el registro (no se duplica).', file=sys.stderr)
            sys.exit(1)

        data['tickets'].append({
            'ticket_id': ticket_id,
            'title': title,
            'type': ttype,
            'status': status,
            'priority': priority,
            'path': path,
        })
        data['updated_at'] = date.today().isoformat()

        # Atomic write: write to temp file in same directory, then rename
        tmp_fd, tmp_path = tempfile.mkstemp(
            dir=REGISTRY.parent,
            prefix='.tickets_tmp_',
            suffix='.json'
        )
        try:
            with os.fdopen(tmp_fd, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.write('\n')
            # Validate before replacing
            json.loads(Path(tmp_path).read_text(encoding='utf-8'))
            os.replace(tmp_path, REGISTRY)
        except Exception as e:
            os.unlink(tmp_path)
            print(f'Error escribiendo el registro: {e}', file=sys.stderr)
            sys.exit(1)

    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        lock_fd.close()

    if next_mode:
        print(f'{ticket_id} registrado ({status}).', file=sys.stderr)
        print(ticket_id)
    else:
        print(f'{ticket_id} registrado ({status}).')


if __name__ == '__main__':
    main()
