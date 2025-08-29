import smbus2
import time
import serial

# ==== MPU9250 (I²C gyro + accel) ====
I2C_BUS = 1
MPU_ADDR = 0x68
bus = smbus2.SMBus(I2C_BUS)

# Wake up MPU9250
bus.write_byte_data(MPU_ADDR, 0x6B, 0x00)

def read_word(reg):
    high = bus.read_byte_data(MPU_ADDR, reg)
    low = bus.read_byte_data(MPU_ADDR, reg+1)
    val = (high << 8) | low
    if val >= 0x8000:
        val = -((65535 - val) + 1)
    return val

# Your measured offsets
gx_offset = -1.525787353515625
gy_offset =  1.486468505859375
gz_offset = -0.779571533203125

ax_offset =  1.002569091796875
ay_offset =  1.00538037109375
az_offset = -0.02664208984375005

def read_gyro():
    gx = read_word(0x43) / 131.0 - gx_offset
    gy = read_word(0x45) / 131.0 - gy_offset
    gz = read_word(0x47) / 131.0 - gz_offset
    return gx, gy, gz

def read_accel():
    ax = read_word(0x3B) / 16384.0 - ax_offset
    ay = read_word(0x3D) / 16384.0 - ay_offset
    az = read_word(0x3F) / 16384.0 - az_offset
    return ax, ay, az

# ==== GY-26 (USB-TTL compass) ====
ser = serial.Serial("/dev/ttyUSB0", baudrate=9600, timeout=0.5)

def read_compass():
    """Query GY-26 for heading (degrees)."""
    ser.write(b'1')  # request heading
    time.sleep(0.05)  # wait for reply
    line = ser.readline().decode(errors="ignore").strip()
    try:
        if line:
            return float(line)
    except ValueError:
        return None
    return None

# ==== Complementary filter ====
print("Reading sensors... Press Ctrl+C to stop.")

yaw = 0.0
alpha = 0.98   # gyro trust factor
dt = 0.05      # loop time (s)

last_compass = 0
comp = None

while True:
    gx, gy, gz = read_gyro()
    yaw += gz * dt   # integrate corrected gyro yaw

    # poll compass every 0.3s
    if time.time() - last_compass > 0.3:
        c = read_compass()
        if c is not None:
            comp = c
        last_compass = time.time()

    # fuse with compass if available
    if comp is not None:
        yaw = alpha * (yaw + gz * dt) + (1 - alpha) * comp

    yaw %= 360
    print(f"Yaw est: {yaw:.2f}° | Compass: {comp}")
    time.sleep(dt)
