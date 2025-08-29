import serial
import time

ser = serial.Serial("/dev/ttyUSB0", baudrate=9600, timeout=1)

def read_compass():
    ser.write(b'1')
    # time.sleep(0.18)
    for _ in range(3):  # try a few times to catch the line
        line = ser.readline().decode(errors="ignore").strip()
        if line:
            try:
                return float(line)
            except ValueError:
                pass
    return None


# Set this offset if you want boat-forward = 0°
offset = 0.0  

while True:
    heading = read_compass()
    if heading is not None:
        # Apply optional offset
        heading_corrected = (heading - offset) % 360
        print(f"Compass heading: {heading:.2f}° | Corrected: {heading_corrected:.2f}°")
    else:
        print("No reading")
    # time.sleep(0.3)
