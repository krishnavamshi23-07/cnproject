"""
Communication Overhead Analysis for Federated IDS
Estimates parameter counts, byte payload sizes (32-bit floats), uplink/downlink overhead,
and bandwidth consumption across rounds for academic reporting.
"""

def count_model_parameters(input_dim=22, hidden_dims=[64, 32], output_dim=6):
    """
    Calculates total scalar weights and biases in the IDS MLP.
    Layer 1: 22 * 64 + 64 = 1472
    Layer 2: 64 * 32 + 32 = 2080
    Layer 3: 32 * 6 + 6   = 198
    Total parameters = 3,750 floats
    """
    dims = [input_dim] + hidden_dims + [output_dim]
    total_weights = 0
    total_biases = 0

    for i in range(len(dims) - 1):
        total_weights += dims[i] * dims[i + 1]
        total_biases += dims[i + 1]

    total_params = total_weights + total_biases
    return {
        "total_parameters": total_params,
        "weights_count": total_weights,
        "biases_count": total_biases
    }

def estimate_payload_size_kb(param_count=3750, bytes_per_param=4, protocol_header_bytes=128):
    """
    Calculates size in Kilobytes (KB) of sending one model checkpoint (Float32 = 4 bytes).
    """
    total_bytes = (param_count * bytes_per_param) + protocol_header_bytes
    return round(total_bytes / 1024, 2)

def calculate_total_comm_matrix(num_clients=4, num_rounds=10, param_count=3750):
    """
    Computes Downlink (Server -> Client broadcast) and Uplink (Client -> Server updates) overhead.
    """
    payload_kb = estimate_payload_size_kb(param_count)
    downlink_per_round = num_clients * payload_kb
    uplink_per_round = num_clients * payload_kb
    round_comm_kb = downlink_per_round + uplink_per_round
    total_fl_comm_kb = round_comm_kb * num_rounds

    # Compare with raw dataset transmission (Centralized training requires sending all raw flows)
    # Approx 22 features * 4 bytes + metadata = ~100 bytes/flow * 4000 flows = ~400 KB
    raw_data_size_kb = 400.0

    return {
        "parameters_per_model": param_count,
        "payload_per_transfer_kb": payload_kb,
        "downlink_kb_per_round": round(downlink_per_round, 2),
        "uplink_kb_per_round": round(uplink_per_round, 2),
        "total_fl_comm_kb": round(total_fl_comm_kb, 2),
        "total_fl_comm_mb": round(total_fl_comm_kb / 1024, 3),
        "privacy_benefit": "Zero raw packet flows sent to server. Only mathematical weights exchanged."
    }
