# Configuration File - config.py

"""
Robot Configuration - Customize these settings for your specific robot
"""

# ============================================================================
# MOTOR CONTROL PINS (L298N Driver)
# ============================================================================

# Left Motor
MOTOR_LEFT_FWD = 17        # Left motor forward direction (GPIO 17)
MOTOR_LEFT_BWD = 27        # Left motor backward direction (GPIO 27)
MOTOR_LEFT_PWM = 12        # Left motor speed control (GPIO 12 - PWM capable)

# Right Motor
MOTOR_RIGHT_FWD = 22       # Right motor forward direction (GPIO 22)
MOTOR_RIGHT_BWD = 23       # Right motor backward direction (GPIO 23)
MOTOR_RIGHT_PWM = 13       # Right motor speed control (GPIO 13 - PWM capable)

# Motor Parameters
PWM_FREQUENCY = 100        # PWM frequency in Hz
MAX_MOTOR_SPEED = 100      # Maximum motor speed (percentage)
MIN_MOTOR_SPEED = 20       # Minimum motor speed to overcome friction (percentage)

# ============================================================================
# IR SENSOR PINS (Lane Detection with LM393)
# ============================================================================

IR_LEFT = 24               # Left IR sensor input (GPIO 24)
IR_RIGHT = 25              # Right IR sensor input (GPIO 25)

# IR Sensor Parameters
IR_SMOOTHING_WINDOW = 7    # Number of readings to average (noise reduction)
                           # Increased from 5 for more stable lane detection at low speed
IR_UPDATE_RATE = 20        # Updates per second (Hz)

# ============================================================================
# CAMERA SETTINGS (Pi Camera V2)
# ============================================================================

CAMERA_RESOLUTION = (640, 480)  # Camera resolution (width, height)
CAMERA_FPS = 5                   # Sign detection frame rate (frames/sec)
CAMERA_PREVIEW = False           # Disable preview on RPi for performance

# ============================================================================
# ROBOT BEHAVIOR PARAMETERS
# ============================================================================

# Speed Control
BASE_SPEED = 45            # Default forward speed (0-100)
                           # Reduced from 75 for better sign detection & lane recovery
                           # ~0.23 m/s (crawling pace) allows time for camera processing
SPEED_ADJUSTMENT_FACTOR = 1.5  # Convert speed limit to motor percentage

# Turn Parameters
TURN_SPEED_LEFT = 50       # Speed when turning left (0-100)
TURN_SPEED_RIGHT = 50      # Speed when turning right (0-100)
TURN_SPEED_RATIO = 0.4     # Ratio of inner motor to outer motor (0.3-0.6)

# Sign Detection Confidence Thresholds
# Lowered thresholds for reliable detection at lower speeds
STOP_SIGN_THRESHOLD = 0.55        # Confidence threshold for STOP sign (was 0.60)
ARROW_SIGN_THRESHOLD = 0.55       # Confidence threshold for direction arrow (was 0.60)
SPEED_LIMIT_THRESHOLD = 0.55      # Confidence threshold for speed limit (was 0.60)
TRAFFIC_LIGHT_THRESHOLD = 0.65    # Confidence threshold for traffic light (was 0.70)

# Timing Parameters
STOP_PAUSE_DURATION = 2.0  # How long to pause at STOP sign (seconds)
TURN_DURATION = 1.5        # How long to execute turn maneuver (seconds)
SIGN_DEBOUNCE_TIME = 0.5   # Minimum time between sign detections (seconds)

# ============================================================================
# ROBOT OPERATION MODES
# ============================================================================

ENABLE_LANE_FOLLOWING = True      # Enable IR sensor lane detection
ENABLE_SIGN_DETECTION = True      # Enable camera sign detection
ENABLE_TRAFFIC_LIGHTS = True      # Recognize and obey traffic lights
ENABLE_SPEED_LIMITS = True        # Recognize and adjust to speed limits
ENABLE_DIRECTIONAL_ARROWS = True  # Follow LEFT/RIGHT arrow signs

# ============================================================================
# DEBUG & LOGGING
# ============================================================================

DEBUG_MODE = True                  # Print detailed debug messages
LOG_SENSOR_DATA = False            # Save sensor data to file
LOG_FILE_PATH = "/home/pi/autonomous-robot/data/robot_log.txt"

# Debug Output Frequency
DEBUG_UPDATE_RATE = 2              # Print status every N seconds

# ============================================================================
# SAFETY PARAMETERS
# ============================================================================

STUCK_DETECTION_TIME = 5.0         # Time without movement before stopping (seconds)
MAX_OPERATION_TIME = 300           # Maximum operation time (seconds, 0 = unlimited)
OBSTACLE_DETECTION = False         # Enable obstacle detection (if using distance sensor)

# ============================================================================
# CALIBRATION VALUES (from IR sensor calibration)
# ============================================================================

# IR Sensor Thresholds (0.0 to 1.0)
# Typical: On track ~0.1, Off track ~0.9
IR_ON_TRACK_THRESHOLD = 0.5        # Value below this = track detected

# Color Ranges for Sign Detection (HSV format)
RED_LOWER = (0, 100, 100)
RED_UPPER = (10, 255, 255)

GREEN_LOWER = (35, 100, 100)
GREEN_UPPER = (85, 255, 255)

BLUE_LOWER = (100, 100, 100)
BLUE_UPPER = (130, 255, 255)

YELLOW_LOWER = (20, 100, 100)
YELLOW_UPPER = (30, 255, 255)

# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

# Lane Following PID Tuning (if implementing PID control in future)
KP = 1.0                           # Proportional gain
KI = 0.1                           # Integral gain
KD = 0.2                           # Derivative gain

# Motion Smoothing
ACCELERATION_RAMP = False          # Gradually increase speed instead of instant
ACCELERATION_RATE = 5              # Speed increase per 100ms (0-100)

# ============================================================================
# FUNCTION TO LOAD CONFIG
# ============================================================================

def load_config():
    """Load configuration as dictionary."""
    return {
        'motors': {
            'left_fwd': MOTOR_LEFT_FWD,
            'left_bwd': MOTOR_LEFT_BWD,
            'left_pwm': MOTOR_LEFT_PWM,
            'right_fwd': MOTOR_RIGHT_FWD,
            'right_bwd': MOTOR_RIGHT_BWD,
            'right_pwm': MOTOR_RIGHT_PWM,
            'base_speed': BASE_SPEED,
        },
        'sensors': {
            'ir_left': IR_LEFT,
            'ir_right': IR_RIGHT,
        },
        'camera': {
            'resolution': CAMERA_RESOLUTION,
            'fps': CAMERA_FPS,
        },
        'thresholds': {
            'stop_sign': STOP_SIGN_THRESHOLD,
            'arrow': ARROW_SIGN_THRESHOLD,
            'speed': SPEED_LIMIT_THRESHOLD,
            'light': TRAFFIC_LIGHT_THRESHOLD,
        }
    }


if __name__ == "__main__":
    config = load_config()
    print("Robot Configuration Loaded:")
    for section, values in config.items():
        print(f"\n[{section}]")
        for key, val in values.items():
            print(f"  {key}: {val}")
