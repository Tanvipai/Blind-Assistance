import cv2
from detector import ObjectDetector
from utils import get_direction, get_distance
from audio import AudioAlert
import time


PRIORITY = {
    "person": 1,
    "car": 2,
    "bus": 2,
    "motorcycle": 2,
    "bicycle": 2,
    "cell phone": 3,
    "chair": 3,
    "table": 3,
}

last_spoken_state = None
last_spoken_time = 0
MIN_REPEAT_GAP = 1.5  


WINDOW_NAME = "Blind Assistance - Obstacle Detection"


def main():
    global last_spoken_state, last_spoken_time

    print("=== STARTING BLIND ASSISTANCE SYSTEM ===")

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("ERROR: Camera not opened")
        return

    detector = ObjectDetector(conf=0.5)
    audio = AudioAlert()

    print("Audio system initialized")
    print("Testing audio with 'System ready'...")
    audio.speak("System ready")
    time.sleep(3)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

    frame_count = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Camera frame not received")
                break

            frame_count += 1
            frame_width = frame.shape[1]
            detections = detector.detect(frame)

            if frame_count % 30 == 0:
                print(f"\n--- Frame {frame_count} ---")
                print(f"Detections: {[det['label'] for det in detections]}")

            priority_det = None
            best_priority = float("inf")

            for det in detections:
                x1, y1, x2, y2 = det["bbox"]
                label = det["label"]

                distance = get_distance(y1, y2, frame.shape[0])
                direction = get_direction(frame_width, x1, x2)
                text = f"{label} | {direction} | {distance}"

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(
                    frame,
                    text,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                priority = PRIORITY.get(label, 999)
                if priority < best_priority:
                    best_priority = priority
                    priority_det = det

            if priority_det:
                label = priority_det["label"]
                x1, y1, x2, y2 = priority_det["bbox"]

                direction = get_direction(frame_width, x1, x2)
                distance = get_distance(y1, y2, frame.shape[0])

                current_state = f"{label}_{direction}_{distance}"
                now = time.time()

                cooldown_expired = now - last_spoken_time > MIN_REPEAT_GAP

                if cooldown_expired:
                    alert_text = f"{label} {distance} on your {direction}"
                    print(f">>> SPEAKING: '{alert_text}'")
                    audio.speak(alert_text)
                    last_spoken_state = current_state
                    last_spoken_time = now

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(10)

            if key == ord('q') or key == 27:
                print("Key press: quitting...")
                break

            if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                print("Window closed: quitting...")
                break

    finally:
        print("Cleaning up...")
        audio.stop()
        cap.release()
        cv2.destroyAllWindows()
        print("Done.")


if __name__ == "__main__":
    main()