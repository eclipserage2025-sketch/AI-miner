import psutil
import logging
import time

class AIController:
    def __init__(self, target_cpu_utilization=80.0):
        self.target_cpu_utilization = target_cpu_utilization
        self.logger = logging.getLogger("AIController")
        self.current_threads = 1
        self.max_threads = psutil.cpu_count() or 1

    def optimize(self):
        """
        Dynamically adjusts the number of mining threads based on CPU utilization.
        """
        cpu_percent = psutil.cpu_percent(interval=1)
        self.logger.info(f"Current CPU Utilization: {cpu_percent}%")

        if cpu_percent < self.target_cpu_utilization - 5:
            if self.current_threads < self.max_threads:
                self.current_threads += 1
                self.logger.info(f"AI: Increasing threads to {self.current_threads}")
        elif cpu_percent > self.target_cpu_utilization + 5:
            if self.current_threads > 1:
                self.current_threads -= 1
                self.logger.info(f"AI: Decreasing threads to {self.current_threads}")

        return self.current_threads

    def get_system_stats(self):
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "threads": self.current_threads
        }
