// Pinos do joystick
#define VRX A0
#define VRY A1

// Botões do console
#define BTN_A 2
#define BTN_B 3
#define BTN_C 4
#define BTN_D 5

void setup() {
  Serial.begin(9600);

  pinMode(BTN_A, INPUT_PULLUP);
  pinMode(BTN_B, INPUT_PULLUP);
  pinMode(BTN_C, INPUT_PULLUP);
  pinMode(BTN_D, INPUT_PULLUP);
}

void loop() {
  int x = analogRead(VRX);
  int y = analogRead(VRY);

  // Joystick
  if (x < 300) {
    Serial.println("LEFT");
    delay(120);
  }

  if (x > 700) {
    Serial.println("RIGHT");
    delay(120);
  }

  if (y < 300) {
    Serial.println("DOWN");
    delay(80);
  }

  if (y > 700) {
    Serial.println("UP");
    delay(120);
  }

  // Botões
  if (digitalRead(BTN_A) == LOW) {
    Serial.println("A");
    delay(150);
  }

  if (digitalRead(BTN_B) == LOW) {
    Serial.println("B");
    delay(150);
  }

  if (digitalRead(BTN_C) == LOW) {
    Serial.println("C");
    delay(150);
  }

  if (digitalRead(BTN_D) == LOW) {
    Serial.println("D");
    delay(150);
  }
}