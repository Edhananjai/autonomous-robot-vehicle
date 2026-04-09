# Autonomous Robot - Hardware Pin Mapping

---

## **RASPBERRY PI 4 PHYSICAL PIN DIAGRAM - PRINT THIS!**

This is your reference guide. Bookmark or print this page!

```
RASPBERRY PI 4 - 40 PIN HEADER LAYOUT
(View from above with USB/Power at BOTTOM)

┌─────────────────────────────────────────────────┐
│  YOUR ROBOT CONNECTIONS HIGHLIGHTED             │
│                                                   │
│  PIN 1  (3V3)    ─┬─  PIN 2  (5V) ← PWR        │
│  PIN 3  (GPIO2)  ─┼─  PIN 4  (5V) ← PWR        │
│  PIN 5  (GPIO3)  ─┼─  PIN 6  (GND) ← GND ✓     │
│  PIN 7  (GPIO4)  ─┼─  PIN 8  (GPIO14)          │
│  PIN 9  (GND)    ─┼─  PIN 10 (GPIO15)          │
│  PIN 11 (GPIO17) ─┤  PIN 12 (GPIO18)  ← L298N IN1
│  PIN 13 (GPIO27) ─┤  PIN 14 (GND)     ← L298N IN2 & GND
│  PIN 15 (GPIO22) ─┤  PIN 16 (GPIO23)  ← L298N IN3 & IN4
│  PIN 17 (3V3)    ─┼─  PIN 18 (GPIO24) ← IR RIGHT ✓
│  PIN 19 (GPIO10) ─┼─  PIN 20 (GND)    ← GND option
│  PIN 21 (GPIO9)  ─┼─  PIN 22 (GPIO25) ← IR LEFT ✓
│  PIN 23 (GPIO11) ─┼─  PIN 24 (GPIO8)
│  PIN 25 (GND)    ─┼─  PIN 26 (GPIO7)  ← GND option
│  PIN 27 (GPIO0)  ─┼─  PIN 28 (GPIO1)
│  PIN 29 (GPIO5)  ─┼─  PIN 30 (GND)    ← GND option
│  PIN 31 (GPIO6)  ─┼─  PIN 32 (GPIO12) ← L298N ENA ✓
│  PIN 33 (GPIO13) ─┤  PIN 34 (GND)     ← L298N ENB & GND ✓
│  PIN 35 (GPIO19) ─┼─  PIN 36 (GPIO16)
│  PIN 37 (GPIO26) ─┼─  PIN 38 (GPIO20)
│  PIN 39 (GND)    ─┼─  PIN 40 (GPIO21) ← GND option
│                   │
│                   └─ USB/Power connections
│
┌─────────────────────────────────────────────────┐
│  COUNTING RULE:                                  │
│  Left column = ODD pins (1,3,5,7...37,39)      │
│  Right column = EVEN pins (2,4,6,8...38,40)    │
│                                                   │
│  ✓ = Your project uses this pin                 │
│  PWR = Power (for IR & L298N +5V)              │
│  GND = Ground (pick any GND pin)               │
└─────────────────────────────────────────────────┘
```

---

## **Easiest Connection Guide**

### **What to Memorize (Just 8 connections!)**

```
L298N Motor Driver → RPi 4
───────────────────────────
IN1  → Pin 11  (GPIO 17)
IN2  → Pin 13  (GPIO 27)
ENA  → Pin 32  (GPIO 12) - PWM Speed
IN3  → Pin 15  (GPIO 22)
IN4  → Pin 16  (GPIO 23)
ENB  → Pin 33  (GPIO 13) - PWM Speed
GND  → Pin 6, 9, 14, 20, 25, 30, 34, or 39 (any!)
+5V  → Pin 2 or 4 (either one)

IR Sensors
──────────
Left  OUT  → Pin 22 (GPIO 25)
Right OUT  → Pin 18 (GPIO 24)
+5V        → Pin 2 or 4
GND        → Pin 6, 9, 14, 20, 25, 30, 34, or 39 (any!)
```

---

## RPi 4 GPIO Pin Configuration with Physical Pins

### Motor Control (L298N)
| Component | GPIO Pin | Physical Pin | L298N Pin | Description |
|-----------|----------|------------|-----------|-------------|
| Motor Left - Forward | GPIO 17 | **Pin 11** | IN1 | Left motor forward |
| Motor Left - Backward | GPIO 27 | **Pin 13** | IN2 | Left motor backward |
| Motor Left - Speed (PWM) | GPIO 12 | **Pin 32** | ENA | Left motor speed |
| Motor Right - Forward | GPIO 22 | **Pin 15** | IN3 | Right motor forward |
| Motor Right - Backward | GPIO 23 | **Pin 16** | IN4 | Right motor backward |
| Motor Right - Speed (PWM) | GPIO 13 | **Pin 33** | ENB | Right motor speed |
| **GND** | GND | **6, 9, 14, 20, 25, 30, 34, 39** | GND | Common ground |
| **+5V** | 5V | **2, 4** | +5V | Power (from L298N) |

### IR Sensors (LM393 Modules)
| Sensor | GPIO Pin | Physical Pin | LM393 Module Pin | Function |
|--------|----------|------------|------------------|----------|
| IR Left | GPIO 24 | **Pin 18** | OUT | Detect track (left side) |
| IR Right | GPIO 25 | **Pin 22** | OUT | Detect track (right side) |
| **GND** | GND | **6, 9, 14, 20, 25, 30, 34, 39** | GND | Common ground |
| **+5V** | 5V | **2, 4** | +5V | Power supply |

### Pi Camera V2
| Connection | RPi Port | Details |
|-----------|----------|---------|
| Camera Ribbon | CSI Port 0 | 15-pin ribbon cable |
| GND | GND | Ground reference |

### Power Distribution
| Component | Voltage | Source |
|-----------|---------|--------|
| RPi 4 | 5V @ 3A | 18650 Battery + Step-down converter (USB-C) |
| L298N Motors | 6-12V (use 9V recommended) | 2x 18650 in series (7.4V) or 3x (11.1V) |
| IR Sensors | 5V | RPi 5V pin with current limiting |
| Pi Camera V2 | 5V | RPi 5V pin |

## Wiring Checklist
- [ ] RPi GND (Pins 6, 9, 14, 20, 25, 30, 34, 39) to L298N GND (common ground - CRITICAL)
- [ ] RPi GND (Pins 6, 9, 14, 20, 25, 30, 34, 39) to IR sensors GND
- [ ] L298N ENA to GPIO 12 / Pin 32 (PWM capable)
- [ ] L298N ENB to GPIO 13 / Pin 33 (PWM capable)
- [ ] L298N IN1 to GPIO 17 / Pin 11 (Motor Left Forward)
- [ ] L298N IN2 to GPIO 27 / Pin 13 (Motor Left Backward)
- [ ] L298N IN3 to GPIO 22 / Pin 15 (Motor Right Forward)
- [ ] L298N IN4 to GPIO 23 / Pin 16 (Motor Right Backward)
- [ ] Motor Left to L298N OUT1 & OUT2
- [ ] Motor Right to L298N OUT3 & OUT4
- [ ] IR Left sensor OUT to GPIO 24 / Pin 18
- [ ] IR Right sensor OUT to GPIO 25 / Pin 22
- [ ] IR Sensors +5V to RPi 5V (Pins 2 or 4)
- [ ] IR Sensors GND to RPi GND (Pins 6, 9, 14, 20, 25, 30, 34, 39)
- [ ] Camera ribbon cable to CSI Port 0 (blue side toward USB)
- [ ] Power supplies connected with correct polarity (+/- correct)

## Notes on Pin Selection
- **GPIO 12 & 13**: Hardware PWM pins for smooth speed control
- **GPIO 24 & 25**: General purpose GPIO for digital input (IR sensors)
- **GPIO 17, 27, 22, 23**: General purpose GPIO for motor direction control
- All sensors and modules share common GND with RPi (CRITICAL for digital communication)
