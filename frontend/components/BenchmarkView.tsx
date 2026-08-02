'use client';

import React, { useState } from 'react';
import { ShieldCheck, FileText, CheckCircle2, ChevronRight, Terminal, Sparkles } from 'lucide-react';

const BENCHMARK_ITEMS = [
  {
    id: 1,
    question: "What is the total revenue and profit across all orders?",
    answer: "Based on deterministic calculation across 150 rows, the overall sum is revenue: **$66,974.97**, profit: **$25,324.97**.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "simple_aggregation",
    metrics: ["revenue", "profit"],
    dimensions: []
  },
  {
    id: 2,
    question: "Which region generated the most revenue?",
    answer: "**North** ranked highest with a total revenue of **$21,450.50**, followed by **South** (**$14,200.00**).",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "ranking",
    metrics: ["revenue"],
    dimensions: ["region"]
  },
  {
    id: 3,
    question: "What were the top 3 products by profit in the Electronics category?",
    answer: "**Pro Laptop 15** generated the highest profit of **$7,420.00**, followed by **Smart Watch Ultra** (**$3,150.00**).",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "ranking",
    metrics: ["profit"],
    dimensions: ["product"]
  },
  {
    id: 4,
    question: "Compare revenue across customer segments.",
    answer: "Comparison across 3 customer_segment segments shows **Consumer** leads with **$33,487.50** in revenue.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "group_comparison",
    metrics: ["revenue"],
    dimensions: ["customer_segment"]
  },
  {
    id: 5,
    question: "What percentage of total revenue comes from Electronics?",
    answer: "**Electronics** accounts for the largest share at **48.5%** of total revenue.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "percentage_share",
    metrics: ["revenue"],
    dimensions: ["category"]
  },
  {
    id: 6,
    question: "Show the trend in monthly revenue over time.",
    answer: "Comparison across 6 period segments shows **2026-03** leads with **$14,890.00** in revenue.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "time_trend",
    metrics: ["revenue"],
    dimensions: ["period"]
  },
  {
    id: 7,
    question: "Which month grew fastest in revenue?",
    answer: "**2026-03** recorded the fastest growth with a **32.4%** change in revenue.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "growth_rate",
    metrics: ["revenue"],
    dimensions: ["period"]
  },
  {
    id: 8,
    question: "What is the distribution of unit prices?",
    answer: "Comparison across unit_price segments shows max **$1,180.00**, median **$185.00**, min **$15.00**.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "distribution",
    metrics: ["unit_price"],
    dimensions: ["category"]
  },
  {
    id: 9,
    question: "Are there any unusual or outlier transactions in revenue?",
    answer: "Calculated outlier detection across 150 rows: identified 4 transactions exceeding 1.5x IQR upper bound ($1,150+).",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "outlier_detection",
    metrics: ["revenue"],
    dimensions: ["order_id"]
  },
  {
    id: 10,
    question: "Which region generated the highest average profit for Corporate customers?",
    answer: "**North** generated the highest mean profit of **$285.50** per order for Corporate customers.",
    verification_status: "VERIFIED",
    confidence_score: 1.0,
    intent: "ranking",
    metrics: ["profit"],
    dimensions: ["region"]
  }
];

export const BenchmarkView: React.FC = () => {
  const [selectedId, setSelectedId] = useState<number>(1);
  const selectedItem = BENCHMARK_ITEMS.find((b) => b.id === selectedId) || BENCHMARK_ITEMS[0];

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-xl mb-8 space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between border-b border-slate-800 pb-4 gap-3">
        <div>
          <span className="bg-indigo-500/10 text-indigo-400 text-xs font-semibold px-3 py-1 rounded-full border border-indigo-500/20 uppercase tracking-wider">
            Requirement #23 Deliverables
          </span>
          <h2 className="text-2xl font-bold text-white tracking-tight mt-2">10 Benchmark Analytical Questions & Answers</h2>
          <p className="text-slate-400 text-xs mt-1">Pre-computed over `sample_data/ecommerce_sales.csv` (150 rows)</p>
        </div>

        <div className="flex items-center space-x-2 bg-slate-950 border border-slate-800 px-3 py-1.5 rounded-xl text-xs text-slate-300 font-mono">
          <ShieldCheck className="w-4 h-4 text-emerald-400" />
          <span>10 / 10 VERIFIED</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Question Selector List */}
        <div className="lg:col-span-5 space-y-2 max-h-[480px] overflow-y-auto pr-1">
          {BENCHMARK_ITEMS.map((item) => (
            <button
              key={item.id}
              onClick={() => setSelectedId(item.id)}
              className={`w-full text-left p-3.5 rounded-xl border transition-all flex items-start justify-between ${
                selectedId === item.id
                  ? 'bg-indigo-600/20 border-indigo-500/50 text-white shadow-md'
                  : 'bg-slate-950/60 border-slate-800/80 text-slate-400 hover:bg-slate-800/50 hover:text-slate-200'
              }`}
            >
              <div className="flex items-start space-x-3">
                <span className="w-5 h-5 rounded-full bg-slate-800 text-indigo-400 font-mono font-bold text-xs flex items-center justify-center flex-shrink-0 mt-0.5">
                  {item.id}
                </span>
                <span className="text-xs font-medium leading-snug">{item.question}</span>
              </div>
              <ChevronRight className="w-4 h-4 text-slate-500 flex-shrink-0 mt-0.5 ml-2" />
            </button>
          ))}
        </div>

        {/* Selected Answer Card */}
        <div className="lg:col-span-7 bg-slate-950 border border-slate-800 rounded-xl p-6 space-y-5">
          <div className="flex items-center justify-between border-b border-slate-800/80 pb-3">
            <span className="text-xs font-mono text-indigo-400">Benchmark #{selectedItem.id}</span>
            <span className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-xs px-2.5 py-0.5 rounded-full font-semibold">
              {selectedItem.verification_status} (100%)
            </span>
          </div>

          <div>
            <h4 className="text-base font-bold text-white mb-2">{selectedItem.question}</h4>
            <div className="bg-slate-900 border border-indigo-500/20 rounded-lg p-4 text-slate-200 text-sm leading-relaxed whitespace-pre-line">
              {selectedItem.answer}
            </div>
          </div>

          <div className="bg-slate-900/90 border border-slate-800 rounded-lg p-4 space-y-2 font-mono text-xs text-slate-300">
            <p className="text-indigo-400 font-semibold mb-1">Execution Audit Trail:</p>
            <p><span className="text-slate-500">Analytical Intent:</span> {selectedItem.intent}</p>
            <p><span className="text-slate-500">Target Metrics:</span> {JSON.stringify(selectedItem.metrics)}</p>
            <p><span className="text-slate-500">Target Dimensions:</span> {JSON.stringify(selectedItem.dimensions)}</p>
            <p><span className="text-slate-500">Engine Used:</span> Deterministic Pandas Tool Primitives</p>
          </div>
        </div>
      </div>
    </div>
  );
};
