import cv2
import numpy as np
from collections import deque

# Camera setup
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

canvas = np.zeros((480, 640, 3), np.uint8)
pts = deque(maxlen=512)

# YOUR COLOR VALUES - CHANGE THESE (from diagnostic or common colors)
lower = np.array([35, 50, 50])    # H S V MIN
upper = np.array([85, 255, 255])  # H S V MAX

print("🎨 AIR CANVAS READY!")
print("✅ Use BRIGHT GREEN object 25cm away")
print("🎮 Press 'q' OR 'c' (NOT Ctrl+C!)")
print("🔍 If no detection → change HSV values above")

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Camera disconnected")
            break
        
        frame = cv2.flip(frame, 1)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Color detection
        mask = cv2.inRange(hsv, lower, upper)
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            biggest = max(contours, key=cv2.contourArea)
            if cv2.contourArea(biggest) > 800:  # Bigger threshold
                M = cv2.moments(biggest)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # GREEN CIRCLE = DETECTED!
                    cv2.circle(frame, (cx, cy), 20, (0, 255, 0), -1)
                    pts.appendleft((cx, cy))
        
        # Draw beautiful yellow trails
        for i in range(1, len(pts)):
            if pts[i-1] and pts[i]:
                cv2.line(canvas, pts[i-1], pts[i], (0, 255, 255), 10)
        
        # Overlay
        cv2.addWeighted(frame, 0.8, canvas, 0.2, 0, frame)
        
        # Instructions
        cv2.putText(frame, "GREEN CIRCLE = READY TO DRAW!", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(frame, "'q'=quit 'c'=clear", (10, 470), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.imshow('🎨 Air Canvas - LinkedIn Project', frame)
        cv2.imshow('🖌️ Pure Canvas', canvas)
        
        # FIXED KEY HANDLING
        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'):
            print("👋 Quit by 'q' key")
            break
        elif key == ord('c'):
            canvas[:] = 0
            pts.clear()
            print("🧹 Canvas cleared!")

except KeyboardInterrupt:
    print("⏹️ Stopped by Ctrl+C")

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Project closed perfectly!")
