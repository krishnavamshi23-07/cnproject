import React from 'react';
import { ExperimentSummary, PersonalizationResult } from '../types';
import { Database, Download, CheckCircle2, Shield, AlertTriangle, ArrowUpRight, Cpu } from 'lucide-react';

interface BenchmarkComparisonTableProps {
  experiments: ExperimentSummary[];
  personalizations: PersonalizationResult[];
  onExportCSV: () => void;
  onExportJSON: () => void;
}

export const BenchmarkComparisonTable: React.FC<BenchmarkComparisonTableProps> = ({
  experiments,
  personalizations,
  onExportCSV,
  onExportJSON,
}) => {
  return (
    <div className="space-y-6">
      {/* Table Header & Export Actions */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Database className="w-5 h-5 text-indigo-400" />
              Centralized vs Federated Experimental Benchmark Matrix
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Empirical validation across all 5 evaluation paradigms on the balanced CIC-IDS validation benchmark.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={onExportCSV}
              className="px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 flex items-center space-x-1.5 transition-all shadow-sm"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export CSV Report</span>
            </button>

            <button
              onClick={onExportJSON}
              className="px-3 py-1.5 rounded-lg text-xs font-medium bg-indigo-600 hover:bg-indigo-500 text-white flex items-center space-x-1.5 transition-all shadow-sm shadow-indigo-600/30"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export JSON Telemetry</span>
            </button>
          </div>
        </div>
      </div>

      {/* Main Benchmark Comparison Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead>
              <tr className="bg-slate-950/80 border-b border-slate-800 text-slate-400 text-[11px]">
                <th className="py-3 px-4 font-semibold">Evaluation Paradigm</th>
                <th className="py-3 px-3 font-semibold text-center">Global Acc</th>
                <th className="py-3 px-3 font-semibold text-center">Macro Precision</th>
                <th className="py-3 px-3 font-semibold text-center">Macro Recall</th>
                <th className="py-3 px-3 font-semibold text-center">Macro F1</th>
                <th className="py-3 px-3 font-semibold text-center">Benign FPR</th>
                <th className="py-3 px-3 font-semibold text-center">Comm Overhead</th>
                <th className="py-3 px-3 font-semibold text-center">Privacy Bound</th>
                <th className="py-3 px-4 font-semibold text-center">Training Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              {experiments.map((exp) => {
                const isCentral = exp.model_type === 'Centralized Baseline';
                const isFed = exp.model_type === 'Standard FedAvg';
                const isDP = exp.model_type === 'Differential Privacy FedAvg';
                const isStrag = exp.model_type === 'Straggler Resilient FedAvg';

                return (
                  <tr key={exp.experiment_name} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3 px-4">
                      <div className="flex items-center space-x-2">
                        {isCentral && <Database className="w-4 h-4 text-emerald-400 flex-shrink-0" />}
                        {isFed && <Cpu className="w-4 h-4 text-indigo-400 flex-shrink-0" />}
                        {isDP && <Shield className="w-4 h-4 text-amber-400 flex-shrink-0" />}
                        {isStrag && <AlertTriangle className="w-4 h-4 text-orange-400 flex-shrink-0" />}
                        <div>
                          <span className="font-semibold text-slate-100 block">{exp.model_type}</span>
                          <span className="text-[10px] text-slate-400 font-sans">{exp.experiment_name}</span>
                        </div>
                      </div>
                    </td>

                    <td className="py-3 px-3 text-center font-bold text-cyan-300">
                      {((exp.accuracy || 0) * 100).toFixed(2)}%
                    </td>

                    <td className="py-3 px-3 text-center text-slate-300">
                      {((exp.precision || 0) * 100).toFixed(1)}%
                    </td>

                    <td className="py-3 px-3 text-center text-slate-300">
                      {((exp.recall || 0) * 100).toFixed(1)}%
                    </td>

                    <td className="py-3 px-3 text-center font-bold text-emerald-400">
                      {((exp.f1_score || 0) * 100).toFixed(2)}%
                    </td>

                    <td className="py-3 px-3 text-center text-amber-400">
                      {((exp.fpr || 0) * 100).toFixed(2)}%
                    </td>

                    <td className="py-3 px-3 text-center text-slate-300">
                      {isCentral ? (
                        <span className="text-rose-400">400.0 KB (Raw Flows)</span>
                      ) : (
                        <span className="text-emerald-400">{exp.communication_kb?.toFixed(1)} KB (Weights)</span>
                      )}
                    </td>

                    <td className="py-3 px-3 text-center">
                      {isDP ? (
                        <span className="bg-amber-950 text-amber-300 border border-amber-800 text-[10px] px-2 py-0.5 rounded font-mono">
                          ε ≈ 3.48 (σ=0.12)
                        </span>
                      ) : isCentral ? (
                        <span className="text-rose-400 text-[10px]">None (Data Pooled)</span>
                      ) : (
                        <span className="text-slate-400 text-[10px]">Data Isolated</span>
                      )}
                    </td>

                    <td className="py-3 px-4 text-center text-slate-400 font-mono">
                      {exp.training_time_sec}s
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Personalized Subnet Fine-Tuning Results */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <ArrowUpRight className="w-5 h-5 text-emerald-400" />
              Subnet-Specific Personalization (Local Fine-Tuning)
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              After receiving the converged global FedAvg model, each subnet fine-tunes for 2 epochs on its local data to specialize against building-specific threats.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {personalizations.map((p) => (
            <div key={p.client_id} className="bg-slate-950 border border-slate-800 rounded-xl p-4 flex flex-col justify-between">
              <div>
                <span className="text-xs font-mono font-bold text-indigo-400 block">{p.name}</span>
                <span className="text-[11px] text-slate-500 font-mono block mt-0.5">{p.subnet_ip}</span>

                <div className="mt-3 space-y-1 text-xs">
                  <div className="flex justify-between text-slate-400">
                    <span>Global Model Acc:</span>
                    <span className="font-mono text-slate-200">{(p.before_accuracy * 100).toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between text-emerald-300 font-bold">
                    <span>Personalized Acc:</span>
                    <span className="font-mono">{(p.personalized_accuracy * 100).toFixed(1)}%</span>
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-800 flex items-center justify-between">
                <span className="text-[10px] text-slate-400 uppercase tracking-wider">Subnet Specialization:</span>
                <span className="bg-emerald-950 text-emerald-300 border border-emerald-800 text-xs px-2 py-0.5 rounded-full font-mono font-bold">
                  +{p.accuracy_gain_pct}%
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
