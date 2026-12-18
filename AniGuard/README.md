# AniGuard Smart Alert System

A complete IoT-based smart animal detection and alert system built with Python, OpenCV, and Arduino Uno.

## 📁 System Requirements
- Python 3.8+
- Arduino IDE (to upload the buzzer code)
- Web Camera (Laptop Native or USB) for Live Mode
- Arduino Uno board + Buzzer

---

## 🛠️ Step-by-Step Setup Instructions

### 1. Arduino Hardware Setup
1. Connect your **Buzzer** to the **Arduino Uno**:
   - Buzzer **VCC (Positive)** -> Arduino **Digital Pin 8**
   - Buzzer **GND (Negative)** -> Arduino **GND**
2. Connect the Arduino Uno to your laptop via USB.
3. Open `arduino_code/arduino_code.ino` using the Arduino IDE.
4. Select the correct **Board** (Arduino Uno) and **Port** (e.g., COM3, COM4). *Remember this COM Port number for later!*
5. Click **Upload** to load the logic onto your board.

### 2. Twilio Account Setup (Optional but required for SMS)
1. Go to [Twilio.com](https://www.twilio.com) and create an account.
2. Get a Twilio phone number.
3. Verify your Farmer's mobile phone number in your Twilio account (if you're using a trial account, messages can only be sent to verified numbers).
4. Copy your **Account SID** and **Auth Token** from your Twilio Console dashboard.

### 3. Software Installation
1. Navigate to the `Desktop/AniGuard` folder.
2. Double click the **`setup.bat`** file.
   - This will automatically install all needed Python libraries (`opencv-python`, `twilio`, `pyserial`, etc.).
   - It will automatically download the required AI Models inside the `models/` folder.
   - It will start the main `AniGuard` application immediately after setup!

---

## 🚀 Running the System
If you want to run the system *after* you've already run `setup.bat`:
1. Open Command Prompt or Windows Terminal.
2. Type: `cd Desktop\AniGuard`
3. Hit enter.
4. Run: `python main.py`

### During the Application Initialization:
- It will ask for your **Arduino COM Port** (e.g., `COM3`).
- It will ask for your **Twilio Credentials**.
- It will ask for the **Farmer's Name** and **Phone Number** (with country code, e.g., +1234567890).

### Dual Mode System:
Choose whether to upload an image from the folder, or test it live with your laptop webcam.

- **Option 1 (Upload Image)**: Ensure your test image (e.g., `test_cow.jpg`) is placed inside the `AniGuard` folder. Type `test_cow.jpg` when prompted.
- **Option 2 (Live Mode)**: Make sure your webcam is pointed towards the field. Press 'q' on your keyboard to quit the camera window.

*Outputs and terminal logs will be saved safely inside the `outputs/` and `logs/` folders.*
