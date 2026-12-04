#!/usr/bin/env python3
"""Claude Code hook: Stop — shim que reenvía a telemetry.ingest (TECH-032, ADR-003).

Copia de proyecto del hook user-level (~/.claude/hooks/extract_usage.py). La lógica real
(dedup por request_id, captura de subagentes, schema v2 de usage.csv) vive en
~/.claude/scripts/telemetry/ingest.py. Nunca debe romper el hook: si el módulo falta o falla,
se ignora en silencio (a stderr) y el hook sale con éxito.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / '.claude' / 'scripts'))

try:
    from telemetry.ingest import main
    sys.exit(main(sys.argv[1:]))
except Exception as e:
    print(f'[extract_usage] telemetry.ingest no disponible: {e}', file=sys.stderr)
    sys.exit(0)
