import unittest
from miner.ai_controller import AIController
from miner.stratum import StratumClient
import psutil

class TestAIController(unittest.TestCase):
    def test_initialization(self):
        ai = AIController(target_cpu_utilization=70.0)
        self.assertEqual(ai.target_cpu_utilization, 70.0)
        self.assertEqual(ai.current_threads, 1)

    def test_get_system_stats(self):
        ai = AIController()
        stats = ai.get_system_stats()
        self.assertIn("cpu_percent", stats)
        self.assertIn("memory_percent", stats)
        self.assertIn("threads", stats)

class TestStratumClient(unittest.TestCase):
    def test_init(self):
        client = StratumClient("localhost", 3333, "address")
        self.assertEqual(client.host, "localhost")
        self.assertEqual(client.port, 3333)
        self.assertEqual(client.address, "address")

if __name__ == '__main__':
    unittest.main()
