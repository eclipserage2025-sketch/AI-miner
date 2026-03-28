import hashlib
import time
import random
import logging
import threading
import subprocess
import os

class Hasher:
    def __init__(self, simulate=True, binary_path="./bin/randomx"):
        self.simulate = simulate
        self.binary_path = binary_path
        self.logger = logging.getLogger("Hasher")
        self.hash_count = 0
        self.running = False

    def mine(self, job, stop_event, callback):
        self.running = True
        job_id = job.get("job_id")
        num_threads = job.get("threads", 1)

        self.logger.info(f"Started mining on job {job_id} with {num_threads} threads")

        if self.simulate:
            self._mine_simulated(job_id, num_threads, stop_event, callback)
        else:
            self._mine_real(job_id, num_threads, stop_event, callback)

        self.logger.info(f"Stopped mining on job {job_id}")
        self.running = False

    def _mine_simulated(self, job_id, num_threads, stop_event, callback):
        threads = []
        for i in range(num_threads):
            t = threading.Thread(target=self._sim_thread, args=(job_id, stop_event, callback))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()

    def _sim_thread(self, job_id, stop_event, callback):
        nonce = random.randint(0, 0xFFFFFFFF)
        while not stop_event.is_set():
            time.sleep(0.01)
            self.hash_count += 1
            if random.random() < 0.001:
                result = hashlib.sha256(str(nonce).encode()).hexdigest()
                callback(job_id, hex(nonce)[2:], result)
                break
            nonce = (nonce + 1) % 0xFFFFFFFF

    def _mine_real(self, job_id, num_threads, stop_event, callback):
        """
        Runs the precompiled RandomX benchmark binary.
        Note: The binary provided is a benchmark tool.
        In a full integration, we would use its library output.
        """
        try:
            # We run it as a subprocess to simulate mining load
            # and verify it works on the system.
            # Using --verify mode for lower memory usage in dev environment if needed,
            # but user asked for miner.
            cmd = [
                self.binary_path,
                "--mine",
                "--threads", str(num_threads),
                "--nonces", "1000000" # Run long enough
            ]
            self.logger.info(f"Executing: {' '.join(cmd)}")

            # Start process
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            # Monitor process while checking stop_event
            while process.poll() is None:
                if stop_event.is_set():
                    process.terminate()
                    break
                time.sleep(1)

            stdout, stderr = process.communicate()
            if stderr:
                self.logger.error(f"RandomX Error: {stderr}")
            if stdout:
                self.logger.debug(f"RandomX Output: {stdout}")
                # Parse stdout for "hashrate" if needed

        except Exception as e:
            self.logger.error(f"Failed to run RandomX: {e}")

    def get_hashrate(self):
        return self.hash_count
