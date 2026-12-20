
import serial
import time

PORT = "/dev/ttyACM0"
BAUD = 115200

arduino = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2)

print("Arduino Motor Controller Ready")
print("Commands:")
print("M 0 1600  - Control motor 0")
print("M 1 1600  - Control motor 1")
print("M 2 1600  - Control motor 2")
print("M 3 1600  - Control motor 3")
print("ALL 1500  - Neutral all motors")
print("STOP      - Stop all motors")
print("EXIT      - Exit controller")

try:
    while True:
        command = input("\nEnter command: ").strip()

        if command.upper() == "EXIT":
            arduino.write(b"STOP\n")
            break

        arduino.write((command + "\n").encode())

        time.sleep(0.2)

        while arduino.in_waiting:
            response = arduino.readline().decode(errors="replace").strip()
            if response:
                print("Arduino:", response)

except KeyboardInterrupt:
    print("\nStopping motors...")

finally:
    arduino.write(b"STOP\n")
    time.sleep(0.2)
    arduino.close()
    print("Controller closed.")
