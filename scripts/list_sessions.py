#!/usr/bin/env python3
"""
List work sessions ordered by last activity (fecha_fin DESC, then mtime).
Reads YAML frontmatter from <SESSIONS_DIR>/*.md files.
"""
import os
import re
import sys
from pathlib import Path
from datetime import datetime

SESSIONS_DIR = Path(__file__).resolve().parent.parent / 'docs/sessions'
TZ_LABEL = os.environ.get('TZ_LABEL', 'ART')
DATE_FORMATS = [
    f'%Y-%m-%d %H:%M {TZ_LABEL}',
    '%Y-%m-%d %H:%M',
    '%Y-%m-%d',
]


def parse_frontmatter(text):
    match = re.match(r'^---\n(.*?)\n---', text, re.DOTALL)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ':' in line:
            key, _, value = line.partition(':')
            data[key.strip()] = value.strip()
    return data


def parse_date(s):
    if not s or s.strip() in ('(activa)', ''):
        return datetime.max
    s = s.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime.min


def sort_key(item):
    fm, mtime = item
    fecha_fin = fm.get('fecha_fin', '')
    if fecha_fin.strip() == '(activa)':
        return (2, datetime.max)  # active sessions always first
    d = parse_date(fecha_fin)
    if d == datetime.min:
        return (1, datetime.fromtimestamp(mtime))
    return (1, d)


def main():
    if not SESSIONS_DIR.exists():
        print('No hay sesiones registradas todavía.')
        print()
        print('N. Crear nueva sesión')
        return

    entries = []
    for path in SESSIONS_DIR.glob('*.md'):
        if path.name.startswith('_'):
            continue  # plantillas (_TEMPLATE.md), no son sesiones
        text = path.read_text(encoding='utf-8')
        fm = parse_frontmatter(text)
        if fm.get('alias'):
            entries.append((fm, path.stat().st_mtime, path))

    if not entries:
        print('No hay sesiones registradas todavía.')
        print()
        print('N. Crear nueva sesión')
        return

    entries.sort(key=lambda x: sort_key((x[0], x[1])), reverse=True)

    print('Sesiones disponibles:\n')
    for i, (fm, mtime, path) in enumerate(entries, 1):
        alias = fm.get('alias', path.stem)
        estado = fm.get('estado', '?')
        fecha_inicio = fm.get('fecha_inicio', '?')
        fecha_fin = fm.get('fecha_fin', '?')
        descripcion = fm.get('descripcion', '')

        mod_label = 'Activa desde' if estado == 'activa' else 'Última actividad'
        mod_value = fecha_inicio if estado == 'activa' else fecha_fin

        print(f'{i}. {alias}')
        print(f'   Inicio: {fecha_inicio}  |  {mod_label}: {mod_value}  |  {estado}')
        if descripcion:
            print(f'   {descripcion}')
        print()

    print('N. Crear nueva sesión')


if __name__ == '__main__':
    main()
