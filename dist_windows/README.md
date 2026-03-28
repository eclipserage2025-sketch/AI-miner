# AI Monero Miner

A brand new, modular Monero (XMR) miner written in Python with an AI-driven thread optimization system and integrated RandomX support.

## Features

- **Stratum V2 Protocol**: Robust implementation of JSON-RPC over TCP for seamless pool communication.
- **RandomX Integration**: Utilizes the official precompiled RandomX binary for high-performance hashing.
- **AI Thread Controller**: Dynamically adjusts mining intensity (thread count) based on real-time CPU utilization to optimize efficiency without overheating or slowing down the host.
- **Modular Design**: Separate components for protocol handling, hashing logic, and system monitoring.
- **Simulation Mode**: Test the miner logic and AI scaling without needing a pool or official RandomX binaries.

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. The miner comes with the RandomX binary pre-integrated in the `bin/` directory.

## Usage

### Configuration
Edit `config.yaml` with your pool details, target CPU utilization, and the path to the RandomX binary.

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

- `bin/randomx`: Precompiled official RandomX binary.
- `miner/stratum.py`: Stratum protocol client.
- `miner/hasher.py`: Hashing interface that manages the RandomX process.
- `miner/ai_controller.py`: Resource-aware AI scaling logic.
- `miner/main.py`: Application entry point.

## Testing

```bash
python3 -m unittest discover tests
```

## Disclaimer
This project is for educational purposes. Ensure you have permission to mine on any hardware you use.
