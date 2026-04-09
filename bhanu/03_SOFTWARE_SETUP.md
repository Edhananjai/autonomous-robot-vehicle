# Software Setup & Installation Guide

## Part 1: Raspberry Pi OS Setup

### Step 1-1: Fresh OS Installation
1. **Download Raspberry Pi OS Lite** (64-bit recommended for RPi 4)
   - Visit: https://www.raspberrypi.com/software/
   - Download: Raspberry Pi OS (Legacy) or Bookworm version

2. **Write to MicroSD Card**:
   - Use Raspberry Pi Imager
   - Select Raspberry Pi 4
   - Select OS (Raspberry Pi OS Lite - 64-bit)
   - Select Storage (your MicroSD card)
   - Click Advanced Options:
     - Set hostname: `robot-pi`
     - Enable SSH
     - Set username: `pi`, password: `raspberry`
     - Select WiFi network (optional but recommended)
   - Click Write (will take 2-3 minutes)

3. **First Boot**:
   - Insert MicroSD card into RPi 4
   - Power on via USB-C (5V 3A minimum)
   - Wait 2-3 minutes for first boot
   - Login via SSH: `ssh pi@robot-pi.local` (or use IP address)

### Step 1-2: Update System
```bash
sudo apt update
sudo apt upgrade -y
sudo apt auto-remove -y
```

---

## Part 2: Enable Required Interfaces

### Step 2-1: Enable Camera Interface
```bash
sudo raspi-config
```
- Navigate to: `Interfacing Options` → `Camera` → `Enable`
- Navigate to: `Interfacing Options` → `GPIO` → `Enable` (for GPIO access)
- Navigate to: `Interfacing Options` → `SSH` → `Enable`
- Press `Finish` and **Reboot**: `sudo reboot`

### Step 2-2: Verify Camera Detection
After reboot:
```bash
libcamera-hello --list-cameras
# Output should show: PiCamera3 0 ...
```

---

## Part 3: Install Python Dependencies

### Step 3-1: Install Python & pip
```bash
sudo apt install -y python3 python3-pip python3-dev python3-venv
```

### Step 3-2: Install OpenCV (for sign detection)
This step takes 15-20 minutes!
```bash
sudo apt install -y libjasper-dev libtiff-dev libtiff5 libjasper1 libharfbuzz0b libwebp6
sudo apt install -y python3-opencv
```

**OR compile from source (faster)**:
```bash
pip install opencv-python==4.5.4.60 --upgrade
```

### Step 3-3: Install GPIO Control Libraries
```bash
pip install RPi.GPIO
# OR (newer, recommended):
pip install gpiozero
```

### Step 3-4: Install Camera Libraries
```bash
pip install picamera2
pip install libcamera-py
```

### Step 3-5: Install Additional Dependencies
```bash
pip install numpy
pip install imutils
pip install scikit-image
```

---

## Part 4: Create Project Directory Structure

### Step 4-1: Create Project Folders
```bash
mkdir -p ~/autonomous-robot/code
mkdir -p ~/autonomous-robot/signs
mkdir -p ~/autonomous-robot/data
mkdir -p ~/autonomous-robot/tests
cd ~/autonomous-robot
```

### Step 4-2: Verify Installation
```bash
python3 -c "import cv2; print(f'OpenCV {cv2.__version__}')"
python3 -c "import RPi.GPIO; print('GPIO Ready')"
python3 -c "import numpy; print('NumPy Ready')"
```

---

## Part 5: GPIO Setup Verification

### Step 5-1: Create GPIO Test Script
```bash
nano ~/autonomous-robot/tests/test_gpio.py
```

Copy this code:
```python
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Define pins
MOTOR_LEFT_FWD = 17
MOTOR_LEFT_BWD = 27
MOTOR_LEFT_PWM = 12
MOTOR_RIGHT_FWD = 22
MOTOR_RIGHT_BWD = 23
MOTOR_RIGHT_PWM = 13
IR_LEFT = 24
IR_RIGHT = 25

# Setup pins as outputs
for pin in [MOTOR_LEFT_FWD, MOTOR_LEFT_BWD, MOTOR_RIGHT_FWD, MOTOR_RIGHT_BWD]:
    GPIO.setup(pin, GPIO.OUT)

# Setup PWM pins
pwm_left = GPIO.PWM(MOTOR_LEFT_PWM, 100)
pwm_right = GPIO.PWM(MOTOR_RIGHT_PWM, 100)

# Setup IR sensors as inputs
GPIO.setup(IR_LEFT, GPIO.IN)
GPIO.setup(IR_RIGHT, GPIO.IN)

print("GPIO Setup Complete!")
print("Motor Pins: 17, 27, 22, 23 (Direction)")
print("PWM Pins: 12, 13 (Speed)")
print("IR Pins: 24, 25 (Input)")

# Test IR sensors
print("\nIR Sensor Test (10 seconds):")
for i in range(10):
    left = GPIO.input(IR_LEFT)
    right = GPIO.input(IR_RIGHT)
    print(f"[{i}] Left: {left}, Right: {right}")
    time.sleep(1)

GPIO.cleanup()
```

### Step 5-2: Run GPIO Test
```bash
python3 ~/autonomous-robot/tests/test_gpio.py
```

---

## Part 6: Camera Test

### Step 6-1: Create Camera Test Script
```bash
nano ~/autonomous-robot/tests/test_camera.py
```

Copy this code:
```python
from picamera2 import Picamera2
import cv2
import time

print("Initializing camera...")
picam2 = Picamera2()
config = picam2.create_preview_configuration()
picam2.configure(config)
picam2.start()

print("Camera started. Taking 5 test images...")
for i in range(5):
    frame = picam2.capture_array()
    filename = f"test_image_{i}.jpg"
    cv2.imwrite(filename, frame)
    print(f"Saved: {filename}")
    time.sleep(1)

picam2.stop()
print("Camera test complete!")
```

### Step 6-2: Run Camera Test
```bash
cd ~/autonomous-robot/tests
python3 test_camera.py
ls -lh test_image_*.jpg  # Verify images created
```

---

## Part 7: Repository Structure

After all installations, your project folder should look like:
```
~/autonomous-robot/
├── code/
│   ├── motor_control.py      (Motor driver functions)
│   ├── ir_sensor.py          (IR sensor lane detection)
│   ├── sign_detection.py     (Camera + OpenCV for signs)
│   ├── main_robot.py         (Main coordination logic)
│   └── config.py             (Configuration constants)
├── signs/
│   ├── stop_sign.jpg         (Training images)
│   ├── left_arrow.jpg
│   ├── right_arrow.jpg
│   └── speed_limit_digits.jpg
├── data/
│   ├── logs/                 (Runtime logs)
│   └── telemetry/            (Sensor data)
├── tests/
│   ├── test_gpio.py
│   ├── test_camera.py
│   └── test_motors.py
└── README.md
```

---

## Troubleshooting Setup

### Issue: Camera not detected
```bash
# Verify camera is enabled
vcgencmd get_camera
# Output should show: supported=1 detected=1

# Reboot if needed
sudo reboot
```

### Issue: GPIO permission denied
```bash
# Add pi user to GPIO groups
sudo usermod -a -G gpio pi
# Reboot
sudo reboot
```

### Issue: OpenCV installation slow
```bash
# Use pre-compiled wheel
pip install opencv-python-headless==4.5.4.60
```

### Issue: Camera ribbon not detected
```bash
# Check CSI port 0 is fully inserted
# Verify ribbon cable not reversed (blue side toward USB)
# Try: libcamera-hello  # Should show camera preview
```

---

## Next Steps

After all installations complete and tests pass:
1. Review `03_MOTOR_CONTROL_CODE.md` for motor control implementation
2. Review `04_IR_LANE_DETECTION.md` for lane following
3. Review `05_SIGN_DETECTION_CODE.md` for sign recognition
4. Review `06_MAIN_ROBOT_CODE.md` for coordination

Test each module individually before integrating!
