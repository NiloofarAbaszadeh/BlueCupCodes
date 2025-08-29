import serial
import time

# Open your USB-TTL serial (adjust ttyUSB0 if needed)
ser = serial.Serial("/dev/ttyUSB0", baudrate=9600, timeout=1)

def send_command(byte_val):
    ser.write(bytes([byte_val]))
    time.sleep(0.1)

print(">>> Starting GY-26 calibration <<<")
print("Step 1: Entering calibration mode...")
send_command(0xC0)  # enter calibration

print("Now slowly rotate the compass in all directions (2–3 turns).")
print("Keep going for ~20 seconds...")

time.sleep(20)  # give you time to rotate the sensor

print("Step 2: Saving calibration and exiting...")
send_command(0xC1)  # save calibration

print("Calibration complete! Now try reading heading again.")
