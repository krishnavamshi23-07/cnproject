import React, { useState } from 'react';
import { ExperimentSummary } from '../types';
import { ShieldAlert, Table, Activity, CheckCircle, AlertTriangle } from 'lucide-react';
import { CLASS_NAMES } from '../data/initialData';

interface ConfusionMatrixViewProps {
  experiments: ExperimentSummary[];
}

export const ConfusionMatrixView: React.FC<ConfusionMatrixViewProps> = ({ experiments }) => {
  const [selectedExpIdx, setSelectedExpIdx] = useState<number>(1); // Default to Standard FedAvg
  const currentExp = experiments[selectedExpIdx] || experiments[0];
  const matrix = currentExp?.confusion_matrix || [
    [561, 7, 5, 6, 4, 5],
    [5, 169, 2, 0, 0, 0],
    [6, 1, 132, 2, 0, 0],
    [3, 0, 2, 88, 1, 0],
    [4, 0, 1, 0, 87, 2],
    [3, 0, 0, 2, 0, 77],
  ];

  // Calculate per-class metrics dynamically from matrix
  const numClasses = CLASS_NAMES.length;
  const totalSamples = matrix.reduce((acc, row) => acc + row.reduce((a, b) => a + b, 0), 0);

  const perClassMetrics = CLASS_NAMES.map((name, i) => {
    const tp = matrix[i][i] || 0;
    const fp = matrix.reduce((acc, row, rIdx) => (rIdx !== i ? acc + (row[i] || 0) : acc), 0);
    const fn = matrix[i].reduce((acc, val, cIdx) => (cIdx !== i ? acc + val : acc), 0);
    const tn = totalSamples - (tp + fp + fn);

    const precision = tp + fp > 0 ? tp / (tp + fp) : 0;
    const recall = tp + fn > 0 ? tp / (tp + fn) : 0;
    const f1 = precision + recall > 0 ? (2 * precision * recall) / (precision + recall) : 0;
    const fpr = fp + tn > 0 ? fp / (fp + tn) : 0;
    const support = tp + fn;

    return { name, tp, fp, fn, tn, precision, recall, f1, fpr, support };
  });

  return (
    <div className="space-y-6">
      {/* Header & Model Selector */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <ShieldAlert className="w-5 h-5 text-indigo-400" />
              Multi-Class Intrusion Detection Confusion Matrix
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Evaluating true versus predicted classifications across all 6 simulated cyber attack and benign traffic types.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <span className="text-xs text-slate-400">Select Model:</span>
            <select
              value={selectedExpIdx}
              onChange={(e) => setSelectedExpIdx(Number(e.target.value))}
              className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-1.5 focus:outline-none focus:border-indigo-500 font-medium"
            >
              {experiments.map((exp, idx) => (
                <option key={exp.experiment_name} value={idx}>
                  {exp.model_type} ({((exp.accuracy || 0) * 100).toFixed(1)}%)
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Grid: Confusion Matrix Heatmap + Per-Class Table */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left 6 Columns: Heatmap Matrix */}
        <div className="lg:col-span-6 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-md">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-bold text-slate-100">Classification Heatmap</h3>
            <span className="text-[11px] font-mono text-slate-400">Total Validated Flows: {totalSamples}</span>
          </div>

          <div className="overflow-x-auto">
            <div className="inline-block min-w-full">
              <div className="grid grid-cols-7 gap-1 text-center font-mono text-[11px]">
                {/* Header corner */}
                <div className="p-2 font-bold text-slate-500 text-[10px]">Actual \ Pred</div>
                {/* Column headers */}
                {CLASS_NAMES.map((name) => (
                  <div key={name} className="p-2 font-bold text-indigo-300 text-[10px] truncate" title={name}>
                    {name.split('_')[0]}
                  </div>
                ))}

                {/* Matrix Rows */}
                {matrix.map((row, rIdx) => {
                  const rowSum = row.reduce((a, b) => a + b, 0);
                  return (
                    <React.Fragment key={rIdx}>
                      {/* Row Label */}
                      <div className="p-2 font-bold text-slate-300 text-[10px] text-right truncate bg-slate-950/40 rounded flex items-center justify-end" title={CLASS_NAMES[rIdx]}>
                        {CLASS_NAMES[rIdx].split('_')[0]}
                      </div>

                      {/* Row Cells */}
                      {row.map((val, cIdx) => {
                        const isDiag = rIdx === cIdx;
                        const pct = rowSum > 0 ? (val / rowSum) * 100 : 0;
                        let bgClass = 'bg-slate-950/80 text-slate-500';
                        if (isDiag) {
                          if (pct > 90) bgClass = 'bg-emerald-950 border border-emerald-700 text-emerald-300 font-bold';
                          else if (pct > 75) bgClass = 'bg-emerald-900/60 border border-emerald-800 text-emerald-300';
                          else bgClass = 'bg-emerald-900/40 text-emerald-400';
                        } else if (val > 0) {
                          bgClass = 'bg-rose-950/60 border border-rose-900 text-rose-300';
                        }

                        return (
                          <div
                            key={cIdx}
                            className={`p-2 rounded flex flex-col justify-center items-center transition-all cursor-default ${bgClass}`}
                            title={`True: ${CLASS_NAMES[rIdx]}, Pred: ${CLASS_NAMES[cIdx]} | Count: ${val} (${pct.toFixed(1)}%)`}
                          >
                            <span className="font-semibold">{val}</span>
                            <span className="text-[9px] opacity-75">{pct.toFixed(0)}%</span>
                          </div>
                        );
                      })}
                    </React.Fragment>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between text-[11px] text-slate-400 mt-4 pt-3 border-t border-slate-800">
            <div className="flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded bg-emerald-700 inline-block" />
              <span>Correct Predictions (Diagonal)</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded bg-rose-800 inline-block" />
              <span>Classification Errors (Off-Diagonal)</span>
            </div>
          </div>
        </div>

        {/* Right 6 Columns: Per-Class Evaluation Table */}
        <div className="lg:col-span-6 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-md flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
                <Table className="w-4 h-4 text-indigo-400" />
                Per-Class Intrusion Detection Metrics
              </h3>
              <span className="text-xs font-mono font-bold text-emerald-400">
                Macro F1: {((currentExp.f1_score || 0.9397) * 100).toFixed(1)}%
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs font-mono">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 text-[11px]">
                    <th className="pb-2 font-semibold">Attack Class</th>
                    <th className="pb-2 font-semibold text-center">Support</th>
                    <th className="pb-2 font-semibold text-center">Precision</th>
                    <th className="pb-2 font-semibold text-center">Recall</th>
                    <th className="pb-2 font-semibold text-center">F1-Score</th>
                    <th className="pb-2 font-semibold text-center">FPR</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-slate-200">
                  {perClassMetrics.map((m) => (
                    <tr key={m.name} className="hover:bg-slate-800/40">
                      <td className="py-2.5 font-medium text-slate-100">{m.name}</td>
                      <td className="py-2.5 text-center text-slate-400">{m.support}</td>
                      <td className="py-2.5 text-center text-cyan-300">{(m.precision * 100).toFixed(1)}%</td>
                      <td className="py-2.5 text-center text-indigo-300">{(m.recall * 100).toFixed(1)}%</td>
                      <td className="py-2.5 text-center font-bold text-emerald-300">{(m.f1 * 100).toFixed(1)}%</td>
                      <td className="py-2.5 text-center text-amber-400">{(m.fpr * 100).toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="mt-4 p-3 bg-slate-950 border border-slate-800 rounded-lg text-xs text-slate-400">
            <span className="font-semibold text-slate-200 block mb-1">Defense Note:</span>
            DDoS (LOIC) and PortScan reach near 98%+ precision due to distinctive packet rate and SYN flag distributions, while SSH Brute Force and SQLi require deep flow temporal analysis.
          </div>
        </div>
      </div>
    </div>
  );
};
