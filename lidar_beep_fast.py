import sys
import time
import RPi.GPIO as GPIO

# --- Settings ---
PIN_ZONE_A = 18   # GPIO 18 (Physical Pin 12) - Zone: 180 to 275
PIN_ZONE_B = 24   # GPIO 24 (Physical Pin 18) - Zone: 276 to 359
DIST_THRESHOLD = 150  # mm

# --- Setup GPIO ---
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(PIN_ZONE_A, GPIO.OUT)
GPIO.setup(PIN_ZONE_B, GPIO.OUT)

print("="*50)
print("          LD19 DUAL-ZONE SIMULTANEOUS MONITOR          ")
print(f" Zone A: 180-275° (GPIO 18) | Zone B: 276-359° (GPIO 24)")
print(f" Threshold: < {DIST_THRESHOLD}mm")
print("="*50)

last_heartbeat = time.time()

try:
    for line in sys.stdin:
        # 1. Heartbeat dot every 2 seconds
        if time.time() - last_heartbeat > 2:
            print(".", end="", flush=True)
            last_heartbeat = time.time()

        # 2. Parse LiDAR Data
        if "distance(mm):" in line:
            try:
                # Fast Parsing
                a_idx = line.find("angle:") + 6
                a_end = line.find(",", a_idx)
                angle = float(line[a_idx:a_end])

                d_idx = line.find("distance(mm):") + 13
                d_end = line.find(",", d_idx)
                distance = float(line[d_idx:d_end])

                # 3. Detection Logic (Using separate IFs for simultaneous action)
                if 0 < distance < DIST_THRESHOLD:
                    
                    # --- Check ZONE A: 180 to 275 ---
                    if 180 <= angle <= 275:
                        print(f"\n[ZONE A] {angle:>6.1f}° | {distance:>5.1f}mm")
                        GPIO.output(PIN_ZONE_A, True)
                        time.sleep(0.01) # Short pulse for high-speed response
                        GPIO.output(PIN_ZONE_A, False)
                    
                    # --- Check ZONE B: 276 to 359 ---
                    # Using 'if' instead of 'elif' allows both zones to be checked
                    if 276 <= angle <= 359:
                        print(f"\n[ZONE B] {angle:>6.1f}° | {distance:>5.1f}mm")
                        GPIO.output(PIN_ZONE_B, True)
                        time.sleep(0.01) 
                        GPIO.output(PIN_ZONE_B, False)

            except (ValueError, IndexError):
                continue

except KeyboardInterrupt:
    print("\n\nShutting down Monitor...")
finally:
    # Cleanup: Turn off both pins
    GPIO.output(PIN_ZONE_A, False)
    GPIO.output(PIN_ZONE_B, False)
    GPIO.cleanup()
    print("GPIO Cleaned up. Goodbye!")
