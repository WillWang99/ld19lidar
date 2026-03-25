import sys
import RPi.GPIO as GPIO
import time

# --- Settings ---
BUZZER_PIN = 18
ANGLE_MIN = 0
ANGLE_MAX = 120
DIST_THRESHOLD = 50 

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

print(f"Beeper Active: Watching {ANGLE_MIN}-{ANGLE_MAX} deg, <{DIST_THRESHOLD}mm")

try:
    for line in sys.stdin:
        if "distance(mm):" in line:
            try:
                # Fast parsing
                a_start = line.find("angle:") + 6
                angle = float(line[a_start : line.find(",", a_start)])
                
                d_start = line.find("distance(mm):") + 13
                dist = float(line[d_start : line.find(",", d_start)])

                if ANGLE_MIN <= angle <= ANGLE_MAX and 0 < dist < DIST_THRESHOLD:
                    # Print detection so you KNOW it's working
                    print(f"DETECTED: {angle:.1f} deg | {dist:.1f}mm")
                    GPIO.output(BUZZER_PIN, True)
                    time.sleep(0.01) 
                    GPIO.output(BUZZER_PIN, False)
            except:
                continue
except KeyboardInterrupt:
    # This prevents the messy Traceback on Ctrl+C
    pass
finally:
    GPIO.cleanup()
    print("\nGPIO Cleaned up.")
