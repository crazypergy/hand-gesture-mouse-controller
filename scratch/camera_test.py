import cv2

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera")
else:
    ok, frame = cap.read()
    if ok:
        print("Frame shape:", frame.shape)
    else:
        print("Camera opened but no frame was returned.")

cap.release()