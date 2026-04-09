# Hardware Connection Guide - Step by Step

---

## **IMPORTANT: RPi 4 Physical Pin Layout Reference**

Before you start, print or bookmark this pin layout. It shows the physical pin positions on your Raspberry Pi 4.

### **Raspberry Pi 4 Physical Pin Diagram (40-pin header)**

```
                    USB Power
                        ↑
    ┌──────────────────────────────┐
    │  ↑ Micro SD Card / Camera    │
    │ GND  5V    3V3  GPIO  GND     │
    │  ●    ●     ●    ●    ●       │
    │ 39   40    1-4   5-38  39     │
    │                                │
    │ PIN 1 (Top-Left) = 3V3        │
    │ PIN 40 (Btm-Right) = GND      │
    └──────────────────────────────┘
```

### **Pin Grid (Use this to find pins)**

```
LEFT SIDE               RIGHT SIDE
(Odd pins 1-39)        (Even pins 2-40)

Pin 1  = 3V3           Pin 2  = 5V
Pin 3  = GPIO2         Pin 4  = 5V
Pin 5  = GPIO3         Pin 6  = GND
Pin 7  = GPIO4         Pin 8  = GPIO14
Pin 9  = GND           Pin 10 = GPIO15
Pin 11 = GPIO17 ◄─────────── Pin 12 = GPIO18
Pin 13 = GPIO27 ◄─────────── Pin 14 = GND
Pin 15 = GPIO22 ◄─────────── Pin 16 = GPIO23
Pin 17 = 3V3           Pin 18 = GPIO24 ◄─────── IR RIGHT
Pin 19 = GPIO10        Pin 20 = GND
Pin 21 = GPIO9         Pin 22 = GPIO25 ◄─────── IR LEFT
Pin 23 = GPIO11        Pin 24 = GPIO8
Pin 25 = GND           Pin 26 = GPIO7
Pin 27 = GPIO0         Pin 28 = GPIO1
Pin 29 = GPIO5         Pin 30 = GND
Pin 31 = GPIO6         Pin 32 = GPIO12 ◄─────── PWM LEFT
Pin 33 = GPIO13 ◄─────────── Pin 34 = GND  ◄─── Pin 33 = PWM RIGHT
Pin 35 = GPIO19        Pin 36 = GPIO16
Pin 37 = GPIO26        Pin 38 = GPIO20
Pin 39 = GND           Pin 40 = GPIO21
```

### **Quick Reference Table: GPIO to Physical Pins (Your Project)**

| Component | GPIO | Physical Pin | Function |
|-----------|------|-------------|----------|
| **LEFT MOTOR** |
| L298N IN1 | GPIO 17 | **11** | Motor Left Forward |
| L298N IN2 | GPIO 27 | **13** | Motor Left Backward |
| L298N ENA | GPIO 12 | **32** | Motor Left Speed (PWM) |
| **RIGHT MOTOR** |
| L298N IN3 | GPIO 22 | **15** | Motor Right Forward |
| L298N IN4 | GPIO 23 | **16** | Motor Right Backward |
| L298N ENB | GPIO 13 | **33** | Motor Right Speed (PWM) |
| **IR SENSORS** |
| IR Left | GPIO 24 | **18** | Lane Detection Left |
| IR Right | GPIO 25 | **22** | Lane Detection Right |
| **POWER & GND** |
| GND | - | **6, 9, 14, 20, 25, 30, 34, 39** | Common Ground |
| 5V | - | **2, 4, 17** | Logic Power |

### **Wiring Cheat Sheet (Copy/Print This)**

**Easiest Connections to Remember:**
- 🔴 **5V Power pins**: Use Pin 2 or Pin 4 (doesn't matter which 5V)
- ⚫ **GND Ground pins**: Use Pin 6, 9, 14, 20, 25, 30, 34, or 39 (any GND)
- 🟢 **GPIO17 (Left Fwd)**: Count to **Pin 11** (left side)
- 🟢 **GPIO27 (Left Bwd)**: Count to **Pin 13** (left side)
- 🟢 **GPIO22 (Right Fwd)**: Count to **Pin 15** (left side)
- 🟢 **GPIO23 (Right Bwd)**: Count to **Pin 16** (right side)
- 🟡 **GPIO12 (L-Speed)**: Count to **Pin 32** (right side)
- 🟡 **GPIO13 (R-Speed)**: Count to **Pin 33** (left side)
- 🔵 **GPIO24 (IR-Right)**: Count to **Pin 18** (right side)
- 🔵 **GPIO25 (IR-Left)**: Count to **Pin 22** (right side)

---

## **Connection Approach**

**Best Practice**: Use a jumper wire color scheme:
```
🔴 Red    = 5V Power
⚫ Black   = GND Ground
🟢 Green   = GPIO Signals (direction control)
🟡 Yellow  = GPIO PWM (speed control)
🔵 Blue    = GPIO Input (IR sensors)
```

---

## **STEP-BY-STEP PHYSICAL PIN CONNECTIONS**

### **Complete Wiring Checklist with Physical Pins**

Print this section! Mark off each connection as you complete it.

#### **SECTION A: Motor Control (L298N to RPi)**
```
L298N Module         →    Raspberry Pi Physical Pin
────────────────────      ──────────────────────────
IN1 (Left Fwd)       →    GPIO 17 [Pin 11]         ☐
IN2 (Left Bwd)       →    GPIO 27 [Pin 13]         ☐
ENA (Left Speed PWM) →    GPIO 12 [Pin 32]         ☐

IN3 (Right Fwd)      →    GPIO 22 [Pin 15]         ☐
IN4 (Right Bwd)      →    GPIO 23 [Pin 16]         ☐
ENB (Right Speed PWM)→    GPIO 13 [Pin 33]         ☐

GND                  →    GND [Pins 6,9,14,20,25,30,34,39] ☐ CRITICAL!
+5V (Logic)          →    5V [Pins 2 or 4]         ☐
```

#### **SECTION B: IR Sensors to RPi**
```
Left IR Sensor (LM393)    →    Raspberry Pi Physical Pin
──────────────────────────      ──────────────────────────
OUT (Signal)              →    GPIO 24 [Pin 18]     ☐
+5V (Power)               →    5V [Pins 2 or 4]    ☐
GND (Ground)              →    GND [Pins 6,9,14,20,25,30,34,39] ☐

Right IR Sensor (LM393)   →    Raspberry Pi Physical Pin
───────────────────────────     ──────────────────────────
OUT (Signal)              →    GPIO 25 [Pin 22]     ☐
+5V (Power)               →    5V [Pins 2 or 4]    ☐
GND (Ground)              →    GND [Pins 6,9,14,20,25,30,34,39] ☐
```

#### **SECTION C: Power Distribution**
```
Battery Connection        →    L298N / Devices
──────────────────────────     ──────────────────
+7.4V or +11.1V           →    L298N +12V Pin     ☐
GND (Battery -)           →    L298N GND Pin      ☐
                          →    RPi GND [Multiple options] ☐
L298N +5V Output          →    RPi 5V [Pins 2,4] ☐ (Optional)
```

---





### Step 1-1: Motor Control Pins
1. **Left Motor Direction**:
   - L298N IN1 → RPi GPIO 17 **(Physical Pin 11)** - Motor Left Forward
   - L298N IN2 → RPi GPIO 27 **(Physical Pin 13)** - Motor Left Backward
   - L298N ENA → RPi GPIO 12 **(Physical Pin 32)** - PWM for speed

2. **Right Motor Direction**:
   - L298N IN3 → RPi GPIO 22 **(Physical Pin 15)** - Motor Right Forward
   - L298N IN4 → RPi GPIO 23 **(Physical Pin 16)** - Motor Right Backward
   - L298N ENB → RPi GPIO 13 **(Physical Pin 33)** - PWM for speed

### Step 1-2: Power Connections
1. L298N GND → RPi GND **(Physical Pin 6, 9, 14, 20, 25, 30, 34, or 39)** ⚠️ CRITICAL - common ground
2. L298N +5V → RPi 5V **(Physical Pin 2 or Pin 4)** - for logic circuits
3. L298N +12V (Motor Power):
   - Option A: 3x 18650 (11.1V) for more torque
   - Option B: 2x 18650 (7.4V) for safer operation (recommended)
   - Use a voltage regulator or step-down converter

4. Motor Power Supply GND → L298N GND → RPi GND (all connected)

### Step 1-3: Motor Connections
1. **Left Motor**:
   - Motor + Terminal → L298N OUT1
   - Motor - Terminal → L298N OUT2

2. **Right Motor**:
   - Motor + Terminal → L298N OUT3
   - Motor - Terminal → L298N OUT4

---

## Part 2: IR Sensor (LM393 Module) Connections

### Step 2-1: Left IR Sensor
- LM393 Module +5V → RPi 5V **(Physical Pin 2 or Pin 4)**
- LM393 Module GND → RPi GND **(Physical Pin 6, 9, 14, 20, 25, 30, 34, or 39)**
- LM393 Module OUT → RPi GPIO 24 **(Physical Pin 18)** - Digital input

### Step 2-2: Right IR Sensor
- LM393 Module +5V → RPi 5V **(Physical Pin 2 or Pin 4)**
- LM393 Module GND → RPi GND **(Physical Pin 6, 9, 14, 20, 25, 30, 34, or 39)**
- LM393 Module OUT → RPi GPIO 25 **(Physical Pin 22)** - Digital input

### Step 2-3: IR Sensor Placement
```
        FRONT OF ROBOT
    ┌─────────────────┐
    │   RPi Camera    │
    │       (V2)      │
    └─────────────────┘
           │
    ┌──IR-L──   ──IR-R──┐ (1-2 inches apart)
    │                    │
    ├─ Left Motor  Right Motor ─┤
    │                    │
    └────────────────────┘
```
- **Height**: 0.5-1 cm above ground
- **Angle**: Pointing downward at ~45°
- **Distance**: Check for black track (low reflectance = LOW signal)

---

## Part 3: Pi Camera V2 Connection

### Step 3-1: Camera Ribbon Connection
1. Gently open the CSI port 0 clip on RPi (pull tabs slightly outward)
2. Insert 15-pin ribbon cable with **blue side facing USB ports**
3. Push clip back to secure (click sound = properly seated)

### Step 3-2: Camera Placement
- Mount **facing forward** above the black track
- **Height**: 10-15 cm above ground for sign detection
- **Angle**: Slightly downward for sign visibility
- **FOV**: Should capture road width + signs

---

## Part 4: Power Supply Setup

### Option A: Higher Power (11.1V) - For heavier robots
```
  [18650 Cell 1] ─┐
                  ├─ [L298N +12V] → Motors
  [18650 Cell 2] ─┤
                  └─ [Voltage Regulator] → RPi 5V
  [18650 Cell 3] ─┘
```

### Option B: Standard Power (7.4V) - Recommended for prototyping
```
  [18650 Cell 1] ─┐
                  ├─ [L298N +12V] → Motors
  [18650 Cell 2] ─┘
  
  [USB Power Bank] or [Step-down 7.4V → 5V] → RPi USB-C
```

### Step 4-1: Battery Configuration
1. Use 2x 18650 cells in **series** for ~7.4V (safer for RPi)
2. Connect battery to XT60 connector for easy disconnect
3. XT60 → L298N +12V and GND
4. RPi power: USB-C cable from step-down converter OR USB power bank

### Step 4-2: Safe Power Sequence
1. **DO NOT power RPi and motors simultaneously from same battery** (voltage drop issues)
2. Power RPi first via USB-C (from separate source or regulator)
3. Then power L298N motors (after RPi boots)

---

## Part 5: Ground Connection Verification (CRITICAL)

Before powering on, verify all grounds are connected:

```
Multiple GND options on RPi 4:
- Physical Pin 6  = GND (Near Pin 5)
- Physical Pin 9  = GND (Near Pin 7)
- Physical Pin 14 = GND (Near Pin 13)
- Physical Pin 20 = GND (Near Pin 19)
- Physical Pin 25 = GND (Near Pin 25)
- Physical Pin 30 = GND (Near Pin 29)
- Physical Pin 34 = GND (Near Pin 33) ← Close to GPIO13
- Physical Pin 39 = GND (Near Pin 38)

PICK ANY PIN AND CONNECT:
        Battery GND ═══════ L298N GND ═══════ RPi GND (Pin 6, 9, 14, 20, 25, 30, 34, or 39)
                ═════════════════════════════════════════════════════════
```

⚠️ **All grounds MUST be connected together!** This is the most common source of issues.

---

## Wiring Verification Checklist

- [ ] All power connections use correct polarity
- [ ] All 4 motor pins (IN1, IN2, IN3, IN4) connected
- [ ] Both PWM pins (ENA, ENB) connected to GPIO 12 & 13
- [ ] IR sensor OUT pins connected to GPIO 24 & 25
- [ ] Camera ribbon fully inserted and secured
- [ ] Common ground between RPi, L298N, and IR sensors
- [ ] No loose or exposed wires
- [ ] Battery connectors soldered (not taped)
- [ ] Motor shafts spin freely when powered

---

## Testing Connections (Before Full Assembly)

1. **Power Test**: Apply battery → RPi boots → Camera stream works
2. **Motor Test**: Run test code → motors respond to GPIO signals
3. **IR Sensor Test**: Black paper over sensors → GPIO 24/25 change state
4. **Camera Test**: Python script → camera captures images

See `03_SOFTWARE_SETUP.md` for testing commands.
