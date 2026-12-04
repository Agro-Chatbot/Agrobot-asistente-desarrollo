#!/usr/bin/env python3
"""
Update the status of a ticket in the ticket registry (REGISTRY).
Usage: python3 scripts/update_ticket_status.py <ticket_id> <status> [note]

Valid statuses: done | ready | not_ready | blocked | pending | cancelled

`note` semantics (molde-personal:ADR-006): the note is a persistent field, not tied to any
single status. If [note] is given as a non-empty string, it's stored as
ticket['note']. If [note] is omitted entirely, any existing note is left
untouched (it survives the status change). To clear an existing note, pass
an explicit empty string: `... <ticket_id> <status> ""`.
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
import tempfile
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY = REPO_ROOT / '02-System/tickets.json'
LOCK_FILE = REPO_ROOT / '.locks/tickets.lock'
VALID_STATUSES = {'done', 'ready', 'not_ready', 'blocked', 'pending', 'cancelled'}


def main():
    if len(sys.argv) not in (3, 4):
        print(f'Uso: python3 {sys.argv[0]} <ticket_id> <status> [note]', file=sys.stderr)
        print(f'Estados válidos: {", ".join(sorted(VALID_STATUSES))}', file=sys.stderr)
        sys.exit(1)

    ticket_id = sys.argv[1].upper()
    new_status = sys.argv[2].lower()
    note = sys.argv[3] if len(sys.argv) == 4 else None

    if new_status not in VALID_STATUSES:
        print(f'Error: estado "{new_status}" no válido.', file=sys.stderr)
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

        ticket = next((t for t in data['tickets'] if t['ticket_id'] == ticket_id), None)
        if ticket is None:
            # ID viejo sin prefijo: traducir vía 02-System/id_map.json (ADR-035)
            id_map_path = REPO_ROOT / '02-System' / 'id_map.json'
            if id_map_path.exists():
                new_id = json.loads(id_map_path.read_text(encoding='utf-8')).get(ticket_id)
                if new_id:
                    print(f'aviso: {ticket_id} -> {new_id}', file=sys.stderr)
                    ticket_id = new_id
                    ticket = next((t for t in data['tickets'] if t['ticket_id'] == ticket_id), None)
        if ticket is None:
            print(f'Error: ticket "{ticket_id}" no encontrado en el registro.', file=sys.stderr)
            sys.exit(1)

        old_status = ticket['status']
        ticket['status'] = new_status
        if note is not None:
            if note == '':
                ticket.pop('note', None)
            else:
                ticket['note'] = note
        # note omitted entirely: leave any existing note untouched (molde-personal:ADR-006)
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

    print(f'{ticket_id}: {old_status} → {new_status}')


if __name__ == '__main__':
    main()
