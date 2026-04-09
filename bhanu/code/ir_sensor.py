# IR Sensor Lane Detection Module - ir_sensor.py

import RPi.GPIO as GPIO
import time
from collections import deque

class IRSensorLaneDetection:
    """
    Detects black track line using two IR sensors (LM393 modules).
    IR_LEFT = GPIO 24, IR_RIGHT = GPIO 25
    
    Sensor Logic:
    - HIGH (1) = No track (reflective surface)
    - LOW (0) = Track detected (black = absorbs IR)
    """
    
    def __init__(self, ir_left=24, ir_right=25, smoothing_window=5):
        """
        Initialize IR sensors.
        
        Args:
            ir_left: GPIO pin for left IR sensor
            ir_right: GPIO pin for right IR sensor
            smoothing_window: How many readings to average (for noise reduction)
        """
        self.IR_LEFT = ir_left
        self.IR_RIGHT = ir_right
        self.SMOOTHING_WINDOW = smoothing_window
        
        # Initialize GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        # Setup pins as inputs
        GPIO.setup(self.IR_LEFT, GPIO.IN)
        GPIO.setup(self.IR_RIGHT, GPIO.IN)
        
        # Smoothing buffers (circular queue)
        self.left_buffer = deque(maxlen=smoothing_window)
        self.right_buffer = deque(maxlen=smoothing_window)
        
        # State tracking
        self.left_on_track = False
        self.right_on_track = False
        self.last_update = 0
        
        print("[IRSensor] Initialized successfully")
        print(f"  Left sensor: GPIO {self.IR_LEFT}")
        print(f"  Right sensor: GPIO {self.IR_RIGHT}")
        print(f"  Smoothing window: {smoothing_window} readings")
    
    def read_raw(self):
        """
        Read raw sensor values.
        
        Returns:
            tuple: (left_raw, right_raw) where 1=no track, 0=track
        """
        left_raw = GPIO.input(self.IR_LEFT)
        right_raw = GPIO.input(self.IR_RIGHT)
        return left_raw, right_raw
    
    def read_smoothed(self):
        """
        Read sensors with smoothing for noise reduction.
        
        Returns:
            tuple: (left_smoothed, right_smoothed) - True if on track
        """
        left_raw, right_raw = self.read_raw()
        
        # Add to smoothing buffers
        self.left_buffer.append(left_raw)
        self.right_buffer.append(right_raw)
        
        # Calculate average (majority vote)
        # If average < 0.5, sensor is mostly detecting track (LOW)
        left_avg = sum(self.left_buffer) / len(self.left_buffer)
        right_avg = sum(self.right_buffer) / len(self.right_buffer)
        
        # Convert to boolean: True = on track (mostly LOW)
        self.left_on_track = left_avg < 0.5
        self.right_on_track = right_avg < 0.5
        
        return self.left_on_track, self.right_on_track
    
    def get_lane_status(self):
        """
        Get current lane detection status.
        
        Returns:
            dict: Contains sensor readings and lane state
        """
        left, right = self.read_smoothed()
        
        # Determine lane position
        if left and right:
            lane_state = "CENTERED"
        elif left and not right:
            lane_state = "DRIFT_RIGHT"  # Left sensor on track, must turn right
        elif right and not left:
            lane_state = "DRIFT_LEFT"   # Right sensor on track, must turn left
        else:
            lane_state = "OFF_TRACK"
        
        return {
            'left_sensor': left,
            'right_sensor': right,
            'lane_state': lane_state,
            'timestamp': time.time()
        }
    
    def is_on_track(self):
        """
        Check if at least one sensor detects the track.
        
        Returns:
            bool: True if on track, False if completely off
        """
        return self.left_on_track or self.right_on_track
    
    def get_correction_direction(self):
        """
        Determine which direction to turn for lane correction.
        
        Returns:
            str: 'NONE', 'LEFT', 'RIGHT', or 'STOP'
        """
        left, right = self.read_smoothed()
        
        if left and right:
            return 'NONE'           # On track, go straight
        elif left and not right:
            return 'RIGHT'          # Left on track, turn right
        elif right and not left:
            return 'LEFT'           # Right on track, turn left
        else:
            return 'STOP'           # Lost track
    
    def calibrate(self, sample_count=20, delay=0.1):
        """
        Calibrate sensor thresholds by sampling different surfaces.
        Good for understanding sensor behavior.
        
        Args:
            sample_count: Number of samples to collect
            delay: Delay between samples (seconds)
        """
        print("\n[IRSensor] Calibration starting...")
        print("Place left sensor on BLACK TRACK")
        time.sleep(2)
        
        left_track_readings = []
        print(f"Sampling left sensor on track ({sample_count} samples)...")
        for i in range(sample_count):
            left_raw, _ = self.read_raw()
            left_track_readings.append(left_raw)
            time.sleep(delay)
        
        left_track_avg = sum(left_track_readings) / len(left_track_readings)
        print(f"Left sensor on track: avg={left_track_avg:.2f}")
        
        print("\nPlace left sensor on WHITE SURFACE")
        time.sleep(2)
        
        left_white_readings = []
        print(f"Sampling left sensor on white ({sample_count} samples)...")
        for i in range(sample_count):
            left_raw, _ = self.read_raw()
            left_white_readings.append(left_raw)
            time.sleep(delay)
        
        left_white_avg = sum(left_white_readings) / len(left_white_readings)
        print(f"Left sensor on white: avg={left_white_avg:.2f}")
        
        print("\n[Calibration Results]")
        print(f"On BLACK: {left_track_avg:.2f} (LOW = good)")
        print(f"On WHITE: {left_white_avg:.2f} (HIGH = good)")
        
        if left_track_avg < 0.5 and left_white_avg > 0.5:
            print("✓ Calibration successful! Sensors working correctly.")
        else:
            print("✗ Calibration issue. Check sensor placement and reflection.")
    
    def monitor_continuous(self, duration=10, refresh_rate=10):
        """
        Monitor and print sensor readings continuously.
        
        Args:
            duration: How long to monitor (seconds)
            refresh_rate: Updates per second
        """
        print(f"\n[IRSensor] Monitoring for {duration} seconds...")
        start_time = time.time()
        interval = 1.0 / refresh_rate
        
        try:
            while time.time() - start_time < duration:
                status = self.get_lane_status()
                direction = self.get_correction_direction()
                
                print(f"L:{int(status['left_sensor'])} R:{int(status['right_sensor'])} "
                      f"State:{status['lane_state']:12} Dir:{direction}")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n[Monitor] Interrupted")
    
    def cleanup(self):
        """Cleanup GPIO."""
        GPIO.cleanup()
        print("[IRSensor] Cleanup complete")


# Test code
if __name__ == "__main__":
    sensor = IRSensorLaneDetection()
    
    try:
        print("\n=== IR Sensor Test ===\n")
        
        # Option 1: Calibration
        print("Running calibration...")
        # Uncomment to run: sensor.calibrate()
        
        # Option 2: Quick test (30 seconds)
        print("\nQuick sensor test (30 seconds):")
        print("Left | Right | Lane State | Correction")
        print("-----|-------|------------|----------")
        
        for i in range(30):
            status = sensor.get_lane_status()
            direction = sensor.get_correction_direction()
            
            left = "█" if status['left_sensor'] else " "
            right = "█" if status['right_sensor'] else " "
            
            print(f" {left}  |  {right}   | {status['lane_state']:10} | {direction}")
            time.sleep(0.5)
        
        print("\n=== Test Complete ===")
        
    except KeyboardInterrupt:
        print("\n[Test] Interrupted by user")
    finally:
        sensor.cleanup()
