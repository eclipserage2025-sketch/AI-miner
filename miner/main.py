import yaml
import logging
import threading
import time
import argparse
import sys
import os
from miner.stratum import StratumClient
from miner.hasher import Hasher
from miner.ai_controller import AIController

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def main():
    parser = argparse.ArgumentParser(description="AI Monero Miner")
    parser.add_argument("--config", default="config.yaml", help="Path to config file")
    parser.add_argument("--simulate", action="store_true", help="Run in simulation mode")
    args = parser.parse_args()

    setup_logging()
    logger = logging.getLogger("Main")

    try:
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        sys.exit(1)

    binary_path = config.get('miner', {}).get('binary_path', './bin/randomx')

    client = StratumClient(
        config['pool']['host'],
        config['pool']['port'],
        config['pool']['address'],
        config['pool']['password']
    )

    hasher = Hasher(simulate=args.simulate, binary_path=binary_path)
    ai = AIController(target_cpu_utilization=config['ai'].get('target_cpu', 80.0))

    stop_event = threading.Event()
    current_job = None
    mining_thread = None

    def on_new_job(job):
        nonlocal current_job, mining_thread
        logger.info(f"New job received: {job.get('job_id')}")
        current_job = job
        stop_event.set()
        if mining_thread:
            mining_thread.join()
        stop_event.clear()

        job['threads'] = ai.optimize()

        mining_thread = threading.Thread(
            target=hasher.mine,
            args=(job, stop_event, client.submit)
        )
        mining_thread.start()

    if not args.simulate:
        if not os.path.exists(binary_path):
            logger.error(f"RandomX binary not found at {binary_path}")
            sys.exit(1)

        if client.connect():
            client.login()
            threading.Thread(target=client.listen, args=(on_new_job,)).start()
    else:
        logger.info("Running in SIMULATION mode")
        on_new_job({"job_id": "sim-1", "blob": "fakeblob", "target": "faketarget"})

    try:
        while True:
            time.sleep(10)
            stats = ai.get_system_stats()
            logger.info(f"Stats: {stats}")
            if current_job:
                new_threads = ai.optimize()
                if new_threads != current_job.get('threads'):
                    logger.info("AI detected need for thread adjustment")
                    on_new_job(current_job)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        stop_event.set()
        if mining_thread:
            mining_thread.join()
        client.close()

if __name__ == "__main__":
    main()
