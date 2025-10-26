# 🖱️ Hand Gesture Mouse Control

Control your computer mouse using hand gestures! This project uses computer vision and machine learning to track your hand movements and translate them into mouse actions.

## ✨ Features

- **Cursor Movement**: Move your cursor by showing your open palm or pointing with your index finger
- **Click**: Perform a mouse click by pinching your thumb and index finger together
- **Scroll**: Scroll up and down by raising three fingers and moving your hand vertically
- **Smooth Tracking**: Advanced smoothing algorithm for fluid cursor movement
- **Real-time Performance**: Optimized for low latency and high FPS

## 🎯 Gestures

| Gesture | Action | Description |
|---------|--------|-------------|
| ![Open Palm](https://via.placeholder.com/50) | **Move Cursor** | Show open palm or point with index finger to move the cursor |
| ![Pinch](https://via.placeholder.com/50) | **Click** | Pinch thumb and index finger together to perform a click |
| ![Three Fingers](https://via.placeholder.com/50) | **Scroll** | Raise index, middle, and ring fingers, then move hand up/down to scroll |

## 🛠️ Technologies Used

- **OpenCV** (`opencv-python`): Computer vision library for camera input and image processing
- **MediaPipe** (`mediapipe`): Google's ML framework for hand tracking and landmark detection
- **PyAutoGUI** (`pyautogui`): Python library for programmatic mouse control
- **NumPy** (`numpy`): Numerical operations and coordinate transformations

## 📋 Prerequisites

- Python 3.8 or higher
- Webcam
- Windows, macOS, or Linux

## 🚀 Installation

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/hand-gesture-mouse-control.git
cd hand-gesture-mouse-control
```

2. **Create a virtual environment** (recommended):
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## 🎮 Usage

### Quick Start

Run the main application:
```bash
python gesture_mouse_control.py
```

### Test Hand Tracking Only

To test just the hand tracking module:
```bash
python hand_tracking.py
```

### Controls

- The purple rectangle on the screen shows the active control area
- Move your hand within this area for best results
- Keep your hand at a comfortable distance from the camera (about 1-2 feet)
- Press **'q'** to quit the application

## 📁 Project Structure

```
hand-gesture-mouse-control/
│
├── hand_tracking.py          # Hand detection and tracking module
├── gesture_mouse_control.py  # Main application with gesture recognition
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🔧 How It Works

### 1. Hand Detection
The application uses **MediaPipe Hands** to detect and track 21 hand landmarks in real-time:
- Palm landmarks
- Finger joints and tips
- Wrist position

### 2. Gesture Recognition
The system analyzes finger positions to identify gestures:
- **Finger State Detection**: Determines which fingers are extended
- **Distance Calculation**: Measures distances between landmarks (e.g., thumb-index distance for pinch)
- **Pattern Matching**: Compares finger states against predefined gesture patterns

### 3. Mouse Control
- **Coordinate Mapping**: Converts camera coordinates to screen coordinates
- **Smoothing Algorithm**: Applies exponential smoothing for fluid cursor movement
- **Action Execution**: Uses PyAutoGUI to control mouse cursor, clicks, and scrolling

## ⚙️ Configuration

You can adjust various parameters in `gesture_mouse_control.py`:

```python
# Smoothness of cursor movement (lower = more responsive, higher = smoother but slower)
self.smoothening = 5  # Values: 3-10, default: 5

# Distance threshold for pinch click (pixels)
self.click_threshold = 50  # Increase for easier clicks

# Delay between clicks to prevent accidental double-clicks (seconds)
self.click_delay = 0.2  # Reduced for better responsiveness

# Frame reduction for control area (pixels from border)
self.frame_reduction = 50  # Reduced for full screen coverage including taskbar
```

### Performance Tips

- **Smoother Movement**: Lower `self.smoothening` to 3-4 for faster response
- **Easier Clicks**: Increase `self.click_threshold` to 60-70
- **Full Screen Access**: Keep `self.frame_reduction` at 50 for taskbar access
- **Faster Scrolling**: Decrease divisor in `scroll_amount = int(scroll_delta / 2)`

## 🐛 Troubleshooting

### Camera not working
- Ensure your webcam is properly connected
- Check if other applications are using the camera
- Try changing the camera index in the code: `cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`

### Jittery cursor movement
- Increase the `smoothening` value for more stability
- Ensure good lighting conditions
- Keep your hand steady

### Gestures not recognized
- Make sure your entire hand is visible in the camera frame
- Adjust camera angle and distance
- Check lighting conditions (avoid backlighting)
- Ensure the purple control area is visible and your hand is within it

### Low FPS
- Close other resource-intensive applications
- Lower the camera resolution
- Reduce `max_hands` to 1 in HandDetector initialization

## 🎨 Customization Ideas

- Add more gestures (e.g., double-click, right-click, drag-and-drop)
- Implement gesture customization through a settings menu
- Add voice commands alongside gestures
- Create a calibration mode for different hand sizes
- Add support for two-hand gestures
- Implement keyboard control using gestures

## 📝 Code Examples

### Basic Hand Detection
```python
from hand_tracking import HandDetector
import cv2

detector = HandDetector()
cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    img = detector.find_hands(img)
    lm_list = detector.find_position(img)
    
    if len(lm_list) != 0:
        # Index finger tip coordinates
        x, y = lm_list[8][1], lm_list[8][2]
        print(f"Index finger: ({x}, {y})")
    
    cv2.imshow("Hand Tracking", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
```

### Check Finger States
```python
fingers = detector.fingers_up()
# Returns: [Thumb, Index, Middle, Ring, Pinky]
# 1 = finger up, 0 = finger down

if fingers == [0, 1, 1, 0, 0]:
    print("Peace sign detected!")
```

## 🤝 Contributing

Contributions are welcome! Here are some ways you can contribute:

1. Report bugs and issues
2. Suggest new features or gestures
3. Improve documentation
4. Submit pull requests

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- **MediaPipe** by Google for the excellent hand tracking solution
- **OpenCV** community for computer vision tools
- **PyAutoGUI** for easy mouse control automation

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

## 🔮 Future Enhancements

- [ ] Add gesture customization interface
- [ ] Implement gesture recording and playback
- [ ] Add support for multiple hands
- [ ] Create a system tray application
- [ ] Add gesture macro support
- [ ] Implement air drawing/whiteboard feature
- [ ] Add accessibility features for users with limited mobility

---

**Made with ❤️ using Python, OpenCV, and MediaPipe**

