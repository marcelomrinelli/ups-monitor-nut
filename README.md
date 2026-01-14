# UPS Monitor con Raspberry Pi

Sistema de monitoreo de UPS usando:

- Network UPS Tools (NUT)
- Python
- MQTT
- Telegram
- Raspberry Pi

## Funciones
- Lectura de estado de UPS
- Publicación por MQTT
- Alertas automáticas ante corte de energía
- Arranque automático con systemd

## Requisitos
- Raspberry Pi
- UPS compatible con NUT
- Python 3.9+
- NUT configurado

## Ejecución
```bash
python ups_monitor.py
