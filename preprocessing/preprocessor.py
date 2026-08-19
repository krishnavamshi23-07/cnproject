"""
Preprocessing Pipeline for Federated Learning Campus IDS
- Cleans data: Handles NaNs, Infs, missing attributes, and negative duration anomalies
- Normalizes features using Min-Max scaling to [0, 1] range
- One-hot / integer encodes multi-class attack categories
- Generates realistic Non-IID distributions for the 4 campus subnets (Buildings A, B, C, D)
- Generates a balanced global validation test split
"""

import csv
import math
import os
import sys
import random
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

LABEL_TO_ID = {
    "BENIGN": 0,
    "DDoS_LOIC": 1,
    "PortScan_Nmap": 2,
    "SSH_BruteForce": 3,
    "Botnet_Ares": 4,
    "WebAttack_SQLi": 5
}

ID_TO_LABEL = {v: k for k, v in LABEL_TO_ID.items()}

FEATURE_NAMES = [
    "flow_duration", "tot_fwd_pkts", "tot_bwd_pkts", "tot_len_fwd_pkts", "tot_len_bwd_pkts",
    "fwd_pkt_len_mean", "bwd_pkt_len_mean", "flow_bytes_s", "flow_pkts_s",
    "flow_iat_mean", "flow_iat_std", "fwd_iat_mean", "bwd_iat_mean",
    "syn_flag_cnt", "rst_flag_cnt", "psh_flag_cnt", "ack_flag_cnt", "urg_flag_cnt",
    "down_up_ratio", "pkt_size_avg", "init_fwd_win_byts", "init_bwd_win_byts"
]

class Preprocessor:
    def __init__(self):
        self.scaler_stats = {}
        self.cleaned_count = 0
        self.dropped_count = 0

    def clean_row(self, row):
        """Sanitizes raw strings, checks for NaN/Inf/None, drops corrupt records."""
        cleaned_features = []
        for feat in FEATURE_NAMES:
            raw_val = row.get(feat, "")
            if raw_val is None or raw_val == "" or str(raw_val).lower() == "none":
                return None
            try:
                val = float(raw_val)
                if math.isnan(val) or math.isinf(val):
                    return None
                cleaned_features.append(val)
            except ValueError:
                return None

        # Check negative durations
        if cleaned_features[0] < 0:
            return None

        label_str = row.get("label", "BENIGN").strip()
        if label_str not in LABEL_TO_ID:
            return None

        label_id = LABEL_TO_ID[label_str]
        return cleaned_features, label_id

    def load_and_clean_dataset(self, csv_path):
        """Loads CSV and applies data cleaning."""
        cleaned_X = []
        cleaned_y = []
        raw_total = 0

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                raw_total += 1
                result = self.clean_row(row)
                if result is not None:
                    feat_vec, lbl = result
                    cleaned_X.append(feat_vec)
                    cleaned_y.append(lbl)
                else:
                    self.dropped_count += 1

        self.cleaned_count = len(cleaned_X)
        print(f"[Preprocessing] Processed {raw_total} records. Cleaned & retained: {self.cleaned_count} (Dropped {self.dropped_count} invalid/corrupt rows).")
        return cleaned_X, cleaned_y

    def fit_minmax_scaler(self, X):
        """Computes min and max for each feature column for [0, 1] normalization."""
        num_features = len(FEATURE_NAMES)
        min_vals = [float("inf")] * num_features
        max_vals = [float("-inf")] * num_features

        for row in X:
            for i in range(num_features):
                val = row[i]
                if val < min_vals[i]:
                    min_vals[i] = val
                if val > max_vals[i]:
                    max_vals[i] = val

        self.scaler_stats = {
            "min": min_vals,
            "max": max_vals
        }
        return self.scaler_stats

    def transform(self, X):
        """Normalizes feature vectors into [0, 1] using fitted scaler stats."""
        min_vals = self.scaler_stats["min"]
        max_vals = self.scaler_stats["max"]
        num_features = len(FEATURE_NAMES)

        normalized_X = []
        for row in X:
            norm_row = []
            for i in range(num_features):
                denom = max_vals[i] - min_vals[i]
                if denom == 0:
                    norm_row.append(0.0)
                else:
                    scaled = (row[i] - min_vals[i]) / denom
                    norm_row.append(max(0.0, min(1.0, scaled)))
            normalized_X.append(norm_row)

        return normalized_X

    def partition_non_iid_subnets(self, X, y, seed=42):
        """
        Partitions the preprocessed dataset across 4 campus subnets (Non-IID distribution)
        and preserves a global balanced test split.

        Subnet profiles:
        - Building A (CS & Data Center): High DDoS (LOIC) + PortScan
        - Building B (Admin & Finance): High Benign + SSH Brute Force + SQLi
        - Building C (IoT & Eng Lab): High Botnet (Ares) + PortScan
        - Building D (Dorms & Wi-Fi): High DDoS + Botnet + SSH (Unmanaged BYOD)
        """
        random.seed(seed)
        
        # Group by label
        by_class = {c: [] for c in range(len(LABEL_TO_ID))}
        for i in range(len(X)):
            by_class[y[i]].append((X[i], y[i]))

        for c in by_class:
            random.shuffle(by_class[c])

        # Hold out 20% of every class for the global test set
        test_data = []
        train_pools = {c: [] for c in range(len(LABEL_TO_ID))}
        for c, samples in by_class.items():
            split_idx = int(len(samples) * 0.20)
            test_data.extend(samples[:split_idx])
            train_pools[c] = samples[split_idx:]

        random.shuffle(test_data)
        X_test = [item[0] for item in test_data]
        y_test = [item[1] for item in test_data]

        # Define Non-IID class weights per building
        # Classes: 0:BENIGN, 1:DDoS, 2:PortScan, 3:SSH_BF, 4:Botnet, 5:SQLi
        building_weights = {
            "Building A": [0.35, 0.40, 0.20, 0.02, 0.02, 0.01],
            "Building B": [0.65, 0.02, 0.03, 0.18, 0.02, 0.10],
            "Building C": [0.40, 0.05, 0.25, 0.02, 0.25, 0.03],
            "Building D": [0.25, 0.30, 0.10, 0.15, 0.15, 0.05],
        }

        client_datasets = {}
        for b_name, weights in building_weights.items():
            client_data = []
            # Calculate target count per class for this building
            total_b_samples = 1000
            for c_id, weight in enumerate(weights):
                num_needed = int(total_b_samples * weight)
                pool = train_pools[c_id]
                # Sample with replacement if pool is smaller than needed
                if len(pool) > 0:
                    sampled = [random.choice(pool) for _ in range(num_needed)]
                    client_data.extend(sampled)

            random.shuffle(client_data)
            client_datasets[b_name] = {
                "X": [item[0] for item in client_data],
                "y": [item[1] for item in client_data],
                "class_distribution": {
                    ID_TO_LABEL[c_id]: sum(1 for item in client_data if item[1] == c_id)
                    for c_id in range(len(LABEL_TO_ID))
                },
                "total_samples": len(client_data)
            }

        print(f"[Preprocessing] Created Non-IID partitions across 4 campus subnets and balanced test set ({len(X_test)} test flows).")
        return client_datasets, (X_test, y_test)

    def export_preprocessed_json(self, client_datasets, test_tuple, output_path="preprocessing/preprocessed_data.json"):
        """Exports preprocessed subnet splits and metadata for dashboard & fast experiments."""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        X_test, y_test = test_tuple

        test_distribution = {
            ID_TO_LABEL[c_id]: sum(1 for lbl in y_test if lbl == c_id)
            for c_id in range(len(LABEL_TO_ID))
        }

        export_obj = {
            "features": FEATURE_NAMES,
            "classes": LABEL_TO_ID,
            "scaler_stats": self.scaler_stats,
            "test_set": {
                "total_samples": len(X_test),
                "distribution": test_distribution,
                "X": X_test,
                "y": y_test
            },
            "clients": {}
        }

        for b_name, b_data in client_datasets.items():
            export_obj["clients"][b_name] = {
                "total_samples": b_data["total_samples"],
                "class_distribution": b_data["class_distribution"],
                "X": b_data["X"],
                "y": b_data["y"]
            }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(export_obj, f)

        print(f"[+] Exported preprocessed dataset metadata to '{output_path}'.")
        return output_path

def run_phase1_pipeline():
    from dataset.cicids_generator import generate_cicids_dataset
    csv_file = generate_cicids_dataset(output_path="dataset/raw_traffic.csv", total_samples=6000)
    pre = Preprocessor()
    X_raw, y_raw = pre.load_and_clean_dataset(csv_file)
    pre.fit_minmax_scaler(X_raw)
    X_scaled = pre.transform(X_raw)
    client_datasets, test_tuple = pre.partition_non_iid_subnets(X_scaled, y_raw)
    pre.export_preprocessed_json(client_datasets, test_tuple)
    return pre, client_datasets, test_tuple

if __name__ == "__main__":
    run_phase1_pipeline()
