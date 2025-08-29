import serial
import pynmea2

port = "/dev/ttyAMA0"  # update if different (not /dev/serial0 :) )
baudrate = 9600        # or 38400 / 115200 if you changed it

with serial.Serial(port, baudrate, timeout=1) as ser:
    while True:
        line = ser.readline().decode('ascii', errors='replace').strip()
        if line.startswith('$GPGGA') or line.startswith('$GPRMC') or line.startswith('$GNGGA') or line.startswith('$GNRMC'):
            msg = pynmea2.parse(line)
            if hasattr(msg, 'latitude') and hasattr(msg, 'longitude'):
                print(f"{msg.latitude},{msg.longitude}")