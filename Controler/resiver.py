import socket
import ast
import pygame
import RPi.GPIO as GPIO
import time

# Define pins for each thruster (BCM mode)
THRUSTER_PINS = {
    "T1": 18,  # Thruster 1
    "T2": 12,  # Thruster 2
    "T3": 13,  # Thruster 3
    "T4": 19   # Thruster 4
}

GPIO.setmode(GPIO.BCM)

# Create PWM objects
pwm_channels = {}
for name, pin in THRUSTER_PINS.items():
    GPIO.setup(pin, GPIO.OUT)
    pwm = GPIO.PWM(pin, 50)  # 50 Hz
    pwm.start(0)
    pwm_channels[name] = pwm

def set_pulsewidth(thruster, pulse_us):
    """Set pulse width (µs) for one thruster"""
    duty = (pulse_us / 20000.0) * 100.0
    pwm_channels[thruster].ChangeDutyCycle(duty)

def set_all(pulse_us):
    """Set same pulse width for all thrusters"""
    for pwm in pwm_channels.values():
        duty = (pulse_us / 20000.0) * 100.0
        pwm.ChangeDutyCycle(duty)

# ---------------- UDP config ----------------
RPI_IP = "0.0.0.0"
RPI_PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((RPI_IP, RPI_PORT))
print(f"Listening for joystick commands on port {RPI_PORT}...")

clock = pygame.time.Clock()

# ---------------- Main loop ----------------
try:
    i = 0
    gear = 0
    print("Initializing all thrusters at neutral (1500 µs)")
    # time.sleep(2)
    set_all(1500)
    # time.sleep(2)

    while True:
        data, addr = sock.recvfrom(1024)
        try:
            joystick_data = ast.literal_eval(data.decode())
        except:
            print("Invalid data format")
            continue

        axes = joystick_data.get("axis", [0.0, 0.0])
        buttons = joystick_data.get("buttons", [])
        hat = joystick_data.get("hat", (0, 0))

        axes_left = joystick_data['axes'][1]
        axes_right = joystick_data['axes'][3]

        system_control = 2
        if buttons != [] and buttons[0] == 15:
            system_control = 2
        elif joystick_data['axes'][4] == 1000 and joystick_data['axes'][5] == 1000:
            system_control = 3

        if (buttons != []):
            match buttons[0]:
                case 0:
                    gear = buttons[0] + 1
                case 1:
                    gear = buttons[0] + 1
                case 2:
                    gear = buttons[0] + 1
                case 3:
                    gear = buttons[0] + 1
                case 5:
                    system_control = 3
                    gear = 0
                case 9:
                    if gear > 1:
                        gear = gear - 1
                case 10: 
                    if gear < 4:
                        gear = gear + 1  
                case 15:
                    system_control = 2  
                    gear = 0
                case _: 
                    print("exaption")
                    
        # Thruster values (example: using raw joystick axes)
        thruster_FL = int(1500 + (- axes_left * gear / 8))
        thruster_FR = int(1500 + (axes_right * gear / 8))
        thruster_RL = int(1500 + (axes_left * gear / 8))
        thruster_RR = int(1500 + (- axes_right * gear / 8))

        print(f"sending data {i}")
        set_pulsewidth("T1", thruster_FL) #right inside
        set_pulsewidth("T3", thruster_FR) #left
        set_pulsewidth("T2", thruster_RL)
        set_pulsewidth("T4", thruster_RR)
        print("gear", gear)
        print("thruster_FL", thruster_FL)
        print("thruster_FR", thruster_FR)
        time.sleep(0.1)
        i = (i + 1) % 256  # keep packet_id in byte range
        # clock.tick(30)

except KeyboardInterrupt:
    print("Exiting...")
finally:
    sock.close()