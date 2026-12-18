
import cv2
import numpy as np
import os
import time
import serial
import logging
import smtplib
from email.message import EmailMessage
from plyer import notification
from ultralytics import YOLO

# --- Configuration & Setup ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

os.makedirs(OUTPUTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOGS_DIR, "app.log")),
        logging.StreamHandler()
    ]
)

# --- Load Custom YOLO Model ---
YOLO_MODEL_PATH = os.path.join(BASE_DIR, "best.pt")

try:
    model = YOLO(YOLO_MODEL_PATH)
    logging.info("Custom Nilgai YOLO model loaded successfully.")
except Exception as e:
    logging.exception(f"Error loading YOLO model: {e}")
    raise

# Model classes
TARGET_CLASSES = ["Nilgai", "nilgai"]


def setup_email_creds():
    # Configure actual credentials later using secure settings
    return "", "", ""


def setup_farmer_details():
    print("\n--- Farmer Details ---")
    name = input("Farmer's Name: ").strip()
    phone = input("Farmer's Phone Number (with +91): ").strip()
    return name, phone


def setup_arduino():
    print("\n--- Arduino Setup ---")
    port = input("Enter Arduino COM (e.g. COM3) or press Enter to skip: ").strip()

    if not port:
        return None

    try:
        ser = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)
        logging.info("Arduino connected successfully.")
        return ser
    except Exception as e:
        logging.error(f"Arduino connection failed: {e}")
        return None


def trigger_buzzer(ser):
    if ser and ser.is_open:
        ser.write(b"1")
        logging.info("Buzzer triggered.")


def trigger_desktop_notification(animal):
    try:
        notification.notify(
            title="AniGuard Alert",
            message=f"Alert: {animal} detected in your field!",
            timeout=5
        )
    except Exception as e:
        logging.error(f"Desktop notification failed: {e}")


def send_alert(farmer_phone, farmer_email, s_email, s_pwd, f_name, animal_name):
    message_body = (
        f"Alert: {animal_name} detected in your field, {f_name}!"
    )

    trigger_desktop_notification(animal_name)

    # Email is sent only when valid credentials are configured
    if s_email and s_pwd and farmer_email:
        try:
            msg = EmailMessage()
            msg.set_content(message_body)
            msg["Subject"] = "AniGuard Nilgai Detection Alert"
            msg["From"] = s_email
            msg["To"] = farmer_email

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(s_email, s_pwd)
                smtp.send_message(msg)

            logging.info("Email sent successfully.")

        except Exception as e:
            logging.error(f"Email failed: {e}")


def detect_animals(frame, net=None, conf_threshold=0.75):
    results = model.predict(
        source=frame,
        conf=conf_threshold,
        verbose=False
    )

    detected_list = []

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])
            class_name = model.names[cls]
            conf = float(box.conf[0])

            if class_name in TARGET_CLASSES:
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 0, 255),
                    3
                )

                label = f"{class_name.upper()} {conf:.2f}"

                cv2.putText(
                    frame,
                    label,
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

                detected_list.append((class_name, conf))

    return frame, detected_list


def main():
    print("===========================================")
    print("      AniGuard: Nilgai Detection System    ")
    print("===========================================")

    arduino_serial = setup_arduino()
    s_email, s_pwd, f_email = setup_email_creds()
    f_name, f_phone = setup_farmer_details()

    last_alert_time = 0
    COOLDOWN = 60

    try:
        while True:
            print("\n1. Image Detection")
            print("2. Live Camera Stream")
            print("3. Video File Classification")
            print("4. Exit")

            choice = input("Select Option: ").strip()

            if choice == "1":
                img_path = input("Enter image name: ").strip()
                full_path = os.path.join(BASE_DIR, img_path)

                frame = cv2.imread(full_path)

                if frame is None:
                    print("Error: Image not found or could not be opened.")
                    continue

                frame, animals = detect_animals(frame)

                if animals:
                    trigger_buzzer(arduino_serial)
                    send_alert(
                        f_phone, f_email, s_email, s_pwd,
                        f_name, "Nilgai"
                    )
                    print("Nilgai detected!")
                else:
                    print("No Nilgai detected.")

                cv2.imshow("Detection Result", frame)
                cv2.waitKey(0)
                cv2.destroyAllWindows()

            elif choice == "2":
                cap = cv2.VideoCapture(0)

                if not cap.isOpened():
                    print("Error: Webcam could not be opened.")
                    cap.release()
                    continue

                while True:
                    ret, frame = cap.read()

                    if not ret:
                        print("Unable to read webcam frame.")
                        break

                    frame, animals = detect_animals(frame)

                    if animals and time.time() - last_alert_time > COOLDOWN:
                        trigger_buzzer(arduino_serial)
                        send_alert(
                            f_phone, f_email, s_email, s_pwd,
                            f_name, "Nilgai"
                        )
                        last_alert_time = time.time()

                    cv2.imshow("AniGuard Live", frame)

                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break

                cap.release()
                cv2.destroyAllWindows()

            elif choice == "3":
                v_name = input("Enter video file name: ").strip()
                v_path = os.path.join(BASE_DIR, v_name)

                if not os.path.exists(v_path):
                    print("Error: Video file not found.")
                    continue

                cap = cv2.VideoCapture(v_path)

                while cap.isOpened():
                    ret, frame = cap.read()

                    if not ret:
                        break

                    frame, animals = detect_animals(frame)

                    cv2.imshow("Video Classification", frame)

                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break

                cap.release()
                cv2.destroyAllWindows()

            elif choice == "4":
                print("Exiting AniGuard.")
                break

            else:
                print("Invalid choice. Please select 1-4.")

    finally:
        if arduino_serial and arduino_serial.is_open:
            arduino_serial.close()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
