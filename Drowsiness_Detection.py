
from scipy.spatial import distance
import imutils
import cv2
import mediapipe as mp
import numpy as np
import requests
import geocoder
from datetime import datetime
import serial
import serial.tools.list_ports
import os
from dotenv import load_dotenv

load_dotenv()

# Arduino Serial Communication Setup

ARDUINO_PORT = 'COM4'

try:
    # Find Arduino port automatically (Windows)
    ports = serial.tools.list_ports.comports()
    arduino_port = None

    # Print all available ports for debugging
    print("Available COM ports:")
    for port in ports:
        print(f"  {port.device}: {port.description}")

    for port in ports:
        if ('Arduino' in port.description or
            'CH340' in port.description or
            'USB-SERIAL' in port.description or
            'USB Serial' in port.description):
            arduino_port = port.device
            break

    if arduino_port:
        arduino = serial.Serial(arduino_port, 9600, timeout=1)
        print(f"Arduino connected on {arduino_port}")
    else:
        # Fallback to manually specified port
        print(f"Auto-detection failed, trying {ARDUINO_PORT}...")
        arduino = serial.Serial(ARDUINO_PORT, 9600, timeout=1)
        print(f"Arduino connected on {ARDUINO_PORT}")

except Exception as e:
    print(f"Arduino connection failed: {e}")
    print("Please check if Arduino is connected and update ARDUINO_PORT to correct COM port")
    arduino = None
    print("Continuing without Arduino buzzer...")


def eye_aspect_ratio(eye):
    A = distance.euclidean(eye[1], eye[5])
    B = distance.euclidean(eye[2], eye[4])
    C = distance.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear


def send_telegram_alert():
    """
    Send alert message via Telegram Bot API with location, date, time, and Google Maps link.
    Replace BOT_TOKEN and CHAT_ID with your actual values.
    """

    # Load Telegram credentials from environment variables
    BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram credentials not configured!")
        return

    # Get current date and time
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    # Get approximate location using IP (multiple services for better accuracy)
    try:
        # Try ipinfo.io first (more accurate)
        response = requests.get('https://ipinfo.io/json', timeout=5)

        if response.status_code == 200:
            data = response.json()

            if 'loc' in data:
                lat, lon = data['loc'].split(',')
                city = data.get('city', 'Unknown')
                region = data.get('region', 'Unknown')
                country = data.get('country', 'Unknown')
                maps_link = f"https://www.google.com/maps?q={lat},{lon}"

                # Format message with detailed location
                message = f""" Drowsiness Detected!
 Driver is sleepy
 Date: {date_str}
 Time: {time_str}
 Location:
 {city}, {region}, {country}
 Latitude: {lat}
 Longitude: {lon}
 Map:
 {maps_link}"""

            else:
                raise Exception("Location data not available")

        else:
            raise Exception(f"API error: {response.status_code}")

    except Exception as e:
        print(f"Primary location service failed: {e}, trying fallback...")

        try:
            # Fallback to geocoder with ipinfo provider
            g = geocoder.ip('me', provider='ipinfo')

            if g.latlng:
                lat, lon = g.latlng
                maps_link = f"https://www.google.com/maps?q={lat},{lon}"
                city = g.city if hasattr(g, 'city') else 'Unknown'

                message = f""" Drowsiness Detected!
 Driver is sleepy
 Date: {date_str}
 Time: {time_str}
 Location:
 {city}
 Latitude: {lat}
 Longitude: {lon}
 Map:
 {maps_link}"""

            else:
                raise Exception("Geocoder location not available")

        except Exception as e2:
            # Final fallback
            print(f"All location services failed: {e2}")

            message = f""" Drowsiness Detected!
 Driver is sleepy
 Date: {date_str}
 Time: {time_str}
 Location: Unable to determine"""

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    params = {
        "chat_id": CHAT_ID,
        "text": message
    }

    try:
        response = requests.get(url, params=params, timeout=5)

        if response.status_code == 200:
            print("Telegram alert sent successfully!")
        else:
            print(f"Failed to send Telegram alert: {response.status_code}")

    except Exception as e:
        print(f"Error sending Telegram alert: {e}")


def control_buzzer(state):
    """
    Control Arduino buzzer via serial communication
    state: True = ON (drowsiness detected), False = OFF (driver alert)
    """

    if arduino and arduino.is_open:
        try:
            if state:
                arduino.write(b'1')  # Send '1' to turn buzzer ON
            else:
                arduino.write(b'0')  # Send '0' to turn buzzer OFF

        except Exception as e:
            print(f"Buzzer control error: {e}")


thresh = 0.25
frame_check = 20

cap = cv2.VideoCapture(0)

print(f"Webcam opened: {cap.isOpened()}")

if not cap.isOpened():
    print("Error: Could not open webcam")
    exit(1)

flag = 0
telegram_sent = False
buzzer_state = False  # Track current buzzer state to avoid spamming

mp_face_mesh = mp.solutions.face_mesh

# MediaPipe FaceMesh landmark indices for eyes (6 points each)
LEFT_EYE_IDXS = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_IDXS = [362, 385, 387, 263, 373, 380]

with mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
) as face_mesh:

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        frame = imutils.resize(frame, width=450)
        h, w = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0].landmark

            def _pts(idxs):
                return [
                    (landmarks[i].x * w, landmarks[i].y * h)
                    for i in idxs
                ]

            leftEye = _pts(LEFT_EYE_IDXS)
            rightEye = _pts(RIGHT_EYE_IDXS)

            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            ear = (leftEAR + rightEAR) / 2.0

            # Convert to int32 arrays for OpenCV drawing
            leftEye_np = np.array(leftEye, dtype=np.int32)
            rightEye_np = np.array(rightEye, dtype=np.int32)

            cv2.drawContours(
                frame,
                [cv2.convexHull(leftEye_np)],
                -1,
                (0, 255, 0),
                1
            )

            cv2.drawContours(
                frame,
                [cv2.convexHull(rightEye_np)],
                -1,
                (0, 255, 0),
                1
            )

            if ear < thresh:
                flag += 1
                print(flag)

                if flag >= frame_check:
                    cv2.putText(
                        frame,
                        "****************ALERT!****************",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        "****************ALERT!****************",
                        (10, 325),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2
                    )

                    # Send Telegram alert only once per drowsiness episode
                    if not telegram_sent:
                        send_telegram_alert()
                        telegram_sent = True

                    # Turn buzzer ON when drowsiness is detected
                    if not buzzer_state:
                        control_buzzer(True)
                        buzzer_state = True

            else:
                flag = 0
                telegram_sent = False

                # Turn buzzer OFF when driver is alert
                if buzzer_state:
                    control_buzzer(False)
                    buzzer_state = False

        else:
            flag = 0
            telegram_sent = False

        cv2.imshow("Frame", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

cv2.destroyAllWindows()
cap.release()

# Turn off buzzer and close serial connection before exit
if arduino and arduino.is_open:
    control_buzzer(False)
    arduino.close()
    print("Arduino connection closed")
