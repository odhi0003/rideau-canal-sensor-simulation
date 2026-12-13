"""
sensor_simulator.py
--------------------
Simulates three IoT sensors placed along the Rideau Canal Skateway.

Every 10 seconds this script sends one reading from each location to Azure IoT Hub
(or just prints it to the terminal if LOCAL_MODE is turned on).

HOW TO RUN (local test — no Azure account needed):
  1. pip install -r requirements.txt
  2. Set LOCAL_MODE = True  (line below)
  3. python sensor_simulator.py
  4. Press Ctrl+C to stop

HOW TO RUN (real Azure mode):
  1. pip install -r requirements.txt
  2. Set LOCAL_MODE = False  (line below)
  3. Copy .env.example to .env and fill in your IoT Hub connection strings
  4. python sensor_simulator.py
  5. Press Ctrl+C to stop
"""

import json                              # turns a Python dict into a JSON string
import random                            # picks random numbers for fake readings
import time                              # lets us pause between sends
import os                                # reads values from environment variables
from datetime import datetime, timezone  # for getting the current UTC time

from dotenv import load_dotenv           # reads our .env file


# ------------------------------------------------------------------
# ★ LOCAL MODE SWITCH
#
#   True  → just print readings to the terminal, no Azure needed
#   False → connect to Azure IoT Hub and send readings for real
# ------------------------------------------------------------------
LOCAL_MODE = False


# ------------------------------------------------------------------
# Load secrets from the .env file.
# In LOCAL_MODE this file is not needed, but load_dotenv() is safe
# to call even if the file does not exist — it simply does nothing.
# ------------------------------------------------------------------
load_dotenv()


# ------------------------------------------------------------------
# Azure IoT SDK — only imported when we actually need it.
# Keeping it inside the if-block means LOCAL_MODE works even if
# the azure-iot-device package is not installed yet.
# ------------------------------------------------------------------
if not LOCAL_MODE:
    from azure.iot.device import IoTHubDeviceClient, Message


# ------------------------------------------------------------------
# The three sensor locations.
# Each entry has a human-readable name and the environment variable
# that holds its Azure connection string.
# ------------------------------------------------------------------
SENSORS = [
    {
        "name": "Dow's Lake",
        "connection_string": os.getenv("IOT_HUB_CONNECTION_STRING_DOWS_LAKE"),
    },
    {
        "name": "Fifth Avenue",
        "connection_string": os.getenv("IOT_HUB_CONNECTION_STRING_FIFTH_AVENUE"),
    },
    {
        "name": "NAC",
        "connection_string": os.getenv("IOT_HUB_CONNECTION_STRING_NAC"),
    },
]

# How long to wait (in seconds) before sending the next round of readings
SEND_INTERVAL_SECONDS = 10


# ------------------------------------------------------------------
# Helper — build one sensor reading
# ------------------------------------------------------------------
def generate_reading(location_name):
    """
    Creates and returns a fake sensor reading as a Python dictionary.

    random.uniform(a, b) picks a random decimal number between a and b.
    round(..., 1) keeps just one decimal place so it looks like a real sensor.
    """

    reading = {
        "location":          location_name,

        # Ice thickness: 20 cm is thin (might be unsafe), 45 cm is very thick (safe)
        "iceThicknessCm":    round(random.uniform(20.0, 45.0), 1),

        # Surface temperature: negative means frozen, close to 0 means melting
        "surfaceTemperatureC": round(random.uniform(-15.0, 2.0), 1),

        # Snow on top of the ice: 0 = clear surface, 15 = heavy snow
        "snowAccumulationCm": round(random.uniform(0.0, 15.0), 1),

        # Air temperature around the sensor
        "externalTemperatureC": round(random.uniform(-20.0, 5.0), 1),

        # Current time in UTC — example: "2025-01-15T14:30:00Z"
        "timestamp":         datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    return reading


# ------------------------------------------------------------------
# Helper (Azure mode only) — connect one sensor to IoT Hub
# ------------------------------------------------------------------
def connect_sensor(sensor):
    """
    Creates an IoT Hub client for the given sensor and connects it.
    Returns the connected client, or None if the connection string is missing.
    """

    name = sensor["name"]
    conn = sensor["connection_string"]

    # Check that the connection string was actually loaded from .env
    if not conn:
        print(f"  ERROR [{name}]: connection string not found.")
        print(f"  Make sure your .env file has the right variable for this location.")
        return None

    print(f"  Connecting [{name}] to Azure IoT Hub...")

    # This one line creates the MQTT connection to Azure IoT Hub
    client = IoTHubDeviceClient.create_from_connection_string(conn)
    client.connect()

    print(f"  Connected  [{name}] ✓")
    return client


# ------------------------------------------------------------------
# Helper (Azure mode only) — send one reading through a connected client
# ------------------------------------------------------------------
def send_reading(client, location_name):
    """
    Generates one reading, converts it to JSON, and sends it to IoT Hub.
    Also prints the sent data so we can watch it in the terminal.
    """

    reading      = generate_reading(location_name)
    reading_json = json.dumps(reading)

    # Wrap the JSON string in an Azure IoT Message object
    message = Message(reading_json)
    message.content_type     = "application/json"
    message.content_encoding = "utf-8"

    client.send_message(message)
    print(f"  Sent [{location_name}]: {reading_json}")


# ==================================================================
# MAIN SCRIPT
# ==================================================================
print("=" * 60)
print("  Rideau Canal Skateway — IoT Sensor Simulator")
print(f"  Mode: {'LOCAL (print only)' if LOCAL_MODE else 'AZURE (sending to IoT Hub)'}")
print("=" * 60)
print()

# ------------------------------------------------------------------
# LOCAL MODE — no Azure connection, just print readings to terminal
# ------------------------------------------------------------------
if LOCAL_MODE:
    print("Running in LOCAL MODE.")
    print("Readings will be printed here every 10 seconds.")
    print("No Azure credentials required.")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            print("--- New round of readings ---")

            for sensor in SENSORS:
                reading      = generate_reading(sensor["name"])
                reading_json = json.dumps(reading, indent=2)
                print(f"[{sensor['name']}]\n{reading_json}\n")

            print(f"Waiting {SEND_INTERVAL_SECONDS} seconds...\n")
            time.sleep(SEND_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nStopped. Goodbye!")

# ------------------------------------------------------------------
# AZURE MODE — connect to IoT Hub and send readings for real
# ------------------------------------------------------------------
else:
    print("Running in AZURE MODE.")
    print("Connecting to Azure IoT Hub...\n")

    # Step 1: Connect all three sensors before the loop starts
    clients = []

    for sensor in SENSORS:
        client = connect_sensor(sensor)
        clients.append({
            "name":   sensor["name"],
            "client": client,
        })

    print()
    print(f"All sensors ready. Sending data every {SEND_INTERVAL_SECONDS} seconds.")
    print("Press Ctrl+C to stop.\n")

    # Step 2: Loop forever — send one reading from each location, then wait
    try:
        while True:
            print("--- Sending new round of readings ---")

            for item in clients:
                name   = item["name"]
                client = item["client"]

                # Skip this sensor if it failed to connect
                if client is None:
                    print(f"  Skipping [{name}] — not connected.")
                    continue

                send_reading(client, name)

            print(f"  Waiting {SEND_INTERVAL_SECONDS} seconds...\n")
            time.sleep(SEND_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        # The user pressed Ctrl+C — disconnect cleanly from IoT Hub
        print("\nStopping simulator...")

        for item in clients:
            if item["client"] is not None:
                item["client"].disconnect()
                print(f"  Disconnected [{item['name']}]")

        print("\nAll sensors stopped. Goodbye!")
