"""Utilidades comunes para descargar archivos CSV desde la API."""

import csv
import io
import re
import unicodedata
from collections.abc import Iterable

from fastapi import Response


def csv_cell(value: object) -> object:
    """Evita que Excel/Sheets interpreten como fórmula un texto que empieza
    por =, +, - o @ (CSV injection, OWASP)."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def slugify(text: str, fallback: str) -> str:
    """Nombre de archivo seguro: sin tildes ni símbolos ("Tienda Ágil" -> "tienda-agil")."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-") or fallback


def to_csv(rows: Iterable[Iterable[object]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    for row in rows:
        writer.writerow([csv_cell(value) for value in row])
    # BOM para que Excel abra bien las tildes.
    return "﻿" + buffer.getvalue()


def attachment(content: str, media_type: str, filename: str) -> Response:
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
