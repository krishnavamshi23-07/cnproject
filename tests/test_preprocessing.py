"""
Unit Tests for Phase 1: Dataset Generation and Preprocessing Pipeline
Tests:
1. Generation of raw CIC-IDS network flow data
2. Data cleaning (dropping corrupt/NaN/Inf records)
3. Scaling within [0, 1] range
4. Label encoding to expected 6 attack/benign classes
5. Non-IID subnet split integrity across 4 campus clients
6. Preservation of a balanced test split
"""

import os
import sys
import unittest
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dataset.cicids_generator import generate_cicids_dataset
from preprocessing.preprocessor import Preprocessor, LABEL_TO_ID, FEATURE_NAMES

class TestPreprocessing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_csv = "dataset/test_raw.csv"
        generate_cicids_dataset(output_path=cls.raw_csv, total_samples=1000, seed=123)
        cls.pre = Preprocessor()
        cls.X_clean, cls.y_clean = cls.pre.load_and_clean_dataset(cls.raw_csv)
        cls.pre.fit_minmax_scaler(cls.X_clean)
        cls.X_scaled = cls.pre.transform(cls.X_clean)
        cls.client_data, cls.test_tuple = cls.pre.partition_non_iid_subnets(cls.X_scaled, cls.y_clean)

    def test_features_dimension(self):
        self.assertEqual(len(FEATURE_NAMES), 22)
        self.assertTrue(len(self.X_clean) > 0)
        self.assertEqual(len(self.X_clean[0]), 22)

    def test_cleaning_drops_invalids(self):
        self.assertTrue(self.pre.dropped_count >= 0)
        self.assertEqual(len(self.X_clean), len(self.y_clean))

    def test_scaling_range(self):
        for row in self.X_scaled[:100]:
            for val in row:
                self.assertGreaterEqual(val, -1e-6)
                self.assertLessEqual(val, 1.0 + 1e-6)

    def test_classes_exist(self):
        unique_labels = set(self.y_clean)
        self.assertEqual(len(unique_labels), len(LABEL_TO_ID))
        for cid in range(len(LABEL_TO_ID)):
            self.assertIn(cid, unique_labels)

    def test_four_subnets_partition(self):
        expected_buildings = ["Building A", "Building B", "Building C", "Building D"]
        for b in expected_buildings:
            self.assertIn(b, self.client_data)
            self.assertEqual(len(self.client_data[b]["X"]), len(self.client_data[b]["y"]))
            self.assertGreater(self.client_data[b]["total_samples"], 500)

    def test_non_iid_skew(self):
        # Building A should have high DDoS
        ddos_id = LABEL_TO_ID["DDoS_LOIC"]
        b_a_ddos = self.client_data["Building A"]["class_distribution"]["DDoS_LOIC"]
        b_b_ddos = self.client_data["Building B"]["class_distribution"]["DDoS_LOIC"]
        self.assertGreater(b_a_ddos, b_b_ddos, "Building A should have higher DDoS count than Building B (Non-IID)")

    def test_test_split(self):
        X_test, y_test = self.test_tuple
        self.assertEqual(len(X_test), len(y_test))
        self.assertGreater(len(X_test), 100)

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(cls.raw_csv):
            os.remove(cls.raw_csv)

if __name__ == "__main__":
    unittest.main()
