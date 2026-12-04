#!/usr/bin/env python3
"""
Concurrent flock test for update_ticket_status.py.

Launches 4 parallel processes, each updating a different ticket to 'pending',
then verifies the JSON is valid and all 4 updates landed. Restores original
statuses afterward.

Usage: python3 scripts/test_flock_concurrent.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY = REPO_ROOT / '02-System/tickets.json'
UPDATE_SCRIPT = REPO_ROOT / 'scripts/update_ticket_status.py'


def run_update(ticket_id: str, status: str) -> tuple[str, int, str]:
    result = subprocess.run(
        [sys.executable, str(UPDATE_SCRIPT), ticket_id, status],
        capture_output=True,
        text=True,
    )
    output = result.stdout.strip() or result.stderr.strip()
    return ticket_id, result.returncode, output


def main() -> None:
    data = json.loads(REGISTRY.read_text(encoding='utf-8'))
    all_tickets = data['tickets']

    if len(all_tickets) < 4:
        print('ERROR: se necesitan al menos 4 tickets en el registro.', file=sys.stderr)
        sys.exit(1)

    # Pick the first 4 tickets; record their original statuses for restoration.
    targets = [(t['ticket_id'], t['status']) for t in all_tickets[:4]]
    ticket_ids = [tid for tid, _ in targets]

    print(f'Tickets elegidos: {ticket_ids}')
    print(f'Estados originales: { {tid: st for tid, st in targets} }')
    print('Lanzando 4 actualizaciones concurrentes a "pending"...')

    failures = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(run_update, tid, 'pending'): tid for tid in ticket_ids}
        for future in as_completed(futures):
            tid, rc, output = future.result()
            status_str = 'OK' if rc == 0 else 'FAIL'
            print(f'  [{status_str}] {tid}: {output}')
            if rc != 0:
                failures.append(tid)

    # Verify the JSON is still valid and all 4 updates landed, then restore
    # original statuses unconditionally.
    json_corrupted = False
    check_failures = []
    try:
        try:
            result_data = json.loads(REGISTRY.read_text(encoding='utf-8'))
        except json.JSONDecodeError as exc:
            print(f'\nERROR: JSON corrupto tras las escrituras concurrentes: {exc}', file=sys.stderr)
            json_corrupted = True
            result_data = None

        if result_data is not None:
            print('\nVerificando estados finales...')
            for tid in ticket_ids:
                ticket = next((t for t in result_data['tickets'] if t['ticket_id'] == tid), None)
                if ticket is None:
                    print(f'  FAIL: {tid} no encontrado en el registro.')
                    check_failures.append(tid)
                elif ticket['status'] != 'pending':
                    print(f'  FAIL: {tid} tiene estado "{ticket["status"]}", esperado "pending".')
                    check_failures.append(tid)
                else:
                    print(f'  OK:   {tid} → pending')
    finally:
        # Restore original statuses regardless of verification outcome.
        print('\nRestaurando estados originales...')
        for tid, original_status in targets:
            _, rc, output = run_update(tid, original_status)
            status_str = 'OK' if rc == 0 else 'FAIL'
            print(f'  [{status_str}] {tid} → {original_status}: {output}')

    if json_corrupted or failures or check_failures:
        print('\nRESULTADO: FALLO — algunas actualizaciones no llegaron o fallaron.')
        sys.exit(1)
    else:
        print('\nRESULTADO: OK — JSON válido, los 4 estados actualizados correctamente.')


if __name__ == '__main__':
    main()
