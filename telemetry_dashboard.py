#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import serial
from datetime import datetime
import os
from collections import deque
import time

# ------------------------------
# Configuración del puerto serial (ESP32)
# ------------------------------
# Cambia '/dev/ttyUSB0' al puerto que detectes en tu Raspberry Pi
SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 115200  # ESP32 puede trabajar a alta velocidad

# ------------------------------
# Archivo de salida en el escritorio
# ------------------------------
desktop = os.path.expanduser("~/Desktop")
filename = os.path.join(desktop, "telemetry_columns.txt")

# Crear archivo si no existe y agregar cabecera alineada
if not os.path.exists(filename):
    with open(filename, "w") as f:
        f.write(
            f"{'Timestamp':<12}"
            f"{'Speed_ft/s':>12}"
            f"{'Latitude':>15}"
            f"{'Longitude':>15}"
            f"{'Altitude_m':>12}"
            f"{'Accel_X':>10}"
            f"{'Accel_Y':>10}"
            f"{'Accel_Z':>10}\n"
        )

# ------------------------------
# Función para limpiar la terminal
# ------------------------------
def clear_screen():
    print("\033[2J\033[H", end="")

# ------------------------------
# Listas para suavizar coordenadas (opcional)
# ------------------------------
lat_history = deque(maxlen=5)
lon_history = deque(maxlen=5)

# ------------------------------
# Conexión al ESP32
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
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if not line:
                continue

            # Separar los datos: timestamp,speed,lat,lon,alt,ax,ay,az
            parts = line.split(',')
            if len(parts) != 8:
                continue  # Ignora líneas incompletas

            try:
                timestamp = parts[0]  # o datetime.now().strftime("%H:%M:%S") si ESP32 no envía timestamp
                speed_ft_s = float(parts[1])
                lat = float(parts[2])
                lon = float(parts[3])
                alt = float(parts[4])
                ax = float(parts[5])
                ay = float(parts[6])
                az = float(parts[7])
            except ValueError:
                continue  # Ignora si no se puede convertir a float

            # Promediar coordenadas para suavizar saltos (opcional)
            lat_history.append(lat)
            lon_history.append(lon)
            lat_smooth = sum(lat_history) / len(lat_history)
            lon_smooth = sum(lon_history) / len(lon_history)

            # Guardar en archivo alineado
            with open(filename, "a") as f:
                f.write(
                    f"{timestamp:<12}"
                    f"{speed_ft_s:>12.2f}"
                    f"{lat_smooth:>15.5f}"
                    f"{lon_smooth:>15.5f}"
                    f"{alt:>12.2f}"
                    f"{ax:>10.2f}"
                    f"{ay:>10.2f}"
                    f"{az:>10.2f}\n"
                )

            # Mostrar en pantalla estilo dashboard
            clear_screen()
            print("====================================")
            print("         TELEMETRY DASHBOARD        ")
            print("====================================")
            print(f"Timestamp : {timestamp}")
            print(f"Speed     : {speed_ft_s:.2f} ft/s")
            print(f"Latitude  : {lat_smooth:.5f}")
            print(f"Longitude : {lon_smooth:.5f}")
            print(f"Altitude  : {alt:.2f} m")
            print(f"Accel X   : {ax:.2f}")
            print(f"Accel Y   : {ay:.2f}")
            print(f"Accel Z   : {az:.2f}")
            print("====================================")
            print(f"Datos guardados en columnas en: {filename}")

        time.sleep(0.1)  # Pequeño retardo para no saturar CPU

except KeyboardInterrupt:
    print("\nDashboard detenido.")
    ser.close()

