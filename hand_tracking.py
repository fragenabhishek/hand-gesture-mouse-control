"""
Hand Tracking Module
Detects hand landmarks using MediaPipe Hands
"""
import cv2
import mediapipe as mp
import time


class HandDetector:
    def __init__(self, mode=False, max_hands=1, detection_confidence=0.7, tracking_confidence=0.7):
        """
        Initialize Hand Detector
        
        Args:
            mode: Static image mode (False for video)
            max_hands: Maximum number of hands to detect
            detection_confidence: Minimum confidence for hand detection
            tracking_confidence: Minimum confidence for hand tracking
        """
        self.mode = mode
        self.max_hands = max_hands
        self.detection_confidence = detection_confidence
        self.tracking_confidence = tracking_confidence
        
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_confidence,
            min_tracking_confidence=self.tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.tip_ids = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky tips
        
    def find_hands(self, img, draw=True):
        """
        Find hands in the image
        
        Args:
            img: Input image (BGR format)
            draw: Whether to draw landmarks on the image
            
        Returns:
            img: Image with drawn landmarks (if draw=True)
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)
        
        if self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        img, 
                        hand_landmarks, 
                        self.mp_hands.HAND_CONNECTIONS
                    )
        return img
    
    def find_position(self, img, hand_no=0, draw=True):
        """
        Get positions of hand landmarks
        
        Args:
            img: Input image
            hand_no: Which hand to track (0 for first hand)
            draw: Whether to draw circles on landmarks
            
        Returns:
            lm_list: List of landmark positions [(id, x, y), ...]
        """
        self.lm_list = []
        if self.results.multi_hand_landmarks:
            if hand_no < len(self.results.multi_hand_landmarks):
                hand = self.results.multi_hand_landmarks[hand_no]
                
                for id, lm in enumerate(hand.landmark):
                    h, w, c = img.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    self.lm_list.append([id, cx, cy])
                    
                    if draw:
                        cv2.circle(img, (cx, cy), 7, (255, 0, 255), cv2.FILLED)
        
        return self.lm_list
    
    def fingers_up(self):
        """
        Check which fingers are up
        
        Returns:
            fingers: List of 5 elements (1 if finger is up, 0 if down)
                     [Thumb, Index, Middle, Ring, Pinky]
        """
        fingers = []
        
        if len(self.lm_list) == 0:
            return fingers
        
        # Thumb (special case - use distance from wrist for better detection)
        # Compare thumb tip to thumb base
        thumb_tip = self.lm_list[self.tip_ids[0]]
        thumb_base = self.lm_list[self.tip_ids[0] - 3]  # Base of thumb
        
        # Calculate if thumb is extended (distance from base)
        thumb_distance = abs(thumb_tip[1] - thumb_base[1])
        
        # If thumb is far from base, it's extended
        if thumb_distance > 30:  # Threshold for thumb extension
            fingers.append(1)
        else:
            fingers.append(0)
        
        # Other 4 fingers (compare y coordinates)
        for id in range(1, 5):
            if self.lm_list[self.tip_ids[id]][2] < self.lm_list[self.tip_ids[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        
        return fingers
    
    def find_distance(self, p1, p2, img, draw=True):
        """
        Find distance between two landmarks
        
        Args:
            p1: First point (landmark id)
            p2: Second point (landmark id)
            img: Input image
            draw: Whether to draw line and circles
            
        Returns:
            length: Distance between the two points
            img: Image with drawings
            info: [x1, y1, x2, y2, cx, cy] coordinates
        """
        if len(self.lm_list) == 0:
            return 0, img, []
        
        x1, y1 = self.lm_list[p1][1], self.lm_list[p1][2]
        x2, y2 = self.lm_list[p2][1], self.lm_list[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        
        if draw:
            cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
            cv2.circle(img, (cx, cy), 10, (0, 255, 0), cv2.FILLED)
        
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        
        return length, img, [x1, y1, x2, y2, cx, cy]


def main():
    """Test the hand tracking module"""
    cap = cv2.VideoCapture(0)
    detector = HandDetector()
    prev_time = 0
    
    while True:
        success, img = cap.read()
        if not success:
            break
        
        img = detector.find_hands(img)
        lm_list = detector.find_position(img, draw=False)
        
        if len(lm_list) != 0:
            print(f"Index finger tip: {lm_list[8]}")
        
        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time)
        prev_time = curr_time
        
        cv2.putText(img, f'FPS: {int(fps)}', (10, 70), 
                   cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
        
        cv2.imshow("Hand Tracking", img)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

