"""
notificador.py
──────────────
Envía emails de alerta cuando el precio baja del umbral mínimo
o sube por encima del umbral máximo.
"""

import logging
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from config.settings import (
    EMAIL_CONTRASENA,
    EMAIL_DESTINATARIO,
    EMAIL_REMITENTE,
    FECHAS,
    FLIGHT_URL,
    PRECIO_UMBRAL_EUR,
    PRECIO_ALERTA_ALTA_EUR,
    RUTA,
    VUELOS,
)

log = logging.getLogger("rastreador.notificador")


def _enviar(asunto: str, cuerpo_html: str) -> bool:
    """Función base para enviar cualquier email."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = asunto
        msg["From"]    = EMAIL_REMITENTE
        msg["To"]      = EMAIL_DESTINATARIO
        msg.attach(MIMEText(cuerpo_html, "html", "utf-8"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(EMAIL_REMITENTE, EMAIL_CONTRASENA)
            servidor.sendmail(EMAIL_REMITENTE, EMAIL_DESTINATARIO, msg.as_string())

        log.info(f"📧 Email enviado a {EMAIL_DESTINATARIO}")
        return True

    except smtplib.SMTPAuthenticationError:
        log.error("❌ Error de autenticación Gmail. Verifica EMAIL_REMITENTE y EMAIL_CONTRASENA.")
        log.error("   Recuerda: debes usar App Password, no tu contraseña normal de Gmail.")
        return False
    except Exception as e:
        log.error(f"❌ Error al enviar email: {e}")
        return False


def enviar_alerta_baja(precio_actual: float, precio_minimo: float | None) -> bool:
    """Email cuando el precio baja del umbral mínimo — momento de comprar."""
    ahora = datetime.now().strftime("%d/%m/%Y %H:%M")
    historico_txt = f"Mínimo histórico: €{precio_minimo:,.2f}" if precio_minimo else ""

    asunto = f"✈️ ¡BAJA! Tiquete CLO→MAD a €{precio_actual:,.2f} — ¡Compra ahora!"

    cuerpo_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333; max-width: 600px; margin: auto;">
        <div style="background: #2a9d4e; padding: 20px; border-radius: 8px 8px 0 0;">
            <h2 style="color: white; margin: 0;">✈️ ¡El precio bajó!</h2>
            <p style="color: #c8f7d8; margin: 4px 0 0;">Tiquete Cali → Madrid por debajo de tu umbral</p>
        </div>
        <div style="border: 1px solid #ddd; border-top: none; border-radius: 0 0 8px 8px; padding: 24px;">
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px;">
                <tr style="background: #f0faf4;">
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold; width: 38%;">Ruta</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{RUTA}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Vuelos</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{VUELOS}</td>
                </tr>
                <tr style="background: #f0faf4;">
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Fechas tentativas</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{FECHAS}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">💰 Precio actual</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">
                        <span style="font-size: 1.6em; color: #2a9d4e; font-weight: bold;">€{precio_actual:,.2f}</span>
                    </td>
                </tr>
                <tr style="background: #f0faf4;">
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Tu umbral mínimo</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">
                        €{PRECIO_UMBRAL_EUR:,.2f}
                        {"&nbsp;&nbsp;<span style='color:#888; font-size:0.9em;'>" + historico_txt + "</span>" if historico_txt else ""}
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Consultado el</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{ahora}</td>
                </tr>
            </table>
            <a href="{FLIGHT_URL}"
               style="display: inline-block; background: #2a9d4e; color: white;
                      padding: 14px 28px; text-decoration: none; border-radius: 6px;
                      font-weight: bold; font-size: 1.05em;">
                🎯 Ver tiquete ahora en Avianca
            </a>
            <p style="color: #aaa; font-size: 0.8em; margin-top: 24px;">
                El precio puede variar al momento de comprar. Verifica en el sitio oficial.
            </p>
        </div>
    </body>
    </html>
    """
    return _enviar(asunto, cuerpo_html)


def enviar_alerta_alta(precio_actual: float) -> bool:
    """Email cuando el precio sube por encima del umbral máximo — momento de esperar."""
    ahora = datetime.now().strftime("%d/%m/%Y %H:%M")

    asunto = f"⚠️ SUBE: Tiquete CLO→MAD llegó a €{precio_actual:,.2f} — Espera"

    cuerpo_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333; max-width: 600px; margin: auto;">
        <div style="background: #e63946; padding: 20px; border-radius: 8px 8px 0 0;">
            <h2 style="color: white; margin: 0;">⚠️ ¡El precio subió!</h2>
            <p style="color: #ffd0d0; margin: 4px 0 0;">Tiquete Cali → Madrid por encima de tu umbral máximo</p>
        </div>
        <div style="border: 1px solid #ddd; border-top: none; border-radius: 0 0 8px 8px; padding: 24px;">
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px;">
                <tr style="background: #fff5f5;">
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold; width: 38%;">Ruta</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{RUTA}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Vuelos</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{VUELOS}</td>
                </tr>
                <tr style="background: #fff5f5;">
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Fechas tentativas</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{FECHAS}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">💸 Precio actual</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">
                        <span style="font-size: 1.6em; color: #e63946; font-weight: bold;">€{precio_actual:,.2f}</span>
                    </td>
                </tr>
                <tr style="background: #fff5f5;">
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Tu umbral máximo</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">€{PRECIO_ALERTA_ALTA_EUR:,.2f}</td>
                </tr>
                <tr>
                    <td style="padding: 10px 14px; border: 1px solid #eee; font-weight: bold;">Consultado el</td>
                    <td style="padding: 10px 14px; border: 1px solid #eee;">{ahora}</td>
                </tr>
            </table>
            <p style="background: #fff3cd; padding: 14px; border-radius: 6px; font-size: 0.95em;">
                💡 <strong>Recomendación:</strong> El precio está caro. Espera unos días antes de comprar.
            </p>
            <a href="{FLIGHT_URL}"
               style="display: inline-block; background: #e63946; color: white;
                      padding: 14px 28px; text-decoration: none; border-radius: 6px;
                      font-weight: bold; font-size: 1.05em;">
                Ver tiquete en Avianca
            </a>
            <p style="color: #aaa; font-size: 0.8em; margin-top: 24px;">
                El precio puede variar al momento de comprar. Verifica en el sitio oficial.
            </p>
        </div>
    </body>
    </html>
    """
    return _enviar(asunto, cuerpo_html)
