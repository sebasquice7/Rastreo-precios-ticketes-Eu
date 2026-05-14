# ✈️ Rastreador de Precios — Avianca CLO → MAD

Revisa el precio de tu tiquete todos los días a las 6:00 AM
y te envía un email si baja del umbral que definas.

---

## 📁 Estructura del proyecto

```
rastreador_avianca/
│
├── main.py                  ← EJECUTAS ESTE
│
├── config/
│   └── settings.py          ← CONFIGURAS ESTE (precio umbral, email)
│
├── src/
│   ├── scraper.py           ← Abre Avianca y extrae el precio
│   ├── notificador.py       ← Envía el email de alerta
│   └── historial.py         ← Guarda precios en CSV
│
├── logs/                    ← Se crea solo al ejecutar
│   ├── rastreador.log
│   └── debug_*.png          ← Capturas si algo falla
│
├── datos/                   ← Se crea solo al ejecutar
│   └── historial_precios.csv
│
└── requirements.txt
```

---

## 🚀 Pasos para ejecutar

### 1. Abrir en VS Code
Arrastra la carpeta `rastreador_avianca/` a VS Code  
o haz File → Open Folder → selecciona esa carpeta.

---

### 2. Instalar dependencias
Abre la terminal integrada de VS Code (`Ctrl + ñ` en Windows / `Ctrl + \`` en Mac)  
y ejecuta:

```bash
pip install -r requirements.txt
```

---

### 3. Configurar (edita `config/settings.py`)

Abre ese archivo y cambia estas 3 cosas:

**a) Precio umbral** — mira cuánto vale el tiquete hoy en Avianca y ponlo:
```python
PRECIO_UMBRAL_EUR = 650.0   # ← tu valor en euros
```

**b) Tu Gmail:**
```python
EMAIL_REMITENTE    = "tu_correo@gmail.com"
EMAIL_CONTRASENA   = "xxxx xxxx xxxx xxxx"   # App Password (ver abajo)
EMAIL_DESTINATARIO = "tu_correo@gmail.com"
```

**Cómo obtener el App Password de Gmail:**
1. Ve a [myaccount.google.com/security](https://myaccount.google.com/security)
2. Activa **Verificación en 2 pasos**
3. Busca **Contraseñas de aplicaciones**
4. Selecciona "Correo" → "Windows" → **Generar**
5. Copia los 16 caracteres que aparecen y pégalos en `EMAIL_CONTRASENA`

---

### 4. Ejecutar
En la terminal de VS Code:

```bash
python main.py
```

Al arrancar verás algo así:
```
2027-01-15 06:00:00  INFO     ════════════════════════════
2027-01-15 06:00:00  INFO       INICIANDO REVISIÓN DE PRECIO
2027-01-15 06:00:01  INFO     Abriendo: https://booking.avianca.com/...
2027-01-15 06:00:18  INFO     ✅ Precio encontrado: €712.00
2027-01-15 06:00:18  INFO     💵 Precio actual:    €712.00
2027-01-15 06:00:18  INFO     🎯 Tu umbral:        €650.00
2027-01-15 06:00:18  INFO     ✋ Precio €62.00 por encima del umbral.
2027-01-15 06:00:18  INFO     💾 Precio guardado en datos/historial_precios.csv
```

---

## ⚠️ Si el scraper no encuentra el precio

Revisa `logs/debug_YYYYMMDD_HHMMSS.png` — es una captura de lo que vio el navegador.

**Solución:** Abre el tiquete en Chrome → clic derecho en el precio → Inspeccionar  
→ clic derecho en el elemento → Copy → **Copy selector**  
→ pega ese selector al principio de la lista `SELECTORES_PRECIO` en `settings.py`

---

## 💡 Mantenerlo corriendo siempre (opcional)

**Windows** — sin que cierres la terminal:
```bash
pythonw main.py
```

**Mac/Linux** — en segundo plano:
```bash
nohup python main.py &
```
