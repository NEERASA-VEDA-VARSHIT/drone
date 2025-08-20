from djitellopy import tello
import cv2
import numpy as np
import time

# --- PARAMETERS ---
frameWidth = 480
frameHeight = 360

# HSV trackbar callback (does nothing, needed for createTrackbar)
def empty(a):
    pass

# --- INITIALIZATION ---
me = tello.Tello()
me.connect()
print(me.get_battery())
me.streamon()

cv2.namedWindow("HSV")
cv2.resizeWindow("HSV", 640, 240)
cv2.createTrackbar("HUE Min", "HSV", 0, 179, empty)
cv2.createTrackbar("HUE Max", "HSV", 179, 179, empty)
cv2.createTrackbar("SAT Min", "HSV", 0, 255, empty)
cv2.createTrackbar("SAT Max", "HSV", 255, 255, empty)
cv2.createTrackbar("VALUE Min", "HSV", 0, 255, empty)
cv2.createTrackbar("VALUE Max", "HSV", 255, 255, empty)

# Optional: For webcam debugging
# cap = cv2.VideoCapture(1)

while True:
    # --- GET FRAME FROM DRONE ---
    img = me.get_frame_read().frame
    img = cv2.resize(img, (frameWidth, frameHeight))
    img = cv2.flip(img, 0)
    imgHsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # --- READ HSV Trackbars ---
    h_min = cv2.getTrackbarPos("HUE Min", "HSV")
    h_max = cv2.getTrackbarPos("HUE Max", "HSV")
    s_min = cv2.getTrackbarPos("SAT Min", "HSV")
    s_max = cv2.getTrackbarPos("SAT Max", "HSV")
    v_min = cv2.getTrackbarPos("VALUE Min", "HSV")
    v_max = cv2.getTrackbarPos("VALUE Max", "HSV")

    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])
    mask = cv2.inRange(imgHsv, lower, upper)
    result = cv2.bitwise_and(img, img, mask=mask)

    # --- REGION ANALYSIS (Line following logic) ---
    # Define three equal vertical sections: left, middle, right
    section_width = frameWidth // 3
    left_count = cv2.countNonZero(mask[:, :section_width])
    middle_count = cv2.countNonZero(mask[:, section_width:2*section_width])
    right_count = cv2.countNonZero(mask[:, 2*section_width:])

    # Decision logic for translation/rotation
    lr_velocity = 0
    fb_velocity = 10  # Forward speed (adjust as necessary)
    if left_count > right_count and left_count > middle_count:
        lr_velocity = -20  # Move left
    elif right_count > left_count and right_count > middle_count:
        lr_velocity = 20   # Move right
    else:
        lr_velocity = 0    # Go straight

    me.send_rc_control(lr_velocity, fb_velocity, 0, 0)

    # --- DISPLAY ---
    mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    hStack = np.hstack([img, mask_bgr, result])
    cv2.imshow('Horizontal Stacking', hStack)

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
me.land()
cv2.destroyAllWindows()
