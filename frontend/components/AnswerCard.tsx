'use client';

import React, { useState } from 'react';
import { QueryResponse } from '@/types';
import { ChartView } from './ChartView';
import { ShieldCheck, ShieldAlert, ChevronDown, ChevronUp, Table, Download, CheckCircle2, XCircle, Info, Sparkles, Terminal } from 'lucide-react';

interface AnswerCardProps {
  response: QueryResponse;
}

export const AnswerCard: React.FC<AnswerCardProps> = ({ response }) => {
  const [showAudit, setShowAudit] = useState<boolean>(false);
  const [tableFilter, setTableFilter] = useState<string>('');

  const exportToCSV = () => {
    if (!response.evidence.data || response.evidence.data.length === 0) return;
    const headers = Object.keys(response.evidence.data[0]);
    const rows = response.evidence.data.map((r) => headers.map((h) => JSON.stringify(r[h] ?? '')).join(','));
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `datasage_evidence_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const getVerificationBadge = () => {
    const status = response.verification.status;
    const score = Math.round(response.verification.confidence_score * 100);

    if (status === 'VERIFIED') {
      return (
        <span className="inline-flex items-center space-x-1.5 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold px-3 py-1 rounded-full shadow-sm">
          <ShieldCheck className="w-4 h-4" />
          <span>VERIFIED ({score}% Confidence)</span>
        </span>
      );
    }
    if (status === 'PARTIALLY_VERIFIED') {
      return (
        <span className="inline-flex items-center space-x-1.5 bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
          <ShieldAlert className="w-4 h-4" />
          <span>PARTIALLY VERIFIED ({score}%)</span>
        </span>
      );
    }
    return (
      <span className="inline-flex items-center space-x-1.5 bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs font-semibold px-3 py-1 rounded-full">
        <XCircle className="w-4 h-4" />
        <span>{status.replace('_', ' ')}</span>
      </span>
    );
  };

  const filteredEvidenceRows = response.evidence.data.filter((row) =>
    Object.values(row).some((val) => String(val).toLowerCase().includes(tableFilter.toLowerCase()))
  );

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-2xl mb-8 space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between border-b border-slate-800 pb-4 gap-3">
        <div>
          <span className="text-xs text-indigo-400 font-mono font-medium">Question Asked</span>
          <h3 className="text-lg font-bold text-white tracking-tight">{response.question}</h3>
        </div>
        <div className="flex items-center space-x-3">
          {getVerificationBadge()}
          <span className="text-xs text-slate-500 font-mono">{response.execution_time_ms} ms</span>
        </div>
      </div>

      {/* Answer Callout Box */}
      <div className="bg-slate-950 border border-indigo-500/20 rounded-xl p-5 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-500/5 rounded-full blur-2xl pointer-events-none" />
        <div className="flex items-start space-x-3">
          <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg mt-0.5">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <span className="text-[10px] font-mono uppercase text-indigo-400 tracking-wider">Grounding Answer</span>
            <div className="text-slate-100 font-medium text-base sm:text-lg mt-1 leading-relaxed whitespace-pre-line">
              {response.answer}
            </div>
          </div>
        </div>
      </div>

      {/* Warnings if any */}
      {response.warnings.length > 0 && (
        <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-4 text-xs text-amber-300 space-y-1">
          <div className="flex items-center space-x-2 font-semibold">
            <Info className="w-4 h-4" />
            <span>Execution Warnings ({response.warnings.length}):</span>
          </div>
          <ul className="list-disc list-inside space-y-0.5 text-amber-200/90 pl-1">
            {response.warnings.map((w, idx) => (
              <li key={idx}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Chart Visualization if spec present */}
      {response.visualization && <ChartView spec={response.visualization} />}

      {/* Supporting Evidence Data Table */}
      <div className="border border-slate-800 rounded-xl overflow-hidden bg-slate-950/60">
        <div className="bg-slate-950 p-4 border-b border-slate-800 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center space-x-2">
            <Table className="w-4 h-4 text-indigo-400" />
            <h4 className="text-sm font-semibold text-white">Supporting Evidence Table</h4>
            <span className="text-xs text-slate-400 font-mono bg-slate-900 px-2 py-0.5 rounded border border-slate-800">
              {response.evidence.row_count_after_filter} calculated rows
            </span>
          </div>

          <div className="flex items-center space-x-2 w-full sm:w-auto">
            <input
              type="text"
              placeholder="Filter table rows..."
              value={tableFilter}
              onChange={(e) => setTableFilter(e.target.value)}
              className="bg-slate-900 border border-slate-800 text-xs text-white px-3 py-1 rounded-lg focus:outline-none focus:border-indigo-500 w-full sm:w-48"
            />
            <button
              onClick={exportToCSV}
              className="flex items-center space-x-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs px-3 py-1 rounded-lg border border-slate-700 transition-all flex-shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              <span>CSV</span>
            </button>
          </div>
        </div>

        {filteredEvidenceRows.length === 0 ? (
          <div className="p-6 text-center text-xs text-slate-500">No rows to display in evidence table.</div>
        ) : (
          <div className="overflow-x-auto max-h-64">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-900 text-slate-400 uppercase font-mono border-b border-slate-800 sticky top-0">
                <tr>
                  {Object.keys(filteredEvidenceRows[0]).map((col) => (
                    <th key={col} className="py-2.5 px-3 whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filteredEvidenceRows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40">
                    {Object.keys(filteredEvidenceRows[0]).map((col) => (
                      <td key={col} className="py-2 px-3 whitespace-nowrap font-mono text-slate-200">
                        {row[col] !== null && row[col] !== undefined ? String(row[col]) : <span className="text-slate-600">null</span>}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Collapsible "How DataSage calculated this" Audit Drawer */}
      <div className="border border-slate-800 rounded-xl bg-slate-950/40 overflow-hidden">
        <button
          onClick={() => setShowAudit(!showAudit)}
          className="w-full p-4 flex items-center justify-between bg-slate-950 hover:bg-slate-900 text-left transition-colors"
        >
          <div className="flex items-center space-x-2">
            <Terminal className="w-4 h-4 text-indigo-400" />
            <span className="text-xs font-semibold text-slate-200 uppercase tracking-wider">How DataSage Calculated This (Auditable Pipeline)</span>
          </div>
          {showAudit ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
        </button>

        {showAudit && (
          <div className="p-5 border-t border-slate-800 space-y-6 text-xs text-slate-300">
            {/* Step 1: Structured Plan */}
            <div>
              <h5 className="font-semibold text-white mb-2 flex items-center space-x-2">
                <span className="w-5 h-5 rounded-full bg-indigo-600 text-white flex items-center justify-center text-[10px]">1</span>
                <span>Structured Analysis Plan (Pydantic Schema)</span>
              </h5>
              <div className="bg-slate-900 border border-slate-800 rounded-lg p-3 space-y-1 font-mono text-slate-300">
                <p><span className="text-indigo-400">Intent:</span> {response.analysis_plan.intent}</p>
                <p><span className="text-indigo-400">Target Metrics:</span> {JSON.stringify(response.analysis_plan.metrics)}</p>
                <p><span className="text-indigo-400">Target Dimensions:</span> {JSON.stringify(response.analysis_plan.dimensions)}</p>
                <p><span className="text-indigo-400">Aggregation:</span> {response.analysis_plan.aggregation}</p>
                <p><span className="text-indigo-400">Sort:</span> {response.analysis_plan.sort} | <span className="text-indigo-400">Limit:</span> {response.analysis_plan.limit ?? 'None'}</p>
                <p><span className="text-indigo-400">Reasoning Summary:</span> "{response.analysis_plan.reasoning_summary}"</p>
              </div>
            </div>

            {/* Step 2: Verification Engine Results */}
            <div>
              <h5 className="font-semibold text-white mb-2 flex items-center space-x-2">
                <span className="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center text-[10px]">2</span>
                <span>Deterministic Post-Execution Verification Checks</span>
              </h5>
              <div className="space-y-2">
                {response.verification.checks.map((c, idx) => (
                  <div key={idx} className="flex items-start space-x-2 bg-slate-900/80 p-2.5 rounded border border-slate-800">
                    {c.passed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                    ) : (
                      <XCircle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
                    )}
                    <div>
                      <span className="font-medium text-white">{c.check_name}: </span>
                      <span className="text-slate-400">{c.details}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
