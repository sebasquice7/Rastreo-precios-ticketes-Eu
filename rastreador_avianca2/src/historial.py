"""
historial.py
────────────
Guarda cada precio consultado en un CSV y permite
leer el mínimo histórico registrado.
"""

import csv
import logging
import os
from datetime import datetime

from config.settings import ARCHIVO_CSV, PRECIO_UMBRAL_EUR

log = logging.getLogger("rastreador.historial")

COLUMNAS = ["fecha", "hora", "precio_eur", "umbral_eur", "alerta_enviada"]


def guardar(precio: float, alerta_enviada: bool) -> None:
    """
    Añade una fila al CSV con la consulta de hoy.
    Crea el archivo (con cabecera) si no existe.
    """
    # Crear carpeta si no existe
    carpeta = os.path.dirname(ARCHIVO_CSV)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)

    existe = os.path.isfile(ARCHIVO_CSV)

    with open(ARCHIVO_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not existe:
            writer.writerow(COLUMNAS)
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d"),
            datetime.now().strftime("%H:%M:%S"),
            f"{precio:.2f}",
            f"{PRECIO_UMBRAL_EUR:.2f}",
            "SI" if alerta_enviada else "NO",
        ])

    log.info(f"💾 Precio guardado en {ARCHIVO_CSV}")


def precio_minimo() -> float | None:
    """
    Lee el CSV y devuelve el precio más bajo registrado.
    Devuelve None si el archivo no existe o está vacío.
    """
    if not os.path.isfile(ARCHIVO_CSV):
        return None
    try:
        with open(ARCHIVO_CSV, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            precios = [
                float(row["precio_eur"])
                for row in reader
                if row.get("precio_eur")
            ]
        return min(precios) if precios else None
    except Exception as e:
        log.warning(f"No se pudo leer el historial: {e}")
        return None
