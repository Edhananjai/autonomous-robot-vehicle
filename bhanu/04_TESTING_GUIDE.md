# Testing Guide & Troubleshooting

## Overview
This guide walks through testing each component individually before running the complete robot.

## Test Sequence
**IMPORTANT**: Test components in this order:
1. GPIO Setup
2. Motor Control
3. IR Sensors
4. Camera (Pi Camera V2)
5. Sign Detection
6. Full Robot Integration

---

## Test 1: GPIO Setup Verification

### Objective
Verify that all GPIO pins are accessible and configured correctly.

### Steps

1. **Create test script**:
```bash
cd ~/autonomous-robot
nano tests/test_gpio_basic.py
```

2. **Copy this code**:
```python
#!/usr/bin/env python3
import RPi.GPIO as GPIO
import time

print("[GPIO Test] Initializing...")
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Define all pins
PINS = {
    'Motor Left Forward': 17,
    'Motor Left Backward': 27,
    'Motor Left PWM': 12,
    'Motor Right Forward': 22,
    'Motor Right Backward': 23,
    'Motor Right PWM': 13,
    'IR Left': 24,
    'IR Right': 25,
}

try:
    # Setup motor pins as outputs
    for name, pin in list(PINS.items())[:6]:
        GPIO.setup(pin, GPIO.OUT)
        GPIO.output(pin, GPIO.LOW)
        print(f"✓ {name:25} (GPIO {pin}) - Output OK")
    
    # Setup IR pins as inputs
    for name, pin in list(PINS.items())[6:]:
        GPIO.setup(pin, GPIO.IN)
        state = GPIO.input(pin)
        print(f"✓ {name:25} (GPIO {pin}) - Input OK (State: {state})")
    
    print("\n✓ ALL GPIO PINS CONFIGURED SUCCESSFULLY!")
    
except Exception as e:
    print(f"\n✗ GPIO ERROR: {e}")
finally:
    GPIO.cleanup()
    print("\n[GPIO Test] Complete")
```

3. **Run test**:
```bash
sudo python3 tests/test_gpio_basic.py
```

**Expected Output**:
- All GPIO pins should show as OK
- IR sensors should show current state (0 or 1)

**Troubleshooting**:
- "Permission denied" → Run with `sudo`
- "Invalid pin" → Check GPIO pin numbers in config.py

---

## Test 2: Motor Control Testing

### Objective
Verify motors respond to control signals and rotate in correct directions.

### Prerequisites
- Battery connected to L298N
- Motors physically mounted
- RPi powered

### Steps

1. **Run motor test** (from motor_control.py):
```bash
cd ~/autonomous-robot/code
sudo python3 motor_control.py
```

2. **Observação**:
   - Motors should spin forward for 2 seconds
   - Then backward for 2 seconds
   - Then left turn for 2 seconds
   - Then right turn for 2 seconds
   - Finally stop

### Expected Behaviors

| Step | Expected | If Different |
|------|----------|-------------|
| Forward | Both wheels spin forward | Check motor connections |
| Backward | Both wheels spin backward | Check IN1, IN2 pins |
| Left Turn | Left motor slower than right | Check PWM pins |
| Right Turn | Right motor slower than left | Motor may need recalibration |

### Troubleshooting - Motors Don't Spin

**Issue**: Motors not responding
- [ ] Check battery voltage (use multimeter: should be ~7.4V or 11.1V)
- [ ] Check L298N power connections (GND must be common with RPi)
- [ ] Verify motor connections to L298N OUT1-4
- [ ] Use `gpio readall` to verify GPIO states during test

**Issue**: Motor spins only in one direction
- [ ] Swap motor wires (reverse polarity)
- [ ] Check INx pins are correctly controlling direction

**Issue**: Motor is very slow
- [ ] Increase speed parameter in test (try 100 instead of 80)
- [ ] Check battery voltage (may be too low)
- [ ] Check for friction (spin motor by hand first)

---

## Test 3: IR Sensor Testing

### Objective
Verify IR sensors detect black track and provide consistent readings.

### Prerequisites
- IR sensors mounted 0.5-1 cm above ground
- Black track or paper available
- Robot stationary

### Steps

1. **Run calibration test**:
```bash
cd ~/autonomous-robot/code
sudo python3 ir_sensor.py
```

2. **Follow the prompts**:
   - Place left sensor on black track
   - Wait for 20 samples
   - Place left sensor on white surface
   - Wait for 20 samples

### Expected Results

```
LEFT SENSOR ON BLACK: avg=0.10
LEFT SENSOR ON WHITE: avg=0.90
```

**Good**: Black < 0.5, White > 0.5 ✓

**Issue**: Inverted readings → Sensor may be backwards (swap wires)

### Real-Time Sensor Monitoring

1. **Create continuous monitoring script**:
```bash
nano tests/test_ir_continuous.py
```

2. **Copy code**:
```python
#!/usr/bin/env python3
import sys
sys.path.insert(0, '/home/pi/autonomous-robot/code')
from ir_sensor import IRSensorLaneDetection
import time

sensor = IRSensorLaneDetection()

print("\nPlace sensors over black track, then white surface...")
print("Press Ctrl+C to stop\n")

try:
    sensor.monitor_continuous(duration=30, refresh_rate=5)
except KeyboardInterrupt:
    print("\nTest stopped")
finally:
    sensor.cleanup()
```

3. **Run it**:
```bash
sudo python3 tests/test_ir_continuous.py
```

### Troubleshooting

**Issue**: Both sensors always show HIGH
- [ ] Check wiring (GPIO 24 & 25)
- [ ] Verify LM393 OUT pins
- [ ] Check sensor is powered (apply black paper, should go LOW)

**Issue**: Readings are unstable
- [ ] Increase `SMOOTHING_WINDOW` in config to 10
- [ ] Clean sensor lenses (remove dust)
- [ ] Check for vibration (secure sensor mounting)

---

## Test 4: Camera Testing

### Objective
Verify camera works and can capture frames correctly.

### Steps

1. **Test camera detection**:
```bash
libcamera-hello --list-cameras
```

Should output:
```
Available cameras
0 : PiCamera3 [80x1056 10-bit RGGB]
```

2. **Run camera stream test** (5 second preview):
```bash
libcamera-hello --duration 5000
```

Should show camera preview for 5 seconds.

3. **Test with Python**:
```bash
cd ~/autonomous-robot/code
python3 -c "from picamera2 import Picamera2; p = Picamera2(); p.start(); import time; time.sleep(2); p.stop(); print('Camera OK')"
```

### Troubleshooting

**Issue**: "Camera not detected"
```bash
# Check if camera interface is enabled
sudo raspi-config
# Go to Interface Options → Camera → Enable (if not already)
# Reboot: sudo reboot
```

**Issue**: "Cannot open /dev/video0"
- [ ] Reboot RPi: `sudo reboot`
- [ ] Check ribbon cable is fully inserted (blue side toward USB)
- [ ] Verify CSI port 0 is being used (not port 1)

**Issue**: Camera preview upside down (in some orientations)
```python
# In sign_detection.py, add this after camera setup:
picam2.set_controls({"Orientation": libcamera.controls.Orientation.Rotate180})
```

---

## Test 5: Sign Detection Testing

### Objective
Verify camera can detect signs with sufficient confidence.

### Prerequisites
- Black track printed/taped
- Stop sign image (red octagon with white "STOP")
- Speed limit sign (white rectangle, red border)
- Arrow sign (blue background, white arrow)
- Traffic light (or colored objects: red, yellow, green circles)

### Steps

1. **Print or create test signs**:

```
STOP Sign:        SPEED LIMIT:      ARROW:            Traffic Light:
┌──────┐         ┌─────────┐       ┌────────┐        ●  RED
│      └──       │ SPEED   │       │   ←    │        ●  YELLOW
│ STOP    │      │ LIMIT   │       │        │        ●  GREEN
│   └────┐│      │  50     │       └────────┘
└──────┘
```

2. **Run sign detection test**:
```bash
cd ~/autonomous-robot/code
python3 sign_detection.py
```

3. **Expected output** (for each frame):
```
[Frame 1]
  ✓ STOP sign detected (confidence: 0.85)

[Frame 2]
  ✓ Speed limit sign detected (speed: 50 km/h)

[Frame 3]
  ✓ LEFT arrow detected (confidence: 0.75)
```

### Troubleshooting

**Issue**: Signs not detected
- [ ] Check image clarity (avoid glare, shadows)
- [ ] Increase camera resolution in config.py
- [ ] Move sign closer to camera (15-30 cm)
- [ ] Lower confidence threshold in config.py

**Issue**: False positives (signs detected when not present)
- [ ] Increase confidence threshold:
```python
# In config.py
STOP_SIGN_THRESHOLD = 0.80  # More conservative
```

**Issue**: Specific sign not detected
- [ ] Verify sign color matches expected ranges (HSV)
- [ ] Check lighting conditions
- [ ] Test with reference image (save to `signs/` folder)

---

## Test 6: Full Robot Integration Test

### Objective
Test complete robot with all systems coordinated.

### Prerequisites
- All individual tests passed ✓
- Black track laid out
- Test signs placed along track
- Sufficient space for safe testing
- Battery fully charged

### Setup

1. **Create test track**:
```
┌─────────────────────────────────────┐
│  START  [Lane Track - Black Tape]   │
│    │         ↓                      │
│    └────►  Straight 1 meter        │
│           └─(SPEED LIMIT 30)───┐  │
│                      │         ▼  │
│              Left at ARROW SIGN   │
│                    │              │
│                 [STOP SIGN]       │
│                    │              │
│                  Right            │
│                    │              │
│               Green Light ◯       │
│                    │              │
│                  END              │
└─────────────────────────────────────┘
```

2. **Place signs along track**
3. **Ensure 2 meters minimum clear space** (emergency stop space)

### Run Test

1. **Start robot safely**:
```bash
cd ~/autonomous-robot/code
sudo python3 main_robot.py
```

2. **Robot should**:
   - Drive forward along black track
   - Maintain lane between IR sensors
   - Reduce speed at SPEED LIMIT sign
   - Turn left/right at arrow signs
   - Stop at STOP sign (2 seconds)
   - Proceed on green light

3. **Stop robot anytime**:
   - Press `Ctrl+C`
   - Physically separate robot from track

### Expected Behavior Timeline

```
t=0s    : Robot starts moving forward
t=1-5s  : Lane following (IR correction)
t=8s    : Speed limit detected, reduces speed
t=12s   : Left arrow detected, turns left
t=15s   : STOP sign, pauses 2 seconds
t=17s   : Resumes forward
t=20s   : Green light, continues
t=25s   : Reaches END, stops
```

### Data Logging

1. **Enable logging in config.py**:
```python
LOG_SENSOR_DATA = True
```

2. **View logs after run**:
```bash
cat ~/autonomous-robot/data/robot_log.txt
```

---

## Troubleshooting Matrix

| Symptom | Likely Cause | Solution |
|---------|-------------|----------|
| Robot won't move | Motors not powered | Check battery & L298N power |
| Veers left constantly | Right motor weaker | Increase right motor speed |
| Doesn't see track | IR sensor height/angle wrong | Adjust to 0.5-1 cm, 45° |
| Signs not detected | Wrong sensor position | Raise camera 10-15 cm |
| Jerky movement | Sensor noises | Increase smoothing window |
| Stops without signal | Obstacle detected? | Check enable_signs setting |
| Camera flickering | Low light | Improve lighting conditions |
| Overheating motors | Too high speed | Reduce BASE_SPEED in config |

---

## Performance Tuning

After all tests pass:

### Speed Optimization
```python
# In config.py, adjust these:
BASE_SPEED = 85  # Increase for faster operation (60-90 recommended)
TURN_SPEED_RATIO = 0.35  # Tighter turns (0.3-0.5)
```

### Accuracy Tuning
```python
# For better lane following
IR_SMOOTHING_WINDOW = 10  # More averaging
# For better sign detection
STOP_SIGN_THRESHOLD = 0.70  # More selective
```

### Safety Tuning
```python
# For cautious operation  
AUTO_PAUSE_UNRECOGNIZED = True
MIN_CONFIDENCE_THRESHOLD = 0.80
```

---

## Test Results Checklist

- [ ] GPIO pins all configured
- [ ] Motors respond to all directions
- [ ] IR sensors detect track and surface differences
- [ ] Camera captures clear frames
- [ ] Sign detection recognizes all sign types
- [ ] Robot follows track continuously
- [ ] Robot responds to directional signs
- [ ] Robot stops at STOP signs
- [ ] Robot adjusts to speed limits
- [ ] Robot obeys traffic lights
- [ ] Full test track completed successfully

**If all checkboxes are ticked, your robot is ready for deployment!** 🤖

---

## Next Steps
1. Expand test track
2. Add more varied terrain
3. Test in different lighting
4. Implement logging and telemetry
5. Add obstacle avoidance (if using ultrasonic sensor)
