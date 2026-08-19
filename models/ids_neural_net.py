"""
Deep IDS Multi-Layer Perceptron (MLP) Classifier
Pure Python & NumPy-compatible implementation with full gradient descent,
Softmax multi-class output, cross-entropy loss, and parameter serialization.
Can also interface with TensorFlow/Keras or PyTorch when available.
"""

import math
import random
import json
import os

class IDSNeuralNet:
    def __init__(self, input_dim=22, hidden_dims=[64, 32], output_dim=6, learning_rate=0.01, seed=42):
        self.input_dim = input_dim
        self.hidden_dims = hidden_dims
        self.output_dim = output_dim
        self.learning_rate = learning_rate
        self.seed = seed
        self.weights = []
        self.biases = []
        self._init_parameters()

    def _init_parameters(self):
        """He / Xavier uniform weight initialization."""
        random.seed(self.seed)
        dims = [self.input_dim] + self.hidden_dims + [self.output_dim]
        self.weights = []
        self.biases = []

        for i in range(len(dims) - 1):
            fan_in = dims[i]
            fan_out = dims[i + 1]
            limit = math.sqrt(6.0 / (fan_in + fan_out))
            # W matrix: shape [fan_in, fan_out]
            w = [[random.uniform(-limit, limit) for _ in range(fan_out)] for _ in range(fan_in)]
            # Bias vector: shape [fan_out]
            b = [0.0 for _ in range(fan_out)]
            self.weights.append(w)
            self.biases.append(b)

    def relu(self, z):
        return max(0.0, z)

    def relu_deriv(self, z):
        return 1.0 if z > 0 else 0.0

    def softmax(self, z_vec):
        max_z = max(z_vec)
        exp_vals = [math.exp(z - max_z) for z in z_vec]
        sum_exp = sum(exp_vals) + 1e-12
        return [e / sum_exp for e in exp_vals]

    def forward(self, x):
        """
        Forward pass for a single input vector x.
        Returns activations and pre-activations for each layer.
        """
        activations = [x]
        zs = []

        current_a = x
        num_layers = len(self.weights)

        for l in range(num_layers):
            w = self.weights[l]
            b = self.biases[l]
            fan_out = len(b)
            fan_in = len(w)

            z = [0.0] * fan_out
            for j in range(fan_out):
                sum_val = b[j]
                for i in range(fan_in):
                    sum_val += current_a[i] * w[i][j]
                z[j] = sum_val
            zs.append(z)

            # Activation: ReLU for hidden layers, Softmax for final output layer
            if l < num_layers - 1:
                current_a = [self.relu(val) for val in z]
            else:
                current_a = self.softmax(z)
            activations.append(current_a)

        return activations, zs

    def predict_proba(self, X):
        """Returns predicted probability distributions for a batch of samples."""
        probs = []
        for x in X:
            activations, _ = self.forward(x)
            probs.append(activations[-1])
        return probs

    def predict(self, X):
        """Returns integer class prediction with highest probability."""
        preds = []
        for x in X:
            activations, _ = self.forward(x)
            out = activations[-1]
            max_idx = out.index(max(out))
            preds.append(max_idx)
        return preds

    def train_epoch(self, X, y, batch_size=32, learning_rate=None):
        """
        Performs one epoch of Mini-batch Gradient Descent with Cross-Entropy Loss.
        """
        if learning_rate is None:
            learning_rate = self.learning_rate

        num_samples = len(X)
        indices = list(range(num_samples))
        random.shuffle(indices)

        total_loss = 0.0
        correct = 0

        for start_idx in range(0, num_samples, batch_size):
            batch_indices = indices[start_idx:start_idx + batch_size]
            b_size = len(batch_indices)

            # Initialize parameter gradients
            grad_w = [[[0.0 for _ in range(len(self.weights[l][0]))] for _ in range(len(self.weights[l]))] for l in range(len(self.weights))]
            grad_b = [[0.0 for _ in range(len(self.biases[l]))] for l in range(len(self.biases))]

            for idx in batch_indices:
                x_sample = X[idx]
                y_true = y[idx]

                activations, zs = self.forward(x_sample)
                output = activations[-1]

                # Categorical Cross-Entropy Loss: -log(p_true)
                loss = -math.log(max(1e-12, output[y_true]))
                total_loss += loss

                pred = output.index(max(output))
                if pred == y_true:
                    correct += 1

                # Backpropagation
                # Output layer gradient: delta = (p - one_hot(y))
                delta = [output[k] - (1.0 if k == y_true else 0.0) for k in range(self.output_dim)]

                num_layers = len(self.weights)
                for l in reversed(range(num_layers)):
                    a_prev = activations[l]
                    fan_in = len(self.weights[l])
                    fan_out = len(self.biases[l])

                    for j in range(fan_out):
                        grad_b[l][j] += delta[j]
                        for i in range(fan_in):
                            grad_w[l][i][j] += a_prev[i] * delta[j]

                    if l > 0:
                        # Propagate delta to previous layer
                        next_delta = [0.0] * fan_in
                        z_prev = zs[l - 1]
                        for i in range(fan_in):
                            sum_delta = 0.0
                            for j in range(fan_out):
                                sum_delta += self.weights[l][i][j] * delta[j]
                            next_delta[i] = sum_delta * self.relu_deriv(z_prev[i])
                        delta = next_delta

            # Apply SGD updates
            for l in range(len(self.weights)):
                fan_in = len(self.weights[l])
                fan_out = len(self.biases[l])
                for j in range(fan_out):
                    self.biases[l][j] -= (learning_rate / b_size) * grad_b[l][j]
                    for i in range(fan_in):
                        self.weights[l][i][j] -= (learning_rate / b_size) * grad_w[l][i][j]

        avg_loss = total_loss / max(1, num_samples)
        accuracy = correct / max(1, num_samples)
        return avg_loss, accuracy

    def get_weights(self):
        """Returns deep copy of model weights and biases."""
        return {
            "weights": [[[val for val in row] for row in w_mat] for w_mat in self.weights],
            "biases": [[val for val in b_vec] for b_vec in self.biases]
        }

    def set_weights(self, params):
        """Sets model weights and biases from deep copied parameter dict."""
        self.weights = [[[val for val in row] for row in w_mat] for w_mat in params["weights"]]
        self.biases = [[val for val in b_vec] for b_vec in params["biases"]]

    def count_parameters(self):
        """Calculates total trainable scalar parameters."""
        total = 0
        for w in self.weights:
            total += len(w) * len(w[0])
        for b in self.biases:
            total += len(b)
        return total
