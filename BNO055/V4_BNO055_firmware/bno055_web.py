
#!/usr/bin/env python3

import time
import threading
import socket

from datetime import datetime, timezone

import board
import adafruit_bno055
import serial
import psutil

from flask import Flask, jsonify, send_file, request
from bno055_csv_logger import BNO055CSVLogger

app = Flask(__name__)

# =====================================================
# CONFIGURATION
# =====================================================

STABLE_LIMIT = 10
WARNING_LIMIT = 20

ARDUINO_PORT = "/dev/ttyACM0"
ARDUINO_BAUD = 115200

# =====================================================
# SENSOR DATA
# =====================================================

sensor_data = {
    "status": "Starting",
    "updated": None,
    "sensors": [],
    "stability": {
        "status": "WAITING",
        "tilt": None
    }
}

data_lock = threading.Lock()

# =====================================================
# ARDUINO SERIAL CONNECTION
# =====================================================

arduino = None
serial_lock = threading.Lock()


def connect_arduino():

    global arduino

    with serial_lock:

        if arduino is not None and arduino.is_open:
            return True

        try:

            arduino = serial.Serial(
                ARDUINO_PORT,
                ARDUINO_BAUD,
                timeout=0.2,
                write_timeout=1
            )

            time.sleep(2)
            arduino.reset_input_buffer()

            print("Arduino connected:", ARDUINO_PORT)

            return True

        except Exception as error:

            print("Arduino connection error:", error)
            arduino = None

            return False


def send_arduino_command(command):

    global arduino

    with serial_lock:

        try:

            if arduino is None or not arduino.is_open:

                arduino = serial.Serial(
                    ARDUINO_PORT,
                    ARDUINO_BAUD,
                    timeout=0.2,
                    write_timeout=1
                )

                time.sleep(2)
                arduino.reset_input_buffer()

                print("Arduino reconnected.")

            arduino.write((command + "\n").encode("utf-8"))
            arduino.flush()

            print("Arduino command:", command)

            return True, "Command sent"

        except Exception as error:

            print("Arduino serial error:", error)

            if arduino is not None:
                try:
                    arduino.close()
                except Exception:
                    pass

            arduino = None

            return False, str(error)


# =====================================================
# WEB ROUTES
# =====================================================

@app.route("/")
def dashboard():

    return send_file(
        app.root_path + "/index.html",
        mimetype="text/html"
    )


@app.route("/api/data")
def api_data():

    with data_lock:
        return jsonify(sensor_data)


# =====================================================
# RASPBERRY PI HEALTH API
# =====================================================

@app.route("/api/pi-health")
def pi_health():

    # CPU usage
    cpu_usage = psutil.cpu_percent(interval=None)

    # RAM information
    memory = psutil.virtual_memory()

    # Disk information
    disk = psutil.disk_usage("/")

    # CPU temperature
    temperature = None

    try:

        with open("/sys/class/thermal/thermal_zone0/temp", "r") as file:
            temperature = int(file.read().strip()) / 1000

    except (OSError, ValueError):

        try:

            temps = psutil.sensors_temperatures()

            for entries in temps.values():

                if entries:
                    temperature = entries[0].current
                    break

        except Exception:
            temperature = None

    # Network IP addresses
    addresses = []

    for interface_addresses in psutil.net_if_addrs().values():

        for address in interface_addresses:

            if (
                address.family == socket.AF_INET
                and not address.address.startswith("127.")
            ):

                addresses.append(address.address)

    # System uptime
    uptime_seconds = int(time.time() - psutil.boot_time())

    return jsonify({

        "cpu_usage": cpu_usage,
        "cpu_temperature": temperature,

        "ram_usage": memory.percent,
        "ram_used_mb": round(memory.used / (1024 ** 2), 1),
        "ram_total_mb": round(memory.total / (1024 ** 2), 1),

        "disk_usage": disk.percent,
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),

        "hostname": socket.gethostname(),
        "ip_addresses": sorted(set(addresses)),

        "uptime_seconds": uptime_seconds

    })


# =====================================================
# MOTOR API
# =====================================================

@app.route("/api/motors", methods=["GET"])
def motor_status():

    connected = (
        arduino is not None
        and arduino.is_open
    )

    return jsonify({
        "connected": connected,
        "port": ARDUINO_PORT,
        "baud": ARDUINO_BAUD
    })


@app.route("/api/motor", methods=["POST"])
def control_motor():

    data = request.get_json(silent=True) or {}

    try:
        channel = int(data.get("channel"))
        pulse = int(data.get("pulse"))

    except (TypeError, ValueError):

        return jsonify({
            "success": False,
            "message": "Channel and pulse must be integers."
        }), 400

    if channel < 0 or channel > 3:

        return jsonify({
            "success": False,
            "message": "Motor channel must be between 0 and 3."
        }), 400

    if pulse < 1000 or pulse > 2000:

        return jsonify({
            "success": False,
            "message": "Pulse must be between 1000 and 2000 microseconds."
        }), 400

    command = f"M {channel} {pulse}"

    success, message = send_arduino_command(command)

    return jsonify({
        "success": success,
        "channel": channel,
        "pulse": pulse,
        "message": message
    }), (200 if success else 503)


@app.route("/api/motors", methods=["POST"])
def control_all_motors():

    data = request.get_json(silent=True) or {}

    try:
        pulse = int(data.get("pulse"))
    except (TypeError, ValueError):

        return jsonify({
            "success": False,
            "message": "Pulse must be an integer."
        }), 400

    if pulse < 1000 or pulse > 2000:

        return jsonify({
            "success": False,
            "message": "Pulse must be between 1000 and 2000 microseconds."
        }), 400

    success, message = send_arduino_command(f"ALL {pulse}")

    return jsonify({
        "success": success,
        "pulse": pulse,
        "message": message
    }), (200 if success else 503)


@app.route("/api/motors/neutral", methods=["POST"])
def neutral_all_motors():

    success, message = send_arduino_command("ALL 1500")

    return jsonify({
        "success": success,
        "message": message,
        "pulse": 1500
    }), (200 if success else 503)


@app.route("/api/motor/neutral", methods=["POST"])
def neutral_one_motor():

    data = request.get_json(silent=True) or {}

    try:
        channel = int(data.get("channel"))

    except (TypeError, ValueError):

        return jsonify({
            "success": False,
            "message": "A valid channel is required."
        }), 400

    if channel < 0 or channel > 3:

        return jsonify({
            "success": False,
            "message": "Channel must be between 0 and 3."
        }), 400

    success, message = send_arduino_command(
        f"M {channel} 1500"
    )

    return jsonify({
        "success": success,
        "channel": channel,
        "pulse": 1500,
        "message": message
    }), (200 if success else 503)


# =====================================================
# SENSOR FUNCTIONS
# =====================================================

def safe_vector(vector):

    if vector is None:
        return None

    return [
        round(float(value), 3) if value is not None else None
        for value in vector
    ]


def read_sensor(label, address, sensor):

    try:

        return {
            "name": label,
            "address": f"0x{address:02X}",
            "temperature": sensor.temperature,
            "euler": safe_vector(sensor.euler),
            "quaternion": safe_vector(sensor.quaternion),
            "acceleration": safe_vector(sensor.acceleration),
            "linear_acceleration": safe_vector(sensor.linear_acceleration),
            "gravity": safe_vector(sensor.gravity),
            "gyro": safe_vector(sensor.gyro),
            "magnetic": safe_vector(sensor.magnetic),
            "calibration": list(sensor.calibration_status),
            "error": None
        }

    except Exception as error:

        return {
            "name": label,
            "address": f"0x{address:02X}",
            "error": str(error)
        }


# =====================================================
# ROBOT STABILITY CALCULATION
# =====================================================

def calculate_stability(readings):

    valid_tilts = []

    for sensor in readings:

        if sensor.get("error"):
            continue

        euler = sensor.get("euler")

        if not euler or len(euler) < 3:
            continue

        roll = euler[1]
        pitch = euler[2]

        if roll is not None:
            valid_tilts.append(abs(roll))

        if pitch is not None:
            valid_tilts.append(abs(pitch))

    if not valid_tilts:

        return {
            "status": "UNAVAILABLE",
            "tilt": None
        }

    maximum_tilt = round(max(valid_tilts), 2)

    if maximum_tilt <= STABLE_LIMIT:
        status = "STABLE"

    elif maximum_tilt <= WARNING_LIMIT:
        status = "WARNING"

    else:
        status = "UNSTABLE"

    return {
        "status": status,
        "tilt": maximum_tilt
    }


# =====================================================
# SENSOR WORKER
# =====================================================

def sensor_worker():

    i2c = board.I2C()
    logger = None

    try:

        sensor1 = adafruit_bno055.BNO055_I2C(
            i2c, address=0x28
        )

        sensor2 = adafruit_bno055.BNO055_I2C(
            i2c, address=0x29
        )

        sensors = [
            ("BNO055 #1", 0x28, sensor1),
            ("BNO055 #2", 0x29, sensor2)
        ]

        logger = BNO055CSVLogger()

        print("Dual BNO055 monitoring started.")

        while True:

            readings = []
            timestamp = logger.timestamp_utc()

            for label, address, sensor in sensors:

                reading = read_sensor(
                    label, address, sensor
                )

                readings.append(reading)

                try:

                    logger.write_sensor(
                        timestamp, label, address, sensor
                    )

                except Exception as error:

                    print(f"CSV logging error ({label}): {error}")

            stability = calculate_stability(readings)

            with data_lock:

                sensor_data["sensors"] = readings
                sensor_data["stability"] = stability

                sensor_data["updated"] = datetime.now(
                    timezone.utc
                ).isoformat(timespec="seconds")

                sensor_data["status"] = "Running"

            logger.flush()

            time.sleep(0.5)

    except Exception as error:

        with data_lock:

            sensor_data["status"] = f"Sensor error: {error}"

            sensor_data["stability"] = {
                "status": "UNAVAILABLE",
                "tilt": None
            }

        print(f"Sensor worker error: {error}")

    finally:

        if logger is not None:
            logger.close()

        i2c.deinit()


# =====================================================
# START APPLICATION
# =====================================================

if __name__ == "__main__":

    worker = threading.Thread(
        target=sensor_worker,
        daemon=True
    )

    worker.start()

    # Try Arduino connection without stopping sensor monitoring.
    connect_arduino()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )
