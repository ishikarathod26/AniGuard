
import streamlit as st
import cv2
import numpy as np
import time
import os
from PIL import Image

from main import (
    detect_animals,
    trigger_buzzer,
    send_alert,
    trigger_desktop_notification,
    BASE_DIR
)

st.set_page_config(
    page_title="AniGuard Smart Alert",
    page_icon="🐂",
    layout="wide"
)

# -------- SIDEBAR --------
st.sidebar.title("⚙️ Settings")

farmer_name = st.sidebar.text_input(
    "Farmer Name",
    value="Farmer"
)

farmer_phone = st.sidebar.text_input(
    "Farmer Phone Number",
    placeholder="+91XXXXXXXXXX"
)

arduino_port = st.sidebar.text_input(
    "Arduino COM Port (Optional)",
    placeholder="COM3"
)

st.sidebar.markdown("---")
st.sidebar.subheader("Email Alert Configuration")

sender_email = st.sidebar.text_input(
    "Sender Email",
    placeholder="your_email@gmail.com"
)

sender_password = st.sidebar.text_input(
    "Sender App Password",
    type="password"
)

farmer_email = st.sidebar.text_input(
    "Farmer Email",
    placeholder="farmer@example.com"
)

# -------- MODEL --------
st.title("🐂 AniGuard Smart Animal Detection System")
st.write("AI-powered Nilgai detection and farmland protection.")

# -------- ARDUINO --------
@st.cache_resource
def init_arduino(port):
    import serial

    if not port:
        return None

    try:
        ser = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)
        return ser
    except Exception as e:
        st.sidebar.error(f"Arduino connection failed: {e}")
        return None


ser = init_arduino(arduino_port) if arduino_port else None

# -------- DETECTION MODE --------
mode = st.radio(
    "Select Detection Mode",
    ["Upload Image Mode", "Live Camera Mode"],
    horizontal=True
)

st.divider()

if mode == "Upload Image Mode":

    st.subheader("Upload Image for Nilgai Detection")

    uploaded_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")
        frame = cv2.cvtColor(
            np.array(image),
            cv2.COLOR_RGB2BGR
        )

        st.image(image, caption="Uploaded Image", use_container_width=True)

        if st.button("🔍 Detect Animal", type="primary"):

            with st.spinner("Analyzing image..."):

                result_frame, animals = detect_animals(
                    frame.copy(),
                    conf_threshold=0.25
                )

            result_rgb = cv2.cvtColor(
                result_frame,
                cv2.COLOR_BGR2RGB
            )

            st.image(
                result_rgb,
                caption="Detection Result",
                use_container_width=True
            )

            if animals:

                top_animal, confidence = animals[0]

                st.success(
                    f"🚨 {top_animal.capitalize()} detected "
                    f"({confidence * 100:.2f}% confidence)"
                )

                trigger_desktop_notification(top_animal)

                if ser:
                    trigger_buzzer(ser)
                    st.info("Arduino buzzer triggered.")

                if sender_email and sender_password and farmer_email:
                    send_alert(
                        farmer_phone,
                        farmer_email,
                        sender_email,
                        sender_password,
                        farmer_name,
                        top_animal
                    )
                    st.info("Email alert attempted.")
                else:
                    st.info("Email alert skipped: credentials not configured.")

            else:
                st.success("No Nilgai detected in this image.")

elif mode == "Live Camera Mode":

    st.subheader("Live Camera Detection")

    st.info(
        "Live camera uses the computer running this application. "
        "For cloud deployment, the server cannot directly access your laptop webcam."
    )

    run_cam = st.checkbox("Start Camera")

    if run_cam:

        camera_placeholder = st.empty()
        status_placeholder = st.empty()

        cap = cv2.VideoCapture(0)
        last_alert_time = 0
        cooldown = 60

        if not cap.isOpened():
            st.error("Unable to open webcam.")
        else:
            try:
                while run_cam:

                    ret, frame = cap.read()

                    if not ret:
                        status_placeholder.error("Unable to read webcam.")
                        break

                    result_frame, animals = detect_animals(
                        frame,
                        conf_threshold=0.25
                    )

                    camera_placeholder.image(
                        cv2.cvtColor(result_frame, cv2.COLOR_BGR2RGB),
                        channels="RGB",
                        use_container_width=True
                    )

                    if animals and time.time() - last_alert_time > cooldown:

                        animal_name = animals[0][0]

                        status_placeholder.warning(
                            f"{animal_name.capitalize()} detected!"
                        )

                        trigger_desktop_notification(animal_name)

                        if ser:
                            trigger_buzzer(ser)

                        if sender_email and sender_password and farmer_email:
                            send_alert(
                                farmer_phone,
                                farmer_email,
                                sender_email,
                                sender_password,
                                farmer_name,
                                animal_name
                            )

                        last_alert_time = time.time()

                    time.sleep(0.03)

            finally:
                cap.release()

st.divider()
st.caption("AniGuard - Smart Animal Detection System")
