# AI Monero Miner

A brand new, modular Monero (XMR) miner written in Python with an AI-driven thread optimization system.

## Features

- **Stratum V2 Protocol**: Robust implementation of JSON-RPC over TCP for seamless pool communication.
- **AI Thread Controller**: Dynamically adjusts mining intensity (thread count) based on real-time CPU utilization to optimize efficiency without overheating or slowing down the host.
- **Modular Design**: Separate components for protocol handling, hashing logic, and system monitoring.
- **Simulation Mode**: Test the miner logic and AI scaling without needing a pool or official RandomX binaries.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Configuration
Edit `config.yaml` with your pool details and target CPU utilization.

### Running the Miner
```bash
export PYTHONPATH=$PYTHONPATH:.
python3 miner/main.py
```

### Running in Simulation Mode
```bash
python3 miner/main.py --simulate
```

## Project Structure

- `miner/stratum.py`: Stratum protocol client.
- `miner/hasher.py`: Hashing interface (currently supports simulation).
- `miner/ai_controller.py`: Resource-aware AI scaling logic.
- `miner/main.py`: Application entry point.

## Testing

```bash
python3 -m unittest discover tests
```

## Disclaimer
This project is for educational purposes. Ensure you have permission to mine on any hardware you use.
