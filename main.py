import cv2 as cv
import numpy as np

# initialize the camera, for multiple camera connected with assign a value in cam_port
cam_port = 2
cam = cv.VideoCapture(cam_port)
k = 100
while True:
    k += 50
    if(k > 300):
        k = 300
    # reading the input using the camera
    result, img = cam.read()
    # cv.imshow("teste", img)
    # Convert the img to grayscale
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    # cv.imshow("gray", gray)

    # Apply edge detection method on the image
    edges = cv.Canny(gray, 50, k, apertureSize=3)
    cv.imshow("canny", edges)

    # This returns an array of r and theta values
    lines = cv.HoughLines(edges, 1, np.pi/180, 200)
    
    # The below for loop runs till r and theta values are in the range of the 2d array
    print("lines = ", lines)
    for r_theta in lines:
        arr = np.array(r_theta[0], dtype=np.float64)
        r, theta = arr
        # Stores the value of cos(theta) in a
        a = np.cos(theta)
    
        # Stores the value of sin(theta) in b
        b = np.sin(theta)
    
        # x0 stores the value rcos(theta)
        x0 = a*r
    
        # y0 stores the value rsin(theta)
        y0 = b*r
    
        # x1 stores the rounded off value of (rcos(theta)-1000sin(theta))
        x1 = int(x0 + 1000*(-b))
    
        # y1 stores the rounded off value of (rsin(theta)+1000cos(theta))
        y1 = int(y0 + 1000*(a))
    
        # x2 stores the rounded off value of (rcos(theta)+1000sin(theta))
        x2 = int(x0 - 1000*(-b))
    
        # y2 stores the rounded off value of (rsin(theta)-1000cos(theta))
        y2 = int(y0 - 1000*(a))
    
        # cv2.line draws a line in img from the point(x1,y1) to (x2,y2).
        # (0,0,255) denotes the colour of the line to be
        # drawn. In this case, it is red.
        cv.line(img, (x1, y1), (x2, y2), (0, 0, 255), 2)
        # cv.imshow("line_detection", img)

    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv.destroyAllWindows()