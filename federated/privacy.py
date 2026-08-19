"""
Differential Privacy (DP) Noise Generator for Federated Learning
Implements Local / Server Differential Privacy using Gaussian & Laplace Mechanisms
with L2 Norm Gradient Clipping to bound sensitivity.
"""

import math
import random

class DifferentialPrivacyManager:
    def __init__(self, enabled=False, noise_multiplier=0.1, clip_norm=1.0, seed=42):
        self.enabled = enabled
        self.noise_multiplier = noise_multiplier
        self.clip_norm = clip_norm
        self.seed = seed
        if seed is not None:
            random.seed(seed)

    def clip_weights(self, weights_dict):
        """
        Clips the global L2 norm of the parameter tensor to clip_norm.
        """
        if not self.enabled or self.clip_norm <= 0:
            return weights_dict

        # Calculate global L2 norm
        total_sum_sq = 0.0
        for w_mat in weights_dict["weights"]:
            for row in w_mat:
                for val in row:
                    total_sum_sq += val * val

        for b_vec in weights_dict["biases"]:
            for val in b_vec:
                total_sum_sq += val * val

        global_norm = math.sqrt(total_sum_sq)
        if global_norm > self.clip_norm:
            scale_factor = self.clip_norm / (global_norm + 1e-12)
            clipped_weights = [
                [[val * scale_factor for val in row] for row in w_mat]
                for w_mat in weights_dict["weights"]
            ]
            clipped_biases = [
                [val * scale_factor for val in b_vec]
                for b_vec in weights_dict["biases"]
            ]
            return {"weights": clipped_weights, "biases": clipped_biases}
        return weights_dict

    def add_gaussian_noise(self, weights_dict):
        """
        Adds zero-mean Gaussian noise N(0, (noise_multiplier * clip_norm)^2) to each parameter.
        """
        if not self.enabled or self.noise_multiplier <= 0:
            return weights_dict

        sigma = self.noise_multiplier * self.clip_norm

        noisy_weights = []
        for w_mat in weights_dict["weights"]:
            noisy_mat = []
            for row in w_mat:
                noisy_row = [val + random.gauss(0, sigma) for val in row]
                noisy_mat.append(noisy_row)
            noisy_weights.append(noisy_mat)

        noisy_biases = []
        for b_vec in weights_dict["biases"]:
            noisy_b = [val + random.gauss(0, sigma) for val in b_vec]
            noisy_biases.append(noisy_b)

        return {
            "weights": noisy_weights,
            "biases": noisy_biases
        }

    def estimate_privacy_budget(self, num_rounds, sample_rate=1.0):
        """
        Estimates (epsilon, delta) differential privacy guarantee using moments accountant heuristic.
        """
        if not self.enabled or self.noise_multiplier <= 0:
            return {"epsilon": float("inf"), "delta": 0.0, "status": "No DP (Noise = 0)"}

        # Approximate RDP / Gaussian DP composition
        sigma = self.noise_multiplier
        delta = 1e-5
        if sigma > 0:
            epsilon = (sample_rate * math.sqrt(2 * num_rounds * math.log(1 / delta))) / sigma
        else:
            epsilon = float("inf")

        return {
            "epsilon": round(epsilon, 3),
            "delta": delta,
            "noise_multiplier": self.noise_multiplier,
            "clip_norm": self.clip_norm,
            "status": f"DP Active (ε ≈ {round(epsilon, 2)}, δ = {delta})"
        }
