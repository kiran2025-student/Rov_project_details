// code for controlling individuall motor

#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pca(0x40);

constexpr uint16_t PWM_HZ = 50;
constexpr uint16_t NEUTRAL_US = 1500;

uint16_t microsecondsToTicks(uint16_t pulseUs) {
  return (uint32_t)pulseUs * PWM_HZ * 4096UL / 1000000UL;
}

void setMotor(uint8_t channel, uint16_t pulseUs) {
  if (channel > 15 || pulseUs < 1000 || pulseUs > 2000) {
    Serial.println("ERROR: Invalid channel or pulse");
    return;
  }

  uint16_t ticks = microsecondsToTicks(pulseUs);
  pca.setPWM(channel, 0, ticks);

  Serial.print("Motor ");
  Serial.print(channel);
  Serial.print(" set to ");
  Serial.print(pulseUs);
  Serial.println(" us");
}

void setAllMotors(uint16_t pulseUs) {
  if (pulseUs < 1000 || pulseUs > 2000) {
    Serial.println("ERROR: Pulse must be 1000-2000");
    return;
  }

  for (uint8_t ch = 0; ch < 16; ch++) {
    pca.setPWM(ch, 0, microsecondsToTicks(pulseUs));
  }

  Serial.print("ALL motors set to ");
  Serial.print(pulseUs);
  Serial.println(" us");
}

void stopAllMotors() {
  setAllMotors(NEUTRAL_US);
}

void processCommand(String command) {
  command.trim();
  command.toUpperCase();

  if (command == "STOP") {
    stopAllMotors();
    return;
  }

  if (command.startsWith("ALL ")) {
    int pulse = command.substring(4).toInt();

    if (pulse < 1000 || pulse > 2000) {
      Serial.println("ERROR: Use 1000-2000");
      return;
    }

    setAllMotors(pulse);
    return;
  }

  if (command.startsWith("M ")) {
    int separator = command.indexOf(' ', 2);

    if (separator < 0) {
      Serial.println("ERROR: Use M channel pulse");
      return;
    }

    int channel = command.substring(2, separator).toInt();
    int pulse = command.substring(separator + 1).toInt();

    if (channel < 0 || channel > 15 ||
        pulse < 1000 || pulse > 2000) {
      Serial.println("ERROR: Invalid channel or pulse");
      return;
    }

    setMotor(channel, pulse);
    return;
  }

  Serial.println("Unknown command");
}

void setup() {
  Serial.begin(115200);
  Wire.begin();

  pca.begin();
  pca.setOscillatorFrequency(27000000);
  pca.setPWMFreq(PWM_HZ);

  delay(20);

  stopAllMotors();

  Serial.println();
  Serial.println("================================");
  Serial.println(" PCA9685 Individual Motor Control");
  Serial.println("================================");
  Serial.println("M channel pulse");
  Serial.println("ALL pulse");
  Serial.println("STOP");
  Serial.println("Example: M 0 1600");
  Serial.println("Example: ALL 1500");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    processCommand(command);
  }
}
