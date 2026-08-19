import React from 'react';
import { SubnetNode } from '../types';
import { Server, Activity, ShieldAlert, Wifi, Cpu, Lock, AlertTriangle, CheckCircle2, RefreshCw, Zap } from 'lucide-react';

interface SubnetTopologyProps {
  subnets: SubnetNode[];
  currentRound: number;
  totalRounds: number;
  isSimulating: boolean;
  onPersonalizeAll: () => void;
  onToggleStraggler: (id: string) => void;
  privacyEnabled: boolean;
  setPrivacyEnabled: (enabled: boolean) => void;
  stragglerEnabled: boolean;
  setStragglerEnabled: (enabled: boolean) => void;
}

export const SubnetTopology: React.FC<SubnetTopologyProps> = ({
  subnets,
  currentRound,
  totalRounds,
  isSimulating,
  onPersonalizeAll,
  onToggleStraggler,
  privacyEnabled,
  setPrivacyEnabled,
  stragglerEnabled,
  setStragglerEnabled,
}) => {
  return (
    <div className="space-y-6">
      {/* Top Banner Control Panel */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Server className="w-5 h-5 text-indigo-400" />
              Simulated Campus Network Topology (4 Virtual Subnets)
            </h2>
            <p className="text-xs text-slate-400 mt-1 max-w-2xl">
              Each building operates an isolated Local IDS model trained on its private subnet traffic.
              Only model parameter weights (3,750 floats ≈ 14.77 KB) are exchanged with the FedAvg aggregator.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {/* DP Toggle */}
            <button
              onClick={() => setPrivacyEnabled(!privacyEnabled)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium border flex items-center gap-1.5 transition-all ${
                privacyEnabled
                  ? 'bg-amber-950/60 border-amber-600 text-amber-300 shadow-sm shadow-amber-600/20'
                  : 'bg-slate-800 border-slate-700 text-slate-400 hover:text-slate-200'
              }`}
            >
              <Lock className="w-3.5 h-3.5" />
              <span>DP Noise: {privacyEnabled ? 'ON (σ=0.12)' : 'OFF'}</span>
            </button>

            {/* Straggler Toggle */}
            <button
              onClick={() => setStragglerEnabled(!stragglerEnabled)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium border flex items-center gap-1.5 transition-all ${
                stragglerEnabled
                  ? 'bg-orange-950/60 border-orange-600 text-orange-300 shadow-sm shadow-orange-600/20'
                  : 'bg-slate-800 border-slate-700 text-slate-400 hover:text-slate-200'
              }`}
            >
              <AlertTriangle className="w-3.5 h-3.5" />
              <span>Stragglers: {stragglerEnabled ? 'ON (15% Drop)' : 'OFF'}</span>
            </button>

            {/* Personalization Trigger */}
            <button
              onClick={onPersonalizeAll}
              disabled={isSimulating}
              className="px-3 py-1.5 rounded-lg text-xs font-medium bg-indigo-600 hover:bg-indigo-500 text-white flex items-center gap-1.5 transition-all shadow-sm shadow-indigo-600/30"
            >
              <Zap className="w-3.5 h-3.5" />
              <span>Fine-Tune Personalized Models</span>
            </button>
          </div>
        </div>
      </div>

      {/* Campus Map & Central Aggregator Hub */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Columns: 4 Subnet Cards */}
        <div className="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-4">
          {subnets.map((subnet) => {
            const isOnline = subnet.status === 'ONLINE_HEALTHY';
            const isStraggler = subnet.status === 'STRAGGLER_DELAYED';
            const isDropped = subnet.status === 'DROPPED_OFFLINE';

            return (
              <div
                key={subnet.id}
                className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex flex-col justify-between hover:border-slate-700 transition-all shadow-md relative overflow-hidden"
              >
                {/* Active Transfer Glow Animation */}
                {isSimulating && isOnline && (
                  <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-cyan-500 via-indigo-500 to-emerald-500 animate-pulse" />
                )}

                <div>
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center space-x-2">
                        <span className="font-mono text-xs font-bold text-indigo-400 bg-indigo-950/80 px-2 py-0.5 rounded border border-indigo-800/40">
                          {subnet.subnet_ip}
                        </span>
                        <span
                          className={`text-xs px-2 py-0.5 rounded-full font-medium flex items-center gap-1 ${
                            isOnline
                              ? 'bg-emerald-950 text-emerald-300 border border-emerald-800/50'
                              : isStraggler
                              ? 'bg-amber-950 text-amber-300 border border-amber-800/50'
                              : 'bg-rose-950 text-rose-300 border border-rose-800/50'
                          }`}
                        >
                          {isOnline ? (
                            <CheckCircle2 className="w-3 h-3" />
                          ) : isStraggler ? (
                            <AlertTriangle className="w-3 h-3" />
                          ) : (
                            <AlertTriangle className="w-3 h-3" />
                          )}
                          {isOnline ? 'Online' : isStraggler ? 'Straggler (+1.8s)' : 'Dropped'}
                        </span>
                      </div>
                      <h3 className="font-bold text-sm text-slate-100 mt-2">{subnet.name}</h3>
                    </div>

                    <button
                      onClick={() => onToggleStraggler(subnet.id)}
                      className="text-xs text-slate-400 hover:text-amber-400 p-1 hover:bg-slate-800 rounded transition-colors"
                      title="Simulate Straggler Latency"
                    >
                      <Zap className="w-4 h-4" />
                    </button>
                  </div>

                  <p className="text-xs text-slate-400 mt-2 leading-relaxed">{subnet.traffic_profile}</p>

                  {/* Dominant Attack Chips */}
                  <div className="mt-3">
                    <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">
                      Dominant Threat Vectors (Non-IID Skew):
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {subnet.dominant_attacks.map((att) => (
                        <span
                          key={att}
                          className="bg-rose-950/70 border border-rose-800/60 text-rose-300 text-[11px] font-mono px-2 py-0.5 rounded"
                        >
                          {att}
                        </span>
                      ))}
                      <span className="bg-slate-800 text-slate-300 text-[11px] font-mono px-2 py-0.5 rounded border border-slate-700">
                        {Math.round(subnet.benign_ratio * 100)}% Benign
                      </span>
                    </div>
                  </div>
                </div>

                {/* Subnet Metrics Footer */}
                <div className="mt-4 pt-3 border-t border-slate-800/80 grid grid-cols-3 gap-2 text-center text-xs">
                  <div className="bg-slate-950/60 rounded p-1.5 border border-slate-800">
                    <span className="text-slate-400 block text-[10px]">Flow Samples</span>
                    <span className="font-mono font-semibold text-slate-200">{subnet.total_samples}</span>
                  </div>
                  <div className="bg-slate-950/60 rounded p-1.5 border border-slate-800">
                    <span className="text-slate-400 block text-[10px]">Global Model Acc</span>
                    <span className="font-mono font-semibold text-cyan-400">{(subnet.local_accuracy * 100).toFixed(1)}%</span>
                  </div>
                  <div className="bg-slate-950/60 rounded p-1.5 border border-slate-800">
                    <span className="text-slate-400 block text-[10px]">Personalized Acc</span>
                    <span className="font-mono font-semibold text-emerald-400">
                      {subnet.personalized_accuracy ? `${(subnet.personalized_accuracy * 100).toFixed(1)}%` : '—'}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Right Column: Central FedAvg Aggregator Hub & Live Status */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg flex flex-col justify-between">
          <div>
            <div className="flex items-center space-x-2 text-indigo-400 mb-2">
              <Cpu className="w-5 h-5" />
              <span className="text-xs font-mono font-semibold uppercase tracking-wider">Campus FL Central Server</span>
            </div>
            <h3 className="text-base font-bold text-slate-100">Federated Aggregator (FedAvg)</h3>
            <p className="text-xs text-slate-400 mt-1">
              Aggregates client model weights via weighted average:
              <br />
              <span className="font-mono text-indigo-300 block my-1 bg-slate-950 p-1.5 rounded border border-slate-800 text-[11px]">
                w_(t+1) = Σ (n_k / N) · w_(t+1)^k
              </span>
            </p>

            <div className="space-y-3 mt-4 text-xs">
              <div className="flex justify-between items-center py-1.5 border-b border-slate-800">
                <span className="text-slate-400">Model Architecture:</span>
                <span className="font-mono text-slate-200">MLP (22 → 64 → 32 → 6)</span>
              </div>
              <div className="flex justify-between items-center py-1.5 border-b border-slate-800">
                <span className="text-slate-400">Total Trainable Parameters:</span>
                <span className="font-mono text-indigo-300 font-semibold">3,750 Float32</span>
              </div>
              <div className="flex justify-between items-center py-1.5 border-b border-slate-800">
                <span className="text-slate-400">Payload per Client Update:</span>
                <span className="font-mono text-emerald-400 font-semibold">14.77 KB</span>
              </div>
              <div className="flex justify-between items-center py-1.5 border-b border-slate-800">
                <span className="text-slate-400">Raw Data Sent:</span>
                <span className="font-mono text-emerald-400 font-bold">0.00 KB (100% Private)</span>
              </div>
              <div className="flex justify-between items-center py-1.5 border-b border-slate-800">
                <span className="text-slate-400">DP Gaussian Mechanism:</span>
                <span className={`font-mono ${privacyEnabled ? 'text-amber-400' : 'text-slate-500'}`}>
                  {privacyEnabled ? 'σ = 0.12 (ε ≈ 3.48)' : 'Disabled'}
                </span>
              </div>
            </div>
          </div>

          {/* Aggregator Status Box */}
          <div className="mt-5 p-3 rounded-lg bg-slate-950 border border-slate-800">
            <div className="flex items-center justify-between text-xs mb-1.5">
              <span className="text-slate-400 font-medium">Training Progress</span>
              <span className="font-mono text-indigo-400">{currentRound}/{totalRounds} Rounds</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
              <div
                className="bg-indigo-600 h-2 rounded-full transition-all duration-500"
                style={{ width: `${(currentRound / totalRounds) * 100}%` }}
              />
            </div>
            <div className="flex justify-between items-center text-[10px] text-slate-500 mt-2">
              <span>Bandwidth: {(currentRound * 11.82).toFixed(1)} KB</span>
              <span>4 Connected Subnets</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
