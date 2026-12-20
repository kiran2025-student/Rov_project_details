
<!DOCTYPE html>
<html lang="en">

<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ROV Control & Health Dashboard</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 20px;
    background: #101827;
    color: #f1f5f9;
    font-family: Arial, sans-serif;
}

.container {
    max-width: 1200px;
    margin: auto;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 25px;
}

h1 {
    font-size: 25px;
    margin: 0;
}

h2 {
    font-size: 20px;
    margin-top: 30px;
}

h3 {
    font-size: 16px;
}

.card {
    background: #1e293b;
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 15px;
    border: 1px solid #334155;
}

.grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 15px;
}

.value {
    font-size: 25px;
    font-weight: bold;
    margin: 10px 0;
}

.muted {
    color: #94a3b8;
    font-size: 13px;
}

.status {
    padding: 7px 12px;
    border-radius: 20px;
    font-size: 12px;
    background: #334155;
}

.good {
    color: #4ade80;
}

.warning {
    color: #facc15;
}

.bad {
    color: #f87171;
}

.bar {
    height: 9px;
    background: #334155;
    border-radius: 10px;
    overflow: hidden;
    margin-top: 12px;
}

.bar-fill {
    height: 100%;
    width: 0%;
    background: #38bdf8;
    transition: width 0.3s;
}

button {
    background: #2563eb;
    border: none;
    padding: 11px 15px;
    color: white;
    border-radius: 7px;
    cursor: pointer;
    font-weight: bold;
}

button:hover {
    opacity: 0.85;
}

.neutral {
    background: #d97706;
}

.stop {
    background: #dc2626;
}

input[type="range"] {
    width: 100%;
    margin: 15px 0;
    accent-color: #38bdf8;
}

input[type="number"] {
    width: 100%;
    padding: 10px;
    background: #0f172a;
    border: 1px solid #475569;
    color: white;
    border-radius: 6px;
    margin-bottom: 10px;
}

.motor-value {
    font-size: 24px;
    color: #38bdf8;
    font-weight: bold;
}

.button-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.sensor-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 8px;
}

.sensor-data {
    background: #0f172a;
    padding: 10px;
    border-radius: 7px;
    font-size: 13px;
    overflow-wrap: anywhere;
}

footer {
    text-align: center;
    color: #64748b;
    margin-top: 30px;
    font-size: 12px;
}

@media(max-width:600px) {
    body {
        padding: 12px;
    }

    h1 {
        font-size: 21px;
    }

    .card {
        padding: 14px;
    }
}
</style>
</head>

<body>

<div class="container">

<header>
    <div>
        <h1>ROV Control Dashboard</h1>
        <p class="muted">Raspberry Pi | BNO055 | Arduino | PCA9685</p>
    </div>

    <span class="status" id="serverStatus">Connecting...</span>
</header>


<!-- ================================= -->
<!-- RASPBERRY PI HEALTH -->
<!-- ================================= -->

<h2>Raspberry Pi System Health</h2>

<div class="grid">

    <div class="card">
        <div class="muted">CPU Usage</div>
        <div class="value" id="cpuUsage">--%</div>
        <div class="bar">
            <div class="bar-fill" id="cpuBar"></div>
        </div>
    </div>

    <div class="card">
        <div class="muted">CPU Temperature</div>
        <div class="value" id="cpuTemp">-- °C</div>
        <div class="muted">Processor temperature</div>
    </div>

    <div class="card">
        <div class="muted">RAM Usage</div>
        <div class="value" id="ramUsage">--%</div>
        <div class="muted" id="ramDetails">-- / -- MB</div>
        <div class="bar">
            <div class="bar-fill" id="ramBar"></div>
        </div>
    </div>

    <div class="card">
        <div class="muted">Storage Usage</div>
        <div class="value" id="diskUsage">--%</div>
        <div class="muted" id="diskDetails">-- / -- GB</div>
        <div class="bar">
            <div class="bar-fill" id="diskBar"></div>
        </div>
    </div>

</div>

<div class="card">
    <h3>System Information</h3>

    <div class="sensor-row">
        <div class="sensor-data">
            <div class="muted">Hostname</div>
            <p id="hostname">--</p>
        </div>

        <div class="sensor-data">
            <div class="muted">IP Addresses</div>
            <p id="ipAddresses">--</p>
        </div>

        <div class="sensor-data">
            <div class="muted">System Uptime</div>
            <p id="uptime">--</p>
        </div>
    </div>

    <p class="muted" id="healthUpdated">Waiting for health data...</p>
</div>


<!-- ================================= -->
<!-- MOTOR CONTROL -->
<!-- ================================= -->

<h2>Motor Control</h2>

<div class="card">
    <div class="button-row">
        <span class="status" id="arduinoStatus">Arduino checking...</span>
        <button class="neutral" onclick="neutralAllMotors()">
            ALL MOTORS NEUTRAL
        </button>
    </div>

    <p class="muted">
        PWM range: 1000–2000 µs. 1500 µs is the configured neutral command.
        This is not a hardware power cutoff.
    </p>

    <p class="muted" id="motorMessage">No motor command sent yet.</p>
</div>

<div class="grid" id="motorGrid"></div>


<!-- ================================= -->
<!-- ROBOT STABILITY -->
<!-- ================================= -->

<h2>Robot Stability</h2>

<div class="card">
    <div class="value" id="stabilityStatus">WAITING</div>
    <div class="muted">Maximum absolute roll/pitch tilt</div>
    <div class="value" id="stabilityTilt">-- °</div>
</div>


<!-- ================================= -->
<!-- BNO055 SENSORS -->
<!-- ================================= -->

<h2>BNO055 Sensor Monitoring</h2>

<div id="sensorGrid" class="grid">
    <div class="card">Waiting for sensor data...</div>
</div>

<footer>
    ROV Monitoring System | Raspberry Pi Web Dashboard
</footer>

</div>


<script>

// ======================================
// MOTOR CONTROLS
// ======================================

const motorGrid = document.getElementById("motorGrid");

for (let i = 0; i < 4; i++) {

    const card = document.createElement("div");

    card.className = "card";

    card.innerHTML = `
        <h3>Motor ${i + 1}</h3>

        <div class="motor-value" id="motorValue${i}">
            1500 µs
        </div>

        <input
            type="range"
            id="motorSlider${i}"
            min="1000"
            max="2000"
            value="1500"
            step="1"
        >

        <input
            type="number"
            id="motorInput${i}"
            min="1000"
            max="2000"
            value="1500"
        >

        <div class="button-row">
            <button onclick="applyMotor(${i})">
                APPLY
            </button>

            <button class="neutral" onclick="neutralMotor(${i})">
                NEUTRAL
            </button>
        </div>
    `;

    motorGrid.appendChild(card);

    const slider = document.getElementById(`motorSlider${i}`);
    const input = document.getElementById(`motorInput${i}`);
    const display = document.getElementById(`motorValue${i}`);

    slider.addEventListener("input", () => {
        input.value = slider.value;
        display.textContent = slider.value + " µs";
    });

    input.addEventListener("input", () => {
        const value = Number(input.value);

        if (Number.isInteger(value) && value >= 1000 && value <= 2000) {
            slider.value = value;
            display.textContent = value + " µs";
        }
    });
}


async function applyMotor(channel) {

    const pulse = Number(
        document.getElementById(`motorInput${channel}`).value
    );

    if (!Number.isInteger(pulse) || pulse < 1000 || pulse > 2000) {
        document.getElementById("motorMessage").textContent =
            "Invalid PWM value.";
        return;
    }

    try {

        const response = await fetch("/api/motor", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                channel: channel,
                pulse: pulse
            })
        });

        const result = await response.json();

        document.getElementById("motorMessage").textContent =
            result.success
                ? `Motor ${channel + 1}: ${pulse} µs command sent.`
                : `Motor error: ${result.message}`;

    } catch (error) {

        document.getElementById("motorMessage").textContent =
            "Motor connection error: " + error.message;
    }
}


async function neutralMotor(channel) {

    if (!confirm(`Set Motor ${channel + 1} to neutral?`)) return;

    try {

        const response = await fetch("/api/motor/neutral", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ channel: channel })
        });

        const result = await response.json();

        if (result.success) {

            document.getElementById(`motorSlider${channel}`).value = 1500;
            document.getElementById(`motorInput${channel}`).value = 1500;
            document.getElementById(`motorValue${channel}`).textContent = "1500 µs";

        }

        document.getElementById("motorMessage").textContent =
            result.success
                ? `Motor ${channel + 1}: neutral command sent.`
                : result.message;

    } catch (error) {

        document.getElementById("motorMessage").textContent =
            "Motor connection error: " + error.message;
    }
}


async function neutralAllMotors() {

    if (!confirm("Send neutral command to all four motors?")) return;

    try {

        const response = await fetch("/api/motors/neutral", {
            method: "POST"
        });

        const result = await response.json();

        if (result.success) {

            for (let i = 0; i < 4; i++) {

                document.getElementById(`motorSlider${i}`).value = 1500;
                document.getElementById(`motorInput${i}`).value = 1500;
                document.getElementById(`motorValue${i}`).textContent = "1500 µs";
            }
        }

        document.getElementById("motorMessage").textContent =
            result.success
                ? "All motors: neutral command sent."
                : result.message;

    } catch (error) {

        document.getElementById("motorMessage").textContent =
            "Motor connection error: " + error.message;
    }
}


// ======================================
// ARDUINO STATUS
// ======================================

async function updateArduinoStatus() {

    try {

        const response = await fetch("/api/motors");
        const data = await response.json();

        const element = document.getElementById("arduinoStatus");

        element.textContent = data.connected
            ? "Serial port open: " + data.port
            : "Arduino disconnected";

        element.className = data.connected
            ? "status good"
            : "status bad";

    } catch {

        document.getElementById("arduinoStatus").textContent =
            "Connection unavailable";
    }
}


// ======================================
// RASPBERRY PI HEALTH
// ======================================

function setBar(id, value) {

    const bar = document.getElementById(id);

    const percentage = Math.max(0, Math.min(100, Number(value) || 0));

    bar.style.width = percentage + "%";
}


function formatUptime(seconds) {

    seconds = Math.max(0, Math.floor(seconds));

    const days = Math.floor(seconds / 86400);
    const hours = Math.floor((seconds % 86400) / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);

    return `${days}d ${hours}h ${minutes}m`;
}


async function updatePiHealth() {

    try {

        const response = await fetch("/api/pi-health", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Health API returned " + response.status);
        }

        const data = await response.json();

        document.getElementById("cpuUsage").textContent =
            Number(data.cpu_usage).toFixed(1) + "%";

        setBar("cpuBar", data.cpu_usage);

        document.getElementById("cpuTemp").textContent =
            data.cpu_temperature == null
                ? "Unavailable"
                : Number(data.cpu_temperature).toFixed(1) + " °C";

        document.getElementById("ramUsage").textContent =
            Number(data.ram_usage).toFixed(1) + "%";

        document.getElementById("ramDetails").textContent =
            `${data.ram_used_mb} / ${data.ram_total_mb} MB`;

        setBar("ramBar", data.ram_usage);

        document.getElementById("diskUsage").textContent =
            Number(data.disk_usage).toFixed(1) + "%";

        document.getElementById("diskDetails").textContent =
            `${data.disk_used_gb} / ${data.disk_total_gb} GB`;

        setBar("diskBar", data.disk_usage);

        document.getElementById("hostname").textContent =
            data.hostname || "--";

        document.getElementById("ipAddresses").textContent =
            Array.isArray(data.ip_addresses)
                ? data.ip_addresses.join(", ")
                : "--";

        document.getElementById("uptime").textContent =
            formatUptime(data.uptime_seconds);

        document.getElementById("healthUpdated").textContent =
            "Last updated: " + new Date().toLocaleTimeString();

    } catch (error) {

        document.getElementById("healthUpdated").textContent =
            "Health data unavailable: " + error.message;
    }
}


// ======================================
// SENSOR DATA
// ======================================

function displayVector(value) {

    if (!value) return "--";

    return value.map(v =>
        v === null ? "--" : Number(v).toFixed(2)
    ).join(", ");
}


function sensorCard(sensor) {

    if (sensor.error) {

        return `
            <div class="card">
                <h3>${sensor.name}</h3>
                <span class="status bad">Sensor error</span>
                <p class="muted">${sensor.error}</p>
            </div>
        `;
    }

    return `
        <div class="card">

            <h3>${sensor.name}</h3>

            <p class="muted">I2C Address: ${sensor.address}</p>

            <div class="sensor-row">

                <div class="sensor-data">
                    Temperature
                    <p>${sensor.temperature ?? "--"} °C</p>
                </div>

                <div class="sensor-data">
                    Euler
                    <p>${displayVector(sensor.euler)}</p>
                </div>

                <div class="sensor-data">
                    Quaternion
                    <p>${displayVector(sensor.quaternion)}</p>
                </div>

                <div class="sensor-data">
                    Acceleration
                    <p>${displayVector(sensor.acceleration)}</p>
                </div>

                <div class="sensor-data">
                    Linear Acceleration
                    <p>${displayVector(sensor.linear_acceleration)}</p>
                </div>

                <div class="sensor-data">
                    Gravity
                    <p>${displayVector(sensor.gravity)}</p>
                </div>

                <div class="sensor-data">
                    Gyroscope
                    <p>${displayVector(sensor.gyro)}</p>
                </div>

                <div class="sensor-data">
                    Magnetic
                    <p>${displayVector(sensor.magnetic)}</p>
                </div>

                <div class="sensor-data">
                    Calibration
                    <p>${sensor.calibration ?? "--"}</p>
                </div>

            </div>

        </div>
    `;
}


async function updateSensors() {

    try {

        const response = await fetch("/api/data", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Sensor API returned " + response.status);
        }

        const data = await response.json();

        document.getElementById("serverStatus").textContent =
            data.status;

        document.getElementById("serverStatus").className =
            data.status === "Running"
                ? "status good"
                : "status warning";

        document.getElementById("sensorGrid").innerHTML =
            data.sensors.map(sensorCard).join("");

        const stability = data.stability || {};

        const statusElement =
            document.getElementById("stabilityStatus");

        statusElement.textContent =
            stability.status || "WAITING";

        statusElement.className =
            "value " +
            (stability.status === "STABLE"
                ? "good"
                : stability.status === "WARNING"
                    ? "warning"
                    : stability.status === "UNSTABLE"
                        ? "bad"
                        : "");

        document.getElementById("stabilityTilt").textContent =
            stability.tilt == null
                ? "-- °"
                : stability.tilt + " °";

    } catch (error) {

        document.getElementById("serverStatus").textContent =
            "Server unavailable";

        document.getElementById("serverStatus").className =
            "status bad";
    }
}


// ======================================
// AUTOMATIC REFRESH
// ======================================

async function updateDashboard() {

    await Promise.all([
        updatePiHealth(),
        updateSensors(),
        updateArduinoStatus()
    ]);
}

updateDashboard();

setInterval(updateDashboard, 2000);
setInterval(updateArduinoStatus, 5000);

</script>

</body>
</html>
