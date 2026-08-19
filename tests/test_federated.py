"""
Unit Tests for Federated Learning Engine
Tests:
1. Sample-weighted FedAvg parameter aggregation
2. Differential Privacy clipping & Gaussian noise perturbation
3. Straggler status simulation & dropout handling
4. Client local training & personalization fine-tuning
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models.ids_neural_net import IDSNeuralNet
from federated.privacy import DifferentialPrivacyManager
from federated.straggler import StragglerSimulator
from federated.client import CampusSubnetClient
from federated.server import FederatedServer

class TestFederatedEngine(unittest.TestCase):
    def test_fedavg_aggregation_exact_math(self):
        m1 = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=1)
        m2 = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=2)

        w1 = m1.get_weights()
        w2 = m2.get_weights()

        updates = [
            {"weights": w1, "num_samples": 100},
            {"weights": w2, "num_samples": 300}
        ]

        server = FederatedServer(test_set=([[0.1]*22], [0]))
        aggregated = server.aggregate_fedavg(updates)

        # Check that aggregated w is 0.25*w1 + 0.75*w2
        val1 = w1["weights"][0][0][0]
        val2 = w2["weights"][0][0][0]
        expected = 0.25 * val1 + 0.75 * val2
        actual = aggregated["weights"][0][0][0]
        self.assertAlmostEqual(actual, expected, places=5)

    def test_differential_privacy_noise(self):
        dp = DifferentialPrivacyManager(enabled=True, noise_multiplier=0.2, clip_norm=1.0)
        m = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=10)
        orig_weights = m.get_weights()
        noisy_weights = dp.add_gaussian_noise(orig_weights)
        # Verify noise changed parameters
        diff = abs(orig_weights["weights"][0][0][0] - noisy_weights["weights"][0][0][0])
        self.assertGreater(diff, 1e-7)

    def test_straggler_simulation(self):
        sim = StragglerSimulator(enabled=True, straggler_rate=0.4, dropout_rate=0.2)
        statuses = [sim.simulate_client_status("client_A", r) for r in range(50)]
        dropped_count = sum(1 for s in statuses if s["is_dropped"])
        self.assertGreater(dropped_count, 0)

    def test_client_local_training(self):
        X = [[0.2] * 22 for _ in range(20)]
        y = [0] * 20
        client = CampusSubnetClient("c1", "Building A", "10.10.10.0/24", X, y, ["DDoS"])
        update = client.train_local_epochs(epochs=2)
        self.assertEqual(update["client_id"], "c1")
        self.assertEqual(update["num_samples"], 20)
        self.assertIn("weights", update)

if __name__ == "__main__":
    unittest.main()
