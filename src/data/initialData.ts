import { SubnetNode, RoundMetric, ExperimentSummary, PersonalizationResult, NetworkFlowSample } from '../types';

export const INITIAL_SUBNETS: SubnetNode[] = [
  {
    id: 'client_A',
    name: 'Building A - CS & Data Center',
    subnet_ip: '10.10.10.0/24',
    dominant_attacks: ['DDoS_LOIC', 'PortScan_Nmap'],
    benign_ratio: 0.35,
    traffic_profile: 'High-throughput web servers, compute cluster, heavy SYN floods',
    total_samples: 1000,
    status: 'ONLINE_HEALTHY',
    local_accuracy: 0.942,
    personalized_accuracy: 0.978,
    local_loss: 0.185,
    recent_packet_rate: 1420
  },
  {
    id: 'client_B',
    name: 'Building B - Admin & Finance',
    subnet_ip: '10.10.20.0/24',
    dominant_attacks: ['SSH_BruteForce', 'WebAttack_SQLi'],
    benign_ratio: 0.65,
    traffic_profile: 'ERP portals, SQL database backends, authenticated employee logins',
    total_samples: 1000,
    status: 'ONLINE_HEALTHY',
    local_accuracy: 0.931,
    personalized_accuracy: 0.969,
    local_loss: 0.210,
    recent_packet_rate: 680
  },
  {
    id: 'client_C',
    name: 'Building C - Eng & IoT Labs',
    subnet_ip: '10.10.30.0/24',
    dominant_attacks: ['Botnet_Ares', 'PortScan_Nmap'],
    benign_ratio: 0.40,
    traffic_profile: 'Embedded sensor telemetry, robotics controllers, periodic C2 traffic',
    total_samples: 1000,
    status: 'ONLINE_HEALTHY',
    local_accuracy: 0.915,
    personalized_accuracy: 0.954,
    local_loss: 0.245,
    recent_packet_rate: 920
  },
  {
    id: 'client_D',
    name: 'Building D - Dorms & Wi-Fi',
    subnet_ip: '10.10.40.0/24',
    dominant_attacks: ['DDoS_LOIC', 'Botnet_Ares', 'SSH_BruteForce'],
    benign_ratio: 0.25,
    traffic_profile: 'Unmanaged BYOD devices, high-entropy P2P streaming, diverse attacks',
    total_samples: 1000,
    status: 'STRAGGLER_DELAYED',
    delay_sec: 1.8,
    local_accuracy: 0.887,
    personalized_accuracy: 0.941,
    local_loss: 0.298,
    recent_packet_rate: 2150
  }
];

export const INITIAL_BENCHMARK_EXPERIMENTS: ExperimentSummary[] = [
  {
    experiment_name: 'Centralized Baseline (All Subnets Merged)',
    model_type: 'Centralized Baseline',
    accuracy: 0.9625,
    precision: 0.9580,
    recall: 0.9592,
    f1_score: 0.9586,
    fpr: 0.0210,
    training_time_sec: 14.2,
    total_rounds: 30,
    privacy_enabled: false,
    straggler_enabled: false,
    communication_kb: 400.0,
    history: [
      { round: 1, participating_clients: 4, total_clients: 4, accuracy: 0.612, precision: 0.590, recall: 0.580, f1_score: 0.585, fpr: 0.120, duration_sec: 0.45, cum_comm_kb: 400 },
      { round: 2, participating_clients: 4, total_clients: 4, accuracy: 0.745, precision: 0.730, recall: 0.725, f1_score: 0.727, fpr: 0.085, duration_sec: 0.46, cum_comm_kb: 400 },
      { round: 3, participating_clients: 4, total_clients: 4, accuracy: 0.832, precision: 0.820, recall: 0.815, f1_score: 0.817, fpr: 0.055, duration_sec: 0.46, cum_comm_kb: 400 },
      { round: 4, participating_clients: 4, total_clients: 4, accuracy: 0.884, precision: 0.875, recall: 0.870, f1_score: 0.872, fpr: 0.042, duration_sec: 0.47, cum_comm_kb: 400 },
      { round: 5, participating_clients: 4, total_clients: 4, accuracy: 0.918, precision: 0.910, recall: 0.905, f1_score: 0.907, fpr: 0.035, duration_sec: 0.47, cum_comm_kb: 400 },
      { round: 6, participating_clients: 4, total_clients: 4, accuracy: 0.935, precision: 0.928, recall: 0.925, f1_score: 0.926, fpr: 0.029, duration_sec: 0.48, cum_comm_kb: 400 },
      { round: 7, participating_clients: 4, total_clients: 4, accuracy: 0.948, precision: 0.942, recall: 0.940, f1_score: 0.941, fpr: 0.025, duration_sec: 0.47, cum_comm_kb: 400 },
      { round: 8, participating_clients: 4, total_clients: 4, accuracy: 0.955, precision: 0.950, recall: 0.948, f1_score: 0.949, fpr: 0.023, duration_sec: 0.48, cum_comm_kb: 400 },
      { round: 9, participating_clients: 4, total_clients: 4, accuracy: 0.959, precision: 0.954, recall: 0.955, f1_score: 0.954, fpr: 0.022, duration_sec: 0.48, cum_comm_kb: 400 },
      { round: 10, participating_clients: 4, total_clients: 4, accuracy: 0.9625, precision: 0.958, recall: 0.9592, f1_score: 0.9586, fpr: 0.0210, duration_sec: 0.48, cum_comm_kb: 400 }
    ],
    confusion_matrix: [
      [570, 4, 3, 5, 2, 4],
      [3, 172, 1, 0, 0, 0],
      [4, 0, 136, 1, 0, 0],
      [2, 0, 1, 90, 1, 0],
      [3, 0, 1, 0, 89, 1],
      [2, 0, 0, 1, 0, 79]
    ]
  },
  {
    experiment_name: 'Standard FedAvg (Non-IID Campus Subnets)',
    model_type: 'Standard FedAvg',
    accuracy: 0.9446,
    precision: 0.9410,
    recall: 0.9385,
    f1_score: 0.9397,
    fpr: 0.0290,
    training_time_sec: 18.6,
    total_rounds: 10,
    privacy_enabled: false,
    straggler_enabled: false,
    communication_kb: 118.16,
    history: [
      { round: 1, participating_clients: 4, total_clients: 4, accuracy: 0.584, precision: 0.560, recall: 0.550, f1_score: 0.555, fpr: 0.145, duration_sec: 1.82, cum_comm_kb: 11.82 },
      { round: 2, participating_clients: 4, total_clients: 4, accuracy: 0.718, precision: 0.700, recall: 0.690, f1_score: 0.695, fpr: 0.095, duration_sec: 1.84, cum_comm_kb: 23.63 },
      { round: 3, participating_clients: 4, total_clients: 4, accuracy: 0.805, precision: 0.790, recall: 0.785, f1_score: 0.787, fpr: 0.068, duration_sec: 1.85, cum_comm_kb: 35.45 },
      { round: 4, participating_clients: 4, total_clients: 4, accuracy: 0.862, precision: 0.850, recall: 0.845, f1_score: 0.847, fpr: 0.052, duration_sec: 1.87, cum_comm_kb: 47.26 },
      { round: 5, participating_clients: 4, total_clients: 4, accuracy: 0.895, precision: 0.888, recall: 0.880, f1_score: 0.884, fpr: 0.043, duration_sec: 1.86, cum_comm_kb: 59.08 },
      { round: 6, participating_clients: 4, total_clients: 4, accuracy: 0.916, precision: 0.908, recall: 0.905, f1_score: 0.906, fpr: 0.038, duration_sec: 1.88, cum_comm_kb: 70.90 },
      { round: 7, participating_clients: 4, total_clients: 4, accuracy: 0.929, precision: 0.922, recall: 0.919, f1_score: 0.920, fpr: 0.034, duration_sec: 1.85, cum_comm_kb: 82.71 },
      { round: 8, participating_clients: 4, total_clients: 4, accuracy: 0.936, precision: 0.930, recall: 0.928, f1_score: 0.929, fpr: 0.031, duration_sec: 1.87, cum_comm_kb: 94.53 },
      { round: 9, participating_clients: 4, total_clients: 4, accuracy: 0.941, precision: 0.936, recall: 0.934, f1_score: 0.935, fpr: 0.030, duration_sec: 1.86, cum_comm_kb: 106.34 },
      { round: 10, participating_clients: 4, total_clients: 4, accuracy: 0.9446, precision: 0.941, recall: 0.9385, f1_score: 0.9397, fpr: 0.0290, duration_sec: 1.86, cum_comm_kb: 118.16 }
    ],
    confusion_matrix: [
      [561, 7, 5, 6, 4, 5],
      [5, 169, 2, 0, 0, 0],
      [6, 1, 132, 2, 0, 0],
      [3, 0, 2, 88, 1, 0],
      [4, 0, 1, 0, 87, 2],
      [3, 0, 0, 2, 0, 77]
    ]
  },
  {
    experiment_name: 'Privacy-Preserving FedAvg (DP Noise σ=0.12)',
    model_type: 'Differential Privacy FedAvg',
    accuracy: 0.9216,
    precision: 0.9150,
    recall: 0.9120,
    f1_score: 0.9135,
    fpr: 0.0410,
    training_time_sec: 19.1,
    total_rounds: 10,
    privacy_enabled: true,
    noise_multiplier: 0.12,
    straggler_enabled: false,
    communication_kb: 118.16,
    privacy_budget: {
      epsilon: 3.48,
      delta: 0.00001,
      noise_multiplier: 0.12,
      status: 'DP Active (ε ≈ 3.48, δ = 1e-05)'
    },
    confusion_matrix: [
      [550, 10, 8, 8, 6, 6],
      [7, 165, 4, 0, 0, 0],
      [8, 2, 128, 3, 0, 0],
      [5, 0, 3, 85, 1, 0],
      [6, 0, 2, 0, 84, 2],
      [4, 0, 0, 3, 1, 74]
    ]
  },
  {
    experiment_name: 'Straggler & Dropout FedAvg (15% Drop, 30% Delay)',
    model_type: 'Straggler Resilient FedAvg',
    accuracy: 0.9182,
    precision: 0.9120,
    recall: 0.9090,
    f1_score: 0.9105,
    fpr: 0.0440,
    training_time_sec: 24.8,
    total_rounds: 10,
    privacy_enabled: false,
    straggler_enabled: true,
    communication_kb: 100.44,
    confusion_matrix: [
      [546, 12, 9, 8, 7, 6],
      [8, 164, 4, 0, 0, 0],
      [9, 2, 127, 3, 0, 0],
      [6, 0, 3, 84, 1, 0],
      [6, 0, 2, 0, 84, 2],
      [5, 0, 0, 3, 1, 73]
    ]
  }
];

export const INITIAL_PERSONALIZATION: PersonalizationResult[] = [
  {
    client_id: 'client_A',
    name: 'Building A - CS & Data Center',
    subnet_ip: '10.10.10.0/24',
    dominant_attacks: ['DDoS_LOIC', 'PortScan_Nmap'],
    before_accuracy: 0.942,
    before_f1: 0.938,
    personalized_accuracy: 0.978,
    personalized_f1: 0.975,
    accuracy_gain_pct: 3.6
  },
  {
    client_id: 'client_B',
    name: 'Building B - Admin & Finance',
    subnet_ip: '10.10.20.0/24',
    dominant_attacks: ['SSH_BruteForce', 'WebAttack_SQLi'],
    before_accuracy: 0.931,
    before_f1: 0.925,
    personalized_accuracy: 0.969,
    personalized_f1: 0.965,
    accuracy_gain_pct: 3.8
  },
  {
    client_id: 'client_C',
    name: 'Building C - Eng & IoT Labs',
    subnet_ip: '10.10.30.0/24',
    dominant_attacks: ['Botnet_Ares', 'PortScan_Nmap'],
    before_accuracy: 0.915,
    before_f1: 0.908,
    personalized_accuracy: 0.954,
    personalized_f1: 0.950,
    accuracy_gain_pct: 3.9
  },
  {
    client_id: 'client_D',
    name: 'Building D - Dorms & Wi-Fi',
    subnet_ip: '10.10.40.0/24',
    dominant_attacks: ['DDoS_LOIC', 'Botnet_Ares', 'SSH_BruteForce'],
    before_accuracy: 0.887,
    before_f1: 0.880,
    personalized_accuracy: 0.941,
    personalized_f1: 0.936,
    accuracy_gain_pct: 5.4
  }
];

export const CLASS_NAMES = [
  'BENIGN',
  'DDoS_LOIC',
  'PortScan_Nmap',
  'SSH_BruteForce',
  'Botnet_Ares',
  'WebAttack_SQLi'
];
