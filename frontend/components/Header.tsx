'use client';

import React, { useEffect, useState } from 'react';
import { Database, ShieldCheck, Cpu, LayoutDashboard, FileText, Sparkles } from 'lucide-react';
import { checkBackendHealth } from '@/lib/api';

interface HeaderProps {
  activeTab: 'dashboard' | 'architecture' | 'benchmark';
  setActiveTab: (tab: 'dashboard' | 'architecture' | 'benchmark') => void;
}

export const Header: React.FC<HeaderProps> = ({ activeTab, setActiveTab }) => {
  const [health, setHealth] = useState<{ status: string; llm_provider: string }>({ status: 'checking', llm_provider: '...' });

  useEffect(() => {
    checkBackendHealth().then(setHealth);
    const interval = setInterval(() => {
      checkBackendHealth().then(setHealth);
    }, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="bg-slate-900 border-b border-slate-800 text-white sticky top-0 z-50 backdrop-blur-md bg-slate-900/90">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Tagline */}
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('dashboard')}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 via-blue-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/30">
              <Database className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-bold text-xl tracking-tight text-white">DataSage</span>
                <span className="bg-indigo-500/20 border border-indigo-400/30 text-indigo-300 text-xs font-semibold px-2 py-0.5 rounded-full">
                  AI Agent
                </span>
              </div>
              <p className="text-xs text-slate-400">Auditable Agentic CSV & Excel Data Analyst</p>
            </div>
          </div>

          {/* Tab Navigation */}
          <nav className="hidden md:flex items-center space-x-1 bg-slate-800/80 p-1 rounded-xl border border-slate-700/50">
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`flex items-center space-x-2 px-4 py-2 text-xs font-medium rounded-lg transition-all ${
                activeTab === 'dashboard'
                  ? 'bg-indigo-600 text-white shadow-md'
                  : 'text-slate-300 hover:text-white hover:bg-slate-700/50'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>Data Dashboard</span>
            </button>

            <button
              onClick={() => setActiveTab('architecture')}
              className={`flex items-center space-x-2 px-4 py-2 text-xs font-medium rounded-lg transition-all ${
                activeTab === 'architecture'
                  ? 'bg-indigo-600 text-white shadow-md'
                  : 'text-slate-300 hover:text-white hover:bg-slate-700/50'
              }`}
            >
              <Cpu className="w-4 h-4" />
              <span>Pipeline Architecture</span>
            </button>

            <button
              onClick={() => setActiveTab('benchmark')}
              className={`flex items-center space-x-2 px-4 py-2 text-xs font-medium rounded-lg transition-all ${
                activeTab === 'benchmark'
                  ? 'bg-indigo-600 text-white shadow-md'
                  : 'text-slate-300 hover:text-white hover:bg-slate-700/50'
              }`}
            >
              <FileText className="w-4 h-4" />
              <span>10 Q&A Benchmarks</span>
            </button>
          </nav>

          {/* Backend Status Pill */}
          <div className="flex items-center space-x-3">
            <div className="flex items-center space-x-2 bg-slate-800/90 border border-slate-700 px-3 py-1.5 rounded-full text-xs">
              <span className={`w-2 h-2 rounded-full ${health.status === 'healthy' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
              <span className="text-slate-300 font-mono">
                {health.status === 'healthy' ? 'Engine Online' : 'Connecting...'}
              </span>
              {health.llm_provider && (
                <span className="text-slate-500 font-sans border-l border-slate-700 pl-2">
                  {health.llm_provider.toUpperCase()}
                </span>
              )}
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};
