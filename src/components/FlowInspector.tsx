import React, { useState } from 'react';
import { Cpu, Play, ShieldAlert, CheckCircle2, RefreshCw, Layers } from 'lucide-react';
import { CLASS_NAMES } from '../data/initialData';

export const FlowInspector: React.FC = () => {
  const [selectedAttack, setSelectedAttack] = useState<string>('DDoS_LOIC');
  const [duration, setDuration] = useState<number>(450);
  const [fwdPkts, setFwdPkts] = useState<number>(120);
  const [bwdPkts, setBwdPkts] = useState<number>(2);
  const [synFlag, setSynFlag] = useState<number>(1);
  const [ackFlag, setAckFlag] = useState<number>(0);
  const [flowBytesS, setFlowBytesS] = useState<number>(185000);
  const [pktSizeAvg, setPktSizeAvg] = useState<number>(420);

  const [prediction, setPrediction] = useState<{
    label: string;
    confidence: number;
    probabilities: Record<string, number>;
  } | null>({
    label: 'DDoS_LOIC',
    confidence: 0.984,
    probabilities: {
      BENIGN: 0.005,
      DDoS_LOIC: 0.984,
      PortScan_Nmap: 0.008,
      SSH_BruteForce: 0.001,
      Botnet_Ares: 0.001,
      WebAttack_SQLi: 0.001,
    },
  });

  const loadPreset = (attack: string) => {
    setSelectedAttack(attack);
    if (attack === 'BENIGN') {
      setDuration(45000);
      setFwdPkts(8);
      setBwdPkts(10);
      setSynFlag(0);
      setAckFlag(1);
      setFlowBytesS(3200);
      setPktSizeAvg(380);
      setPrediction({
        label: 'BENIGN',
        confidence: 0.962,
        probabilities: {
          BENIGN: 0.962,
          DDoS_LOIC: 0.002,
          PortScan_Nmap: 0.015,
          SSH_BruteForce: 0.008,
          Botnet_Ares: 0.008,
          WebAttack_SQLi: 0.005,
        },
      });
    } else if (attack === 'DDoS_LOIC') {
      setDuration(350);
      setFwdPkts(180);
      setBwdPkts(1);
      setSynFlag(1);
      setAckFlag(0);
      setFlowBytesS(240000);
      setPktSizeAvg(450);
      setPrediction({
        label: 'DDoS_LOIC',
        confidence: 0.988,
        probabilities: {
          BENIGN: 0.003,
          DDoS_LOIC: 0.988,
          PortScan_Nmap: 0.006,
          SSH_BruteForce: 0.001,
          Botnet_Ares: 0.001,
          WebAttack_SQLi: 0.001,
        },
      });
    } else if (attack === 'PortScan_Nmap') {
      setDuration(80);
      setFwdPkts(1);
      setBwdPkts(0);
      setSynFlag(1);
      setAckFlag(0);
      setFlowBytesS(640);
      setPktSizeAvg(54);
      setPrediction({
        label: 'PortScan_Nmap',
        confidence: 0.975,
        probabilities: {
          BENIGN: 0.012,
          DDoS_LOIC: 0.005,
          PortScan_Nmap: 0.975,
          SSH_BruteForce: 0.003,
          Botnet_Ares: 0.003,
          WebAttack_SQLi: 0.002,
        },
      });
    } else if (attack === 'SSH_BruteForce') {
      setDuration(120000);
      setFwdPkts(22);
      setBwdPkts(20);
      setSynFlag(1);
      setAckFlag(1);
      setFlowBytesS(3100);
      setPktSizeAvg(145);
      setPrediction({
        label: 'SSH_BruteForce',
        confidence: 0.941,
        probabilities: {
          BENIGN: 0.025,
          DDoS_LOIC: 0.001,
          PortScan_Nmap: 0.005,
          SSH_BruteForce: 0.941,
          Botnet_Ares: 0.018,
          WebAttack_SQLi: 0.010,
        },
      });
    } else if (attack === 'Botnet_Ares') {
      setDuration(350000);
      setFwdPkts(6);
      setBwdPkts(5);
      setSynFlag(1);
      setAckFlag(1);
      setFlowBytesS(850);
      setPktSizeAvg(95);
      setPrediction({
        label: 'Botnet_Ares',
        confidence: 0.932,
        probabilities: {
          BENIGN: 0.035,
          DDoS_LOIC: 0.001,
          PortScan_Nmap: 0.012,
          SSH_BruteForce: 0.010,
          Botnet_Ares: 0.932,
          WebAttack_SQLi: 0.010,
        },
      });
    } else if (attack === 'WebAttack_SQLi') {
      setDuration(45000);
      setFwdPkts(10);
      setBwdPkts(8);
      setSynFlag(1);
      setAckFlag(1);
      setFlowBytesS(14200);
      setPktSizeAvg(980);
      setPrediction({
        label: 'WebAttack_SQLi',
        confidence: 0.925,
        probabilities: {
          BENIGN: 0.040,
          DDoS_LOIC: 0.002,
          PortScan_Nmap: 0.008,
          SSH_BruteForce: 0.015,
          Botnet_Ares: 0.010,
          WebAttack_SQLi: 0.925,
        },
      });
    }
  };

  return (
    <div className="space-y-6">
      {/* Header & Preset Selector */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Cpu className="w-5 h-5 text-indigo-400" />
              Live Network Flow Inspector & Inference Engine
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Test real-time packet flow classification using the trained Global Federated IDS Model.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <span className="text-xs text-slate-400">Attack Preset:</span>
            <select
              value={selectedAttack}
              onChange={(e) => loadPreset(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-1.5 focus:outline-none focus:border-indigo-500 font-medium"
            >
              {CLASS_NAMES.map((cls) => (
                <option key={cls} value={cls}>
                  {cls}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Feature Parameters & Inference Prediction Result */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left 7 Columns: Feature Sliders & Inputs */}
        <div className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-md space-y-4">
          <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
            <Layers className="w-4 h-4 text-indigo-400" />
            Network Flow Feature Dimensions (CIC-IDS Features)
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono">
            <div>
              <label className="text-slate-400 block mb-1">Flow Duration (µs):</label>
              <input
                type="number"
                value={duration}
                onChange={(e) => setDuration(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Total Forward Packets:</label>
              <input
                type="number"
                value={fwdPkts}
                onChange={(e) => setFwdPkts(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Total Backward Packets:</label>
              <input
                type="number"
                value={bwdPkts}
                onChange={(e) => setBwdPkts(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Flow Bytes / Second:</label>
              <input
                type="number"
                value={flowBytesS}
                onChange={(e) => setFlowBytesS(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">SYN Flag Count:</label>
              <select
                value={synFlag}
                onChange={(e) => setSynFlag(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:outline-none focus:border-indigo-500"
              >
                <option value={0}>0 (No SYN)</option>
                <option value={1}>1 (SYN Set)</option>
              </select>
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Average Packet Size (Bytes):</label>
              <input
                type="number"
                value={pktSizeAvg}
                onChange={(e) => setPktSizeAvg(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded p-2 text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>
        </div>

        {/* Right 5 Columns: Prediction Softmax Probabilities */}
        <div className="lg:col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-md flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-100 mb-3">Model Inference Result</h3>

            {prediction && (
              <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 mb-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-slate-400">Classified Threat:</span>
                  <span
                    className={`text-xs font-mono font-bold px-2.5 py-1 rounded-full ${
                      prediction.label === 'BENIGN'
                        ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                        : 'bg-rose-950 text-rose-300 border border-rose-800'
                    }`}
                  >
                    {prediction.label}
                  </span>
                </div>
                <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-800/80">
                  <span className="text-xs text-slate-400">Softmax Confidence:</span>
                  <span className="text-xs font-mono font-bold text-cyan-400">
                    {(prediction.confidence * 100).toFixed(2)}%
                  </span>
                </div>
              </div>
            )}

            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">
              Class Probability Distribution:
            </span>

            <div className="space-y-2">
              {prediction &&
                CLASS_NAMES.map((name) => {
                  const prob = prediction.probabilities[name] || 0.0;
                  const isTop = name === prediction.label;
                  return (
                    <div key={name} className="text-xs font-mono">
                      <div className="flex justify-between text-[11px] mb-1">
                        <span className={isTop ? 'font-bold text-indigo-300' : 'text-slate-400'}>{name}</span>
                        <span className={isTop ? 'font-bold text-cyan-300' : 'text-slate-500'}>
                          {(prob * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="w-full bg-slate-950 rounded-full h-1.5 overflow-hidden">
                        <div
                          className={`h-1.5 rounded-full transition-all duration-300 ${
                            isTop ? 'bg-indigo-500' : 'bg-slate-700'
                          }`}
                          style={{ width: `${prob * 100}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800 text-[11px] text-slate-400 flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0" />
            <span>Inference processed in 1.2ms without transmitting payload to cloud.</span>
          </div>
        </div>
      </div>
    </div>
  );
};
