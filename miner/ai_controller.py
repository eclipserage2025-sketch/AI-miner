import psutil
import logging
import time

class AIController:
    def __init__(self, target_cpu_utilization=80.0):
        self.target_cpu_utilization = target_cpu_utilization
        self.logger = logging.getLogger("AIController")
        self.current_threads = 1
        self.max_threads = psutil.cpu_count() or 1
        self.last_adjustment = 0

    def optimize(self):
        """
        Dynamically adjusts the number of mining threads based on CPU utilization.
        Allows for more frequent checks but implements a cooldown for adjustments.
        """
        now = time.time()
        cpu_percent = psutil.cpu_percent(interval=0.5)
        self.logger.info(f"Current CPU Utilization: {cpu_percent}%")

        if now - self.last_adjustment > 5: # 5 second cooldown
            if cpu_percent < self.target_cpu_utilization - 5:
                if self.current_threads < self.max_threads:
                    self.current_threads += 1
                    self.logger.info(f"AI: Increasing threads to {self.current_threads}")
                    self.last_adjustment = now
            elif cpu_percent > self.target_cpu_utilization + 5:
                if self.current_threads > 1:
                    self.current_threads -= 1
                    self.logger.info(f"AI: Decreasing threads to {self.current_threads}")
                    self.last_adjustment = now

        return self.current_threads

    def get_system_stats(self):
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "threads": self.current_threads
        }
