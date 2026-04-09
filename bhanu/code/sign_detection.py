# Sign Detection Module - sign_detection.py

import cv2
import numpy as np
from picamera2 import Picamera2
import time
import threading
from collections import deque

class SignDetection:
    """
    Detects road signs (STOP, LEFT, RIGHT, SPEED LIMIT, TRAFFIC LIGHT)
    using Pi Camera V2 and OpenCV.
    """
    
    def __init__(self, camera_resolution=(640, 480), preview=False):
        """
        Initialize camera and detection parameters.
        
        Args:
            camera_resolution: Tuple (width, height)
            preview: Whether to display preview (disable on RPi)
        """
        self.RESOLUTION = camera_resolution
        self.PREVIEW_ENABLED = preview
        
        # Initialize camera
        self.picam2 = Picamera2()
        config = self.picam2.create_preview_configuration(
            main={"format": "RGB888", "size": camera_resolution}
        )
        self.picam2.configure(config)
        self.picam2.start()
        
        # Detection confidence threshold
        self.CONFIDENCE_THRESHOLD = 0.6
        
        # Color ranges for different signs
        self.COLOR_RANGES = {
            'RED': {
                'lower': (np.array([0, 100, 100]), np.array([10, 255, 255])),
                'upper': (np.array([170, 100, 100]), np.array([180, 255, 255]))
            },
            'GREEN': {
                'lower': (np.array([35, 100, 100]), np.array([85, 255, 255]))
            },
            'YELLOW': {
                'lower': (np.array([20, 100, 100]), np.array([30, 255, 255]))
            }
        }
        
        # Detection history for confidence
        self.detection_history = deque(maxlen=5)
        
        print("[SignDetection] Initialized successfully")
        print(f"  Camera resolution: {camera_resolution}")
    
    def get_frame(self):
        """
        Capture a frame from the camera.
        
        Returns:
            np.ndarray: Frame in BGR format
        """
        frame = self.picam2.capture_array()
        return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    
    def detect_stop_sign(self, frame):
        """
        Detect STOP sign (red octagon with white text).
        
        Args:
            frame: Input frame
            
        Returns:
            tuple: (detected: bool, confidence: float, bbox: (x, y, w, h))
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask for red color (stop signs are red)
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(mask1, mask2)
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Get largest contour
            contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(contour)
            
            # Check if contour is large enough and roughly octagonal
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = float(w) / h if h != 0 else 0
            
            # STOP sign is roughly square (octagon in box)
            if 200 < area < 50000 and 0.7 < aspect_ratio < 1.3:
                # Check if it contains white text "STOP"
                roi = frame[y:y+h, x:x+w]
                gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                white_mask = cv2.inRange(gray_roi, 200, 255)
                white_pixels = cv2.countNonZero(white_mask)
                
                # STOP sign should have white pixels (text)
                if white_pixels > (area * 0.05):  # At least 5% white
                    confidence = min(1.0, (white_pixels / area) * 2)
                    return True, confidence, (x, y, w, h)
        
        return False, 0.0, (0, 0, 0, 0)
    
    def detect_directional_arrow(self, frame):
        """
        Detect LEFT or RIGHT arrow signs (usually white on blue background).
        
        Args:
            frame: Input frame
            
        Returns:
            tuple: (direction: 'LEFT'/'RIGHT'/None, confidence: float, bbox)
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Blue color range (arrow signs are typically white/blue)
        lower_blue = np.array([100, 100, 100])
        upper_blue = np.array([130, 255, 255])
        blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)
        
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        blue_mask = cv2.morphologyEx(blue_mask, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(contour)
            
            if 150 < area < 30000:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Check for arrow shape (vertical orientation)
                if h > w:  # Taller than wide = vertical arrow
                    # Analyze to determine left or right
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        
                        # LEFT arrow: contour center is in right half of box
                        # RIGHT arrow: contour center is in left half of box
                        box_center = x + w/2
                        
                        confidence = min(1.0, area / 5000)
                        
                        if cx > box_center:
                            return 'LEFT', confidence, (x, y, w, h)
                        else:
                            return 'RIGHT', confidence, (x, y, w, h)
        
        return None, 0.0, (0, 0, 0, 0)
    
    def detect_speed_limit(self, frame):
        """
        Detect SPEED LIMIT signs (white rectangle with red border and numbers).
        Extract the speed value if possible.
        
        Args:
            frame: Input frame
            
        Returns:
            tuple: (detected: bool, speed: int or None, confidence: float)
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Red border detection
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(mask1, mask2)
        
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        speed_values = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            # Speed limit signs are typically small rectangles
            if 100 < area < 20000:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Check for rectangular shape and appropriate aspect ratio
                aspect_ratio = float(w) / h if h != 0 else 0
                if 0.5 < aspect_ratio < 2.0:
                    # Extract ROI and look for numbers
                    roi = frame[y:y+h, x:x+w]
                    gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                    
                    # White numbers on sign
                    white_mask = cv2.inRange(gray_roi, 150, 255)
                    
                    # Basic speed detection (could use OCR for better results)
                    white_pixels = cv2.countNonZero(white_mask)
                    if white_pixels > area * 0.1:
                        # Known speed limits
                        speed_values.append(('SPEED_SIGN', area, (x, y, w, h)))
        
        if speed_values:
            # Return largest detected sign
            speed_info = max(speed_values, key=lambda x: x[1])
            confidence = min(1.0, speed_info[1] / 5000)
            return True, 50, confidence  # Default to 50 km/h if detected
        
        return False, None, 0.0
    
    def detect_traffic_light(self, frame):
        """
        Detect traffic light status (RED, YELLOW, GREEN).
        
        Args:
            frame: Input frame
            
        Returns:
            tuple: (color: 'RED'/'YELLOW'/'GREEN'/None, confidence: float)
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define color ranges
        red_mask1 = cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255]))
        red_mask2 = cv2.inRange(hsv, np.array([170, 100, 100]), np.array([180, 255, 255]))
        red_mask = cv2.bitwise_or(red_mask1, red_mask2)
        
        green_mask = cv2.inRange(hsv, np.array([35, 100, 100]), np.array([85, 255, 255]))
        
        yellow_mask = cv2.inRange(hsv, np.array([20, 100, 100]), np.array([30, 255, 255]))
        
        # Count pixels for each color
        red_count = cv2.countNonZero(red_mask)
        green_count = cv2.countNonZero(green_mask)
        yellow_count = cv2.countNonZero(yellow_mask)
        
        total_count = red_count + green_count + yellow_count
        
        if total_count > 50:  # Minimum pixels threshold
            colors = {
                'RED': red_count,
                'GREEN': green_count,
                'YELLOW': yellow_count
            }
            
            detected_color = max(colors, key=colors.get)
            confidence = colors[detected_color] / total_count
            
            return detected_color, confidence
        
        return None, 0.0
    
    def detect_all_signs(self, frame):
        """
        Perform all sign detections on a frame.
        
        Args:
            frame: Input frame
            
        Returns:
            dict: Detection results for all sign types
        """
        stop_detected, stop_conf, stop_bbox = self.detect_stop_sign(frame)
        arrow_dir, arrow_conf, arrow_bbox = self.detect_directional_arrow(frame)
        speed_detected, speed_value, speed_conf = self.detect_speed_limit(frame)
        light_color, light_conf = self.detect_traffic_light(frame)
        
        return {
            'STOP': {
                'detected': stop_detected,
                'confidence': stop_conf,
                'bbox': stop_bbox
            },
            'ARROW': {
                'direction': arrow_dir,
                'confidence': arrow_conf,
                'bbox': arrow_bbox
            },
            'SPEED_LIMIT': {
                'detected': speed_detected,
                'speed': speed_value,
                'confidence': speed_conf
            },
            'TRAFFIC_LIGHT': {
                'color': light_color,
                'confidence': light_conf
            }
        }
    
    def cleanup(self):
        """Stop camera and cleanup."""
        self.picam2.stop()
        print("[SignDetection] Cleanup complete")


# Test code
if __name__ == "__main__":
    detector = SignDetection(preview=False)
    
    try:
        print("\n=== Sign Detection Test ===\n")
        
        for i in range(10):
            frame = detector.get_frame()
            results = detector.detect_all_signs(frame)
            
            print(f"\n[Frame {i+1}]")
            
            if results['STOP']['detected']:
                print(f"  ✓ STOP sign detected (confidence: {results['STOP']['confidence']:.2f})")
            
            if results['ARROW']['direction']:
                print(f"  ✓ {results['ARROW']['direction']} arrow detected "
                      f"(confidence: {results['ARROW']['confidence']:.2f})")
            
            if results['SPEED_LIMIT']['detected']:
                print(f"  ✓ Speed limit sign detected (speed: {results['SPEED_LIMIT']['speed']} km/h)")
            
            if results['TRAFFIC_LIGHT']['color']:
                print(f"  ✓ Traffic light: {results['TRAFFIC_LIGHT']['color']} "
                      f"(confidence: {results['TRAFFIC_LIGHT']['confidence']:.2f})")
            
            time.sleep(0.5)
        
        print("\n=== Test Complete ===")
        
    except KeyboardInterrupt:
        print("\n[Test] Interrupted by user")
    finally:
        detector.cleanup()
