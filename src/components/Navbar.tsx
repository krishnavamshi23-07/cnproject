import React from 'react';
import { ShieldCheck, Server, RefreshCw, Play, Sliders, Database, ShieldAlert, Cpu } from 'lucide-react';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  isSimulating: boolean;
  onRunSimulation: () => void;
  onReset: () => void;
  currentRound: number;
  totalRounds: number;
  globalAcc: number;
  privacyEnabled: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  isSimulating,
  onRunSimulation,
  onReset,
  currentRound,
  totalRounds,
  globalAcc,
  privacyEnabled,
}) => {
  const tabs = [
    { id: 'topology', label: 'Subnet Topology & Nodes', icon: Server },
    { id: 'convergence', label: 'Convergence & Training', icon: Sliders },
    { id: 'confusion', label: 'Confusion Matrix & Classes', icon: ShieldAlert },
    { id: 'benchmarks', label: 'Centralized vs FL Benchmark', icon: Database },
    { id: 'inspector', label: 'Live Flow Inspector', icon: Cpu },
  ];

  return (
    <header className="bg-slate-900 border-b border-slate-800 text-white sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Project Title */}
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-indigo-600 rounded-lg shadow-md shadow-indigo-500/20">
              <ShieldCheck className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h1 className="font-bold text-lg text-slate-100 tracking-tight">
                  Federated Learning Campus IDS
                </h1>
                <span className="bg-indigo-950 text-indigo-300 border border-indigo-700/50 text-xs px-2 py-0.5 rounded-full font-mono">
                  FedAvg v1.0
                </span>
              </div>
              <p className="text-xs text-slate-400">
                Privacy-Preserving Collaborative Intrusion Detection Simulation Across 4 Subnets
              </p>
            </div>
          </div>

          {/* Quick Realtime Telemetry Pills */}
          <div className="hidden lg:flex items-center space-x-3 text-xs">
            <div className="bg-slate-800/80 border border-slate-700 px-3 py-1.5 rounded-lg flex items-center space-x-2">
              <span className="text-slate-400">Round:</span>
              <span className="font-mono font-semibold text-emerald-400">{currentRound}/{totalRounds}</span>
            </div>

            <div className="bg-slate-800/80 border border-slate-700 px-3 py-1.5 rounded-lg flex items-center space-x-2">
              <span className="text-slate-400">Global Acc:</span>
              <span className="font-mono font-semibold text-cyan-400">{(globalAcc * 100).toFixed(1)}%</span>
            </div>

            <div className="bg-slate-800/80 border border-slate-700 px-3 py-1.5 rounded-lg flex items-center space-x-2">
              <span className="text-slate-400">DP Privacy:</span>
              <span className={`font-mono font-semibold ${privacyEnabled ? 'text-amber-400' : 'text-slate-400'}`}>
                {privacyEnabled ? 'Active (σ=0.12)' : 'Disabled'}
              </span>
            </div>

            <button
              onClick={onRunSimulation}
              disabled={isSimulating}
              className={`px-3 py-1.5 rounded-lg font-medium text-xs flex items-center space-x-1.5 transition-all shadow-sm ${
                isSimulating
                  ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
                  : 'bg-emerald-600 hover:bg-emerald-500 text-white shadow-emerald-600/30'
              }`}
            >
              <Play className={`w-3.5 h-3.5 ${isSimulating ? 'animate-spin' : ''}`} />
              <span>{isSimulating ? 'Training FL...' : 'Run Simulation'}</span>
            </button>

            <button
              onClick={onReset}
              disabled={isSimulating}
              className="p-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg text-slate-300 transition-colors"
              title="Reset Simulation State"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex space-x-1 overflow-x-auto pb-2 border-t border-slate-800/60 pt-2 scrollbar-none">
          {tabs.map((t) => {
            const Icon = t.icon;
            const isActive = activeTab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setActiveTab(t.id)}
                className={`flex items-center space-x-2 px-3.5 py-1.5 rounded-md text-xs font-medium whitespace-nowrap transition-all ${
                  isActive
                    ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-600/30'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{t.label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
};
