
#!/usr/bin/env python3

"""Web dashboard for two BNO055 sensors on Raspberry Pi."""

import time
import threading
from datetime import datetime, timezone

import board
import adafruit_bno055
from flask import Flask, jsonify, render_template

from bno055_csv_logger import BNO055CSVLogger


app = Flask(__name__)

# Shared sensor readings
sensor_data = {
    "sensors": [],
    "updated": None,
    "status": "Starting"
}

data_lock = threading.Lock()


def safe_vector(vector):
    """Convert sensor tuples into JSON-compatible lists."""
    if vector is None:
        return None

    return [
        round(float(value), 3) if value is not None else None
        for value in vector
    ]


def read_sensor(label, address, sensor):
    """Read one BNO055 sensor safely."""

    try:
        calibration = sensor.calibration_status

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
            "calibration": list(calibration) if calibration else None,
            "error": None
        }

    except Exception as error:
        return {
            "name": label,
            "address": f"0x{address:02X}",
            "error": str(error)
        }


def sensor_worker():
    """Continuously read sensors in the background."""

    i2c = board.I2C()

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

    print("BNO055 web monitoring started.")

    try:
        while True:

            readings = []

            for label, address, sensor in sensors:
                readings.append(
                    read_sensor(label, address, sensor)
                )

                # Preserve existing CSV logging.
                try:
                    logger.write_sensor(
                        logger.timestamp_utc(),
                        label,
                        address,
                        sensor
                    )
                except Exception as error:
                    print(f"CSV logging error ({label}): {error}")

            with data_lock:
                sensor_data["sensors"] = readings
                sensor_data["updated"] = datetime.now(
                    timezone.utc
                ).isoformat(timespec="seconds")
                sensor_data["status"] = "Running"

            logger.flush()
            time.sleep(0.5)

    except Exception as error:
        with data_lock:
            sensor_data["status"] = f"Sensor error: {error}"

        print(f"Sensor worker stopped: {error}")

    finally:
        logger.close()
        i2c.deinit()


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/data")
def api_data():
    with data_lock:
        return jsonify(sensor_data)


if __name__ == "__main__":

    worker = threading.Thread(
        target=sensor_worker,
        daemon=True
    )

    worker.start()

    # Accessible from other devices on the network.
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )
