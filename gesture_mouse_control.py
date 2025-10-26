"""
Hand Gesture Mouse Control
Controls mouse cursor, clicks, and scrolling using hand gestures
"""
import cv2
import numpy as np
import pyautogui
import time
from hand_tracking import HandDetector


class GestureMouseControl:
    def __init__(self):
        """Initialize Gesture Mouse Control"""
        # Screen dimensions
        self.screen_width, self.screen_height = pyautogui.size()
        
        # Camera settings
        self.cam_width, self.cam_height = 640, 480
        
        # Frame reduction for smoother cursor movement (reduced for better coverage)
        self.frame_reduction = 50  # Pixels to reduce from frame border
        self.frame_reduction_bottom = 0  # NO reduction at bottom for full taskbar access
        
        # Smoothening factor for cursor movement (lower = more responsive)
        self.smoothening = 3  # Reduced for better edge reach
        self.prev_x, self.prev_y = 0, 0
        self.curr_x, self.curr_y = 0, 0
        
        # Gesture control settings
        self.click_threshold = 50  # Distance threshold for pinch click (increased for easier detection)
        self.scroll_threshold = 50  # Distance threshold for scroll detection
        
        # Timing controls to prevent accidental multiple clicks
        self.click_time = 0
        self.click_delay = 0.2  # Seconds between clicks (reduced for better responsiveness)
        
        # Scroll state
        self.scroll_mode = False
        self.prev_scroll_y = 0
        
        # Initialize hand detector
        self.detector = HandDetector(max_hands=1, detection_confidence=0.75)
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        pyautogui.PAUSE = 0  # No pause between commands for smoothness
        
        # Mouse movement duration for smoother motion
        self.move_duration = 0.0  # Instant movement (smoothing handled by our algorithm)
        
    def get_smoothed_position(self, x, y):
        """
        Apply smoothening to cursor position for fluid movement
        
        Args:
            x, y: Raw cursor position
            
        Returns:
            Smoothed x, y coordinates
        """
        self.curr_x = self.prev_x + (x - self.prev_x) / self.smoothening
        self.curr_y = self.prev_y + (y - self.prev_y) / self.smoothening
        
        self.prev_x, self.prev_y = self.curr_x, self.curr_y
        
        return int(self.curr_x), int(self.curr_y)
    
    def convert_coordinates(self, x, y):
        """
        Convert camera coordinates to screen coordinates
        
        Args:
            x, y: Camera frame coordinates
            
        Returns:
            Screen coordinates
        """
        # Map camera coordinates to screen coordinates (with full screen coverage)
        # Use extended range mapping to guarantee we can reach all edges
        screen_x = np.interp(x, 
                            [self.frame_reduction, self.cam_width - self.frame_reduction],
                            [0, self.screen_width])
        
        # Use NO reduction at bottom and extend the mapping range to ensure taskbar access
        # Map to slightly beyond screen bounds, then clamp
        screen_y = np.interp(y,
                            [self.frame_reduction, self.cam_height - self.frame_reduction_bottom],
                            [-20, self.screen_height + 20])  # Extended range for guaranteed coverage
        
        # Clamp to actual screen bounds (ensures we don't go off screen)
        screen_x = int(max(0, min(screen_x, self.screen_width - 1)))
        screen_y = int(max(0, min(screen_y, self.screen_height - 1)))
        
        return screen_x, screen_y
    
    def detect_gesture(self, fingers, lm_list):
        """
        Detect which gesture is being performed
        
        Args:
            fingers: List of finger states [Thumb, Index, Middle, Ring, Pinky]
            lm_list: List of landmark positions
            
        Returns:
            gesture: String describing the gesture
        """
        # Three fingers up (Index, Middle, Ring) = Scroll mode
        # Check this first to avoid conflicts
        if fingers == [0, 1, 1, 1, 0] or fingers == [1, 1, 1, 1, 0]:
            return "scroll"
        
        # Check for pinch gesture (thumb and index close together)
        # This works regardless of finger "up" state
        if len(lm_list) >= 9:  # Need at least thumb tip and index tip
            # Calculate distance between thumb tip (4) and index tip (8)
            x1, y1 = lm_list[4][1], lm_list[4][2]
            x2, y2 = lm_list[8][1], lm_list[8][2]
            distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            
            # If pinch is close enough, it's a click gesture
            if distance < self.click_threshold:
                return "click"
        
        # Open palm (all 5 fingers up) = Move cursor
        if fingers == [1, 1, 1, 1, 1]:
            return "move"
        
        # Index finger up only = Move cursor (alternative)
        if fingers == [0, 1, 0, 0, 0] or fingers == [1, 1, 0, 0, 0]:
            return "move"
        
        # Index and middle finger up = Move cursor
        if fingers == [0, 1, 1, 0, 0] or fingers == [1, 1, 1, 0, 0]:
            return "move"
        
        return "none"
    
    def perform_click(self):
        """Perform mouse click with delay to prevent multiple clicks"""
        current_time = time.time()
        if current_time - self.click_time > self.click_delay:
            pyautogui.click()
            self.click_time = current_time
            return True
        return False
    
    def perform_scroll(self, y_position):
        """
        Perform scrolling based on hand movement
        
        Args:
            y_position: Current y position of hand
        """
        if self.prev_scroll_y != 0:
            # Calculate scroll amount
            scroll_delta = self.prev_scroll_y - y_position
            
            if abs(scroll_delta) > 3:  # Minimum movement threshold (reduced for more sensitivity)
                # Normalize scroll speed (increased multiplier for faster scrolling)
                scroll_amount = int(scroll_delta / 2)
                pyautogui.scroll(scroll_amount)
                print(f"Scrolling: {scroll_amount}")  # Debug output
        
        self.prev_scroll_y = y_position
    
    def draw_ui(self, img, gesture, fps):
        """
        Draw UI elements on the frame
        
        Args:
            img: Input image
            gesture: Current gesture
            fps: Frames per second
        """
        # Draw frame boundary for cursor control area (with different bottom edge)
        cv2.rectangle(img, 
                     (self.frame_reduction, self.frame_reduction),
                     (self.cam_width - self.frame_reduction, self.cam_height - self.frame_reduction_bottom),
                     (255, 0, 255), 2)
        
        # Highlight bottom edge in different color to show FULL taskbar access zone
        bottom_y = max(self.cam_height - self.frame_reduction_bottom - 1, self.cam_height - 5)
        cv2.line(img, 
                (self.frame_reduction, bottom_y),
                (self.cam_width - self.frame_reduction, bottom_y),
                (0, 255, 0), 4)  # Thick green line - move finger here to reach taskbar!
        
        # Add text to emphasize taskbar zone
        cv2.putText(img, "TASKBAR ZONE", 
                   (self.cam_width // 2 - 70, bottom_y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Display FPS
        cv2.putText(img, f'FPS: {int(fps)}', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Display current gesture
        gesture_text = f'Gesture: {gesture.upper()}'
        cv2.putText(img, gesture_text, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Display screen info for debugging
        cv2.putText(img, f'Screen: {self.screen_width}x{self.screen_height}', (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        # Display controls
        controls = [
            "Open Palm / Index Up: Move Cursor",
            "Thumb + Index (Pinch): Click",
            "3 Fingers: Scroll",
            "Press 'q' to Quit"
        ]
        
        y_offset = self.cam_height - 100
        for i, control in enumerate(controls):
            cv2.putText(img, control, (10, y_offset + i * 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    def run(self):
        """Main loop for gesture mouse control"""
        cap = cv2.VideoCapture(0)
        cap.set(3, self.cam_width)
        cap.set(4, self.cam_height)
        
        prev_time = 0
        gesture = "none"
        
        print("=" * 50)
        print("Hand Gesture Mouse Control Started!")
        print("=" * 50)
        print("Gestures:")
        print("  - Open palm or index finger: Move cursor")
        print("  - Pinch (thumb + index): Click")
        print("  - Three fingers up: Scroll mode")
        print("  - Press 'q' to quit")
        print("=" * 50)
        
        while True:
            success, img = cap.read()
            if not success:
                print("Failed to capture frame from camera")
                break
            
            # Flip image for mirror effect
            img = cv2.flip(img, 1)
            
            # Find hands
            img = self.detector.find_hands(img)
            lm_list = self.detector.find_position(img, draw=False)
            
            # Calculate FPS
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time)
            prev_time = curr_time
            
            # Process hand gestures if hand is detected
            if len(lm_list) != 0:
                # Get finger states
                fingers = self.detector.fingers_up()
                
                # Detect gesture
                gesture = self.detect_gesture(fingers, lm_list)
                
                # Index finger tip (landmark 8) for cursor control
                x1, y1 = lm_list[8][1], lm_list[8][2]
                
                # Handle gestures
                if gesture == "move":
                    # Move cursor
                    # Draw circle on index finger
                    cv2.circle(img, (x1, y1), 15, (0, 255, 0), cv2.FILLED)
                    
                    # Convert and smooth coordinates
                    screen_x, screen_y = self.convert_coordinates(x1, y1)
                    smooth_x, smooth_y = self.get_smoothed_position(screen_x, screen_y)
                    
                    # Display cursor position for debugging
                    cv2.putText(img, f'Cursor: ({int(smooth_x)}, {int(smooth_y)})', 
                               (x1 + 20, y1),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    
                    # Move mouse with no duration (instant, smoothness from our algorithm)
                    pyautogui.moveTo(smooth_x, smooth_y, duration=self.move_duration)
                    
                    # Reset scroll state
                    self.prev_scroll_y = 0
                
                elif gesture == "click":
                    # Pinch to click
                    # Draw visual feedback for click gesture
                    length, img, info = self.detector.find_distance(4, 8, img, draw=True)
                    
                    # Perform click (already detected as close enough in detect_gesture)
                    cv2.circle(img, (info[4], info[5]), 15, (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, "CLICKING", (info[4] - 50, info[5] - 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    
                    if self.perform_click():
                        print("Click! Distance:", int(length))
                    
                    # Reset scroll state
                    self.prev_scroll_y = 0
                
                elif gesture == "scroll":
                    # Scroll mode
                    # Use middle finger (landmark 12) y-position for scrolling for better stability
                    middle_y = lm_list[12][2]
                    cv2.circle(img, (lm_list[12][1], middle_y), 15, (255, 255, 0), cv2.FILLED)
                    cv2.putText(img, "SCROLL MODE", (lm_list[12][1] - 80, middle_y - 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
                    
                    # Draw scroll indicator
                    cv2.arrowedLine(img, (lm_list[12][1], middle_y - 50), 
                                   (lm_list[12][1], middle_y + 50),
                                   (0, 255, 255), 3)
                    
                    self.perform_scroll(middle_y)
                
                else:
                    # No gesture
                    self.prev_scroll_y = 0
            
            else:
                gesture = "none"
                self.prev_scroll_y = 0
            
            # Draw UI
            self.draw_ui(img, gesture, fps)
            
            # Display
            cv2.imshow("Hand Gesture Mouse Control", img)
            
            # Exit on 'q' press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        print("\nGesture Mouse Control stopped.")


def main():
    """Entry point"""
    controller = GestureMouseControl()
    controller.run()


if __name__ == "__main__":
    main()

