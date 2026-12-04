"""Convierte una hoja de un .xlsx a CSV usando solo la stdlib (HANK-TECH-181).

Uso: python3 scripts/xlsx_a_csv.py <xlsx> [--hoja datos] [--out <csv>]
"""

import argparse
import csv
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
NS_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
NS_PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def _col_index(ref: str) -> int:
    letras = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for c in letras:
        n = n * 26 + ord(c) - 64
    return n - 1


def _shared_strings(zf: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    out = []
    with zf.open("xl/sharedStrings.xml") as f:
        for _, el in ET.iterparse(f):
            if el.tag == NS + "si":
                out.append("".join(t.text or "" for t in el.iter(NS + "t")))
                el.clear()
    return out


def _ruta_hoja(zf: zipfile.ZipFile, hoja: str) -> str:
    wb = ET.fromstring(zf.read("xl/workbook.xml"))
    rid = None
    nombres = []
    for s in wb.iter(NS + "sheet"):
        nombres.append(s.get("name"))
        if s.get("name") == hoja:
            rid = s.get(NS_REL + "id")
    if rid is None:
        raise SystemExit(f"Hoja '{hoja}' no encontrada. Disponibles: {nombres}")
    rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    for r in rels.iter(NS_PKG + "Relationship"):
        if r.get("Id") == rid:
            target = r.get("Target")
            return target.lstrip("/") if target.startswith("/") else "xl/" + target
    raise SystemExit(f"Relación {rid} no encontrada en workbook.xml.rels")


def convertir(xlsx: Path, hoja: str, out: Path) -> tuple[int, int]:
    tmp = out.with_name(out.name + ".tmp")
    filas = 0
    ncols = 0
    with zipfile.ZipFile(xlsx) as zf:
        shared = _shared_strings(zf)
        ruta = _ruta_hoja(zf, hoja)
        with zf.open(ruta) as f, open(tmp, "w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo)
            for _, el in ET.iterparse(f):
                if el.tag != NS + "row":
                    continue
                fila: list[str] = []
                for c in el.iter(NS + "c"):
                    idx = _col_index(c.get("r"))
                    fila.extend([""] * (idx - len(fila)))
                    t = c.get("t")
                    if t == "inlineStr":
                        val = "".join(x.text or "" for x in c.iter(NS + "t"))
                    else:
                        v = c.find(NS + "v")
                        val = "" if v is None or v.text is None else v.text
                        if t == "s" and val != "":
                            val = shared[int(val)]
                    fila.append(val)
                ncols = max(ncols, len(fila))
                w.writerow(fila)
                filas += 1
                el.clear()
    os.replace(tmp, out)
    return filas, ncols


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("xlsx", type=Path)
    ap.add_argument("--hoja", default="datos")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    out = a.out or a.xlsx.with_suffix(".csv")
    filas, ncols = convertir(a.xlsx, a.hoja, out)
    print(f"{out}: {filas} filas (incl. header), {ncols} columnas", file=sys.stdout)


if __name__ == "__main__":
    main()
