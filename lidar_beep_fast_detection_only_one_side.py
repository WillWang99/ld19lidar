import sys
import time
import RPi.GPIO as GPIO

# --- Settings ---
PIN_ZONE_A = 18   # For 180 to 275 degrees
PIN_ZONE_B = 24   # For 276 to 359 degrees
DIST_THRESHOLD = 150  # mm

# --- Setup GPIO ---
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(PIN_ZONE_A, GPIO.OUT)
GPIO.setup(PIN_ZONE_B, GPIO.OUT)

print("="*50)
print("             LD19 DUAL-ZONE MONITOR             ")
print(f" Zone A: 180-275° (GPIO 18) | Zone B: 276-359° (GPIO 24)")
print(f" Threshold: < {DIST_THRESHOLD}mm")
print("="*50)

last_heartbeat = time.time()

try:
    for line in sys.stdin:
        if time.time() - last_heartbeat > 2:
            print(".", end="", flush=True)
            last_heartbeat = time.time()

        if "distance(mm):" in line:
            try:
                # Fast parsing
                a_idx = line.find("angle:") + 6
                a_end = line.find(",", a_idx)
                angle = float(line[a_idx:a_end])

                d_idx = line.find("distance(mm):") + 13
                d_end = line.find(",", d_idx)
                distance = float(line[d_idx:d_end])

                # Detection Logic
                if 0 < distance < DIST_THRESHOLD:
                    
                    # --- ZONE A: 180 to 275 ---
                    if 180 <= angle <= 275:
                        print(f"\n[ZONE A] {angle:>6.1f}° | {distance:>5.1f}mm")
                        GPIO.output(PIN_ZONE_A, True)
                        time.sleep(0.05) 
                        GPIO.output(PIN_ZONE_A, False)
                    
                    # --- ZONE B: 276 to 359 ---
                    elif 276 <= angle <= 359:
                        print(f"\n[ZONE B] {angle:>6.1f}° | {distance:>5.1f}mm")
                        GPIO.output(PIN_ZONE_B, True)
                        time.sleep(0.05) 
                        GPIO.output(PIN_ZONE_B, False)

            except (ValueError, IndexError):
                continue

except KeyboardInterrupt:
    print("\n\nShutting down Monitor...")
finally:
    GPIO.output(PIN_ZONE_A, False)
    GPIO.output(PIN_ZONE_B, False)
    GPIO.cleanup()
    print("GPIO Cleaned up. Goodbye!")
