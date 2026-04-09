# 🔌 Physical Pin Connection Quick Guide

**PRINT THIS PAGE AND BRING TO YOUR WORKSPACE!**

---

## **One-Minute Setup Reference**

```
YOUR ROBOT PIN CONNECTIONS (8 total for motors)

┌─────────────────────────────────────┐
│  L298N Motor Driver Connections     │
├─────────────────────────────────────┤
│  L298N Pin → RPi Physical Pin       │
├─────────────────────────────────────┤
│  IN1    → Pin 11 (GPIO 17)          │ ← Motor Left Forward
│  IN2    → Pin 13 (GPIO 27)          │ ← Motor Left Backward  
│  ENA    → Pin 32 (GPIO 12)          │ ← Left Motor Speed (PWM)
│                                      │
│  IN3    → Pin 15 (GPIO 22)          │ ← Motor Right Forward
│  IN4    → Pin 16 (GPIO 23)          │ ← Motor Right Backward
│  ENB    → Pin 33 (GPIO 13)          │ ← Right Motor Speed (PWM)
│                                      │
│  GND    → Pin 6, 9, 14, 20,         │ ← Pick ANY GND pin
│           25, 30, 34, or 39         │
│                                      │
│  +5V    → Pin 2 or 4                │ ← For logic circuits
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  IR Sensor Connections (×2 sensors) │
├─────────────────────────────────────┤
│  LM393 Pin → RPi Physical Pin       │
├─────────────────────────────────────┤
│  LEFT IR:                            │
│  OUT  → Pin 22 (GPIO 25)            │
│  +5V  → Pin 2 or 4                  │
│  GND  → Pin 6, 9, 14, 20, 25,       │
│         30, 34, or 39               │
│                                      │
│  RIGHT IR:                           │
│  OUT  → Pin 18 (GPIO 24)            │
│  +5V  → Pin 2 or 4                  │
│  GND  → Pin 6, 9, 14, 20, 25,       │
│         30, 34, or 39               │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  Power Connections                  │
├─────────────────────────────────────┤
│  Battery (7.4V or 11.1V)            │
│    ├─ GND  → L298N GND              │
│    └─ +    → L298N +12V             │
│                                      │
│  Connect L298N output to RPi:        │
│  L298N +5V → RPi Pin 2 or 4         │
│  L298N GND → RPi Pin 6, 9, 14, 20,  │
│              25, 30, 34, or 39      │
└─────────────────────────────────────┘
```

---

## **Physical Pin Diagram - Mark Where You Connect!**

```
        USB POWER (Bottom)
              ↓

  LEFT COLUMN    RIGHT COLUMN
  (ODD PINS)     (EVEN PINS)

   Pin 1  ●●  Pin 2   ← 5V for IR & L298N      ☑
   Pin 3  ●●  Pin 4   ← Another 5V option      
   Pin 5  ●●  Pin 6   ← GND (use this!)       ☑
   Pin 7  ●●  Pin 8   
   Pin 9  ●●  Pin 10  ← GND option             
  Pin 11  ●●  Pin 12  ← GPIO17: L298N IN1     ☑
  Pin 13  ●●  Pin 14  ← GPIO27: L298N IN2     ☑
  Pin 15  ●●  Pin 16  ← GPIO22: L298N IN3     ☑
  Pin 17  ●●  Pin 18  ← GPIO23: L298N IN4     ☑
  Pin 19  ●●  Pin 20  ← GPIO24: IR RIGHT      ☑
  Pin 21  ●●  Pin 22  ← GPIO25: IR LEFT       ☑
  Pin 23  ●●  Pin 24  
  Pin 25  ●●  Pin 26  ← GND option
  Pin 27  ●●  Pin 28  
  Pin 29  ●●  Pin 30  ← GND option
  Pin 31  ●●  Pin 32  ← GPIO12: ENA (PWM)     ☑
  Pin 33  ●●  Pin 34  ← GPIO13: ENB (PWM)     ☑
  Pin 35  ●●  Pin 36  
  Pin 37  ●●  Pin 38  
  Pin 39  ●●  Pin 40  ← GND option

   ALL GROUNDS MUST CONNECT TO ONE OF:
   Pins 6, 9, 14, 20, 25, 30, 34, or 39
```

---

## **Step-by-Step Wiring Order**

**Do it in this order to avoid confusion:**

```
STEP 1: Common Ground (FIRST & MOST CRITICAL)
┌──────────────────────────────────────────────┐
│ Connect ALL grounds together:                │
│                                              │
│ Battery GND ──────┐                          │
│                   ├──→ L298N GND            │
│ L298N +5V GND ────┤                          │
│                   ├──→ RPi Pin 6 (or 9,14..) │
│ IR Left GND ──────┤                          │
│ IR Right GND ─────┘                          │
│                                              │
│ ✓ CHECK: All device grounds connected!      │
└──────────────────────────────────────────────┘

STEP 2: 5V Power (shared)
┌──────────────────────────────────────────────┐
│ +5V connects to:                             │
│ - RPi Pin 2 or 4                             │
│ - L298N +5V input (logic power)              │
│ - IR Left +5V                                │
│ - IR Right +5V                               │
│                                              │
│ ✓ CHECK: All 5V devices powered!             │
└──────────────────────────────────────────────┘

STEP 3: Motor Control Signals (color: 🟢 Green)
┌──────────────────────────────────────────────┐
│ L298N IN1  → Pin 11  (GPIO 17)               │
│ L298N IN2  → Pin 13  (GPIO 27)               │
│ L298N IN3  → Pin 15  (GPIO 22)               │
│ L298N IN4  → Pin 16  (GPIO 23)               │
│                                              │
│ ✓ CHECK: All 4 direction pins connected!    │
└──────────────────────────────────────────────┘

STEP 4: Motor Speed PWM (color: 🟡 Yellow)
┌──────────────────────────────────────────────┐
│ L298N ENA  → Pin 32  (GPIO 12)               │
│ L298N ENB  → Pin 33  (GPIO 13)               │
│                                              │
│ ✓ CHECK: Both PWM pins connected!            │
└──────────────────────────────────────────────┘

STEP 5: IR Sensor Signals (color: 🔵 Blue)
┌──────────────────────────────────────────────┐
│ IR Right OUT  → Pin 18  (GPIO 24)            │
│ IR Left OUT   → Pin 22  (GPIO 25)            │
│                                              │
│ ✓ CHECK: Both IR signals connected!          │
└──────────────────────────────────────────────┘

STEP 6: Motor Connections
┌──────────────────────────────────────────────┐
│ Left Motor  → L298N OUT1 & OUT2              │
│ Right Motor → L298N OUT3 & OUT4              │
│                                              │
│ ✓ CHECK: Motors spin freely!                 │
└──────────────────────────────────────────────┘

STEP 7: Power Supply
┌──────────────────────────────────────────────┐
│ Battery +   → L298N +12V                     │
│ Battery GND → L298N GND (already done!)      │
│                                              │
│ ⚠️ VERIFY POLARITY BEFORE CONNECTING!        │
└──────────────────────────────────────────────┘
```

---

## **Connection Checklist - Mark as You Go**

```
MOTOR CONTROL
 ☐ IN1  connected to Pin 11
 ☐ IN2  connected to Pin 13
 ☐ IN3  connected to Pin 15
 ☐ IN4  connected to Pin 16
 ☐ ENA  connected to Pin 32
 ☐ ENB  connected to Pin 33
 ☐ GND  connected to Pin 6 (or alt: 9,14,20,25,30,34,39)
 ☐ +5V  connected to Pin 2 or 4

IR SENSORS
 ☐ Left IR OUT   connected to Pin 22
 ☐ Left IR +5V   connected to Pin 2 or 4
 ☐ Left IR GND   connected to GND pins
 ☐ Right IR OUT  connected to Pin 18
 ☐ Right IR +5V  connected to Pin 2 or 4
 ☐ Right IR GND  connected to GND pins

MOTORS
 ☐ Left motor    connected to L298N OUT1 & OUT2
 ☐ Right motor   connected to L298N OUT3 & OUT4
 ☐ Motors spin freely (no friction)

POWER
 ☐ Battery +     connected to L298N +12V
 ☐ Battery -     connected to L298N GND
 ☐ L298N GND     connected to RPi GND
 ☐ All grounds   tested with multimeter (continuity)

FINAL CHECK
 ☐ No loose wires
 ☐ No exposed connections
 ☐ Polarity verified (+ and -)
 ☐ All solder joints solid
 ☐ No shorts detected
```

---

## **Quick Pin Counter** 

If you can't remember which pin is which:

```
REMEMBER THESE:
- Pin 2 = 5V (first even pin)
- Pin 6 = GND (first ground after pin 2)
- Pin 11 = GPIO17 (first GPIO after pin 6, LEFT side)
- Pin 13 = right below pin 11 = GPIO27
- Pin 15 = right below pin 13 = GPIO22
- ...and so on

COUNTING TIP:
Top-left corner is Pin 1
If on LEFT side: count down odd numbers (1,3,5,7...)
If on RIGHT side: count down even numbers (2,4,6,8...)
```

---

## **Most Common Mistakes**

```
❌ Forgetting ground connection
✓ Solution: Connect ALL device GNDs to same pins (6, 9, 14, etc)

❌ Reversed polarity on battery
✓ Solution: Red = +, Black = GND. Check BEFORE powering!

❌ Wrong pin numbers
✓ Solution: Use this guide! Pin 11 ≠ GPIO 11

❌ Motor wires to GPIO pins
✓ Solution: Motors go to L298N OUT1-4, NOT directly to RPi

❌ IR sensors to 3.3V instead of 5V
✓ Solution: IR sensors NEED 5V (Pin 2 or 4)

❌ Forgetting PWM pins
✓ Solution: ENA → Pin 32, ENB → Pin 33 (for speed control)
```

---

## **Testing Each Connection**

**Before plugging in battery:**

```
1. VISUAL CHECK
   - No loose wires?
   - Correct pins?
   - Proper solder joints?

2. MULTIMETER CHECK
   - Measure voltage between 5V and GND: Should be 5V
   - Measure voltage between +12V and GND: Should be 7.4V or 11.1V
   - Test continuity on all GND connections

3. MOTOR SPIN TEST (with battery connected)
   - Manual spin: Motors should roll freely
   - No grinding or resistance?

4. GPIO TEST (from RPi terminal)
   - sudo python3 tests/test_gpio_basic.py
   - All pins should show OK
```

---

**🎯 You've got this! Take your time, use this guide, and your robot will work perfectly!** 🤖

