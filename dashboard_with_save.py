import time
import random
from datetime import datetime
import os

desktop_path = os.path.expanduser("~/Desktop")
filename = os.path.join(desktop_path, "telemetry_columns.txt")

if not os.path.exists(filename):
    with open(filename, "w") as f:
        f.write("Timestamp\tSpeed_ft/s\tLatitude\tLongitude\tAltitude_m\tAccel_X\tAccel_Y\tAccel_Z\n")

def clear_screen():
    print("\033[2J\033[H", end="")

try:
    while True:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        speed_kmh = random.randint(0, 100)
        speed_ft_s = round(speed_kmh * 0.911344, 2)
        lat = round(-33 + random.random(), 5)
        lon = round(-70 + random.random(), 5)
        alt = round(1000 + random.random() * 50, 2)
        accel_x = round(random.random() * 2, 2)
        accel_y = round(random.random() * 2, 2)
        accel_z = round(random.random() * 2, 2)

        with open(filename, "a") as f:
            f.write(f"{timestamp}\t{speed_ft_s}\t{lat}\t{lon}\t{alt}\t{accel_x}\t{accel_y}\t{accel_z}\n")

        clear_screen()
        print("====================================")
        print("         TELEMETRY DASHBOARD        ")
        print("====================================")
        print(f"Timestamp : {timestamp}")
        print(f"Speed     : {speed_ft_s} ft/s")
        print(f"Latitude  : {lat}")
        print(f"Longitude : {lon}")
        print(f"Altitude  : {alt} m")
        print(f"Accel X   : {accel_x}")
        print(f"Accel Y   : {accel_y}")
        print(f"Accel Z   : {accel_z}")
        print("====================================")
        print(f"Datos guardados en columnas en: {filename}")

        time.sleep(1)

except KeyboardInterrupt:
    print("\nDashboard detenido.")

