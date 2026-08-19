/**
 * Type definitions for Federated Learning Campus IDS Dashboard
 */

export interface SubnetNode {
  id: string;
  name: string;
  subnet_ip: string;
  dominant_attacks: string[];
  benign_ratio: number;
  traffic_profile: string;
  total_samples: number;
  status: 'ONLINE_HEALTHY' | 'STRAGGLER_DELAYED' | 'DROPPED_OFFLINE';
  delay_sec?: number;
  local_accuracy: number;
  personalized_accuracy?: number;
  local_loss: number;
  recent_packet_rate: number;
}

export interface RoundMetric {
  round: number;
  participating_clients: number;
  total_clients: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  fpr: number;
  duration_sec: number;
  cum_comm_kb: number;
}

export interface PerClassMetric {
  tp: number;
  fp: number;
  fn: number;
  tn: number;
  support: number;
  precision: number;
  recall: number;
  f1_score: number;
  fpr: number;
}

export interface ExperimentSummary {
  experiment_name: string;
  model_type: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  fpr: number;
  training_time_sec: number;
  total_rounds: number;
  privacy_enabled: boolean;
  noise_multiplier?: number;
  straggler_enabled: boolean;
  communication_kb: number;
  history?: RoundMetric[];
  confusion_matrix?: number[][];
  per_class?: Record<string, PerClassMetric>;
  class_labels?: string[];
  privacy_budget?: {
    epsilon: number;
    delta: number;
    noise_multiplier: number;
    status: string;
  };
}

export interface PersonalizationResult {
  client_id: string;
  name: string;
  subnet_ip: string;
  dominant_attacks: string[];
  before_accuracy: number;
  before_f1: number;
  personalized_accuracy: number;
  personalized_f1: number;
  accuracy_gain_pct: number;
}

export interface NetworkFlowSample {
  id: string;
  source_subnet: string;
  flow_duration: number;
  tot_fwd_pkts: number;
  tot_bwd_pkts: number;
  flow_bytes_s: number;
  syn_flag_cnt: number;
  ack_flag_cnt: number;
  pkt_size_avg: number;
  true_label: string;
  predicted_label: string;
  confidence: number;
  probabilities: Record<string, number>;
  timestamp: string;
}
