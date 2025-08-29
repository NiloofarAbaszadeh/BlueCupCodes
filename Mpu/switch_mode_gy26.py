import serial
import time

ser = serial.Serial("/dev/ttyUSB0", baudrate=9600, timeout=1)

# Send command to enable continuous mode
ser.write(bytes([0xC2]))
time.sleep(0.5)

print("GY-26 set to continuous mode. Try reading values now!")
