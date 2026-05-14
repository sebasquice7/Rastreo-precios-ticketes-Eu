# ══════════════════════════════════════════════
#  CONFIGURACIÓN CENTRAL — Edita solo este archivo
# ══════════════════════════════════════════════

FLIGHT_URL = (
    "https://booking.avianca.com/av/booking/metasearch"
    "?departureDate=2027-04-01"
    "&returnDate=2027-04-26"
    "&fromFlights=AV14"
    "&toFlights=AV11,AV9221"
    "&from=CLO&to=MAD"
    "&nbAdults=1&nbYoungs=0&nbChildren=0&nbInfants=0"
    "&language=ES&pointOfSale=ES&backend=PRD"
    "&utm_source=skyscanner&utm_medium=cpc"
    "&tripType=round-trip"
)

# ── Umbrales de precio ─────────────────────────────────────────────
# Alerta BAJA: te avisa cuando el precio cae POR DEBAJO de este valor
PRECIO_UMBRAL_EUR = 535.0

# Alerta ALTA: te avisa cuando el precio sube POR ENCIMA de este valor
PRECIO_ALERTA_ALTA_EUR = 700.0

# ── Detalles del vuelo (solo para el email) ────────────────────────
RUTA   = "CLO (Cali) → MAD (Madrid) → CLO"
VUELOS = "AV14 (ida) / AV11 + AV9221 (regreso)"
FECHAS = "01 Abr 2027 – 26 Abr 2027"

# ── Email ──────────────────────────────────────────────────────────
EMAIL_REMITENTE    = "sebasquice@gmail.com"
EMAIL_CONTRASENA   = "ybbubdidlczptbjk"
EMAIL_DESTINATARIO = "sebasquice@gmail.com"

# ── Horario ────────────────────────────────────────────────────────
HORA_EJECUCION = "06:00"

# ── Archivos ───────────────────────────────────────────────────────
ARCHIVO_CSV = "datos/historial_precios.csv"
ARCHIVO_LOG = "logs/rastreador.log"

# ── Scraper ────────────────────────────────────────────────────────
TIMEOUT_SEGUNDOS = 40

SELECTORES_PRECIO = [
    "span.amount.amount-branded-fare.is-economy-class",
    "span.amount.amount-branded-fare",
    "span.amount",
    "[data-testid='total-price']",
    "[class*='TotalPrice']",
    "[class*='total-price']",
]
