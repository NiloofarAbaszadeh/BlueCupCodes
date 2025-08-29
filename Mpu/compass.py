import serial
import time

DECLINATION = 5.5  # replace with your local declination

ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)

while True:
    ser.write(b'1')
    data = ser.readline().decode(errors="ignore").strip().split(".")
    if len(data[0]) > 0:
        heading = int(data[0]) % 360
        heading_corrected = (heading + DECLINATION) % 360
        print(f"Raw: {heading}, Corrected: {heading_corrected}")
    else:
        print("nothing")
    time.sleep(0.02)
