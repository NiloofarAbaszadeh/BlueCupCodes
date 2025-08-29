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

try:
    print("Initializing all thrusters at neutral (1490 µs)")
    time.sleep(3)
    set_all(1500)
    time.sleep(5)

    print("start 1")
    set_pulsewidth("T1", 1700)
    set_pulsewidth("T2", 1490)
    set_pulsewidth("T3", 1490)
    set_pulsewidth("T4", 1490)
    time.sleep(3)

    print("start 2")
    set_pulsewidth("T1", 1490)
    set_pulsewidth("T2", 1700)
    set_pulsewidth("T3", 1490)
    set_pulsewidth("T4", 1490)
    time.sleep(3)

    print("start 3")
    set_pulsewidth("T1", 1490)
    set_pulsewidth("T2", 1490)
    set_pulsewidth("T3", 1700)
    set_pulsewidth("T4", 1490)
    time.sleep(3)

    print("start 4")
    set_pulsewidth("T1", 1700)
    set_pulsewidth("T2", 1490)
    set_pulsewidth("T3", 1490)
    set_pulsewidth("T4", 1700)
    time.sleep(3)

    print("end semolate")
    set_pulsewidth("T1", 1490)
    set_pulsewidth("T2", 1490)
    set_pulsewidth("T3", 1490)
    set_pulsewidth("T4", 1490)
    time.sleep(3)

    print("all start")
    set_all(1700)
    time.sleep(3)

    print("all stop")
    set_all(1490)
    time.sleep(5)

    # print("Back to neutral (1490 µs)")
    # set_all(1490)
    # time.sleep(2)

finally:
    print("Stopping all PWM and cleaning up")
    for pwm in pwm_channels.values():
        pwm.stop()
        del pwm
    GPIO.cleanup()
