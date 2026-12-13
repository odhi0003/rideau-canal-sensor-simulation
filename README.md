# Rideau Canal Skateway: Sensor Simulation

## 1. Overview

This project simulates three IoT sensors that monitor environmental conditions at three Rideau Canal Skateway locations.

- Dow's Lake (dows-lake)
- Fifth Avenue (fifth-avenue)
- National Arts Centre (nac)

Each sensor generates ice and weather readings every 10 seconds and sends them to Azure IoT Hub.

**Technologies:** Python, Azure IoT Device SDK, MQTT, python-dotenv.

## 2. Prerequisites

- Python 3.8+
- pip and Git
- Azure account
- Azure IoT Hub with three registered devices

## 3. Installation

Clone the repository:

```bash

git clone https://github.com/YOUR_USERNAME/rideau-canal-sensor-simulation.git
cd rideau-canal-sensor-simulation
```

Create and activate a virtual environment:

```bash

python -m venv venv
```

Windows:

```bash

venv\Scripts\activate
```

Mac/Linux:

```bash

source venv/bin/activate
```

Install dependencies:

```bash

pip install -r requirements.txt
```

## 4. Configuration

Create a .env file and copy from .env.example:

```bash

cp .env.example .env
```

Add the three Azure IoT Hub device connection strings:

IOT_HUB_CONNECTION_STRING_DOWS_LAKE=YOUR_CONNECTION_STRING
IOT_HUB_CONNECTION_STRING_FIFTH_AVENUE=YOUR_CONNECTION_STRING
IOT_HUB_CONNECTION_STRING_NAC=YOUR_CONNECTION_STRING

Run the Simulator

```bash

python sensor_simulator.py
```

## 7. Code Structure

rideau-canal-sensor-simulation/
├── sensor_simulator.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── config/
    └── sensor_config.json

## 8. Sensor Data Format

Example JSON message:

json

{
  "location": "Dow's Lake",
  "ice_thickness_cm": 32.4,
  "surface_temp_c": -5.1,
  "snow_accum_cm": 3.2,
  "external_temp_c": -8.7,
  "timestamp": "2025-01-15T14:30:00Z"
}