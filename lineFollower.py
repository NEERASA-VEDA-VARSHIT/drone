import cv2
import numpy as np
from djitellopy import tello

me = tello.Tello()
me.connect()
print(me.get_battery())

me.streamon()
me.takeoff()

cap = cv2.VideoCapture(0)
hsvVals = [0, 0, 117, 179, 22, 219] #from colourPicker
sensors = 3
Threshold = 1000
width, height = 480, 360

senstivity = 3 # if number is high less sensitive

weights = [-25, -15, 0, 15, 25]
fspeed = 15

def threshold(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower = np.array(hsvVals[0:3])
    upper = np.array(hsvVals[3:6])
    mask = cv2.inRange(hsv, lower, upper)
    return mask


def getCountours(imgThreshold, img):

    contours, hieracrhy = cv2.findContours(imgThreshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if len(contours) != 0:
        biggest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(biggest)
        cx = x + w // 2
        cy = y + h // 2

        cv2.drawContours(img, biggest, -1, (255, 0, 255), 7)
        cv2.circle(img, (cx, cy), 10, (0, 255, 0), cv2.FILLED)
    else:
        cx = 0

    return cx


def getSensorOutput(imgThreshold, sensors):

    imgs = np.hsplit(imgThreshold, sensors)
    totalPixels = imgThreshold.shape[1]// sensors * imgThreshold.shape[0]
    sensorOutput = []
    for x, im in enumerate(imgs):

        pixelCount = cv2.countNonZero(im)
        if pixelCount > Threshold*totalPixels:
            sensorOutput.append(1)
        else:
            sensorOutput.append(0)
        # cv2.imshow(f"Sensor {x}", im)

    #print(sensorOutput)

    return sensorOutput


def sendCommand(sensorOutput, cx):

    ## Translation
    lr = (cx - width//2)// senstivity
    lr = int(np.clip(lr, -10, 10))

    if lr<2 and lr>-2: lr = 0

    ## Rotation
    if sensorOutput == [1, 0, 0]: curve = weights[0]
    elif sensorOutput == [1, 1, 0]: curve = weights[1]
    elif sensorOutput == [0, 1, 0]: curve = weights[2]
    elif sensorOutput == [0, 1, 1]: curve = weights[3]
    elif sensorOutput == [0, 0, 1]: curve = weights[4]
    else: curve = 0

    #me.send_rc_control(lr, fspeed, 0, curve)

    print(lr, curve)


    if sensorOutput[0] == 1:
        print("Left")
    elif sensorOutput[1] == 1:
        print("Forward")
    elif sensorOutput[2] == 1:
        print("Right")


while True:
    #ret, img = cap.read()
    img = me.get_frame_read().frame
    img = cv2.resize(img, (480, 360))
    img = cv2.flip(img, 0)

    imgThreshold = threshold(img)
    cx = getCountours(imgThreshold, img) #translation
    sensorOutput = getSensorOutput(imgThreshold, sensors) #rotation

    sendCommand(sensorOutput, cx)

    cv2.imshow("Output", img)
    cv2.imshow("path", imgThreshold)
    cv2.waitKey(1)