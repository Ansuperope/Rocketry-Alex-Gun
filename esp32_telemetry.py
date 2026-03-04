#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import serial
from datetime import datetime
import os
import time

# ------------------------------
# Configuración del puerto serial
# ------------------------------
SERIAL_PORT = '/dev/ttyACM0'   # Cambia si tu ESP32 tiene otro puerto
BAUD_RATE = 115200

# ------------------------------
# Archivo de salida en el escritorio
# ------------------------------
desktop = os.path.expanduser("~/Desktop")
output_file = os.path.join(desktop, "telemetry_columns.txt")

# Crear archivo si no existe y agregar cabecera
if not os.path.exists(output_file):
    with open(output_file, 'w') as f:
        f.write("Timestamp,Speed_ft/s,Latitude,Longitude,Altitude_m,Accel_X,Accel_Y,Accel_Z\n")

# ------------------------------
# Función para convertir km/h a ft/s
# ------------------------------
def kmh_to_ftps(speed_kmh):
    return speed_kmh * 1000 / 3600 * 3.28084  # km/h → m/s → ft/s

# ------------------------------
# Función para procesar una línea del ESP32
# ------------------------------
def process_line(line):
    line = line.strip()
    if not line:
        return

    parts = line.split(',')
    if len(parts) != 8:
        print("Línea inválida:", line)
        return

    # Timestamp del ESP32 o de respaldo Pi
    timestamp = parts[0] if parts[0] else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        speed_ftps = kmh_to_ftps(float(parts[1]))
        lat = float(parts[2])
        lon = float(parts[3])
        alt = float(parts[4])
        ax = float(parts[5])
        ay = float(parts[6])
        az = float(parts[7])
    except ValueError:
        print("Error de conversión en línea:", line)
        return

    # Mostrar en HUD (terminal simulada)
    print(f"[{timestamp}] Speed: {speed_ftps:.2f} ft/s | Lat: {lat:.5f} Lon: {lon:.5f} Alt: {alt} m | Accel: ({ax}, {ay}, {az})")

    # Guardar en archivo
    with open(output_file, 'a') as f:
        f.write(f"{timestamp},{speed_ftps:.2f},{lat},{lon},{alt},{ax},{ay},{az}\n")

# ------------------------------
# Conexión al puerto serial
# ------------------------------
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print("Conectado al ESP32 en", SERIAL_PORT)
except serial.SerialException:
    print("No se pudo abrir el puerto serial", SERIAL_PORT)
    exit(1)

# ------------------------------
# Loop principal
# ------------------------------
try:
    while True:
        if ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore')
            process_line(line)
        time.sleep(0.01)  # evita consumir 100% CPU
except KeyboardInterrupt:
    print("Cerrando programa...")
    ser.close()

