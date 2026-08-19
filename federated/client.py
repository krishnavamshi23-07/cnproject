"""
Virtual Campus Subnet Federated Learning Client
Represents an isolated building subnet (e.g. Building A, B, C, or D).
Trains a local IDS model on its private data without transmitting raw network flows.
Supports Personalized Local Fine-Tuning after global model convergence.
"""

import copy
import time
from models.ids_neural_net import IDSNeuralNet
from evaluation.metrics import calculate_comprehensive_metrics

class CampusSubnetClient:
    def __init__(self, client_id, name, subnet_ip, X_train, y_train, dominant_attacks, seed=42):
        self.client_id = client_id
        self.name = name
        self.subnet_ip = subnet_ip
        self.X_train = X_train
        self.y_train = y_train
        self.dominant_attacks = dominant_attacks
        self.num_samples = len(X_train)
        self.seed = seed
        self.local_model = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=seed)
        self.personal_model = None

    def set_global_weights(self, global_weights):
        """Receives global model weights broadcast from the FedAvg aggregator."""
        self.local_model.set_weights(global_weights)

    def train_local_epochs(self, epochs=3, batch_size=32, learning_rate=0.01):
        """
        Trains the local model for E epochs on private subnet traffic.
        Returns the updated weights, number of training samples, and local loss.
        """
        start_time = time.time()
        losses = []
        accuracies = []

        for e in range(epochs):
            loss, acc = self.local_model.train_epoch(
                self.X_train, self.y_train,
                batch_size=batch_size,
                learning_rate=learning_rate
            )
            losses.append(loss)
            accuracies.append(acc)

        train_duration = time.time() - start_time
        updated_weights = self.local_model.get_weights()

        return {
            "client_id": self.client_id,
            "name": self.name,
            "weights": updated_weights,
            "num_samples": self.num_samples,
            "avg_loss": round(sum(losses) / len(losses), 4),
            "final_train_acc": round(accuracies[-1], 4),
            "train_duration_sec": round(train_duration, 4)
        }

    def evaluate_local_data(self, model_weights=None):
        """Evaluates model performance on local subnet's private distribution."""
        if model_weights is not None:
            temp_model = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6)
            temp_model.set_weights(model_weights)
            preds = temp_model.predict(self.X_train)
        else:
            preds = self.local_model.predict(self.X_train)

        return calculate_comprehensive_metrics(self.y_train, preds)

    def fine_tune_personalized_model(self, global_weights, epochs=2, learning_rate=0.005, batch_size=32):
        """
        Personalization Phase: Fine-tunes the converged global model weights
        specifically on this building's unique local traffic distribution.
        """
        self.personal_model = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, seed=self.seed)
        self.personal_model.set_weights(global_weights)

        for _ in range(epochs):
            self.personal_model.train_epoch(
                self.X_train, self.y_train,
                batch_size=batch_size,
                learning_rate=learning_rate
            )

        preds = self.personal_model.predict(self.X_train)
        metrics = calculate_comprehensive_metrics(self.y_train, preds)
        metrics["client_id"] = self.client_id
        metrics["name"] = self.name
        metrics["fine_tune_epochs"] = epochs
        return metrics
