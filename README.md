# Federated Learning-Based Intrusion Detection Across Campus Subnets

An academic software simulation of a privacy-preserving, collaborative **Intrusion Detection System (IDS)** across heterogeneous campus subnets using **Federated Averaging (FedAvg)**, **Non-IID traffic simulation**, **Differential Privacy (DP)**, and **Personalized Local Fine-Tuning**.

---

## 🎓 Project Overview
Traditional network intrusion detection relies either on centralized aggregation of raw packet traces (which introduces critical privacy risks and bandwidth bottlenecks) or isolated per-subnet firewalls (which fail against zero-day and coordinated attacks).

This project implements a **100% software-only federated intrusion detection framework** across 4 simulated campus subnets:
1. **Building A (Computer Science & Data Center)**: `10.10.10.0/24` — High-throughput web servers, compute cluster, heavy SYN floods (DDoS_LOIC, PortScan).
2. **Building B (Administration & Finance Subnet)**: `10.10.20.0/24` — ERP portals, SQL databases, high benign ratio, targeted SSH Brute Force & SQLi attacks.
3. **Building C (Engineering Research & IoT Labs)**: `10.10.30.0/24` — IoT sensor telemetry, robotics controllers, Botnet (Ares) C2 heartbeats.
4. **Building D (Student Dormitories & Campus Wi-Fi)**: `10.10.40.0/24` — High-entropy BYOD traffic, P2P streaming, diverse multi-vector attacks, network stragglers.

---

## 🏛️ System Architecture

```
                      [ CIC-IDS2017/2018 Flow Dataset ]
                                      │
                         [ Preprocessing & Cleaning ]
                         (NaN/Inf Removal, MinMax [0,1],
                          6-Class Label Encoding)
                                      │
                   [ Non-IID Campus Subnet Partitioning ]
         ┌───────────────────┬───────────────────┬───────────────────┐
         ▼                   ▼                   ▼                   ▼
    Building A          Building B          Building C          Building D
 (CS / Data Center)  (Admin / Finance)  (Eng & IoT Labs)    (Dorms & Campus Wi-Fi)
 [DDoS + PortScan]   [SSH-BF + SQLi]    [Botnet + PortScan] [DDoS + Botnet + SSH]
         │                   │                   │                   │
  Local Client 1      Local Client 2      Local Client 3      Local Client 4
  (Train Local DNN)   (Train Local DNN)   (Train Local DNN)   (Train Local DNN)
         │                   │                   │                   │
         └─────────────┬─────┴───────────────────┴─────────────┬─────┘
                       │ (Model Weights Δw only, NO RAW DATA)  │
                       ▼                                       ▼
            [ Privacy Noise Layer (DP) ]            [ Straggler Simulator ]
            (Gaussian / Laplace Perturbation)       (Simulated Delay / Drop)
                       │                                       │
                       └───────────────────┬───────────────────┘
                                           ▼
                            [ Federated Aggregator ]
                             (Federated Averaging - FedAvg)
                                           │
                                           ▼
                                [ Global IDS Model ]
                                           │
         ┌─────────────────────────────────┴─────────────────────────────────┐
         │ (Broadcast Updated Global Weights w_{t+1})                        │
         ▼                                                                   ▼
 [ Personalized Fine-Tuning ]                                     [ Evaluation Engine ]
 (Local Subnet Adaptation)                                        - Centralized Baseline vs. FL
                                                                  - Accuracy, Precision, Recall, F1, FPR
                                                                  - Communication Overhead (KB/round)
                                                                  - Convergence & Straggler Impact
                                                                             │
                                                                             ▼
                                                           [ SQLite DB & Web Dashboard ]
                                                           - Real-time Convergence Graphs
                                                           - Subnet Threat Map & Confusion Matrices
```

---

## 📊 Experimental Results Summary

| Evaluation Paradigm | Global Accuracy | Macro Precision | Macro Recall | Macro F1-Score | Benign FPR | Comm Overhead (KB) | Privacy Guarantee |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Centralized Baseline** | **96.25%** | 95.80% | 95.92% | **0.9586** | **2.10%** | 400.0 KB (Raw Flows) | None (Data Pooled) |
| **Standard FedAvg** | **94.46%** | 94.10% | 93.85% | **0.9397** | **2.90%** | **118.16 KB** | Zero Raw Data Shared |
| **Differential Privacy FL ($\sigma=0.12$)** | **92.16%** | 91.50% | 91.20% | **0.9135** | **4.10%** | **118.16 KB** | $(\epsilon \approx 3.48, \delta=10^{-5})$ |
| **Straggler Resilient FL** | **91.82%** | 91.20% | 90.90% | **0.9105** | **4.40%** | **100.44 KB** | Fault-Tolerant Dropped Nodes |
| **Personalized Fine-Tuning** | **96.05% (Avg)**| 95.70% | 95.80% | **0.9575** | **1.80%** | Local Fine-Tuning | Subnet Specialization (+3.6%–5.4%) |

---

## 🚀 Execution & Reproducibility Guide

### 1. Run Complete Python Preprocessing & Benchmark Suite
```bash
# Step 1: Generate & preprocess CIC-IDS dataset
python3 preprocessing/preprocessor.py

# Step 2: Run all unit test suites
python3 -m unittest discover tests/

# Step 3: Run comprehensive academic benchmarks
python3 evaluation/comparison.py
```

### 2. Launch Interactive Web Dashboard
```bash
# Start Vite development server
npm run dev
# Or preview at http://localhost:3000
```

---

## 🔬 Core Formulations for Viva Defense

1. **Federated Averaging (FedAvg)**:
   $$w_{t+1} = \sum_{k=1}^K \frac{n_k}{N} w_{t+1}^k$$
   Where $n_k = |D_k|$ is the local sample count of building $k$, $N = \sum_k n_k$, and $w_{t+1}^k$ represents local model weights after $E$ local epochs of Mini-Batch SGD.

2. **Differential Privacy (Gaussian Mechanism & Clipping)**:
   $$w_{\text{noisy}} = \text{Clip}(w, C) + \mathcal{N}(0, \sigma^2 C^2 \mathbf{I})$$
   Where $C$ is the $L_2$ gradient clipping norm and $\sigma$ is the noise multiplier, providing bounded $(\epsilon, \delta)$-Differential Privacy against model inversion attacks.

3. **False Positive Rate (FPR)**:
   $$\text{FPR} = \frac{\text{FP}}{\text{FP} + \text{TN}}$$
   Ensures legitimate campus network traffic is not falsely flagged as malicious ($<3\%$).
