"""
Federated Learning Aggregator (FedAvg Server)
Coordinates multi-round Federated Averaging across campus subnets:
1. Broadcasts global model parameters w_t to active clients
2. Receives client updates w_{t+1}^k and sample counts n_k
3. Filters stragglers / dropped nodes
4. Computes sample-weighted FedAvg parameter aggregation:
   w_{t+1} = sum_{k in S_t} (n_k / N_total) * w_{t+1}^k
5. Applies Differential Privacy noise if enabled
6. Evaluates global convergence on the balanced hold-out validation dataset
"""

import time
import copy
from models.ids_neural_net import IDSNeuralNet
from federated.privacy import DifferentialPrivacyManager
from federated.straggler import StragglerSimulator
from evaluation.metrics import calculate_comprehensive_metrics
from evaluation.comm_overhead import estimate_payload_size_kb

class FederatedServer:
    def __init__(self, test_set, input_dim=22, hidden_dims=[64, 32], output_dim=6,
                 dp_config=None, straggler_config=None, seed=42):
        self.X_test, self.y_test = test_set
        self.global_model = IDSNeuralNet(
            input_dim=input_dim, hidden_dims=hidden_dims, output_dim=output_dim, seed=seed
        )
        self.round_history = []
        self.seed = seed

        # Initialize DP & Straggler subsystems
        dp_cfg = dp_config or {}
        self.dp_manager = DifferentialPrivacyManager(
            enabled=dp_cfg.get("enabled", False),
            noise_multiplier=dp_cfg.get("noise_multiplier", 0.1),
            clip_norm=dp_cfg.get("clip_norm", 1.0),
            seed=seed
        )

        strag_cfg = straggler_config or {}
        self.straggler_sim = StragglerSimulator(
            enabled=strag_cfg.get("enabled", False),
            straggler_rate=strag_cfg.get("straggler_rate", 0.25),
            max_delay_factor=strag_cfg.get("max_delay_factor", 3.0),
            dropout_rate=strag_cfg.get("dropout_rate", 0.10),
            seed=seed
        )

        self.param_count = self.global_model.count_parameters()
        self.payload_kb_per_client = estimate_payload_size_kb(self.param_count)

    def get_global_weights(self):
        """Returns deep copy of current global model weights."""
        return self.global_model.get_weights()

    def aggregate_fedavg(self, client_updates):
        """
        Calculates sample-weighted FedAvg parameter aggregation:
        w_new = sum( (n_k / sum_n) * w_k )
        """
        if not client_updates:
            return self.get_global_weights()

        total_samples = sum(u["num_samples"] for u in client_updates)
        first_weights = client_updates[0]["weights"]
        num_layers = len(first_weights["weights"])

        # Initialize accumulated zero weights
        agg_weights = []
        for l in range(num_layers):
            fan_in = len(first_weights["weights"][l])
            fan_out = len(first_weights["weights"][l][0])
            agg_weights.append([[0.0 for _ in range(fan_out)] for _ in range(fan_in)])

        agg_biases = []
        for l in range(num_layers):
            fan_out = len(first_weights["biases"][l])
            agg_biases.append([0.0 for _ in range(fan_out)])

        # Accumulate weighted parameters
        for u in client_updates:
            weight_factor = u["num_samples"] / total_samples
            c_weights = u["weights"]["weights"]
            c_biases = u["weights"]["biases"]

            for l in range(num_layers):
                fan_in = len(c_weights[l])
                fan_out = len(c_weights[l][0])
                for i in range(fan_in):
                    for j in range(fan_out):
                        agg_weights[l][i][j] += weight_factor * c_weights[l][i][j]

                for j in range(fan_out):
                    agg_biases[l][j] += weight_factor * c_biases[l][j]

        aggregated_dict = {
            "weights": agg_weights,
            "biases": agg_biases
        }

        # Apply Differential Privacy if enabled
        if self.dp_manager.enabled:
            aggregated_dict = self.dp_manager.clip_weights(aggregated_dict)
            aggregated_dict = self.dp_manager.add_gaussian_noise(aggregated_dict)

        self.global_model.set_weights(aggregated_dict)
        return aggregated_dict

    def evaluate_global_model(self):
        """Evaluates global model on balanced validation test set."""
        preds = self.global_model.predict(self.X_test)
        return calculate_comprehensive_metrics(self.y_test, preds)

    def train_federated_rounds(self, clients, num_rounds=10, local_epochs=3,
                               batch_size=32, learning_rate=0.01):
        """
        Executes full Federated Learning workflow across all rounds.
        """
        self.round_history = []
        total_comm_bytes = 0
        start_time = time.time()

        for r in range(1, num_rounds + 1):
            round_start = time.time()
            current_global_weights = self.get_global_weights()

            client_updates = []
            client_statuses = []

            for client in clients:
                # Straggler / Fault simulation
                status_info = self.straggler_sim.simulate_client_status(client.client_id, r)
                client_statuses.append(status_info)

                if status_info["is_dropped"]:
                    # Client dropped out in this round due to network partition
                    continue

                # Broadcast global weights to client
                client.set_global_weights(current_global_weights)

                # Local training on private subnet flows
                update = client.train_local_epochs(
                    epochs=local_epochs,
                    batch_size=batch_size,
                    learning_rate=learning_rate
                )
                update["status_info"] = status_info
                client_updates.append(update)

                # Track communication (Downlink: global weights, Uplink: client weights)
                total_comm_bytes += (self.payload_kb_per_client * 2 * 1024)

            # FedAvg Aggregation on received client updates
            self.aggregate_fedavg(client_updates)

            # Global evaluation
            eval_metrics = self.evaluate_global_model()
            round_duration = round(time.time() - round_start, 3)

            round_entry = {
                "round": r,
                "participating_clients": len(client_updates),
                "total_clients": len(clients),
                "accuracy": eval_metrics["accuracy"],
                "precision": eval_metrics["precision"],
                "recall": eval_metrics["recall"],
                "f1_score": eval_metrics["f1_score"],
                "fpr": eval_metrics["fpr"],
                "duration_sec": round_duration,
                "client_statuses": client_statuses,
                "cum_comm_kb": round(total_comm_bytes / 1024, 2)
            }
            self.round_history.append(round_entry)

            print(f"Round {r:02d}/{num_rounds:02d} | Active Clients: {len(client_updates)}/{len(clients)} | Acc: {eval_metrics['accuracy']*100:.2f}% | F1: {eval_metrics['f1_score']:.4f} | Time: {round_duration}s")

        total_elapsed = round(time.time() - start_time, 3)
        final_metrics = self.evaluate_global_model()
        final_metrics["total_rounds"] = num_rounds
        final_metrics["total_training_time_sec"] = total_elapsed
        final_metrics["total_comm_kb"] = round(total_comm_bytes / 1024, 2)
        final_metrics["history"] = self.round_history
        final_metrics["privacy_budget"] = self.dp_manager.estimate_privacy_budget(num_rounds)

        return final_metrics
