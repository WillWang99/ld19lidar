import os
import time
import subprocess
import RPi.GPIO as GPIO

# --- Settings ---
LOG_FILE = "log/test20260324-23-03.log" # Update this to your current log file
BUZZER_PIN = 18
ANGLE_MIN = 0
ANGLE_MAX = 180
DIST_THRESHOLD = 50 # mm

# --- Setup GPIO ---
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

def beep(duration):
    GPIO.output(BUZZER_PIN, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(BUZZER_PIN, GPIO.LOW)

print(f"Monitoring {LOG_FILE} for objects < {DIST_THRESHOLD}mm between {ANGLE_MIN}-{ANGLE_MAX}°...")

# Use 'tail' to read the log file as it grows
process = subprocess.Popen(['tail', '-F', LOG_FILE], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

try:
    for line in process.stdout:
        if "angle:" in line and "distance(mm):" in line:
            try:
                # Extract angle and distance from the string
                parts = line.split(',')
                angle = float(parts[1].split(':')[1])
                distance = float(parts[2].split(':')[1])

                # Logic Check
                if ANGLE_MIN <= angle <= ANGLE_MAX:
                    if 0 < distance < DIST_THRESHOLD: # Ignore 0 (often an error/no return)
                        print(f"!!! OBJECT DETECTED: Angle {angle}°, Dist {distance}mm")
                        beep(0.1) 
            except (IndexError, ValueError):
                continue
except KeyboardInterrupt:
    print("\nStopping...")
finally:
    GPIO.cleanup()
    process.terminate()
