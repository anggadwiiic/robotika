// Motor kiri
const int motor1Pin1 = 22, motor1Pin2 = 23, enable1Pin = 21;
// Motor kanan
const int motor2Pin1 = 17, motor2Pin2 = 18, enable2Pin = 16;

void setup() {
  Serial.begin(115200);
  pinMode(motor1Pin1, OUTPUT); pinMode(motor1Pin2, OUTPUT); pinMode(enable1Pin, OUTPUT);
  pinMode(motor2Pin1, OUTPUT); pinMode(motor2Pin2, OUTPUT); pinMode(enable2Pin, OUTPUT);
  digitalWrite(enable1Pin, HIGH);
  digitalWrite(enable2Pin, HIGH);
  berhenti();
  Serial.println("SIAP. Kirim 1/2/3/4/0");
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == '1') maju();
    else if (c == '2') kiri();
    else if (c == '3') kanan();
    else if (c == '4') mundur();
    else if (c == '0') berhenti();
  }
}

void setMotor(int a1, int a2, int b1, int b2) {
  digitalWrite(motor1Pin1, a1); digitalWrite(motor1Pin2, a2);
  digitalWrite(motor2Pin1, b1); digitalWrite(motor2Pin2, b2);
}

void maju()     { setMotor(HIGH, LOW, HIGH, LOW);  Serial.println("Maju"); }
void kiri()     { setMotor(LOW, HIGH, HIGH, LOW);  Serial.println("Kiri"); }
void kanan()    { setMotor(HIGH, LOW, LOW, HIGH);  Serial.println("Kanan"); }
void mundur()   { setMotor(LOW, HIGH, LOW, HIGH);  Serial.println("Mundur"); }
void berhenti() { setMotor(LOW, LOW, LOW, LOW);    Serial.println("Berhenti"); }