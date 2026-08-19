"""
Unit Tests for IDS Neural Network Model
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from models.ids_neural_net import IDSNeuralNet

class TestIDSNeuralNet(unittest.TestCase):
    def setUp(self):
        self.model = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=42)

    def test_parameter_count(self):
        # 22*64 + 64 + 64*32 + 32 + 32*6 + 6 = 1472 + 2080 + 198 = 3750
        count = self.model.count_parameters()
        self.assertEqual(count, 3750)

    def test_forward_pass_shape(self):
        sample_x = [0.5] * 22
        activations, zs = self.model.forward(sample_x)
        self.assertEqual(len(activations), 4) # Input, Hidden 1, Hidden 2, Output
        self.assertEqual(len(activations[-1]), 6)
        # Softmax outputs sum to 1.0
        self.assertAlmostEqual(sum(activations[-1]), 1.0, places=5)

    def test_training_epoch_reduces_loss(self):
        # Dummy synthetic classification batch
        X = [[0.1 * (i % 5) for i in range(22)] for _ in range(32)]
        y = [i % 6 for i in range(32)]
        loss1, _ = self.model.train_epoch(X, y, batch_size=16, learning_rate=0.05)
        for _ in range(5):
            loss_final, _ = self.model.train_epoch(X, y, batch_size=16, learning_rate=0.05)
        self.assertLess(loss_final, loss1)

    def test_get_and_set_weights(self):
        weights = self.model.get_weights()
        new_model = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=99)
        sample_x = [0.3] * 22
        pred_original = self.model.predict_proba([sample_x])
        new_model.set_weights(weights)
        pred_restored = new_model.predict_proba([sample_x])
        for p1, p2 in zip(pred_original[0], pred_restored[0]):
            self.assertAlmostEqual(p1, p2, places=6)

if __name__ == "__main__":
    unittest.main()
