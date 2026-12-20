
#!/usr/bin/env python3

import time
import threading
from datetime import datetime, timezone

import board
import adafruit_bno055

from flask import Flask, jsonify, send_file
from bno055_csv_logger import BNO055CSVLogger

app = Flask(__name__)

# Stability thresholds in degrees
STABLE_LIMIT = 10
WARNING_LIMIT = 20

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

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )
