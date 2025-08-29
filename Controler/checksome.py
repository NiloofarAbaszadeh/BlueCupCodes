import socket
import serial
import struct
import json  # به‌جای ast
import pygame
import time

# ---------------- Serial config ----------------
ser = None
try:
    ser = serial.Serial(
        port='/dev/ttyUSB0',
        baudrate=115200,
        bytesize=serial.EIGHTBITS,
        parity=serial.PARITY_NONE,
        stopbits=serial.STOPBITS_ONE,
        timeout=0.5
    )
    print("STM32 serial connected")
except Exception as e:
    print(f"no stm connection detected: {e}")

# ---------------- UDP config ----------------
RPI_IP = "0.0.0.0"
RPI_PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((RPI_IP, RPI_PORT))
print(f"Listening for joystick commands on port {RPI_PORT}...")

clock = pygame.time.Clock()

# ---------------- CRC function ----------------
def crc16_ccitt(data: bytes, poly=0x1021, init_crc=0xFFFF) -> int:
    crc = init_crc
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) & 0xFFFF) ^ poly
            else:
                crc = (crc << 1) & 0xFFFF
    return crc

# ---------------- helpers ----------------
def clamp(v, lo, hi): return lo if v < lo else hi if v > hi else v

alpha = 0.3
prev_FL = prev_FR = prev_RL = prev_RR = 0

def scale_and_filter(raw, prev):
    # raw را اگر -1..1 است به -1000..1000 ببریم؛ اگر همین الان -1000..1000 است همان را می‌گیریم
    if isinstance(raw, float) or abs(raw) <= 1.0:
        scaled = int(clamp(raw * 1000, -1000, 1000))
    else:
        scaled = int(clamp(raw, -1000, 1000))
    # low-pass
    return int(alpha * scaled + (1 - alpha) * prev)

# ---------------- Packet creator ----------------
def create_packet(packet_id, system_state, gear,
                  thruster_FL, thruster_FR, thruster_RL, thruster_RR):
    header1 = 0xAA
    header2 = 0x55
    payload = struct.pack('>BBBhhhh',
                          packet_id & 0xFF,
                          system_state & 0xFF,
                          gear & 0xFF,
                          int(thruster_FL),
                          int(thruster_FR),
                          int(thruster_RL),
                          int(thruster_RR))
    crc = crc16_ccitt(payload)
    return struct.pack('>BB', header1, header2) + payload + struct.pack('>H', crc)

# ---------------- Main loop ----------------
try:
    i = 0
    gear = 0
    last_print = time.time()
    while True:
        data, addr = sock.recvfrom(1024)
        try:
            # انتظار JSON: {"axes":[...], "buttons":[...], "hat":[x,y]}
            joystick_data = json.loads(data.decode())
        except Exception as e:
            print(f"Invalid data format: {e}")
            continue

        axes = joystick_data.get("axes", [0,0,0,0,0,0])
        buttons = joystick_data.get("buttons", [])
        # axes index safety
        a1 = axes[1] if len(axes) > 1 else 0.0
        a3 = axes[3] if len(axes) > 3 else 0.0

        # سیستم: پیش‌فرض دستی
        system_control = 2
        # مثال اضطراری با یک دکمه خاص (قابل تغییر)
        if buttons and buttons[0] == 15:
            system_control = 3

        # گیربکس از دکمه 0..3 -> 1..4، غیر از آن 0 (neutral)
        if buttons:
            b0 = buttons[0]
            gear = b0 + 1 if b0 in (0,1,2,3) else 0

        # پردازش تراستر (int در بازه ±1000 + فیلتر)
        FL = scale_and_filter(a1, prev_FL)
        FR = scale_and_filter(a3, prev_FR)
        RL = scale_and_filter(a1, prev_RL)
        RR = scale_and_filter(a3, prev_RR)
        prev_FL, prev_FR, prev_RL, prev_RR = FL, FR, RL, RR

        packet = create_packet(i, system_control, gear, FL, FR, RL, RR)

        if ser and ser.writable():
            ser.write(packet)

        # چاپ سبک هر ~0.2s برای دیباگ
        now = time.time()
        if now - last_print > 0.2:
            print(f"ID:{i:3d} SYS:{system_control} GEAR:{gear} FL:{FL:5d} FR:{FR:5d} RL:{RL:5d} RR:{RR:5d}")
            last_print = now

        i = (i + 1) % 256
        clock.tick(30)

except KeyboardInterrupt:
    print("Exiting...")
finally:
    sock.close()
    try:
        if ser and ser.is_open:
            ser.close()
    except:
        pass