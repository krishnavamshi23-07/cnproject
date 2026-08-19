"""
Unit Tests for Evaluation Metrics & Communication Overhead
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from evaluation.metrics import calculate_comprehensive_metrics
from evaluation.comm_overhead import count_model_parameters, estimate_payload_size_kb, calculate_total_comm_matrix

class TestEvaluation(unittest.TestCase):
    def test_metrics_perfect_predictions(self):
        y_true = [0, 1, 2, 3, 4, 5]
        y_pred = [0, 1, 2, 3, 4, 5]
        m = calculate_comprehensive_metrics(y_true, y_pred)
        self.assertEqual(m["accuracy"], 1.0)
        self.assertEqual(m["precision"], 1.0)
        self.assertEqual(m["recall"], 1.0)
        self.assertEqual(m["f1_score"], 1.0)
        self.assertEqual(m["fpr"], 0.0)

    def test_metrics_imperfect_predictions(self):
        y_true = [0, 0, 1, 1]
        y_pred = [0, 1, 1, 1] # One False Positive on class 1 / False Negative on class 0
        m = calculate_comprehensive_metrics(y_true, y_pred, num_classes=2)
        self.assertEqual(m["accuracy"], 0.75)
        self.assertEqual(len(m["confusion_matrix"]), 2)

    def test_communication_overhead_calculations(self):
        param_info = count_model_parameters(22, [64, 32], 6)
        self.assertEqual(param_info["total_parameters"], 3750)
        payload_kb = estimate_payload_size_kb(3750)
        self.assertGreater(payload_kb, 10.0) # ~14.77 KB
        self.assertLess(payload_kb, 20.0)
        matrix = calculate_total_comm_matrix(num_clients=4, num_rounds=10)
        self.assertGreater(matrix["total_fl_comm_kb"], 0)

if __name__ == "__main__":
    unittest.main()
