"""
Test Click Detection - Debug tool to see pinch distances
This helps you find the right threshold for click detection
"""
import cv2
from hand_tracking import HandDetector
import time


def main():
    """Test pinch detection and show distance values"""
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)
    
    detector = HandDetector(max_hands=1, detection_confidence=0.75)
    
    prev_time = 0
    min_distance = float('inf')
    max_distance = 0
    
    print("=" * 60)
    print("Click Detection Tester")
    print("=" * 60)
    print("Instructions:")
    print("  1. Make a pinch gesture (thumb and index close together)")
    print("  2. Watch the distance value on screen")
    print("  3. The distance should be < 50 for a click to register")
    print("  4. Press 'q' to quit")
    print("=" * 60)
    
    while True:
        success, img = cap.read()
        if not success:
            break
        
        img = cv2.flip(img, 1)
        img = detector.find_hands(img)
        lm_list = detector.find_position(img, draw=False)
        
        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time)
        prev_time = curr_time
        
        distance_text = "No hand detected"
        distance = 0
        
        if len(lm_list) >= 9:
            # Get distance between thumb and index
            length, img, info = detector.find_distance(4, 8, img, draw=True)
            distance = int(length)
            
            # Track min/max
            if distance < min_distance:
                min_distance = distance
            if distance > max_distance:
                max_distance = distance
            
            # Display distance
            distance_text = f"Distance: {distance} px"
            
            # Visual feedback
            if distance < 50:
                # Would trigger click
                cv2.putText(img, "CLICK!", (info[4] - 40, info[5] - 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
                color = (0, 255, 0)  # Green
            elif distance < 70:
                color = (0, 255, 255)  # Yellow - getting close
            else:
                color = (0, 0, 255)  # Red - too far
            
            # Draw distance text on screen
            cv2.putText(img, distance_text, (info[4] - 80, info[5] + 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Display info
        cv2.putText(img, f'FPS: {int(fps)}', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(img, distance_text, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(img, f'Threshold: 50 px', (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(img, f'Min: {int(min_distance)} | Max: {int(max_distance)}', (10, 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Instructions
        cv2.putText(img, 'Make a pinch gesture', (10, 450),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.putText(img, 'Green = Click will trigger', (10, 470),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        cv2.imshow("Click Detection Test", img)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "=" * 60)
    print("Session Statistics:")
    print(f"  Minimum distance achieved: {int(min_distance)} px")
    print(f"  Maximum distance: {int(max_distance)} px")
    print(f"  Current threshold: 50 px")
    if min_distance < 50:
        print("  ✓ You successfully triggered click detection!")
    else:
        print(f"  ✗ You need to pinch closer (got to {int(min_distance)} px)")
    print("=" * 60)


if __name__ == "__main__":
    main()

