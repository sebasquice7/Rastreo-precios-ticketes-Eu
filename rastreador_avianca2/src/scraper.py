"""
scraper.py
──────────
Abre el sitio de Avianca con un navegador real (Selenium)
y extrae el precio del vuelo.

Usa undetected-chromedriver para evitar la detección anti-bot
de Avianca / Cloudflare.
"""

import logging
import re
from datetime import datetime

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import (
    FLIGHT_URL,
    SELECTORES_PRECIO,
    TIMEOUT_SEGUNDOS,
)

log = logging.getLogger("rastreador.scraper")


# ─────────────────────────────────────────────
#  Crear el navegador
# ─────────────────────────────────────────────

def _crear_driver() -> uc.Chrome:
    """
    Crea Chrome en modo headless (sin ventana visible)
    con configuración anti-detección.
    """
    opciones = uc.ChromeOptions()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_argument("--disable-blink-features=AutomationControlled")
    opciones.add_argument("--window-size=1440,900")
    opciones.add_argument("--lang=es-ES")
    opciones.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
    return uc.Chrome(options=opciones, use_subprocess=True)


# ─────────────────────────────────────────────
#  Limpiar texto → número
# ─────────────────────────────────────────────

def _limpiar_precio(texto: str) -> float | None:
    """
    Convierte texto como "€ 1.234,56" o "1234.56 EUR" en float 1234.56
    Soporta formato europeo (punto=miles, coma=decimal) y americano.
    """
    texto = texto.strip()
    texto = re.sub(r"[€EUReur$\s]", "", texto)

    if re.search(r"\d\.\d{3},\d", texto):        # "1.234,56" → europeo
        texto = texto.replace(".", "").replace(",", ".")
    elif re.search(r"\d,\d{2}$", texto):          # "1234,56"  → coma decimal
        texto = texto.replace(",", ".")

    texto = re.sub(r"[^\d.]", "", texto)

    try:
        return float(texto)
    except ValueError:
        return None


# ─────────────────────────────────────────────
#  Búsqueda de respaldo por XPath
# ─────────────────────────────────────────────

def _buscar_por_xpath(driver) -> float | None:
    """
    Si ningún selector CSS funciona, recorre toda la página
    buscando textos que contengan '€' con aspecto de precio.
    """
    try:
        elementos = driver.find_elements(By.XPATH, "//*[contains(text(),'€')]")
        candidatos = []
        for el in elementos:
            texto = el.text.strip()
            if len(texto) < 20 and re.search(r"\d", texto):
                precio = _limpiar_precio(texto)
                if precio and 100 < precio < 10_000:
                    candidatos.append(precio)
        if candidatos:
            return max(candidatos)   # El precio total suele ser el mayor
    except Exception:
        pass
    return None


# ─────────────────────────────────────────────
#  Función principal pública
# ─────────────────────────────────────────────

def obtener_precio() -> float | None:
    """
    Abre Avianca, espera a que carguen los resultados
    y devuelve el precio total como float (EUR).

    Returns:
        float con el precio, o None si no se pudo obtener.
    """
    log.info(f"Abriendo: {FLIGHT_URL[:70]}...")
    driver = None

    try:
        driver = _crear_driver()
        driver.get(FLIGHT_URL)
        wait = WebDriverWait(driver, TIMEOUT_SEGUNDOS)

        # Probar cada selector en orden
        for selector in SELECTORES_PRECIO:
            try:
                el = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                texto = el.text.strip() or el.get_attribute("innerText") or ""
                log.debug(f"Selector '{selector}' → '{texto}'")

                precio = _limpiar_precio(texto)
                if precio and 100 < precio < 10_000:
                    log.info(f"✅ Precio encontrado con selector '{selector}': €{precio:,.2f}")
                    return precio

            except Exception:
                continue

        # Respaldo genérico
        log.warning("Selectores CSS fallaron. Intentando búsqueda genérica...")
        precio = _buscar_por_xpath(driver)
        if precio:
            log.info(f"✅ Precio encontrado por XPath: €{precio:,.2f}")
            return precio

        # Nada funcionó — guardar captura para diagnóstico
        ruta_img = f"logs/debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        driver.save_screenshot(ruta_img)
        log.error(f"No se encontró precio. Captura guardada en: {ruta_img}")
        log.error("Revisa esa imagen para ver qué cargó el navegador.")
        return None

    except Exception as e:
        log.error(f"Error inesperado en scraper: {e}", exc_info=True)
        return None

    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass
