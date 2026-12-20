//4 motor test code with arduino and the pca9685 

//a4 -- SDA of pca9685
//a5 -- SCL of pca9685

// Broadcast ESC test across ALL 16 PCA9685 channels (CH0 - CH15)
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pca(0x40);

constexpr uint16_t PWM_HZ = 50;

// Bidirectional ESC: 1500 neutral / 2000 full forward
// Unidirectional ESC: change NEUTRAL_US to 1000
constexpr uint16_t NEUTRAL_US = 1500;
constexpr uint16_t FORWARD_TEST_US = 2000;

uint16_t microsecondsToTicks(uint16_t pulseUs) {
  return static_cast<uint32_t>(pulseUs) * PWM_HZ * 4096UL / 1000000UL;
}

void setAllChannels(uint16_t pulseUs) {
  uint16_t ticks = microsecondsToTicks(pulseUs);
  for (uint8_t ch = 0; ch < 16; ch++) {
    pca.setPWM(ch, 0, ticks);
  }
  Serial.print("ALL CH (0-15) -> ");
  Serial.print(pulseUs);
  Serial.print(" us (ticks: ");
  Serial.print(ticks);
  Serial.println(")");
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  pca.begin();
  pca.setOscillatorFrequency(27000000);
  pca.setPWMFreq(PWM_HZ);
  delay(20);

  Serial.println("Arming ESC on all channels...");
  setAllChannels(NEUTRAL_US);
  delay(3000);
}

void loop() {
  Serial.println("Neutral (stop)");
  setAllChannels(NEUTRAL_US);
  delay(3000);

  Serial.println("FULL RPM test");
  setAllChannels(FORWARD_TEST_US);
  delay(2000);

  Serial.println("Neutral (stop)");
  setAllChannels(NEUTRAL_US);
  delay(5000);
}
