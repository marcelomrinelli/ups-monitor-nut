#!/usr/bin/env python3

import subprocess
import time
import smtplib
from email.mime.text import MIMEText
import paho.mqtt.client as mqtt
from datetime import datetime
import requests
# ---------------- CONFIGURACIÓN ----------------

UPS_NAME = "ups"
UPS_HOST = "localhost"

MQTT_BROKER = "mjm.duckdns.org"
MQTT_PORT = 1883
MQTT_TOPIC = "ups/lyonn/status"

EMAIL_FROM = "botanicoposadosinv@gmail.com"
EMAIL_TO = "marcelojmarinelli@gmail.com"
SMTP_SERVER = "localhost"   # usa postfix local
SMTP_PORT = 25

INTERVALO = 180  # 3 minutos

TELEGRAM_TOKEN = "8002529204:AAErDJTJYL7m5QHigYBCQtDI0HBNC5i6P0I"
TELEGRAM_CHAT_ID = "8415351078"

# ----------------------------------------------

ultimo_estado = None

def leer_ups():
    try:
        result = subprocess.check_output(
            ["upsc", f"{UPS_NAME}@{UPS_HOST}"],
            stderr=subprocess.STDOUT,
            text=True
        )
        data = {}
        for line in result.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                data[k.strip()] = v.strip()
        return data
    except Exception as e:
        return {"error": str(e)}

def enviar_mail(asunto, mensaje):
    try:
        msg = MIMEText(mensaje)
        msg["Subject"] = asunto
        msg["From"] = EMAIL_FROM
        msg["To"] = EMAIL_TO

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(
                "botanicoposadasinv@gmail.com",
                "axzd dkav stbt bkpi"
            )
            s.send_message(msg)

        print("📧 Alarma enviada por mail")

    except Exception as e:
        print("❌ Error enviando mail:", e)


def enviar_telegram(mensaje):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": mensaje
        }
        requests.post(url, data=payload, timeout=10)
        print("📲 Alerta enviada por Telegram")
    except Exception as e:
        print("❌ Error Telegram:", e)

def publicar_mqtt(payload):
    try:
        client = mqtt.Client()
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.publish(MQTT_TOPIC, payload)
        client.disconnect()
    except Exception as e:
        print("❌ Error MQTT:", e)

# ---------------- BUCLE PRINCIPAL ----------------

print("🔌 Monitor UPS iniciado")

while True:
    datos = leer_ups()
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if "error" in datos:
        print(f"[{ahora}] ❌ Error leyendo UPS: {datos['error']}")
        time.sleep(INTERVALO)
        continue

    estado = datos.get("ups.status", "UNKNOWN")
    voltaje = datos.get("input.voltage", "N/A")
    bateria = datos.get("battery.charge", "N/A")

    mensaje = (
        f"Fecha: {ahora}\n"
        f"Estado UPS: {estado}\n"
        f"Voltaje entrada: {voltaje} V\n"
        f"Batería: {bateria} %"
    )

    print("──────── UPS STATUS ────────")
    print(mensaje)
    print("────────────────────────────")

    # Publicar por MQTT
    publicar_mqtt(mensaje)

    # Detectar cambio a OFFLINE
    if ultimo_estado is not None:
        if "OB" in estado and "OB" not in ultimo_estado:
            enviar_mail(
                "⚠️ ALERTA UPS – Corte de energía",
                f"La UPS pasó a modo batería (OFFLINE)\n\n{mensaje}"
            )
        enviar_telegram(
              f"⚠️ ALERTA UPS\n\n"
              f"Estado: {estado}\n"
              f"Voltaje: {voltaje} V\n"
              f"Batería: {bateria} %\n"
              f"Hora: {ahora}"
        )
      
    ultimo_estado = estado
    time.sleep(INTERVALO)

