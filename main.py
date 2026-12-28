import mediapipe as mp
import cv2
import time
import math

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="models/hand_landmarker.task"),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
)

#is_finger_extended test
def is_finger_extended(landmarks, tip_index, joint_index):
    # Get the coordinates of the fingertip and the joint below it
    fingertip = landmarks[tip_index] # Fingertip landmark
    wrist = landmarks[0]  # Wrist landmark
    joint_below = landmarks[joint_index]  # Joint below the fingertip

    #distance from wrist to fingertip
    tip_distance = math.sqrt((fingertip.x - wrist.x) ** 2 + (fingertip.y - wrist.y) ** 2)

    #distance from wrist to middle joint
    joint_distance = math.sqrt((joint_below.x - wrist.x) ** 2 + (joint_below.y - wrist.y) ** 2)

    #True when tip is further from wrist than joint below it, meaning finger is extended
    return tip_distance > joint_distance

#tip landmark, middle joint landmark for each finger)
FINGERS = {
    "index": (8, 6),
    "middle": (12, 10),
    "ring": (16, 14),
    "pinky": (20, 18),
}

def identify_gesture(hand_landmarks):
    #True/False is finger extended
        extended = {}
        for name, (tip, joint) in FINGERS.items():
            extended[name] = is_finger_extended(hand_landmarks, tip, joint)

        #True when middle finger, ring finger, and pinky are curled
        others_curled = not extended["middle"] and not extended["ring"] and not extended["pinky"]

        if extended["index"] and others_curled:
            return "Pointing"
        elif all(extended.values()):
            return "Open Hand"
        elif not any(extended.values()):
            return "Fist"
        else:
            return "Unknown Gesture"

def main():
    with HandLandmarker.create_from_options(options) as landmarker:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open video.")
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        # Read frames from the camera
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Could not read frame.")
                break

            #Flip the frame to mirror the image
            frame = cv2.flip(frame, 1)

            # Convert the BGR image to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            #Wrap frame in a MediaPipe Image object
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

            # Get the current timestamp in milliseconds
            timestamp_ms = int(time.monotonic() * 1000)

            # Process the frame with the hand landmarker
            result = landmarker.detect_for_video(mp_image, timestamp_ms)
            
            # Draw the hand landmarks on the frame
            height, width, _ = frame.shape

            if result.hand_landmarks:
                for hand_landmarks in result.hand_landmarks:
                        
                    #Identify the gesture based on the detected landmarks
                    gesture = identify_gesture(hand_landmarks)
                    # Display the identified gesture on the frame
                    cv2.putText(frame, gesture, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2,)
                    for landmark in hand_landmarks:
                        x = int(landmark.x * width)
                        y = int(landmark.y * height)
                        cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)

            # Display the frame
            cv2.imshow('Hand Landmarker', frame)

            # Break the loop on 'q' key press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()