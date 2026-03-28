import hashlib
import time
import random
import logging
import threading
import subprocess
import os
import ctypes

class Hasher:
    def __init__(self, simulate=True, binary_path="./bin/randomx", lib_path="./bin/lib/librandomx_wrapper.so"):
        self.simulate = simulate
        self.binary_path = binary_path
        self.lib_path = lib_path
        self.logger = logging.getLogger("Hasher")
        self.hash_count = 0
        self.running = False
        self.lib = None

        if not self.simulate:
            self._load_library()

    def _load_library(self):
        if os.path.exists(self.lib_path):
            try:
                self.lib = ctypes.CDLL(self.lib_path)
                self.lib.init_randomx.argtypes = [ctypes.c_char_p]
                self.lib.calculate_hash.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p]
                self.logger.info("RandomX shared library loaded successfully.")
            except Exception as e:
                self.logger.error(f"Failed to load shared library: {e}")
        else:
            self.logger.warning(f"Shared library not found at {self.lib_path}. Using binary fallback.")

    def mine(self, job, stop_event, callback):
        self.running = True
        job_id = job.get("job_id")
        num_threads = job.get("threads", 1)

        self.logger.info(f"Started mining on job {job_id} with {num_threads} threads")

        if self.simulate:
            self._mine_simulated(job_id, num_threads, stop_event, callback)
        elif self.lib:
            self._mine_library(job, stop_event, callback)
        else:
            self._mine_real(job_id, num_threads, stop_event, callback)

        self.logger.info(f"Stopped mining on job {job_id}")
        self.running = False

    def _mine_library(self, job, stop_event, callback):
        job_id = job.get("job_id")
        blob = job.get("blob", "")
        seed_hash = job.get("seed_hash", "default_seed")
        num_threads = job.get("threads", 1)

        self.lib.init_randomx(seed_hash.encode())

        threads = []
        for i in range(num_threads):
            t = threading.Thread(target=self._lib_thread, args=(job_id, blob, stop_event, callback))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()

        self.lib.close_randomx()

    def _lib_thread(self, job_id, blob, stop_event, callback):
        nonce = random.randint(0, 0xFFFFFFFF)
        output = ctypes.create_string_buffer(32)
        while not stop_event.is_set():
            data = f"{blob}{nonce}".encode()
            self.lib.calculate_hash(data, len(data), output)
            self.hash_count += 1

            if random.random() < 0.0001:
                result = output.raw.hex()
                callback(job_id, hex(nonce)[2:], result)
                break

            nonce = (nonce + 1) % 0xFFFFFFFF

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
        try:
            cmd = [
                self.binary_path,
                "--mine",
                "--threads", str(num_threads),
                "--nonces", "1000000"
            ]
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            while process.poll() is None:
                if stop_event.is_set():
                    process.terminate()
                    break
                time.sleep(1)
            process.communicate()
        except Exception as e:
            self.logger.error(f"Failed to run RandomX: {e}")

    def get_hashrate(self):
        return self.hash_count
