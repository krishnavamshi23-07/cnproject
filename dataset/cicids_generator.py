"""
CIC-IDS2017/2018 Simulated Benchmark Data Generator
Generates realistic network flow records modeled after the Canadian Institute for Cybersecurity (CIC) IDS datasets.
Includes BENIGN traffic and 5 major attack vectors:
- DDoS_LOIC (High frequency SYN/UDP bursts)
- PortScan_Nmap (Rapid single-packet flows, SYN flags)
- SSH_BruteForce (Frequent authentication attempts, small payload flows)
- Botnet_Ares (Periodic C2 heartbeats, low packet rate)
- WebAttack_SQLi (High packet size variability, HTTP POST/GET flow signatures)
"""

import csv
import math
import os
import random

def generate_sample(attack_type, inject_noise=False):
    """
    Generates a single flow record with 22 CIC-IDS feature dimensions.
    """
    if attack_type == "BENIGN":
        flow_duration = random.expovariate(1 / 45000) + 500  # microseconds
        tot_fwd_pkts = max(1, int(random.gauss(8, 4)))
        tot_bwd_pkts = max(1, int(random.gauss(10, 5)))
        tot_len_fwd_pkts = tot_fwd_pkts * random.uniform(60, 450)
        tot_len_bwd_pkts = tot_bwd_pkts * random.uniform(100, 1200)
        fwd_pkt_len_mean = tot_len_fwd_pkts / tot_fwd_pkts
        bwd_pkt_len_mean = tot_len_bwd_pkts / tot_bwd_pkts
        flow_bytes_s = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_pkts_s = (tot_fwd_pkts + tot_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_iat_mean = flow_duration / (tot_fwd_pkts + tot_bwd_pkts)
        flow_iat_std = flow_iat_mean * random.uniform(0.3, 0.9)
        fwd_iat_mean = flow_duration / tot_fwd_pkts
        bwd_iat_mean = flow_duration / tot_bwd_pkts
        syn_flag_cnt = 1 if random.random() < 0.3 else 0
        rst_flag_cnt = 1 if random.random() < 0.05 else 0
        psh_flag_cnt = 1 if random.random() < 0.4 else 0
        ack_flag_cnt = 1 if random.random() < 0.8 else 0
        urg_flag_cnt = 0
        down_up_ratio = round(tot_bwd_pkts / max(1, tot_fwd_pkts), 2)
        pkt_size_avg = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (tot_fwd_pkts + tot_bwd_pkts)
        init_fwd_win_byts = random.choice([8192, 14600, 29200, 65535])
        init_bwd_win_byts = random.choice([8192, 14600, 29200, 65535])

    elif attack_type == "DDoS_LOIC":
        flow_duration = random.uniform(50, 4000)  # Very fast short flood
        tot_fwd_pkts = int(random.uniform(50, 400))
        tot_bwd_pkts = int(random.uniform(0, 5))
        tot_len_fwd_pkts = tot_fwd_pkts * random.uniform(200, 800)
        tot_len_bwd_pkts = tot_bwd_pkts * random.uniform(0, 100)
        fwd_pkt_len_mean = tot_len_fwd_pkts / tot_fwd_pkts
        bwd_pkt_len_mean = (tot_len_bwd_pkts / max(1, tot_bwd_pkts)) if tot_bwd_pkts > 0 else 0
        flow_bytes_s = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_pkts_s = (tot_fwd_pkts + tot_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_iat_mean = flow_duration / max(1, tot_fwd_pkts + tot_bwd_pkts)
        flow_iat_std = flow_iat_mean * 0.1
        fwd_iat_mean = flow_duration / tot_fwd_pkts
        bwd_iat_mean = 0 if tot_bwd_pkts == 0 else flow_duration / tot_bwd_pkts
        syn_flag_cnt = 1
        rst_flag_cnt = 0
        psh_flag_cnt = 0
        ack_flag_cnt = 0
        urg_flag_cnt = 0
        down_up_ratio = 0.0
        pkt_size_avg = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (tot_fwd_pkts + tot_bwd_pkts)
        init_fwd_win_byts = 256
        init_bwd_win_byts = -1

    elif attack_type == "PortScan_Nmap":
        flow_duration = random.uniform(10, 500)
        tot_fwd_pkts = random.choice([1, 2])
        tot_bwd_pkts = random.choice([0, 1])
        tot_len_fwd_pkts = tot_fwd_pkts * random.uniform(40, 64)
        tot_len_bwd_pkts = tot_bwd_pkts * random.uniform(0, 40)
        fwd_pkt_len_mean = tot_len_fwd_pkts / tot_fwd_pkts
        bwd_pkt_len_mean = (tot_len_bwd_pkts / max(1, tot_bwd_pkts)) if tot_bwd_pkts > 0 else 0
        flow_bytes_s = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_pkts_s = (tot_fwd_pkts + tot_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_iat_mean = flow_duration / (tot_fwd_pkts + tot_bwd_pkts)
        flow_iat_std = 0.0
        fwd_iat_mean = flow_duration / tot_fwd_pkts
        bwd_iat_mean = 0.0
        syn_flag_cnt = 1
        rst_flag_cnt = 1 if tot_bwd_pkts > 0 else 0
        psh_flag_cnt = 0
        ack_flag_cnt = 0
        urg_flag_cnt = 0
        down_up_ratio = 0.0 if tot_bwd_pkts == 0 else 0.5
        pkt_size_avg = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (tot_fwd_pkts + tot_bwd_pkts)
        init_fwd_win_byts = 1024
        init_bwd_win_byts = 0

    elif attack_type == "SSH_BruteForce":
        flow_duration = random.uniform(80000, 350000)
        tot_fwd_pkts = int(random.uniform(15, 30))
        tot_bwd_pkts = int(random.uniform(14, 28))
        tot_len_fwd_pkts = tot_fwd_pkts * random.uniform(110, 180)
        tot_len_bwd_pkts = tot_bwd_pkts * random.uniform(120, 190)
        fwd_pkt_len_mean = tot_len_fwd_pkts / tot_fwd_pkts
        bwd_pkt_len_mean = tot_len_bwd_pkts / tot_bwd_pkts
        flow_bytes_s = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_pkts_s = (tot_fwd_pkts + tot_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_iat_mean = flow_duration / (tot_fwd_pkts + tot_bwd_pkts)
        flow_iat_std = flow_iat_mean * random.uniform(0.1, 0.4)
        fwd_iat_mean = flow_duration / tot_fwd_pkts
        bwd_iat_mean = flow_duration / tot_bwd_pkts
        syn_flag_cnt = 1
        rst_flag_cnt = 1 if random.random() < 0.6 else 0
        psh_flag_cnt = 1
        ack_flag_cnt = 1
        urg_flag_cnt = 0
        down_up_ratio = round(tot_bwd_pkts / tot_fwd_pkts, 2)
        pkt_size_avg = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (tot_fwd_pkts + tot_bwd_pkts)
        init_fwd_win_byts = 65535
        init_bwd_win_byts = 65535

    elif attack_type == "Botnet_Ares":
        flow_duration = random.uniform(200000, 800000)
        tot_fwd_pkts = int(random.uniform(4, 8))
        tot_bwd_pkts = int(random.uniform(3, 6))
        tot_len_fwd_pkts = tot_fwd_pkts * random.uniform(70, 120)
        tot_len_bwd_pkts = tot_bwd_pkts * random.uniform(80, 150)
        fwd_pkt_len_mean = tot_len_fwd_pkts / tot_fwd_pkts
        bwd_pkt_len_mean = tot_len_bwd_pkts / tot_bwd_pkts
        flow_bytes_s = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_pkts_s = (tot_fwd_pkts + tot_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_iat_mean = flow_duration / (tot_fwd_pkts + tot_bwd_pkts)
        flow_iat_std = flow_iat_mean * random.uniform(0.05, 0.2)  # High regularity
        fwd_iat_mean = flow_duration / tot_fwd_pkts
        bwd_iat_mean = flow_duration / tot_bwd_pkts
        syn_flag_cnt = 1
        rst_flag_cnt = 0
        psh_flag_cnt = 1
        ack_flag_cnt = 1
        urg_flag_cnt = 0
        down_up_ratio = round(tot_bwd_pkts / tot_fwd_pkts, 2)
        pkt_size_avg = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (tot_fwd_pkts + tot_bwd_pkts)
        init_fwd_win_byts = 14600
        init_bwd_win_byts = 14600

    elif attack_type == "WebAttack_SQLi":
        flow_duration = random.uniform(15000, 120000)
        tot_fwd_pkts = int(random.uniform(5, 14))
        tot_bwd_pkts = int(random.uniform(4, 12))
        tot_len_fwd_pkts = tot_fwd_pkts * random.uniform(350, 950)  # Large HTTP body payload
        tot_len_bwd_pkts = tot_bwd_pkts * random.uniform(500, 3500) # SQL error page / response
        fwd_pkt_len_mean = tot_len_fwd_pkts / tot_fwd_pkts
        bwd_pkt_len_mean = tot_len_bwd_pkts / tot_bwd_pkts
        flow_bytes_s = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_pkts_s = (tot_fwd_pkts + tot_bwd_pkts) / (flow_duration / 1e6 + 1e-5)
        flow_iat_mean = flow_duration / (tot_fwd_pkts + tot_bwd_pkts)
        flow_iat_std = flow_iat_mean * random.uniform(0.4, 0.8)
        fwd_iat_mean = flow_duration / tot_fwd_pkts
        bwd_iat_mean = flow_duration / tot_bwd_pkts
        syn_flag_cnt = 1
        rst_flag_cnt = 0
        psh_flag_cnt = 1
        ack_flag_cnt = 1
        urg_flag_cnt = 0
        down_up_ratio = round(tot_bwd_pkts / tot_fwd_pkts, 2)
        pkt_size_avg = (tot_len_fwd_pkts + tot_len_bwd_pkts) / (tot_fwd_pkts + tot_bwd_pkts)
        init_fwd_win_byts = 29200
        init_bwd_win_byts = 29200
    else:
        raise ValueError(f"Unknown attack type: {attack_type}")

    # Inject realistic messy data (NaNs, Infs, missing fields) in ~1.5% of samples
    # to realistically test the preprocessing cleaning pipeline
    if inject_noise and random.random() < 0.02:
        noise_choice = random.choice(["nan", "inf", "negative_duration", "missing"])
        if noise_choice == "nan":
            flow_bytes_s = float("nan")
        elif noise_choice == "inf":
            flow_pkts_s = float("inf")
        elif noise_choice == "negative_duration":
            flow_duration = -100.0
        elif noise_choice == "missing":
            fwd_pkt_len_mean = None

    return {
        "flow_duration": flow_duration,
        "tot_fwd_pkts": tot_fwd_pkts,
        "tot_bwd_pkts": tot_bwd_pkts,
        "tot_len_fwd_pkts": tot_len_fwd_pkts,
        "tot_len_bwd_pkts": tot_len_bwd_pkts,
        "fwd_pkt_len_mean": fwd_pkt_len_mean,
        "bwd_pkt_len_mean": bwd_pkt_len_mean,
        "flow_bytes_s": flow_bytes_s,
        "flow_pkts_s": flow_pkts_s,
        "flow_iat_mean": flow_iat_mean,
        "flow_iat_std": flow_iat_std,
        "fwd_iat_mean": fwd_iat_mean,
        "bwd_iat_mean": bwd_iat_mean,
        "syn_flag_cnt": syn_flag_cnt,
        "rst_flag_cnt": rst_flag_cnt,
        "psh_flag_cnt": psh_flag_cnt,
        "ack_flag_cnt": ack_flag_cnt,
        "urg_flag_cnt": urg_flag_cnt,
        "down_up_ratio": down_up_ratio,
        "pkt_size_avg": pkt_size_avg,
        "init_fwd_win_byts": init_fwd_win_byts,
        "init_bwd_win_byts": init_bwd_win_byts,
        "label": attack_type
    }

def generate_cicids_dataset(output_path="dataset/raw_traffic.csv", total_samples=6000, seed=42):
    """
    Generates a full simulated CIC-IDS dataset with realistic class distributions.
    """
    random.seed(seed)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Class distribution ratio (Benign 50%, Attacks 50% distributed)
    distribution = [
        ("BENIGN", int(total_samples * 0.50)),
        ("DDoS_LOIC", int(total_samples * 0.15)),
        ("PortScan_Nmap", int(total_samples * 0.12)),
        ("SSH_BruteForce", int(total_samples * 0.08)),
        ("Botnet_Ares", int(total_samples * 0.08)),
        ("WebAttack_SQLi", int(total_samples * 0.07)),
    ]

    records = []
    for attack_type, count in distribution:
        for _ in range(count):
            records.append(generate_sample(attack_type, inject_noise=True))

    random.shuffle(records)

    fieldnames = [
        "flow_duration", "tot_fwd_pkts", "tot_bwd_pkts", "tot_len_fwd_pkts", "tot_len_bwd_pkts",
        "fwd_pkt_len_mean", "bwd_pkt_len_mean", "flow_bytes_s", "flow_pkts_s",
        "flow_iat_mean", "flow_iat_std", "fwd_iat_mean", "bwd_iat_mean",
        "syn_flag_cnt", "rst_flag_cnt", "psh_flag_cnt", "ack_flag_cnt", "urg_flag_cnt",
        "down_up_ratio", "pkt_size_avg", "init_fwd_win_byts", "init_bwd_win_byts", "label"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            writer.writerow(r)

    print(f"[+] Successfully generated {len(records)} CIC-IDS flow records saved to '{output_path}'.")
    return output_path

if __name__ == "__main__":
    generate_cicids_dataset()
