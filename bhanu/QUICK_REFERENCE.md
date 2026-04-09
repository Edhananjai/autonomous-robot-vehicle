# Quick Reference & Cheat Sheet

## 🚀 Quick Start Commands

### First-Time Setup
```bash
# 1. Download and setup (on RPi 4)
mkdir ~/autonomous-robot
cd ~/autonomous-robot
git clone <your-repo>  # or copy files

# 2. Install dependencies
sudo apt update && sudo apt upgrade -y
pip install opencv-python RPi.GPIO picamera2 numpy

# 3. Enable camera interface
sudo raspi-config
# → Interfacing Options → Camera → Enable → Finish → Reboot
sudo reboot
```

### Run Robot
```bash
cd ~/autonomous-robot/code
sudo python3 main_robot.py
```

### Stop Robot
```
Press Ctrl+C in terminal
```

---

## 🧪 Quick Tests

### Test Everything at Once
```bash
cd ~/autonomous-robot/code

# GPIO
sudo python3 ../tests/test_gpio_basic.py

# Motors
sudo python3 motor_control.py

# IR Sensors
sudo python3 ir_sensor.py

# Camera
libcamera-hello --duration 5000

# Signs
python3 sign_detection.py

# Full Robot
sudo python3 main_robot.py
```

---

## 📌 GPIO Pin Quick Reference

| Function | GPIO | Mode | Function | GPIO | Mode |
|----------|------|------|----------|------|------|
| Motor L Fwd | 17 | OUT | Motor R Fwd | 22 | OUT |
| Motor L Bwd | 27 | OUT | Motor R Bwd | 23 | OUT |
| Motor L PWM | 12 | PWM | Motor R PWM | 13 | PWM |
| IR Left | 24 | IN | IR Right | 25 | IN |

---

## 🎮 Motor Control Commands (Python)

```python
from motor_control import MotorControl

motor = MotorControl()

# Movement
motor.move_forward(80)      # Speed 0-100
motor.move_backward(80)
motor.turn_left(80)         # Slow down left motor
motor.turn_right(80)        # Slow down right motor
motor.stop()

# Independent control
motor.set_speed(80, 50)     # Left 80%, Right 50%

# Cleanup
motor.cleanup()
```

---

## 📷 IR Sensor Commands (Python)

```python
from ir_sensor import IRSensorLaneDetection

sensor = IRSensorLaneDetection()

# Read values
left, right = sensor.read_raw()          # 0 or 1
left, right = sensor.read_smoothed()     # True or False

# Get status
status = sensor.get_lane_status()        # Dict with lane state
direction = sensor.get_correction_direction()  # 'LEFT', 'RIGHT', 'NONE', 'STOP'

# Check if on track
is_on = sensor.is_on_track()             # True/False

# Calibrate sensors
sensor.calibrate(sample_count=20)

# Monitor continuously
sensor.monitor_continuous(duration=30, refresh_rate=10)

# Cleanup
sensor.cleanup()
```

---

## 🎥 Camera & Sign Detection (Python)

```python
from sign_detection import SignDetection

detector = SignDetection()

# Get a frame
frame = detector.get_frame()

# Detect individual signs
stop_detected, confidence, bbox = detector.detect_stop_sign(frame)
direction, confidence, bbox = detector.detect_directional_arrow(frame)
speed_detected, speed_value, confidence = detector.detect_speed_limit(frame)
light_color, confidence = detector.detect_traffic_light(frame)

# Detect all at once
results = detector.detect_all_signs(frame)
# Returns dict with all sign info

# Cleanup
detector.cleanup()
```

---

## ⚙️ Configuration Quick Tips

### Speed Fine-Tuning
```python
# In config.py
BASE_SPEED = 50   # Slow (for tight precision)
BASE_SPEED = 75   # Medium (default, balanced)
BASE_SPEED = 100  # Fast (for open areas)
```

### Turn Sharpness
```python
# In config.py
TURN_SPEED_RATIO = 0.3  # Sharp turns (tighter)
TURN_SPEED_RATIO = 0.4  # Medium turns (balanced)
TURN_SPEED_RATIO = 0.6  # Gentle turns (wider)
```

### Sign Detection Confidence
```python
# In config.py - Use lower for challenging lighting
STOP_SIGN_THRESHOLD = 0.50      # More sensitive
STOP_SIGN_THRESHOLD = 0.70      # Conservative

# Same for other signs
ARROW_SIGN_THRESHOLD = 0.60
TRAFFIC_LIGHT_THRESHOLD = 0.75
```

### Lane Following Response
```python
# In config.py
IR_SMOOTHING_WINDOW = 3   # Fast response, noisy
IR_SMOOTHING_WINDOW = 5   # Balanced
IR_SMOOTHING_WINDOW = 10  # Smooth, slow response
```

---

## 🔍 Debugging Commands

### Check GPIO States
```bash
# View all GPIO pins
gpio readall

# Monitor specific pin
gpio read 17      # Read GPIO 17 (0 or 1)
gpio write 17 1   # Set GPIO 17 HIGH
gpio write 17 0   # Set GPIO 17 LOW
```

### Check Camera
```bash
# List cameras
libcamera-hello --list-cameras

# Test preview (5 seconds)
libcamera-hello --duration 5000

# Capture image
libcamera-still -o test.jpg
```

### Check Battery Voltage
```bash
# Install voltage monitor
pip install adafruit-circuitpython-ads1x15

# Or use multimeter on battery terminals
# 2x 18650: Should read ~7.4V
# 3x 18650: Should read ~11.1V
```

### Monitor System
```bash
# CPU and Memory
top
# Press 'q' to quit

# Disk usage
df -h

# Temperature
vcgencmd measure_temp
```

---

## 📊 Expected Readings

### IR Sensors (Good Values)
```
On BLACK track: Reading = 0.1 (LOW)
On WHITE surface: Reading = 0.9 (HIGH)
```

### Motor Current
```
No load: ~200 mA per motor
Under load: ~500-800 mA per motor
```

### Camera
```
Resolution: 640x480 pixels
FPS: 5 (for sign detection)
Latency: ~200 ms
```

### Speed
```
BASE_SPEED 50: ~0.2 m/s (slow)
BASE_SPEED 75: ~0.4 m/s (medium)
BASE_SPEED 100: ~0.6 m/s (fast)
```

---

## ❌ Common Errors & Quick Fixes

| Error | Fix |
|-------|-----|
| "Permission denied GPIO" | Add `sudo` to command |
| "Camera not found" | Reboot: `sudo reboot` |
| "Motor not responding" | Check battery voltage |
| "Signs not detected" | Raise camera height 5 cm |
| "Off track" | Slow down, improve lighting |
| "Import error: RPi.GPIO" | `pip install RPi.GPIO` |
| "Module not found" | Check working directory |

---

## 🛑 Emergency Stop

If robot is out of control:

1. **Immediate**: Physically block/catch the robot
2. **Terminal**: Press `Ctrl+C`
3. **Power**: Disconnect battery

---

## 📱 Useful Linux Commands

```bash
# Navigation
ls                  # List files
cd folder/          # Change directory
pwd                 # Show current path
mkdir folder        # Create folder
rm file.txt         # Delete file

# File editing
nano file.py        # Edit file (Ctrl+X to exit)
cat file.py         # View file contents
head -20 file.py    # View first 20 lines
tail -20 file.py    # View last 20 lines

# Python
python3 script.py           # Run script
python3 -m pip list         # List packages
python3 -c "import cv2"     # Test import

# System
sudo reboot         # Restart RPi
sudo shutdown -h now  # Shutdown RPi
top                 # Monitor processes
Ctrl+C             # Stop running program
```

---

## 📦 File Structure (Quick)

```
~/autonomous-robot/
├── code/
│   ├── motor_control.py     ← Motor driver
│   ├── ir_sensor.py         ← Lane following
│   ├── sign_detection.py    ← Camera & signs
│   ├── main_robot.py        ← Main program
│   └── config.py            ← Settings
├── tests/
│   └── test_*.py            ← Test scripts
├── data/
│   └── logs/                ← Runtime logs
└── *.md                     ← Documentation
```

---

## ⚡ Performance Optimization

### Make Robot Faster
```python
# config.py
BASE_SPEED = 90              # Higher speed
TURN_SPEED_RATIO = 0.5       # Wider turns
IR_SMOOTHING_WINDOW = 3      # Less averaging
CAMERA_FPS = 10              # More camera updates
```

### Make Robot More Accurate
```python
# config.py
BASE_SPEED = 50              # Slower (more control)
TURN_SPEED_RATIO = 0.2       # Tighter turns
IR_SMOOTHING_WINDOW = 10     # More averaging
STOP_SIGN_THRESHOLD = 0.80   # More picky
```

### Reduce Power Consumption
```python
# config.py
ENABLE_SIGN_DETECTION = False        # Disable camera
CAMERA_FPS = 2                       # Lower camera rate
BASE_SPEED = 50                      # Slower = less power
```

---

## 🎓 Learning Resources

### Concepts
- IR sensing: How reflectance sensors work
- OpenCV: Image processing library
- GPIO: General Purpose Input/Output
- PWM: Pulse Width Modulation (speed control)
- Differential steering: Tank-style turning

### Tools
- `nano`: Text editor on RPi
- `gpio`: GPIO control utility
- `libcamera`: Camera control tools
- `opencv`: Computer vision library

---

## 🔗 Useful References

- Raspberry Pi Official: https://www.raspberrypi.com/
- RPi.GPIO docs: https://sourceforge.net/projects/raspberry-gpio-python/
- OpenCV docs: https://docs.opencv.org/
- GPIO pins: `gpio readall` command

---

## ✨ Pro Tips

1. **Calibrate sensors** in the actual environment (lighting matters!)
2. **Use masking tape** for the track (high contrast black on white)
3. **Keep camera clean** (dust reduces detection accuracy)
4. **Test at night** with additional lighting for consistent results
5. **Log data** while testing to identify issues
6. **Modular design**: Each file can be tested independently
7. **Git tracking**: Keep your code version controlled
8. **Comments**: Document any changes to configuration

---

## 📝 Quick Log Check

```bash
# View last 50 lines of log
tail -50 ~/autonomous-robot/data/robot_log.txt

# Search for errors
grep "ERROR" ~/autonomous-robot/data/robot_log.txt

# Real-time monitoring
tail -f ~/autonomous-robot/data/robot_log.txt
```

---

## 🎯 Typical Workflow

```
1. Modify config.py
     ↓
2. Run main_robot.py
     ↓
3. Observe robot behavior
     ↓
4. Issues? → Debug specific module with test scripts
     ↓
5. Adjust config.py parameters
     ↓
6. Re-run and repeat until satisfied
```

---

**Quick reference complete! Refer back to detailed docs as needed.** 📚

For full details, see:
- [README.md](README.md) - Complete overview
- [04_TESTING_GUIDE.md](04_TESTING_GUIDE.md) - Detailed testing
- Code files - Docstrings and comments

