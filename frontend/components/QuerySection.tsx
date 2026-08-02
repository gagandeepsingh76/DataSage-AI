'use client';

import React, { useState } from 'react';
import { Search, Sparkles, Send, Loader2 } from 'lucide-react';

interface QuerySectionProps {
  onExecuteQuery: (question: string) => void;
  isQuerying: boolean;
}

const SAMPLE_QUESTIONS = [
  "Which region generated the most revenue?",
  "What were the top 3 products by profit in the Electronics category?",
  "Show the trend in monthly revenue over time.",
  "What percentage of total revenue comes from Electronics?",
  "Compare revenue across customer segments.",
  "Which month grew fastest in revenue?",
  "Are there any unusual or outlier transactions in revenue?"
];

export const QuerySection: React.FC<QuerySectionProps> = ({ onExecuteQuery, isQuerying }) => {
  const [question, setQuestion] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || isQuerying) return;
    onExecuteQuery(question.trim());
  };

  const handleChipClick = (sampleQ: string) => {
    setQuestion(sampleQ);
    onExecuteQuery(sampleQ);
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl mb-8">
      <div className="flex items-center space-x-2 mb-4">
        <Sparkles className="w-5 h-5 text-indigo-400" />
        <h3 className="text-lg font-bold text-white tracking-tight">Ask DataSage AI an Analytical Question</h3>
      </div>

      <form onSubmit={handleSubmit} className="relative mb-4">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g. Which region grew fastest last quarter? or Top 5 products by profit..."
          disabled={isQuerying}
          className="w-full bg-slate-950 border border-slate-700/80 rounded-xl py-3.5 pl-4 pr-28 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all shadow-inner"
        />

        <button
          type="submit"
          disabled={!question.trim() || isQuerying}
          className="absolute right-2 top-2 bottom-2 bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-800 text-white text-xs font-semibold px-4 rounded-lg flex items-center space-x-2 transition-all shadow-md"
        >
          {isQuerying ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin text-white" />
              <span>Analyzing...</span>
            </>
          ) : (
            <>
              <span>Execute</span>
              <Send className="w-3.5 h-3.5" />
            </>
          )}
        </button>
      </form>

      {/* Quick Sample Prompt Chips */}
      <div>
        <p className="text-xs text-slate-400 font-medium mb-2">Example Analytical Prompts:</p>
        <div className="flex flex-wrap gap-2">
          {SAMPLE_QUESTIONS.map((sq, idx) => (
            <button
              key={idx}
              onClick={() => handleChipClick(sq)}
              disabled={isQuerying}
              className="bg-slate-800/60 hover:bg-indigo-600/20 hover:border-indigo-500/40 border border-slate-700/60 text-slate-300 text-xs px-3 py-1.5 rounded-lg transition-all text-left"
            >
              {sq}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};
