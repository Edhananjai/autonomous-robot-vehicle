# Main Robot Coordinator - main_robot.py

import time
import threading
from motor_control import MotorControl
from ir_sensor import IRSensorLaneDetection
from sign_detection import SignDetection

class AutonomousRobot:
    """
    Main coordinator for autonomous path-following and sign-detection robot.
    Integrates motor control, IR lane detection, and camera sign detection.
    """
    
    # Robot states
    STATE_IDLE = "IDLE"
    STATE_RUNNING = "RUNNING"
    STATE_STOPPED = "STOPPED"  # STOP sign detected
    STATE_TURNING = "TURNING"  # Turning per sign instruction
    STATE_ERROR = "ERROR"
    
    def __init__(self, lane_speed=75, enable_signs=True, debug=True):
        """
        Initialize autonomous robot.
        
        Args:
            lane_speed: Base speed for lane following (0-100)
            enable_signs: Whether to process sign detection
            debug: Print debug messages
        """
        self.lane_speed = lane_speed
        self.enable_signs = enable_signs
        self.debug = debug
        
        # State management
        self.current_state = self.STATE_IDLE
        self.running = False
        self.stop_requested = False
        
        # Movement state
        self.current_speed = 0
        self.current_direction = "FORWARD"
        
        # Sign-based pause
        self.pause_until = 0
        self.last_stop_sign_time = 0
        self.STOP_DURATION = 2.0  # How long to pause at STOP sign (seconds)
        self.TURN_DURATION = 1.5  # How long to turn
        
        # Initialize components
        self._log("Initializing motor control...")
        self.motor = MotorControl(max_speed=100)
        
        self._log("Initializing IR sensors...")
        self.ir_sensor = IRSensorLaneDetection(smoothing_window=5)
        
        if self.enable_signs:
            self._log("Initializing sign detection...")
            self.sign_detector = SignDetection(preview=False)
        else:
            self.sign_detector = None
        
        # Threading
        self.sensor_thread = None
        self.camera_thread = None
        
        self._log("Robot initialization complete!")
    
    def _log(self, message):
        """Print debug message if debug mode enabled."""
        if self.debug:
            print(f"[Robot] {message}")
    
    def start(self):
        """Start the robot's main control loop."""
        if self.running:
            self._log("Robot already running!")
            return
        
        self.running = True
        self.stop_requested = False
        self.current_state = self.STATE_RUNNING
        
        self._log("Starting robot...")
        
        # Start sensor monitoring thread
        self.sensor_thread = threading.Thread(target=self._sensor_loop, daemon=True)
        self.sensor_thread.start()
        
        # Start camera thread if signs enabled
        if self.enable_signs:
            self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
            self.camera_thread.start()
        
        # Main control loop
        self._main_loop()
    
    def _sensor_loop(self):
        """Background thread for IR sensor monitoring."""
        while self.running:
            # Get lane status
            status = self.ir_sensor.get_lane_status()
            
            if self.current_state == self.STATE_RUNNING:
                # Apply lane correction based on IR sensors
                if status['lane_state'] == "CENTERED":
                    self.current_direction = "FORWARD"
                elif status['lane_state'] == "DRIFT_LEFT":
                    self.current_direction = "LEFT"
                elif status['lane_state'] == "DRIFT_RIGHT":
                    self.current_direction = "RIGHT"
                else:
                    self.current_direction = "STOP"
            
            time.sleep(0.05)  # 20 Hz update rate
    
    def _camera_loop(self):
        """Background thread for sign detection."""
        while self.running:
            try:
                if self.sign_detector is None:
                    time.sleep(0.1)
                    continue
                
                # Capture frame and detect signs
                frame = self.sign_detector.get_frame()
                results = self.sign_detector.detect_all_signs(frame)
                
                current_time = time.time()
                
                # Check for STOP sign
                if results['STOP']['detected'] and results['STOP']['confidence'] > 0.6:
                    self._log(f"⛔ STOP sign detected! Stopping...")
                    self.motor.stop()
                    self.current_state = self.STATE_STOPPED
                    self.last_stop_sign_time = current_time
                    self.pause_until = current_time + self.STOP_DURATION
                
                # Check for traffic light (RED = stop, GREEN = go)
                elif results['TRAFFIC_LIGHT']['color'] == 'RED' and \
                     results['TRAFFIC_LIGHT']['confidence'] > 0.7:
                    self._log("🔴 Red light detected! Stopping...")
                    self.motor.stop()
                    self.current_state = self.STATE_STOPPED
                    self.pause_until = current_time + self.STOP_DURATION
                
                # Check for direction arrows
                elif results['ARROW']['direction'] and \
                     results['ARROW']['confidence'] > 0.6:
                    direction = results['ARROW']['direction']
                    self._log(f"🔀 {direction} arrow detected!")
                    self.current_state = self.STATE_TURNING
                    self.pause_until = current_time + self.TURN_DURATION
                    
                    if direction == 'LEFT':
                        self.motor.turn_left(self.lane_speed)
                    else:  # RIGHT
                        self.motor.turn_right(self.lane_speed)
                
                # Check for speed limit
                elif results['SPEED_LIMIT']['detected'] and \
                     results['SPEED_LIMIT']['confidence'] > 0.6:
                    speed = results['SPEED_LIMIT']['speed']
                    # Map speed limit to motor speed (0-100%)
                    motor_speed = max(20, min(100, int(speed / 1.5)))
                    self._log(f"🚗 Speed limit {speed} km/h → Motor {motor_speed}%")
                    self.lane_speed = motor_speed
                
                time.sleep(0.2)  # 5 Hz update rate for camera
                
            except Exception as e:
                self._log(f"Camera error: {e}")
                time.sleep(0.5)
    
    def _main_loop(self):
        """Main control loop - executes continuously."""
        try:
            while self.running:
                current_time = time.time()
                
                # Handle pause states
                if current_time < self.pause_until:
                    time.sleep(0.1)
                    continue
                
                # Resume state if paused
                if self.current_state == self.STATE_STOPPED:
                    self._log("Resuming movement...")
                    self.current_state = self.STATE_RUNNING
                
                if self.current_state == self.STATE_TURNING:
                    self._log("Turn complete, returning to lane following...")
                    self.current_state = self.STATE_RUNNING
                
                # Apply lane correction when running
                if self.current_state == self.STATE_RUNNING:
                    left, right = self.ir_sensor.read_smoothed()
                    
                    if self.current_direction == "FORWARD":
                        self.motor.move_forward(self.lane_speed)
                    elif self.current_direction == "LEFT":
                        self.motor.turn_left(self.lane_speed)
                    elif self.current_direction == "RIGHT":
                        self.motor.turn_right(self.lane_speed)
                    else:
                        self.motor.stop()
                        self.current_state = self.STATE_ERROR
                
                time.sleep(0.1)  # 10 Hz main loop
        
        except KeyboardInterrupt:
            self._log("Main loop interrupted!")
        except Exception as e:
            self._log(f"Main loop error: {e}")
            self.current_state = self.STATE_ERROR
        finally:
            self.stop()
    
    def stop(self):
        """Stop the robot safely."""
        self.running = False
        self.stop_requested = True
        self.current_state = self.STATE_IDLE
        
        # Stop motors
        self.motor.stop()
        
        self._log("Stopping robot...")
        time.sleep(0.5)
        
        # Cleanup
        self.motor.cleanup()
        self.ir_sensor.cleanup()
        if self.sign_detector:
            self.sign_detector.cleanup()
        
        self._log("Robot stopped safely!")
    
    def get_status(self):
        """Get current robot status."""
        return {
            'state': self.current_state,
            'running': self.running,
            'current_speed': self.lane_speed,
            'direction': self.current_direction,
            'on_track': self.ir_sensor.is_on_track(),
            'left_sensor': self.ir_sensor.left_on_track,
            'right_sensor': self.ir_sensor.right_on_track,
        }


def main():
    """Main execution function."""
    print("""
    ╔════════════════════════════════════════════╗
    ║  AUTONOMOUS ROBOT - PATH & SIGN DETECTOR   ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Create and start robot
    robot = AutonomousRobot(
        lane_speed=75,      # Base forward speed
        enable_signs=True,  # Enable sign detection
        debug=True          # Print debug info
    )
    
    try:
        robot.start()
    
    except KeyboardInterrupt:
        print("\n[Main] Interrupted by user")
    except Exception as e:
        print(f"\n[Main] Error: {e}")
    finally:
        robot.stop()
        print("\nRobot shutdown complete!")


# Configuration file reference
CONFIG_TEMPLATE = """
# robot_config.py

# Motor control
MOTOR_LEFT_FWD = 17
MOTOR_LEFT_BWD = 27
MOTOR_LEFT_PWM = 12
MOTOR_RIGHT_FWD = 22
MOTOR_RIGHT_BWD = 23
MOTOR_RIGHT_PWM = 13

# IR Sensors
IR_LEFT = 24
IR_RIGHT = 25

# Robot behavior
BASE_SPEED = 75  # Default forward speed (0-100)
ENABLE_SIGNS = True
DEBUG = True

# Timing
STOP_DURATION = 2.0  # Pause at STOP sign (seconds)
TURN_DURATION = 1.5  # Duration of turn maneuver (seconds)
"""


if __name__ == "__main__":
    main()
