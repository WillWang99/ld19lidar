import os
import time
import glob
import subprocess
import RPi.GPIO as GPIO

# --- Settings ---
LOG_DIR = "log"
BUZZER_PIN = 18
ANGLE_MIN = 0
ANGLE_MAX = 180
DIST_THRESHOLD = 50  # mm

# --- Setup GPIO ---
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

def beep(duration):
    GPIO.output(BUZZER_PIN, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(BUZZER_PIN, GPIO.LOW)

def get_latest_log():
    # Loop for up to 10 seconds waiting for the file to appear
    for i in range(10):
        list_of_files = glob.glob(os.path.join(LOG_DIR, '*.log'))
        if list_of_files:
            # Pick the absolute newest file
            latest = max(list_of_files, key=os.path.getctime)
            return latest
        print(f"Waiting for log file... ({i+1}/10)")
        time.sleep(1)
    return None



# 1. Locate the file
current_log = get_latest_log()

if not current_log:
    print(f"Error: No log files found in {LOG_DIR}/ folder.")
    exit(1)

print(f"--- Monitoring: {current_log} ---")
print(f"--- Range: {ANGLE_MIN}-{ANGLE_MAX}° | Threshold: <{DIST_THRESHOLD}mm ---")

# 2. Open 'tail' to read the file in real-time
# -F ensures it keeps reading even if the file is recreated
process = subprocess.Popen(['tail', '-n', '0', '-F', current_log], 
                         stdout=subprocess.PIPE, 
                         stderr=subprocess.PIPE, 
                         text=True)

try:
    for line in process.stdout:
        # Expected format: ...angle:330.25,distance(mm):77...
        if "angle:" in line and "distance(mm):" in line:
            try:
                # Basic string parsing
                # Split by comma to isolate segments
                parts = line.split(',')
                
                # Extract Angle
                angle_part = [p for p in parts if "angle:" in p][0]
                angle = float(angle_part.split(':')[1])
                
                # Extract Distance
                dist_part = [p for p in parts if "distance(mm):" in p][0]
                distance = float(dist_part.split(':')[1])

                # Logic Check
                if ANGLE_MIN <= angle <= ANGLE_MAX:
                    # distance > 0 avoids false positives from sensor errors
                    if 0 < distance < DIST_THRESHOLD:
                        print(f"ALARM! Angle: {angle:.1f}°, Dist: {distance:.1f}mm")
                        beep(0.1)
                        
            except (IndexError, ValueError) as e:
                # Skip lines that don't match the expected format exactly
                continue
except KeyboardInterrupt:
    print("\nStopping...")
finally:
    GPIO.cleanup()
    process.terminate()
