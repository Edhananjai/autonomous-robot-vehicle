# Complete Execution & Deployment Guide

## Overview

This guide walks through the complete process from unpacking hardware to running your autonomous robot successfully.

---

## Phase 1: Hardware Assembly (Day 1)

### Step 1: Gather All Components

**Before starting, verify you have:**

✓ Raspberry Pi 4 (4GB)
✓ Pi Camera V2 + 15-pin ribbon cable
✓ 2x DC gear motors (~6-12V)
✓ L298N motor driver module
✓ 2x IR sensors (LM393 module)
✓ 2WD robot chassis
✓ 2-3x 18650 Li-ion batteries + holder
✓ Jumper wires (male-female, male-male)
✓ Soldering iron + solder (for battery connections)
✓ USB-C power cable (for RPi)
✓ MicroSD card (32GB recommended)
✓ 5V 3A power adapter (for flashing and initial setup)

### Step 2: Motor Installation

1. **Mount motors on chassis using brackets**
   - Ensure wheels spin freely
   - Motors should be at same height
   - Secure with screws/bolts

2. **Connect motors to chassis wheels**
   - Press-fit wheels onto motor shafts
   - Or use wheel hub adapters if needed

3. **Label motors**
   - Mark LEFT motor and RIGHT motor
   - Note rotation direction with battery

### Step 3: L298N Motor Driver Installation

1. **Mount L298N on chassis**
   - Use double-sided tape or small brackets
   - Keep away from motors (heat)
   - Ensure easy access for testing

2. **Connect motor wires to L298N outputs**
   - LEFT motor → OUT1 and OUT2
   - RIGHT motor → OUT3 and OUT4
   - Note the polarity (test rotation later)

### Step 4: IR Sensor Installation

1. **Mount IR sensors on front of chassis**
   - 1-2 inches apart (measure carefully)
   - Facing downward at ~45° angle
   - 0.5-1 cm above track surface
   
   ```
   FRONT OF ROBOT
   ░░ IR-L    IR-R ░░
   ░   (1-2 inches)  ░
   ░   □ Chassis □   ░
   ```

2. **Secure sensors with brackets**
   - Use zip ties or hot glue
   - Ensure sensors don't vibrate

### Step 5: Camera Installation

1. **Insert ribbon cable into CSI Port 0**
   - Gently pull clips outward
   - Slide ribbon with **blue side toward USB ports**
   - Push clips back until they click
   - Cable must be fully inserted (no exposed gold connectors on top)

2. **Mount camera on top of chassis**
   - 10-15 cm height above ground
   - Facing forward slightly downward
   - Secure with brackets or tape

### Step 6: Power System Setup

1. **Battery Pack Assembly**
   
   **Option A: High Power (3x 18650 = 11.1V)**
   ```
   [+18650]─┐
   [+18650]─┼─→ Solder to XT60 connector
   [+18650]─┘
   
   [−side]  ──→ Solder to XT60 connector ground
   ```

   **Option B: Safe Power (2x 18650 = 7.4V)** ← Recommended
   ```
   [+18650]─┐
   [+18650]─┼─→ Solder to XT60 connector  
   [−side]  ┘
   ```

2. **Connect Battery to L298N**
   - XT60 connector to L298N +12V and GND
   - Use automotive fuse holder (10A) for safety
   - Polarity: Red (+) to +12V, Black (-) to GND

3. **Connect voltage regulator for RPi**
   - Input: Battery 7.4V or 11.1V
   - Output: 5V via USB-C
   - Or use separate USB power bank for RPi

### Step 7: Wiring Connections (CRITICAL)

**Use the GPIO Pin Mapping document (01_HARDWARE_PIN_MAPPING.md)**

Follow this order:

1. **Common Ground First** (most important!)
   ```
   Battery GND ═╦═ L298N GND ═╦═ RPi GND ═╦═ IR Sensor GND
                 ║             ║            ║
             [Motor Return]  [Logic GND]  [Sensor Return]
   ```

2. **Motor Control Pins**
   - L298N IN1 → GPIO 17
   - L298N IN2 → GPIO 27
   - L298N ENA → GPIO 12
   - L298N IN3 → GPIO 22
   - L298N IN4 → GPIO 23
   - L298N ENB → GPIO 13

3. **Sensor Input Pins**
   - IR Left OUT → GPIO 24
   - IR Right OUT → GPIO 25
   - 5V power from RPi 5V rail

4. **Power Distribution**
   - L298N power from battery
   - RPi power from voltage regulator or power bank
   - All grounds share common connection

### Step 8: Connection Verification

Before powering on, check:

- [ ] All motors connected to L298N outputs
- [ ] All GPIO pins soldered securely
- [ ] Camera ribbon fully inserted
- [ ] Common ground between battery, L298N, and RPi
- [ ] No loose wires near moving parts
- [ ] Motors spin freely by hand
- [ ] Battery connections are solid (not taped)

---

## Phase 2: Software Setup (Day 2)

### Step 1: Flash Raspberry Pi OS

1. **Download Raspberry Pi Imager from official site**

2. **Select settings**:
   - OS: Raspberry Pi OS (64-bit)
   - Device: Raspberry Pi 4
   - Storage: Your MicroSD card

3. **Advanced Options**:
   - Hostname: `robot-pi`
   - SSH enabled
   - Username: `pi`
   - Password: `raspberry`
   - WiFi: Optional but recommended

4. **Write** (will take 3-5 minutes)

5. **Insert MicroSD into RPi** and power on

### Step 2: Initial Setup (via SSH)

```bash
# On your computer
ssh pi@robot-pi.local
# Or use IP address: ssh pi@192.168.x.x

# Password: raspberry
```

### Step 3: Complete Software Installation

```bash
# Update system
sudo apt update
sudo apt upgrade -y
sudo apt autoremove -y

# Install Python and dependencies
sudo apt install -y python3 python3-pip python3-dev

# Install OpenCV
pip install opencv-python==4.5.4.60 --upgrade
# (This takes 10-15 minutes)

# Install GPIO libraries
pip install RPi.GPIO gpiozero

# Install camera libraries
pip install picamera2 libcamera-py

# Install additional tools
pip install numpy imutils scikit-image simplejson
```

### Step 4: Enable Camera Interface

```bash
sudo raspi-config
```

Navigate:
- `Interface Options` → `Camera` → `Enable`
- `Interface Options` → `SSH` → `Enable`
- `Interfacing Options` → `GPIO` → `Enable`
- Select `Finish` and `Reboot`

```bash
sudo reboot
```

### Step 5: Copy Project Files

```bash
# Create project directory
mkdir -p ~/autonomous-robot/code
mkdir -p ~/autonomous-robot/tests
mkdir -p ~/autonomous-robot/data
mkdir -p ~/autonomous-robot/signs

# Copy all .py files from code/ folder
# Copy all test files
# Copy all documentation (.md files)

# Set permissions
chmod +x ~/autonomous-robot/code/*.py
```

---

## Phase 3: Component Testing (Day 3)

### Test Sequence

**IMPORTANT**: Test in this exact order!

#### Test 1: GPIO Setup
```bash
cd ~/autonomous-robot
sudo python3 tests/test_gpio_basic.py
```

Expected: All pins show as OK ✓

#### Test 2: Motor Control
```bash
sudo python3 code/motor_control.py
```

Expected:
- Motors spin forward 2 seconds
- Motors spin backward 2 seconds
- Motors turn left 2 seconds
- Motors turn right 2 seconds

#### Test 3: IR Sensors
```bash
sudo python3 code/ir_sensor.py
```

Expected:
- Sensors calibrate (place on black/white)
- Left on black: ~0.1, on white: ~0.9

#### Test 4: Camera
```bash
libcamera-hello --list-cameras
libcamera-hello --duration 5000
```

Expected: Camera preview shows for 5 seconds

#### Test 5: Sign Detection
```bash
python3 code/sign_detection.py
```

Expected:
- Nothing detected initially (no signs visible)
- Show printed signs to camera
- Should detect and print sign type

#### Test 6: Complete Integration
```bash
sudo python3 code/main_robot.py
```

Expected:
- Robot initializes
- Waits for input
- Can start moving

---

## Phase 4: Create Test Track (Day 4)

### Track Design

1. **Materials Needed**:
   - Black electrical tape or poster board
   - White poster board or craft paper
   - Printed sign images
   - Tape (blue painter's tape for layout)

2. **Track Layout** (minimum 2m x 1m):

```
START POINT
    │
    ▼
┌─────────────────────────────┐
│ ▮▮▮▮▮▮ (black track)        │
│    │                        │
│    ├─ SPEED LIMIT 30 sign   │
│    │                        │
│    ├─ LEFT ARROW sign       │
│    │ (turn left)            │
│    │                        │
│    ├─ STOP sign             │
│    │ (pause 2 seconds)      │
│    │                        │
│    ├─ GREEN LIGHT ◯         │
│    │                        │
│    ▼                        │
│  END POINT                  │
└─────────────────────────────┘
```

3. **Track Construction**:
   - Lay white paper as base
   - Create 5-10 cm wide black track using tape
   - Ensure track is continuous
   - Smooth corners (R > 20 cm)

4. **Sign Placement**:
   - Place 30-50 cm before relevant track point
   - Angle at 45° for visibility
   - Test camera detection distance

### Track Dimensions

```
Length: 2-3 meters minimum
Width: 30-40 cm minimum (for turns)
Track width: 5-10 cm (black carpet tape)
Clearance: 1m minimum around track
```

---

## Phase 5: Final System Test (Day 5)

### Pre-Launch Checklist

- [ ] Battery fully charged (multimeter reading: 7.4V or 11.1V)
- [ ] All motors tested and working
- [ ] IR sensors calibrated
- [ ] Camera focusing on track
- [ ] All GPIO connections verified
- [ ] Test track laid out and tested
- [ ] Sufficient lighting in test area
- [ ] Clear emergency stop path (can catch robot)
- [ ] config.py reviewed for your hardware

### Launch Sequence

1. **Power order** (Important!):
   ```
   Step 1: Connect RPi to power (via USB-C)
   Wait 30 seconds for boot
   
   Step 2: Connect battery to L298N
   Wait 5 seconds for initialization
   
   Step 3: Place robot on track at START
   ```

2. **Start Robot**:
   ```bash
   cd ~/autonomous-robot/code
   sudo python3 main_robot.py
   ```

3. **Monitor Output**:
   ```
   [Robot] Initializing system...
   [Robot] Motor control initialized
   [Robot] IR sensors ready
   [Robot] Camera started
   [Robot] Starting robot...
   ```

4. **Observe Behavior**:
   - Robot should drive forward
   - IR sensors control steering
   - Camera detects signs
   - Robot responds to detected signs

### Expected Behavior Timeline

```
t=0-2s:     Robot initializes, drives forward
t=2-10s:    Lane following (IR correction)
t=10-15s:   Speed limit sign detected → Speed reduced
t=15-20s:   Arrow sign → Turn executed
t=20-25s:   STOP sign → Pause 2 seconds
t=25-30s:   Continues forward on green light
t=30s:      Reaches end, stops
```

### Troubleshooting During Test

| Symptom | Quick Fix |
|---------|-----------|
| Robot doesn't move | Check battery |
| Veers to one side | Adjust TURN_SPEED_RATIO |
| Doesn't see signs | Raise camera 5 cm |
| Crashes into turns | Reduce BASE_SPEED |
| Sensor readings unstable | Increase IR_SMOOTHING_WINDOW |

---

## Phase 6: Performance Tuning (Ongoing)

### Speed Optimization

1. **If too slow**:
   ```python
   # config.py
   BASE_SPEED = 90  # (instead of 75)
   ```

2. **If crashes or unstable**:
   ```python
   # config.py
   BASE_SPEED = 50  # (slower for control)
   IR_SMOOTHING_WINDOW = 10  # (more stable)
   ```

### Accuracy Improvement

1. **Better lane following**:
   ```python
   IR_SMOOTHING_WINDOW = 8  # Average more readings
   TURN_SPEED_RATIO = 0.3   # Tighter turns
   ```

2. **Better sign detection**:
   ```python
   STOP_SIGN_THRESHOLD = 0.75  # More selective
   ARROW_SIGN_THRESHOLD = 0.75
   ```

### Extended Testing

```bash
# Test with different lighting
# Test with curved tracks
# Test with multiple signs in sequence
# Log all data for analysis
LOG_SENSOR_DATA = True  # In config.py
```

---

## Phase 7: Production Deployment

### Final System Checks

1. **Hardware**:
   - All connections tight
   - No loose wires
   - Battery fully charged
   - Motors smooth operation
   - Camera clear image

2. **Software**:
   - All modules updated
   - config.py optimized for your setup
   - Test scripts all passing
   - Logs enabled for troubleshooting

3. **Safety**:
   - Clear test area
   - Emergency stop procedure known
   - Backup power available
   - Data backup available

### Long-Term Operation

1. **Battery Management**:
   - Check voltage before each test
   - Recharge if below 7V
   - Monitor for damage/swelling

2. **Sensor Maintenance**:
   - Clean camera lens weekly
   - Check IR sensors for dust
   - Verify track contrast regularly

3. **Code Updates**:
   - Keep backups of working config
   - Test new changes on bench first
   - Document all modifications

### Logging & Analysis

```bash
# View current logs
tail -100 ~/autonomous-robot/data/robot_log.txt

# Analyze performance
grep SUCCESS ~/autonomous-robot/data/robot_log.txt | wc -l

# Debug issues
grep ERROR ~/autonomous-robot/data/robot_log.txt
```

---

## Troubleshooting Matrix

### "Robot won't start"

1. Check power:
   ```bash
   vcgencmd measure_temp  # If this works, RPi is on
   ```

2. Check permissions:
   ```bash
   sudo python3 main_robot.py  # Use sudo!
   ```

3. Check imports:
   ```bash
   python3 -c "import motor_control"
   ```

### "Motors not responding"

1. Check voltage:
   ```bash
   # Multimeter on battery terminals
   # Should read 7.4V or 11.1V
   ```

2. Test directly:
   ```bash
   sudo python3 code/motor_control.py
   ```

3. Check connections:
   ```bash
   # Use "gpio readall" to see GPIO states
   gpio readall
   ```

### "Sensors not reading"

1. Verify hardware:
   ```bash
   sudo python3 tests/test_gpio_basic.py
   ```

2. Manual calibration:
   ```bash
   sudo python3 code/ir_sensor.py
   # Follow calibration prompts
   ```

### "Signs not detected"

1. Test camera:
   ```bash
   libcamera-hello --duration 5000
   ```

2. Adjust settings:
   ```python
   # config.py
   STOP_SIGN_THRESHOLD = 0.50  # More lenient
   ```

3. Improve environment:
   - Better lighting
   - Clearer signs
   - Different angle/distance

---

## Success Criteria

Your robot is ready when:

✓ Lane following works on 2m track
✓ Recognizes at least 3 different signs
✓ Responds correctly to sign commands
✓ Operates for 30+ minutes on single charge
✓ Safely stops when required
✓ Handles turns without crashing
✓ All components functional in your environment

---

## Next Steps After Success

### Optional Enhancements

1. **Add motor encoders** for speed feedback
2. **Implement PID control** for smoother movement
3. **Add ultrasonic sensor** for obstacle detection
4. **Improve sign detection** with ML model (YOLOv5)
5. **Add telemetry** and cloud logging
6. **Build web dashboard** for monitoring

### Advanced Projects

- Multiple robot coordination
- Autonomous path planning
- Light-based charging dock
- Real-time video streaming
- Voice commands
- Mobile app control

---

## Support & Troubleshooting

If you get stuck:

1. **Review relevant documentation** (01-05 files)
2. **Run individual test** (tests/ folder)
3. **Check config.py** for parameter issues
4. **Verify hardware connections** (multimeter test)
5. **Search error messages** in documentation
6. **Isolate problem** to specific component

---

## Final Notes

🎯 **Patience**: Debugging is 80% of robotics. Test systematically!

🎓 **Learn**: Each component teaches valuable electronics & CS concepts

⚡ **Safety**: Always know how to emergency stop your robot

📝 **Document**: Keep notes of what works and what doesn't

🚀 **Have fun**: Building robots is awesome! 

---

**You're now ready to deploy your autonomous robot!** 🤖

Go back to [README.md](README.md) for quick navigation to all resources.

