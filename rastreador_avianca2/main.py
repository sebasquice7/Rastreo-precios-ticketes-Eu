"""
main.py
───────
Punto de entrada. Ejecuta: python3 main.py
"""

import logging
import os
import sys
import time

import schedule

from config.settings import (
    ARCHIVO_LOG,
    HORA_EJECUCION,
    PRECIO_ALERTA_ALTA_EUR,
    PRECIO_UMBRAL_EUR,
)
from src.historial    import guardar, precio_minimo
from src.notificador  import enviar_alerta_baja, enviar_alerta_alta
from src.scraper      import obtener_precio

os.makedirs("logs", exist_ok=True)
os.makedirs("datos", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(ARCHIVO_LOG, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("rastreador")


def revisar_precio() -> None:
    log.info("=" * 52)
    log.info("  INICIANDO REVISIÓN DE PRECIO")
    log.info("=" * 52)

    precio_actual = obtener_precio()

    if precio_actual is None:
        log.warning("⚠️  No se pudo obtener el precio hoy. Reintentará mañana.")
        return

    minimo = precio_minimo()

    log.info(f"💵 Precio actual:     €{precio_actual:,.2f}")
    log.info(f"🟢 Umbral baja:       €{PRECIO_UMBRAL_EUR:,.2f}")
    log.info(f"🔴 Umbral sube:       €{PRECIO_ALERTA_ALTA_EUR:,.2f}")
    if minimo:
        log.info(f"📉 Mínimo histórico: €{minimo:,.2f}")

    alerta_enviada = False

    if precio_actual <= PRECIO_UMBRAL_EUR:
        log.info("🚨 PRECIO POR DEBAJO DEL UMBRAL — enviando alerta de BAJA...")
        alerta_enviada = enviar_alerta_baja(precio_actual, minimo)

    elif precio_actual >= PRECIO_ALERTA_ALTA_EUR:
        log.info("🚨 PRECIO POR ENCIMA DEL UMBRAL — enviando alerta de SUBIDA...")
        alerta_enviada = enviar_alerta_alta(precio_actual)

    else:
        log.info(f"✋ Precio dentro del rango normal. Sin alerta.")

    guardar(precio_actual, alerta_enviada)
    log.info("✅ Revisión completada.\n")


def main() -> None:
    log.info("━" * 52)
    log.info("  RASTREADOR DE TIQUETES AVIANCA — CLO → MAD")
    log.info("━" * 52)
    log.info(f"  Revisión diaria:    {HORA_EJECUCION}")
    log.info(f"  Alerta si BAJA de:  €{PRECIO_UMBRAL_EUR:,.2f}")
    log.info(f"  Alerta si SUBE de:  €{PRECIO_ALERTA_ALTA_EUR:,.2f}")
    log.info("  Presiona Ctrl+C para detener.")
    log.info("━" * 52 + "\n")

    revisar_precio()

    schedule.every().day.at(HORA_EJECUCION).do(revisar_precio)

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    main()
