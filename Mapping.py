from inspect import Parameter
from djitellopy import tello
from time import sleep
import keyPressModule as kp
import cv2
import numpy as np

#Parameters
fspeed = 117/10 #forward speed in cm/s (117 max speed)
aspeed = 360/10 #angular speed in cm/s (360 max speed)
interval = 0.25

dInterval = fspeed*interval
aInterval = aspeed*interval
########################################################

#global variables
p1 = 500
p2 = 500
a = 0
yaw = 0

#initialization
me = tello.Tello()
kp.init()
me.connect()
print(me.get_battery())

points = [(0, 0), (0, 0)]


#get keyboard input
def getKeyboardInput():
    lr, fb, ud, yv = 0, 0, 0, 0
    speed = 15
    aSpeed = 50
    global p1, p2, a, yaw
    d = 0
    
    
    if kp.getKey("LEFT"): 
        lr = -speed
        d = -dInterval
        a = -180
    elif kp.getKey("RIGHT"): 
        lr = speed
        d = dInterval
        a = 180

    if kp.getKey("UP"): 
        fb = speed
        d = dInterval
        a = 270
    elif kp.getKey("DOWN"): 
        fb = -speed
        d = -dInterval
        a = -90
    
    if kp.getKey("w"): ud = speed
    elif kp.getKey("s"): ud = -speed
    
    if kp.getKey("a"): 
        yv = aSpeed
        yaw -= aInterval
    elif kp.getKey("d"): 
        yv = -aSpeed
        yaw += aInterval

    if kp.getKey("q"): me.land()
    if kp.getKey("e"): me.takeoff()

    sleep(interval)
    a += yaw
    p1 += int(d * np.cos(a))
    p2 += int(d * np.sin(a))

    return [lr, fb, ud, yv]


def drawPoints(img, points):
    for point in points:
        cv2.circle(img, (point[0], point[1]), 5, (0, 0, 255), cv2.FILLED)

    cv2.circle(img, (points[-1]), 8, (0, 255, 0), cv2.FILLED)
    cv2.putText(img, f"({p1-500/100}, {p2-500})m", (p1+10, p2+30), cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 255), 1)
    

me.takeoff()

while True:
    vals = getKeyboardInput()
    me.send_rc_control(vals[0], vals[1], vals[2], vals[3])
    sleep(0.05)

    if(points[-1][0] != p1 or points[-1][1] != p2):
        points.append((p1, p2))

    img = np.zeros((1000, 1000, 3), np.uint8)
    drawPoints(img, points)
    cv2.imshow("Image", img)
    cv2.waitKey(1)


