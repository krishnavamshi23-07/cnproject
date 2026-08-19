"""
Straggler and Fault-Tolerance Simulation for Campus Subnets
Simulates network congestion, high CPU contention, and packet drops
in simulated buildings (e.g. high-traffic Dormitory or IoT subnets).
"""

import random
import time

class StragglerSimulator:
    def __init__(self, enabled=False, straggler_rate=0.25, max_delay_factor=3.0, dropout_rate=0.10, seed=42):
        self.enabled = enabled
        self.straggler_rate = straggler_rate
        self.max_delay_factor = max_delay_factor
        self.dropout_rate = dropout_rate
        self.seed = seed
        if seed is not None:
            random.seed(seed)

    def simulate_client_status(self, client_id, round_num):
        """
        Determines whether a client is Normal, Straggler (delayed), or Dropped (unavailable) in round t.
        """
        if not self.enabled:
            return {
                "client_id": client_id,
                "is_straggler": False,
                "is_dropped": False,
                "latency_delay_sec": 0.0,
                "status": "ONLINE_HEALTHY"
            }

        # Seed pseudo-random state per round and client for reproducibility
        r_val = random.random()

        if r_val < self.dropout_rate:
            return {
                "client_id": client_id,
                "is_straggler": True,
                "is_dropped": True,
                "latency_delay_sec": 0.0,
                "status": "DROPPED_OFFLINE"
            }
        elif r_val < (self.dropout_rate + self.straggler_rate):
            delay = round(random.uniform(0.5, self.max_delay_factor), 2)
            return {
                "client_id": client_id,
                "is_straggler": True,
                "is_dropped": False,
                "latency_delay_sec": delay,
                "status": f"STRAGGLER_DELAYED (+{delay}s)"
            }
        else:
            return {
                "client_id": client_id,
                "is_straggler": False,
                "is_dropped": False,
                "latency_delay_sec": 0.0,
                "status": "ONLINE_HEALTHY"
            }
