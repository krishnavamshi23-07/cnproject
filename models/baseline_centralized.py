"""
Centralized IDS Baseline Benchmark Trainer
Trains a single global model using the complete pooled training dataset (all subnet data merged)
representing the ideal upper-bound performance without privacy constraints or data silos.
"""

import time
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models.ids_neural_net import IDSNeuralNet
from evaluation.metrics import calculate_comprehensive_metrics

def train_centralized_baseline(preprocessed_data_path="preprocessing/preprocessed_data.json", epochs=15, lr=0.01, seed=42):
    """
    Trains the Centralized Baseline model on the pooled data of all 4 subnets.
    """
    with open(preprocessed_data_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Pool all client training data together
    X_pool = []
    y_pool = []
    for client_name, client_info in data["clients"].items():
        X_pool.extend(client_info["X"])
        y_pool.extend(client_info["y"])

    X_test = data["test_set"]["X"]
    y_test = data["test_set"]["y"]

    print(f"[Centralized Baseline] Training on {len(X_pool)} pooled flows across all buildings. Validating on {len(X_test)} test flows.")

    model = IDSNeuralNet(input_dim=22, hidden_dims=[64, 32], output_dim=6, learning_rate=lr, seed=seed)

    history = []
    start_time = time.time()

    for epoch in range(1, epochs + 1):
        loss, train_acc = model.train_epoch(X_pool, y_pool, batch_size=32, learning_rate=lr)
        y_pred = model.predict(X_test)
        metrics = calculate_comprehensive_metrics(y_test, y_pred)
        
        history.append({
            "epoch": epoch,
            "train_loss": round(loss, 4),
            "train_acc": round(train_acc, 4),
            "test_acc": metrics["accuracy"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1_score": metrics["f1_score"],
            "fpr": metrics["fpr"]
        })
        if epoch % 3 == 0 or epoch == epochs:
            print(f"  Epoch {epoch:02d}/{epochs} | Loss: {loss:.4f} | Train Acc: {train_acc*100:.2f}% | Test Acc: {metrics['accuracy']*100:.2f}% | F1: {metrics['f1_score']:.4f}")

    elapsed_time = round(time.time() - start_time, 3)
    final_preds = model.predict(X_test)
    final_metrics = calculate_comprehensive_metrics(y_test, final_preds)
    final_metrics["training_time_sec"] = elapsed_time
    final_metrics["total_epochs"] = epochs
    final_metrics["total_samples"] = len(X_pool)
    final_metrics["model_type"] = "Centralized Baseline"
    final_metrics["history"] = history

    print(f"[+] Centralized Baseline complete in {elapsed_time}s. Test Accuracy: {final_metrics['accuracy']*100:.2f}%, F1: {final_metrics['f1_score']:.4f}")
    return model, final_metrics

if __name__ == "__main__":
    train_centralized_baseline()
