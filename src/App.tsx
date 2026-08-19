import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { SubnetTopology } from './components/SubnetTopology';
import { ConvergenceChart } from './components/ConvergenceChart';
import { ConfusionMatrixView } from './components/ConfusionMatrixView';
import { BenchmarkComparisonTable } from './components/BenchmarkComparisonTable';
import { FlowInspector } from './components/FlowInspector';
import { INITIAL_SUBNETS, INITIAL_BENCHMARK_EXPERIMENTS, INITIAL_PERSONALIZATION } from './data/initialData';
import { SubnetNode, ExperimentSummary, PersonalizationResult } from './types';

export default function App() {
  const [activeTab, setActiveTab] = useState<string>('topology');
  const [subnets, setSubnets] = useState<SubnetNode[]>(INITIAL_SUBNETS);
  const [experiments, setExperiments] = useState<ExperimentSummary[]>(INITIAL_BENCHMARK_EXPERIMENTS);
  const [personalizations, setPersonalizations] = useState<PersonalizationResult[]>(INITIAL_PERSONALIZATION);

  const [currentRound, setCurrentRound] = useState<number>(10);
  const [totalRounds] = useState<number>(10);
  const [isSimulating, setIsSimulating] = useState<boolean>(false);
  const [privacyEnabled, setPrivacyEnabled] = useState<boolean>(false);
  const [stragglerEnabled, setStragglerEnabled] = useState<boolean>(true);

  // Global metrics derived from standard FedAvg run
  const activeExp = privacyEnabled
    ? experiments[2] // DP FedAvg
    : stragglerEnabled
    ? experiments[3] // Straggler FedAvg
    : experiments[1]; // Standard FedAvg

  const globalAcc = activeExp?.accuracy || 0.9446;

  // Real-time live simulation runner
  const handleRunSimulation = () => {
    setIsSimulating(true);
    setCurrentRound(0);

    let round = 0;
    const interval = setInterval(() => {
      round += 1;
      setCurrentRound(round);

      // Dynamically simulate client loss and accuracy progression
      setSubnets((prev) =>
        prev.map((s) => {
          const accGain = (0.95 - s.local_accuracy) * 0.15;
          return {
            ...s,
            local_accuracy: Math.min(0.965, s.local_accuracy + accGain),
            local_loss: Math.max(0.12, s.local_loss * 0.92),
            recent_packet_rate: Math.floor(s.recent_packet_rate * (0.95 + Math.random() * 0.1)),
          };
        })
      );

      if (round >= totalRounds) {
        clearInterval(interval);
        setIsSimulating(false);
      }
    }, 600);
  };

  const handleReset = () => {
    setCurrentRound(10);
    setSubnets(INITIAL_SUBNETS);
    setIsSimulating(false);
  };

  const handlePersonalizeAll = () => {
    setSubnets((prev) =>
      prev.map((s) => {
        const pMatch = personalizations.find((p) => p.client_id === s.id);
        return {
          ...s,
          personalized_accuracy: pMatch ? pMatch.personalized_accuracy : 0.96,
        };
      })
    );
    alert('Personalization Complete: All 4 campus subnets fine-tuned on local data (+3.6% to +5.4% accuracy gain).');
  };

  const handleToggleStraggler = (id: string) => {
    setSubnets((prev) =>
      prev.map((s) => {
        if (s.id === id) {
          const newStatus =
            s.status === 'ONLINE_HEALTHY'
              ? 'STRAGGLER_DELAYED'
              : s.status === 'STRAGGLER_DELAYED'
              ? 'DROPPED_OFFLINE'
              : 'ONLINE_HEALTHY';
          return { ...s, status: newStatus };
        }
        return s;
      })
    );
  };

  const handleExportCSV = () => {
    const headers = 'Evaluation Paradigm,Global Accuracy,Macro Precision,Macro Recall,Macro F1,Benign FPR,Comm Overhead (KB),Training Time (s)\n';
    const rows = experiments
      .map(
        (e) =>
          `"${e.model_type}",${(e.accuracy * 100).toFixed(2)}%,${(e.precision * 100).toFixed(2)}%,${(e.recall * 100).toFixed(2)}%,${(e.f1_score * 100).toFixed(2)}%,${(e.fpr * 100).toFixed(2)}%,${e.communication_kb},${e.training_time_sec}`
      )
      .join('\n');
    const blob = new Blob([headers + rows], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', 'federated_campus_ids_results.csv');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleExportJSON = () => {
    const exportData = {
      project: 'Federated Learning-Based Intrusion Detection Across Campus Subnets',
      timestamp: new Date().toISOString(),
      experiments,
      personalizations,
      subnets,
    };
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', 'federated_campus_ids_telemetry.json');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-indigo-500 selection:text-white">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        isSimulating={isSimulating}
        onRunSimulation={handleRunSimulation}
        onReset={handleReset}
        currentRound={currentRound}
        totalRounds={totalRounds}
        globalAcc={globalAcc}
        privacyEnabled={privacyEnabled}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === 'topology' && (
          <SubnetTopology
            subnets={subnets}
            currentRound={currentRound}
            totalRounds={totalRounds}
            isSimulating={isSimulating}
            onPersonalizeAll={handlePersonalizeAll}
            onToggleStraggler={handleToggleStraggler}
            privacyEnabled={privacyEnabled}
            setPrivacyEnabled={setPrivacyEnabled}
            stragglerEnabled={stragglerEnabled}
            setStragglerEnabled={setStragglerEnabled}
          />
        )}

        {activeTab === 'convergence' && (
          <ConvergenceChart experiments={experiments} currentRound={currentRound} />
        )}

        {activeTab === 'confusion' && <ConfusionMatrixView experiments={experiments} />}

        {activeTab === 'benchmarks' && (
          <BenchmarkComparisonTable
            experiments={experiments}
            personalizations={personalizations}
            onExportCSV={handleExportCSV}
            onExportJSON={handleExportJSON}
          />
        )}

        {activeTab === 'inspector' && <FlowInspector />}
      </main>

      <footer className="border-t border-slate-900 bg-slate-950 py-6 mt-12 text-center text-xs text-slate-500">
        <p>
          Federated Learning-Based Intrusion Detection Across Campus Subnets • Academic Software Simulation Project
        </p>
        <p className="mt-1 text-[11px] text-slate-600">
          Pure Software Simulation • 4 Virtual Subnets (Building A, B, C, D) • Zero Raw Flow Data Transmitted
        </p>
      </footer>
    </div>
  );
}
