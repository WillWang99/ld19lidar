import sys
import time
import RPi.GPIO as GPIO

# --- Settings ---
BUZZER_PIN = 18
ANGLE_MIN = 180
ANGLE_MAX = 350
DIST_THRESHOLD = 150  # mm (Adjust this if 50mm is too close for your sensor)

# --- Setup GPIO ---
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

print("="*50)
print("             LD19 FAST MONITOR ACTIVE             ")
print(f" Watching: {ANGLE_MIN}° to {ANGLE_MAX}° | Threshold: < {DIST_THRESHOLD}mm")
print(" Waiting for LiDAR data stream... (Ctrl+C to stop)")
print("="*50)

last_heartbeat = time.time()

try:
    # Read directly from the Linux Pipe (STDOUT of the driver)
    for line in sys.stdin:
        
        # 1. Heartbeat: Print a dot every 2 seconds to confirm data is flowing
        if time.time() - last_heartbeat > 2:
            print(".", end="", flush=True)
            last_heartbeat = time.time()

        # 2. Look for data lines containing 'distance(mm):'
        if "distance(mm):" in line:
            try:
                # Fast string slicing to extract values
                # Extract Angle
                a_idx = line.find("angle:") + 6
                a_end = line.find(",", a_idx)
                angle = float(line[a_idx:a_end])

                # Extract Distance
                d_idx = line.find("distance(mm):") + 13
                d_end = line.find(",", d_idx)
                distance = float(line[d_idx:d_end])

                # 3. Detection Logic
                if ANGLE_MIN <= angle <= ANGLE_MAX:
                    # Ignore 0 (usually means no return/blind spot)
                    if 0 < distance < DIST_THRESHOLD:
                        # Print visual alert to terminal
                        print(f"\n[!!!] DETECTED: {angle:>6.1f}° | {distance:>5.1f}mm")
                        
                        # Trigger physical buzzer
                        GPIO.output(BUZZER_PIN, True)
                        time.sleep(0.05)  # 20ms pulse for buzzer and 50ms for led
                        GPIO.output(BUZZER_PIN, False)

            except (ValueError, IndexError):
                # Skip lines that are malformed or incomplete
                continue

except KeyboardInterrupt:
    print("\n\nShutting down Monitor...")
finally:
    # Ensure the buzzer is OFF and pins are released
    GPIO.output(BUZZER_PIN, False)
    GPIO.cleanup()
    print("GPIO Cleaned up. Goodbye!")
