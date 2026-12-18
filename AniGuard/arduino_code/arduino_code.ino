const int buzzerPin = 8; // Buzzer connected to Digital Pin 8

void setup() {
  pinMode(buzzerPin, OUTPUT);
  Serial.begin(9600);           // Start serial communication at 9600 baud rate
  digitalWrite(buzzerPin, LOW); // Ensure buzzer is off initially
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read(); // Read the incoming byte
    
    // If '1' is received, turn buzzer ON for 3 seconds
    if (command == '1') {
      digitalWrite(buzzerPin, HIGH); // Turn Buzzer ON
      delay(3000);                   // Keep it ON for 3 seconds
      digitalWrite(buzzerPin, LOW);  // Turn Buzzer OFF
    }
    // We flush the rest of the serial buffer just in case of noise
    while (Serial.available() > 0) {
      Serial.read();
    }
  }
}
