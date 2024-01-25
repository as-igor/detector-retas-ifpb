from camera import Camera
from config import Config

if __name__ == "__main__":
    config = Config()

    camera = Camera(0)
    if camera.open():
        camera.configure()

        ret, frame = camera.read()
        if ret:
            cv2.imshow("Frame", frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print("Error reading frame")
    else:
        print("Error opening camera")
