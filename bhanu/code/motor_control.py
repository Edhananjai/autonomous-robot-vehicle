# Motor Control Module - motor_control.py

import RPi.GPIO as GPIO
import time

class MotorControl:
    """
    Controls 2WD rover movement using L298N motor driver.
    Left motor via GPIO 17, 27 (direction) + GPIO 12 (PWM/speed)
    Right motor via GPIO 22, 23 (direction) + GPIO 13 (PWM/speed)
    """
    
    def __init__(self, left_fwd=17, left_bwd=27, left_pwm=12,
                 right_fwd=22, right_bwd=23, right_pwm=13,
                 pwm_freq=100, max_speed=100):
        """
        Initialize motor control pins and PWM.
        
        Args:
            left_fwd, left_bwd: GPIO pins for left motor direction
            left_pwm: GPIO pin for left motor speed (PWM)
            right_fwd, right_bwd: GPIO pins for right motor direction
            right_pwm: GPIO pin for right motor speed (PWM)
            pwm_freq: PWM frequency in Hz
            max_speed: Maximum speed percentage (0-100)
        """
        # Store pin numbers
        self.LEFT_FWD = left_fwd
        self.LEFT_BWD = left_bwd
        self.LEFT_PWM = left_pwm
        self.RIGHT_FWD = right_fwd
        self.RIGHT_BWD = right_bwd
        self.RIGHT_PWM = right_pwm
        self.PWM_FREQ = pwm_freq
        self.MAX_SPEED = max_speed
        
        # Initialize GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        # Setup pins as outputs
        for pin in [self.LEFT_FWD, self.LEFT_BWD, self.RIGHT_FWD, self.RIGHT_BWD]:
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.LOW)  # Start with motors off
        
        # Setup PWM pins
        GPIO.setup(self.LEFT_PWM, GPIO.OUT)
        GPIO.setup(self.RIGHT_PWM, GPIO.OUT)
        
        # Create PWM objects
        self.pwm_left = GPIO.PWM(self.LEFT_PWM, self.PWM_FREQ)
        self.pwm_right = GPIO.PWM(self.RIGHT_PWM, self.PWM_FREQ)
        
        # Start PWM at 0% duty cycle
        self.pwm_left.start(0)
        self.pwm_right.start(0)
        
        # Current speed state
        self.left_speed = 0
        self.right_speed = 0
        
        print("[MotorControl] Initialized successfully")
    
    def _set_motor_speed(self, pwm_obj, speed):
        """
        Set PWM duty cycle for smooth speed control.
        
        Args:
            pwm_obj: PWM object (left or right)
            speed: Speed 0-100 (percentage of max_speed)
        """
        speed = max(0, min(100, speed))  # Clamp between 0-100
        pwm_obj.ChangeDutyCycle(speed)
    
    def move_forward(self, speed=80):
        """
        Move robot forward at specified speed.
        
        Args:
            speed: Speed 0-100 (default 80%)
        """
        speed = max(0, min(100, speed))
        
        # Set direction: FWD high, BWD low
        GPIO.output(self.LEFT_FWD, GPIO.HIGH)
        GPIO.output(self.LEFT_BWD, GPIO.LOW)
        GPIO.output(self.RIGHT_FWD, GPIO.HIGH)
        GPIO.output(self.RIGHT_BWD, GPIO.LOW)
        
        # Set speed
        self._set_motor_speed(self.pwm_left, speed)
        self._set_motor_speed(self.pwm_right, speed)
        
        self.left_speed = speed
        self.right_speed = speed
        
        print(f"[Motor] Forward: {speed}%")
    
    def move_backward(self, speed=80):
        """Move robot backward at specified speed."""
        speed = max(0, min(100, speed))
        
        # Set direction: FWD low, BWD high
        GPIO.output(self.LEFT_FWD, GPIO.LOW)
        GPIO.output(self.LEFT_BWD, GPIO.HIGH)
        GPIO.output(self.RIGHT_FWD, GPIO.LOW)
        GPIO.output(self.RIGHT_BWD, GPIO.HIGH)
        
        # Set speed
        self._set_motor_speed(self.pwm_left, speed)
        self._set_motor_speed(self.pwm_right, speed)
        
        self.left_speed = -speed
        self.right_speed = -speed
        
        print(f"[Motor] Backward: {speed}%")
    
    def turn_left(self, speed=80):
        """
        Turn left by reducing left motor speed (or reversing it).
        This creates differential steering.
        """
        speed = max(0, min(100, speed))
        
        # Left motor slower/stopped, right motor forward
        GPIO.output(self.LEFT_FWD, GPIO.HIGH)
        GPIO.output(self.LEFT_BWD, GPIO.LOW)
        GPIO.output(self.RIGHT_FWD, GPIO.HIGH)
        GPIO.output(self.RIGHT_BWD, GPIO.LOW)
        
        left_speed = int(speed * 0.4)  # Left motor at 40% of speed
        right_speed = speed              # Right motor at full speed
        
        self._set_motor_speed(self.pwm_left, left_speed)
        self._set_motor_speed(self.pwm_right, right_speed)
        
        self.left_speed = left_speed
        self.right_speed = right_speed
        
        print(f"[Motor] Turn Left: L={left_speed}%, R={right_speed}%")
    
    def turn_right(self, speed=80):
        """Turn right by reducing right motor speed."""
        speed = max(0, min(100, speed))
        
        # Right motor slower/stopped, left motor forward
        GPIO.output(self.LEFT_FWD, GPIO.HIGH)
        GPIO.output(self.LEFT_BWD, GPIO.LOW)
        GPIO.output(self.RIGHT_FWD, GPIO.HIGH)
        GPIO.output(self.RIGHT_BWD, GPIO.LOW)
        
        left_speed = speed              # Left motor at full speed
        right_speed = int(speed * 0.4)  # Right motor at 40% of speed
        
        self._set_motor_speed(self.pwm_left, left_speed)
        self._set_motor_speed(self.pwm_right, right_speed)
        
        self.left_speed = left_speed
        self.right_speed = right_speed
        
        print(f"[Motor] Turn Right: L={left_speed}%, R={right_speed}%")
    
    def lane_correction(self, ir_left, ir_right, base_speed=75):
        """
        Automatic lane correction based on IR sensor feedback.
        
        Args:
            ir_left: IR sensor left reading (True = track detected)
            ir_right: IR sensor right reading (True = track detected)
            base_speed: Base forward speed
        """
        if ir_left and ir_right:
            # Both sensors on track - go straight
            self.move_forward(base_speed)
        elif ir_left and not ir_right:
            # Left sensor on track, right off - turn right
            self.turn_right(base_speed)
        elif ir_right and not ir_left:
            # Right sensor on track, left off - turn left
            self.turn_left(base_speed)
        else:
            # Both sensors off track - stop & wait for signal
            self.stop()
    
    def stop(self):
        """Stop all motors immediately."""
        self._set_motor_speed(self.pwm_left, 0)
        self._set_motor_speed(self.pwm_right, 0)
        
        self.left_speed = 0
        self.right_speed = 0
        
        print("[Motor] Stopped")
    
    def set_speed(self, left_speed, right_speed):
        """
        Independently set left and right motor speeds.
        Positive = forward, negative = backward (treated as 0 for PWM).
        
        Args:
            left_speed: -100 to +100
            right_speed: -100 to +100
        """
        left_speed = max(-100, min(100, left_speed))
        right_speed = max(-100, min(100, right_speed))
        
        # Handle direction for left motor
        if left_speed >= 0:
            GPIO.output(self.LEFT_FWD, GPIO.HIGH)
            GPIO.output(self.LEFT_BWD, GPIO.LOW)
            self._set_motor_speed(self.pwm_left, left_speed)
        else:
            GPIO.output(self.LEFT_FWD, GPIO.LOW)
            GPIO.output(self.LEFT_BWD, GPIO.HIGH)
            self._set_motor_speed(self.pwm_left, abs(left_speed))
        
        # Handle direction for right motor
        if right_speed >= 0:
            GPIO.output(self.RIGHT_FWD, GPIO.HIGH)
            GPIO.output(self.RIGHT_BWD, GPIO.LOW)
            self._set_motor_speed(self.pwm_right, right_speed)
        else:
            GPIO.output(self.RIGHT_FWD, GPIO.LOW)
            GPIO.output(self.RIGHT_BWD, GPIO.HIGH)
            self._set_motor_speed(self.pwm_right, abs(right_speed))
        
        self.left_speed = left_speed
        self.right_speed = right_speed
    
    def cleanup(self):
        """Stop motors and cleanup GPIO."""
        self.stop()
        self.pwm_left.stop()
        self.pwm_right.stop()
        GPIO.cleanup()
        print("[MotorControl] Cleanup complete")


# Test code (run this to test motor control)
if __name__ == "__main__":
    motor = MotorControl()
    
    try:
        print("\n=== Motor Control Test ===")
        
        # Test forward
        print("\n1. Moving forward for 2 seconds...")
        motor.move_forward(80)
        time.sleep(2)
        
        # Test backward
        print("\n2. Moving backward for 2 seconds...")
        motor.move_backward(80)
        time.sleep(2)
        
        # Test left turn
        print("\n3. Turning left for 2 seconds...")
        motor.turn_left(80)
        time.sleep(2)
        
        # Test right turn
        print("\n4. Turning right for 2 seconds...")
        motor.turn_right(80)
        time.sleep(2)
        
        # Test stop
        print("\n5. Stopping...")
        motor.stop()
        time.sleep(1)
        
        print("\n=== Test Complete ===")
        
    except KeyboardInterrupt:
        print("\n[Test] Interrupted by user")
    finally:
        motor.cleanup()
