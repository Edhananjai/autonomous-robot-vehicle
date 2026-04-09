# Autonomous Path & Sign Detection Robot - Complete Project Guide

## 🤖 Project Overview

This is a **Raspberry Pi 4-based autonomous robot** that:
- ✅ Follows a black lane track using IR sensors
- ✅ Detects and responds to road signs (STOP, LEFT/RIGHT, Speed Limit, Traffic Lights)
- ✅ Adjusts speed and direction based on detected signals
- ✅ Operates independently without remote control

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│              RASPBERRY PI 4 (4GB)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   IR Lane    │  │ Motor Control│  │  Camera &    │  │
│  │  Follower    │──│   (L298N)    │──│  Sign Reader │  │
│  │ (GPIO24,25)  │  │ (GPIO12-23)  │  │  (CSI Port)  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│         ↓                 ↓                   ↓          │
│    [Sensors]      [Motor Output]      [Processing]      │
└─────────────────────────────────────────────────────────┘
         ↓                 ↓                   ↓
   ┌─────────────┐  ┌──────────────┐  ┌───────────────┐
   │  IR Module  │  │ 2x DC Motors │  │  Pi Camera V2 │
   │ (LM393 IC)  │  │  + L298N     │  │               │
   └─────────────┘  └──────────────┘  └───────────────┘
         ↓                 ↓                   ↓
    [Track]          [Rover Movement]     [Signs]
```

---

## 📋 Quick Start (5 Steps)

### 1. **Hardware Assembly** (30-45 minutes)
```bash
👉 Follow: 01_HARDWARE_PIN_MAPPING.md
👉 Check: 02_HARDWARE_CONNECTIONS.md
```
- Mount motors on 2WD chassis
- Connect L298N motor driver
- Attach IR sensors (1-2 inches apart, 0.5-1 cm high)
- Mount Pi Camera V2
- Connect 18650 battery pack

### 2. **Software Setup** (20-30 minutes)
```bash
👉 Follow: 03_SOFTWARE_SETUP.md
cd ~/autonomous-robot
sudo apt update && sudo apt upgrade
pip install opencv-python RPi.GPIO picamera2
```

### 3. **Test Individual Components** (30 minutes)
```bash
👉 Use: 04_TESTING_GUIDE.md

# Test GPIO
sudo python3 tests/test_gpio_basic.py

# Test motors
sudo python3 code/motor_control.py

# Test IR sensors
sudo python3 code/ir_sensor.py

# Test camera
libcamera-hello --duration 5000

# Test sign detection
python3 code/sign_detection.py
```

### 4. **Run Complete Robot**
```bash
cd ~/autonomous-robot/code
sudo python3 main_robot.py
```

### 5. **Monitor & Tune**
```
Adjust BASE_SPEED in config.py
Fine-tune detection thresholds
Improve track surface (use high-contrast tape)
```

---

## 📁 Project Structure

```
autonomous-robot/
├── 01_HARDWARE_PIN_MAPPING.md      ← Pin definitions
├── 02_HARDWARE_CONNECTIONS.md      ← Wiring instructions
├── 03_SOFTWARE_SETUP.md            ← Installation guide
├── 04_TESTING_GUIDE.md             ← Detailed test procedures
├── README.md                       ← This file
│
├── code/
│   ├── config.py                   ← All configuration parameters
│   ├── motor_control.py            ← Motor driver module
│   ├── ir_sensor.py                ← Lane detection module
│   ├── sign_detection.py           ← Camera & OpenCV module
│   └── main_robot.py               ← Main coordinator
│
├── tests/
│   ├── test_gpio_basic.py
│   ├── test_gpio.py
│   ├── test_camera.py
│   ├── test_motors.py
│   └── test_ir_continuous.py
│
├── signs/                          ← Training images (optional)
│   ├── stop_sign.jpg
│   ├── left_arrow.jpg
│   ├── right_arrow.jpg
│   └── speed_limit_30.jpg
│
└── data/
    ├── logs/                       ← Runtime logs
    └── telemetry/                  ← Sensor data

```

---

## 🔧 Hardware Requirements

### Essential Components
| Item | Quantity | Details |
|------|----------|---------|
| Raspberry Pi 4 | 1 | 4GB variant (minimum) |
| Pi Camera V2 | 1 | 15-pin CSI ribbon |
| 2x DC Gear Motors | 2 | ~6-12V, 200+ RPM |
| L298N Motor Driver | 1 | Dual H-bridge module |
| IR Sensors (LM393) | 2 | Digital output type |
| 18650 Batteries | 2-3 | Li-ion battery cells |
| 2WD Robot Chassis | 1 | Or custom frame |

### Optional (Recommended)
- [ ] Motor encoder (speed feedback)
- [ ] Distance sensor (obstacle detection)
- [ ] Buzzer/LED (status indicators)
- [ ] Power bank (backup RPi power)

---

## 🎓 How Each Component Works

### 1. **Lane Following (IR Sensors)**
```
Black Track Detection:
- IR light doesn't reflect from black (absorbs)
- IR light reflects from white (bounces back)

Logic:
- Both sensors detect track → Go straight
- Left sensor only → Turn right
- Right sensor only → Turn left
- No detection → Stop (lost track)
```

### 2. **Motor Control (L298N)**
```
Direction Control (GPIO pins):
- IN1 & IN2 (or IN3 & IN4): Select forward/backward
- ENA & ENB (PWM): Control speed (0-100%)

Turning:
- Left turn: Reduce left motor speed
- Right turn: Reduce right motor speed
```

### 3. **Sign Detection (Camera + OpenCV)**
```
Detection Process:
1. Capture frame from camera
2. Convert to HSV color space
3. Create color masks (RED, BLUE, GREEN, YELLOW)
4. Find contours (connected regions)
5. Analyze shape & size → Identify sign
6. Return sign type & confidence
```

### 4. **Decision Making (Main Loop)**
```
Priority Order:
1. STOP sign → Pause 2 seconds
2. Traffic light RED → Pause
3. Direction arrow → Execute turn
4. Speed limit → Adjust speed
5. Lane correction → Maintain track
```

---

## 🚀 Basic Operation Flow

```
START
  ↓
[Initialize Motors, Sensors, Camera]
  ↓
[Main Loop - Repeats every 100ms]
  ├─→ [Read IR Sensors]
  │   └─→ Determine direction (forward/left/right)
  │
  ├─→ [Capture Camera Frame]
  │   └─→ Detect signs → Return (sign_type, confidence)
  │
  ├─→ [Decision Making]
  │   ├─ STOP detected? → pause_until = now + 2 sec
  │   ├─ Arrow detected? → turn_left() or turn_right()
  │   ├─ Speed limit? → adjust speed
  │   └─ Else → apply lane correction
  │
  └─→ [Execute Motor Commands]
      └─→ move_forward() / turn_left() / turn_right()
  ↓
[User presses Ctrl+C]
  ↓
[Stop motors, cleanup GPIO]
  ↓
STOP
```

---

## 📊 Configuration & Tuning

### Speed Control
```python
# In config.py
BASE_SPEED = 75           # Default: 0-100 (%)
TURN_SPEED_RATIO = 0.4    # Inner motor to outer ratio
```

### Sign Detection Sensitivity
```python
# in config.py - Increase threshold for fewer false detections
STOP_SIGN_THRESHOLD = 0.70        # Default: 0.60
ARROW_SIGN_THRESHOLD = 0.70       # Default: 0.60
TRAFFIC_LIGHT_THRESHOLD = 0.75    # Default: 0.70
```

### Lane Following Response
```python
# in config.py
IR_SMOOTHING_WINDOW = 5           # Average last 5 readings
STOP_PAUSE_DURATION = 2.0         # How long to wait at STOP
```

---

## 🐛 Common Issues & Solutions

### Robot Won't Move
1. Check battery voltage (should be 7.4V or 11.1V)
2. Verify L298N power connections
3. Test motors with `python3 code/motor_control.py`

### Robot Veers to One Side
1. Adjust `TURN_SPEED_RATIO` in config.py
2. Check motor mounting (bent shaft?)
3. Test each motor individually

### Doesn't Follow Track
1. Lower IR sensors to 0.5-1 cm above ground
2. Angle sensors downward 45°
3. Ensure track has high contrast (black on white)
4. Test with `python3 code/ir_sensor.py`

### Signs Not Detected
1. Increase camera height to 10-15 cm
2. Improve lighting conditions
3. Lower confidence thresholds in config.py
4. Test with `python3 code/sign_detection.py`

### Camera Not Found
1. Enable camera interface: `sudo raspi-config`
2. Verify ribbon cable orientation (blue side toward USB)
3. Try: `libcamera-hello --list-cameras`

**👉 More detailed troubleshooting in [04_TESTING_GUIDE.md](04_TESTING_GUIDE.md)**

---

## 📈 Performance Metrics

| Metric | Typical Value | Your Setting |
|--------|---------------|--------------|
| Speed | 0.3-0.5 m/s | 75% duty cycle |
| Lane Following Accuracy | ±5 cm | With IR smoothing |
| Sign Detection Latency | 200 ms | At 5 fps camera |
| Battery Life | 45-60 minutes | At BASE_SPEED=75% |
| Turn Radius | 20-30 cm | With ratio=0.4 |

---

## 🎯 Next Steps & Enhancements

### Phase 1: Validation (Current Phase)
- [x] Hardware assembly
- [x] Individual component testing
- [x] Full robot operation
- [x] Basic sign detection

### Phase 2: Improvements
- [ ] Motor encoder feedback
- [ ] PID speed control
- [ ] Better sign detection (ML model)
- [ ] Obstacle avoidance
- [ ] Data logging & telemetry

### Phase 3: Advanced Features
- [ ] LIDAR mapping
- [ ] Autonomous path planning
- [ ] Multiple robot coordination
- [ ] Cloud connectivity

---

## 📚 Documentation Map

1. **Hardware Setup** → [01_HARDWARE_PIN_MAPPING.md](01_HARDWARE_PIN_MAPPING.md)
2. **Wiring Details** → [02_HARDWARE_CONNECTIONS.md](02_HARDWARE_CONNECTIONS.md)
3. **Software Install** → [03_SOFTWARE_SETUP.md](03_SOFTWARE_SETUP.md)
4. **Testing Procedures** → [04_TESTING_GUIDE.md](04_TESTING_GUIDE.md)
5. **Code Reference** → See files in `code/` folder

---

## 💡 Key Concepts

### Why Two IR Sensors?
They detect the track position and allow:
- Straight motion when both on track
- Differential turns when one sensor drifts
- Simple, robust lane following without complex algorithms

### Why Camera Separately from Lane Following?
- IR sensors: Fast (20 Hz), simple lane correction
- Camera: Slower (5 Hz), complex processing but strategic decisions
- Two systems work in parallel for efficiency

### Why Confidence Thresholds?
- Prevents false detections from shadows/reflections
- Allows tuning based on lighting conditions
- Safety mechanism to avoid erratic behavior

---

## 🤝 Troubleshooting Support

If issues persist:

1. **Check all GPIO connections** with `gpio readall`
2. **Verify sensor readings** with individual test scripts
3. **Review logs** in `~/autonomous-robot/data/`
4. **Test in controlled environment** (clear table, bright lights)
5. **Isolate issue** to specific component

---

## 📞 Contact & Support

For questions on:
- **Hardware connections** → See 02_HARDWARE_CONNECTIONS.md
- **Code functionality** → Check docstrings in code/
- **Sensor calibration** → Run calibration tests in 04_TESTING_GUIDE.md

---

## License & Credits

This project demonstrates:
- Embedded systems (RPi + GPIO)
- Real-time sensor fusion
- Computer vision (OpenCV)
- Autonomous robotics

Educational use encouraged! 🎓

---

## ✅ Launch Checklist

Before running the robot:

- [ ] All motors connected and tested
- [ ] IR sensors mounted at correct height/angle
- [ ] Pi Camera V2 ribbon inserted and secured
- [ ] Battery fully charged (7.4V or 11.1V)
- [ ] Test track created with clear black line
- [ ] Sufficient open space around robot (2m minimum)
- [ ] All individual tests passed
- [ ] config.py reviewed for your setup
- [ ] `sudo` permissions verified
- [ ] Emergency stop plan (how to catch/stop robot)

**Ready? Run:**
```bash
cd ~/autonomous-robot/code
sudo python3 main_robot.py
```

---

**Happy roboticizing! 🤩** 

For detailed step-by-step instructions, start with [01_HARDWARE_PIN_MAPPING.md](01_HARDWARE_PIN_MAPPING.md).

