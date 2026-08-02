'use client';

import React from 'react';
import { Database, Brain, Cpu, ShieldCheck, FileCheck, Layers, ArrowRight, CheckCircle2, Lock, Terminal } from 'lucide-react';

export const ArchitectureView: React.FC = () => {
  const steps = [
    {
      step: '1',
      title: 'Dataset Ingestion & Profiler',
      engine: 'Python / Pandas / OpenPyXL',
      desc: 'Parses .CSV and .XLSX files. Extracts dataset overview, infers semantic categories (currency, datetime, categorical, numeric), and calculates data quality flags.',
      icon: <Database className="w-6 h-6 text-indigo-400" />,
      color: 'border-indigo-500/30 bg-indigo-500/5'
    },
    {
      step: '2',
      title: 'LLM Analysis Planner',
      engine: 'Gemini API / Pydantic Schema',
      desc: 'Translates natural language questions into a validated, strongly typed Pydantic AnalysisPlan (intent, metrics, dimensions, filters, aggregation, sorting).',
      icon: <Brain className="w-6 h-6 text-purple-400" />,
      color: 'border-purple-500/30 bg-purple-500/5'
    },
    {
      step: '3',
      title: 'Deterministic Pandas Engine',
      engine: 'Whitelisted Pandas Tools (No eval/exec)',
      desc: 'Executes exact arithmetic and transformations in Python. The LLM NEVER guesses or fabricates calculated numbers.',
      icon: <Cpu className="w-6 h-6 text-cyan-400" />,
      color: 'border-cyan-500/30 bg-cyan-500/5'
    },
    {
      step: '4',
      title: 'Deterministic Verification Layer',
      engine: 'Post-Execution Validation Engine',
      desc: 'Performs multi-point sanity checks (finite numbers, column grounding, non-empty outputs, filter row match, percentage boundaries 0-100%).',
      icon: <ShieldCheck className="w-6 h-6 text-emerald-400" />,
      color: 'border-emerald-500/30 bg-emerald-500/5'
    },
    {
      step: '5',
      title: 'Grounded Answer & Visualization',
      engine: 'Synthesizer & Recharts Engine',
      desc: 'Composes natural language explanations strictly grounded in verified evidence, alongside interactive visual charts and full computational audit logs.',
      icon: <FileCheck className="w-6 h-6 text-amber-400" />,
      color: 'border-amber-500/30 bg-amber-500/5'
    }
  ];

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-xl mb-8 space-y-8">
      <div className="text-center max-w-3xl mx-auto">
        <span className="bg-indigo-500/10 text-indigo-400 text-xs font-semibold px-3 py-1 rounded-full border border-indigo-500/20 uppercase tracking-wider">
          Auditable AI Architecture
        </span>
        <h2 className="text-2xl sm:text-3xl font-bold text-white tracking-tight mt-2">
          How DataSage AI Solves the Numerical Hallucination Problem
        </h2>
        <p className="text-slate-400 text-sm mt-2 leading-relaxed">
          Generic "Chat with CSV" chatbots ask LLMs to perform arithmetic or run unvalidated arbitrary code.
          DataSage AI enforces a safe, deterministic pipeline: <span className="text-indigo-300 font-semibold">PLAN → EXECUTE → VERIFY → EXPLAIN</span>.
        </p>
      </div>

      {/* Pipeline Diagram Cards */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        {steps.map((s, idx) => (
          <div key={idx} className={`border rounded-xl p-5 flex flex-col justify-between ${s.color} relative overflow-hidden`}>
            <div>
              <div className="flex items-center justify-between mb-3">
                <div className="w-8 h-8 rounded-lg bg-slate-900 border border-slate-800 flex items-center justify-center font-mono font-bold text-xs text-white">
                  {s.step}
                </div>
                {s.icon}
              </div>
              <h4 className="text-sm font-bold text-white mb-1">{s.title}</h4>
              <p className="text-[11px] font-mono text-indigo-300 mb-2">{s.engine}</p>
              <p className="text-slate-400 text-xs leading-relaxed">{s.desc}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Differentiators Matrix */}
      <div className="bg-slate-950 border border-slate-800 rounded-xl p-6">
        <h3 className="text-base font-bold text-white mb-4 flex items-center space-x-2">
          <Terminal className="w-5 h-5 text-indigo-400" />
          <span>Core Engineering Guarantees & Tradeoff Decisions</span>
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="bg-slate-900/80 border border-slate-800 p-4 rounded-lg space-y-2">
            <h4 className="font-semibold text-emerald-400 flex items-center space-x-2">
              <CheckCircle2 className="w-4 h-4" />
              <span>Structured Operations vs Arbitrary Code Exec</span>
            </h4>
            <p className="text-slate-300 leading-relaxed">
              We execute validated, strongly typed Pandas tool primitives (aggregations, growth, rankings) rather than running arbitrary unvalidated Python scripts. This guarantees 100% security against RCE and ensures reproducible calculations.
            </p>
          </div>

          <div className="bg-slate-900/80 border border-slate-800 p-4 rounded-lg space-y-2">
            <h4 className="font-semibold text-emerald-400 flex items-center space-x-2">
              <Lock className="w-4 h-4" />
              <span>Deterministic Verification Layer</span>
            </h4>
            <p className="text-slate-300 leading-relaxed">
              Every numerical result undergoes post-computation validation (schema column presence, finite number checks, non-empty filter results, 0-100% percentage share bounds) before an answer is presented.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
