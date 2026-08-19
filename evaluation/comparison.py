"""
Comprehensive Academic Comparison Runner
Executes and benchmarks:
1. Centralized IDS Baseline (Pooled training)
2. Standard Federated Learning (FedAvg on 4 Campus Subnets)
3. Federated Learning + Differential Privacy (Gaussian Noise Injection)
4. Federated Learning + Straggler / Dropout Simulation
5. Local Model Personalization (Fine-Tuning per Building)

Saves all experimental values to SQLite and JSON summary.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config.config import SUBNETS
from models.ids_neural_net import IDSNeuralNet
from models.baseline_centralized import train_centralized_baseline
from federated.client import CampusSubnetClient
from federated.server import FederatedServer
from evaluation.metrics import calculate_comprehensive_metrics
from evaluation.comm_overhead import calculate_total_comm_matrix
from results.db_manager import log_experiment_run, init_database

def load_data(preprocessed_path="preprocessing/preprocessed_data.json"):
    with open(preprocessed_path, "r", encoding="utf-8") as f:
        return json.load(f)

def run_full_academic_benchmarks(data_path="preprocessing/preprocessed_data.json", rounds=10, epochs=3, lr=0.01):
    data = load_data(data_path)
    X_test = data["test_set"]["X"]
    y_test = data["test_set"]["y"]
    test_set = (X_test, y_test)

    # Subnet metadata lookup
    subnet_meta = {
        "Building A": {"id": "client_A", "ip": "10.10.10.0/24", "dominant": ["DDoS_LOIC", "PortScan_Nmap"]},
        "Building B": {"id": "client_B", "ip": "10.10.20.0/24", "dominant": ["SSH_BruteForce", "WebAttack_SQLi"]},
        "Building C": {"id": "client_C", "ip": "10.10.30.0/24", "dominant": ["Botnet_Ares", "PortScan_Nmap"]},
        "Building D": {"id": "client_D", "ip": "10.10.40.0/24", "dominant": ["DDoS_LOIC", "Botnet_Ares", "SSH_BruteForce"]}
    }

    def instantiate_clients():
        clients = []
        for b_name, b_info in data["clients"].items():
            meta = subnet_meta.get(b_name, {"id": b_name, "ip": "10.10.0.0/24", "dominant": []})
            c = CampusSubnetClient(
                client_id=meta["id"],
                name=b_name,
                subnet_ip=meta["ip"],
                X_train=b_info["X"],
                y_train=b_info["y"],
                dominant_attacks=meta["dominant"]
            )
            clients.append(c)
        return clients

    comm_info = calculate_total_comm_matrix(num_clients=4, num_rounds=rounds)

    print("=" * 70)
    print("  FEDERATED LEARNING CAMPUS IDS: ACADEMIC BENCHMARK SUITE")
    print("=" * 70)

    results_summary = {}

    # 1. Centralized Baseline
    print("\n>>> [1/5] Executing Centralized IDS Baseline Benchmark...")
    _, cent_metrics = train_centralized_baseline(preprocessed_data_path=data_path, epochs=rounds * epochs, lr=lr)
    cent_metrics["experiment_name"] = "Centralized Baseline (All Subnets Merged)"
    cent_metrics["communication_kb"] = 400.0  # Raw data transmission
    log_experiment_run(cent_metrics)
    results_summary["centralized"] = cent_metrics

    # 2. Standard FedAvg (Non-IID Subnets)
    print("\n>>> [2/5] Executing Standard Federated Learning (FedAvg)...")
    fed_clients = instantiate_clients()
    server_standard = FederatedServer(test_set=test_set)
    fl_metrics = server_standard.train_federated_rounds(
        clients=fed_clients, num_rounds=rounds, local_epochs=epochs, learning_rate=lr
    )
    fl_metrics["experiment_name"] = "Standard FedAvg (Non-IID Campus Subnets)"
    fl_metrics["model_type"] = "Standard FedAvg"
    fl_metrics["privacy_enabled"] = False
    fl_metrics["straggler_enabled"] = False
    fl_metrics["communication_kb"] = comm_info["total_fl_comm_kb"]
    log_experiment_run(fl_metrics)
    results_summary["fedavg_standard"] = fl_metrics

    # 3. Federated Learning + Differential Privacy
    print("\n>>> [3/5] Executing Privacy-Preserving FL (Gaussian Noise DP)...")
    dp_clients = instantiate_clients()
    dp_config = {"enabled": True, "noise_multiplier": 0.12, "clip_norm": 1.0}
    server_dp = FederatedServer(test_set=test_set, dp_config=dp_config)
    dp_metrics = server_dp.train_federated_rounds(
        clients=dp_clients, num_rounds=rounds, local_epochs=epochs, learning_rate=lr
    )
    dp_metrics["experiment_name"] = "Privacy-Preserving FedAvg (DP Noise σ=0.12)"
    dp_metrics["model_type"] = "Differential Privacy FedAvg"
    dp_metrics["privacy_enabled"] = True
    dp_metrics["noise_multiplier"] = 0.12
    dp_metrics["straggler_enabled"] = False
    dp_metrics["communication_kb"] = comm_info["total_fl_comm_kb"]
    log_experiment_run(dp_metrics)
    results_summary["fedavg_differential_privacy"] = dp_metrics

    # 4. Federated Learning + Straggler Simulation
    print("\n>>> [4/5] Executing Straggler & Fault-Tolerant FL...")
    strag_clients = instantiate_clients()
    strag_config = {"enabled": True, "straggler_rate": 0.30, "dropout_rate": 0.15}
    server_strag = FederatedServer(test_set=test_set, straggler_config=strag_config)
    strag_metrics = server_strag.train_federated_rounds(
        clients=strag_clients, num_rounds=rounds, local_epochs=epochs, learning_rate=lr
    )
    strag_metrics["experiment_name"] = "Straggler & Dropout FedAvg (15% Drop, 30% Delay)"
    strag_metrics["model_type"] = "Straggler Resilient FedAvg"
    strag_metrics["privacy_enabled"] = False
    strag_metrics["straggler_enabled"] = True
    strag_metrics["communication_kb"] = comm_info["total_fl_comm_kb"] * 0.85
    log_experiment_run(strag_metrics)
    results_summary["fedavg_straggler"] = strag_metrics

    # 5. Personalized Local Model Fine-Tuning
    print("\n>>> [5/5] Executing Personalized Local Model Fine-Tuning per Building...")
    personal_results = []
    global_weights = server_standard.get_global_weights()

    for client in fed_clients:
        # Evaluate global model on local subnet before personalization
        before_metrics = client.evaluate_local_data(global_weights)
        # Personalize via local gradient steps
        after_metrics = client.fine_tune_personalized_model(global_weights, epochs=2, learning_rate=0.005)

        personal_results.append({
            "client_id": client.client_id,
            "name": client.name,
            "subnet_ip": client.subnet_ip,
            "dominant_attacks": client.dominant_attacks,
            "before_accuracy": before_metrics["accuracy"],
            "before_f1": before_metrics["f1_score"],
            "personalized_accuracy": after_metrics["accuracy"],
            "personalized_f1": after_metrics["f1_score"],
            "accuracy_gain_pct": round((after_metrics["accuracy"] - before_metrics["accuracy"]) * 100, 2)
        })
        print(f"  {client.name}: Global Acc {before_metrics['accuracy']*100:.2f}% -> Personalized Acc {after_metrics['accuracy']*100:.2f}% (+{personal_results[-1]['accuracy_gain_pct']}%)")

    results_summary["personalization"] = personal_results
    results_summary["communication_analysis"] = comm_info

    # Save summary JSON
    summary_path = "results/benchmark_summary.json"
    os.makedirs(os.path.dirname(summary_path), exist_ok=True)
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results_summary, f, indent=2)

    print("\n" + "=" * 70)
    print(f"[+] All benchmarks complete! Results saved to '{summary_path}' & SQLite 'results/fl_experiments.db'.")
    print("=" * 70)
    return results_summary

if __name__ == "__main__":
    run_full_academic_benchmarks()
