import socket
import json
import logging
import threading
import time

class StratumClient:
    def __init__(self, host, port, address, password="x"):
        self.host = host
        self.port = port
        self.address = address
        self.password = password
        self.sock = None
        self.rpc_id = 1
        self.running = False
        self.logger = logging.getLogger("StratumClient")

    def connect(self):
        try:
            self.sock = socket.create_connection((self.host, self.port))
            self.running = True
            self.logger.info(f"Connected to {self.host}:{self.port}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect: {e}")
            return False

    def send_rpc(self, method, params):
        request = {
            "id": self.rpc_id,
            "jsonrpc": "2.0",
            "method": method,
            "params": params
        }
        self.rpc_id += 1
        if not self.sock:
            self.logger.debug(f"Simulation/Offline: skipped sending RPC {method}")
            return request["id"]
        try:
            self.sock.sendall((json.dumps(request) + "\n").encode())
            return request["id"]
        except Exception as e:
            self.logger.error(f"Error sending RPC: {e}")
            self.running = False
            return None

    def login(self):
        params = {
            "login": self.address,
            "pass": self.password,
            "agent": "AI-Miner/1.0"
        }
        return self.send_rpc("login", params)

    def submit(self, job_id, nonce, result):
        params = {
            "id": self.address,
            "job_id": job_id,
            "nonce": nonce,
            "result": result
        }
        self.logger.info(f"Submitting share for job {job_id}: nonce={nonce}")
        return self.send_rpc("submit", params)

    def listen(self, job_callback):
        buffer = ""
        while self.running:
            try:
                data = self.sock.recv(4096).decode()
                if not data:
                    break
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if line.strip():
                        try:
                            response = json.loads(line)
                            self.logger.debug(f"Received: {response}")
                            if "method" in response and response["method"] == "job":
                                job_callback(response["params"])
                            elif "result" in response and response.get("id") == 1:
                                if response["result"] and "job" in response["result"]:
                                    job_callback(response["result"]["job"])
                        except json.JSONDecodeError:
                            continue
            except Exception as e:
                self.logger.error(f"Listen error: {e}")
                break
        self.running = False

    def close(self):
        self.running = False
        if self.sock:
            self.sock.close()
