import cv2
import numpy as np
import sys

def nothing(X):
    pass

def main():
    # The first element of sys.argv is the script name itself
    script_name = sys.argv[0]
    print("Script name:", script_name)
    
    # The rest of the elements are the command-line arguments
    arguments = sys.argv[1:]
    print("Arguments:", arguments)

    for el in arguments:
        image = cv2.imread(el, cv2.IMREAD_COLOR)
        # Create a window
        cv2.namedWindow(f"trackbar->{el}", cv2.WINDOW_NORMAL)

        # Create trackbars for color change
        # Hue is from 0-179 for Opencv
        # nothing should be used, because argument should be callable
        cv2.createTrackbar('HMin', f"trackbar->{el}", 0, 179, nothing)
        cv2.createTrackbar('SMin', f"trackbar->{el}", 0, 255, nothing)
        cv2.createTrackbar('VMin', f"trackbar->{el}", 0, 255, nothing)
        cv2.createTrackbar('HMax', f"trackbar->{el}", 0, 179, nothing)
        cv2.createTrackbar('SMax', f"trackbar->{el}", 0, 255, nothing)
        cv2.createTrackbar('VMax', f"trackbar->{el}", 0, 255, nothing)

        # Set default value for Max HSV trackbars
        cv2.setTrackbarPos('HMax', f"trackbar->{el}", 179)
        cv2.setTrackbarPos('SMax', f"trackbar->{el}", 255)
        cv2.setTrackbarPos('VMax', f"trackbar->{el}", 255)

        # Initialize HSV min/max values
        hMin = sMin = vMin = hMax = sMax = vMax = 0
        phMin = psMin = pvMin = phMax = psMax = pvMax = 0

        while(1):
            # Get current positions of all trackbars
            hMin = cv2.getTrackbarPos('HMin', f"trackbar->{el}")
            sMin = cv2.getTrackbarPos('SMin', f"trackbar->{el}")
            vMin = cv2.getTrackbarPos('VMin', f"trackbar->{el}")
            hMax = cv2.getTrackbarPos('HMax', f"trackbar->{el}")
            sMax = cv2.getTrackbarPos('SMax', f"trackbar->{el}")
            vMax = cv2.getTrackbarPos('VMax', f"trackbar->{el}")

            # Set minimum and maximum HSV values to display
            lower = np.array([hMin, sMin, vMin])
            upper = np.array([hMax, sMax, vMax])

            # Convert to HSV format and color threshold
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            mask = cv2.inRange(hsv, lower, upper)
            result = cv2.bitwise_and(image, image, mask=mask)

            # Print if there is a change in HSV value
            if((phMin != hMin) | (psMin != sMin) | (pvMin != vMin) | (phMax != hMax) | (psMax != sMax) | (pvMax != vMax) ):
                print(f"(hMin = {hMin}, sMin = {sMin}, vMin = {vMin}), (hMax = {hMax} , sMax = {sMax}, vMax = {vMax})")
                print(f"({hMin},{sMin},{vMin}), ({hMax}, {sMax}, {vMax})")
                phMin = hMin
                psMin = sMin
                pvMin = vMin
                phMax = hMax
                psMax = sMax
                pvMax = vMax

            # Display result image
            cv2.imshow(f"image_only->{el}", result)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

