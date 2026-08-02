'use client';

import React, { useState } from 'react';
import { Header } from '@/components/Header';
import { FileUpload } from '@/components/FileUpload';
import { DatasetProfileView } from '@/components/DatasetProfileView';
import { QuerySection } from '@/components/QuerySection';
import { AnswerCard } from '@/components/AnswerCard';
import { ArchitectureView } from '@/components/ArchitectureView';
import { BenchmarkView } from '@/components/BenchmarkView';
import { DatasetOverview, QueryResponse } from '@/types';
import { postDatasetQuery } from '@/lib/api';
import { Database, ShieldCheck, Cpu, ArrowRight, Sparkles } from 'lucide-react';

export default function Home() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'architecture' | 'benchmark'>('dashboard');
  const [datasetProfile, setDatasetProfile] = useState<DatasetOverview | null>(null);
  const [isLoadingFile, setIsLoadingFile] = useState<boolean>(false);
  const [isQuerying, setIsQuerying] = useState<boolean>(false);
  const [queryResponses, setQueryResponses] = useState<QueryResponse[]>([]);
  const [queryError, setQueryError] = useState<string | null>(null);

  const handleUploadSuccess = (profile: DatasetOverview) => {
    setDatasetProfile(profile);
    setQueryResponses([]);
    setQueryError(null);
  };

  const handleResetDataset = () => {
    setDatasetProfile(null);
    setQueryResponses([]);
    setQueryError(null);
  };

  const handleExecuteQuery = async (question: string) => {
    if (!datasetProfile) return;
    setIsQuerying(true);
    setQueryError(null);

    const history = queryResponses.map((r) => [
      { role: 'user', content: r.question },
      { role: 'assistant', content: r.answer }
    ]).flat();

    try {
      const response = await postDatasetQuery(datasetProfile.dataset_id, question, history);
      setQueryResponses((prev) => [response, ...prev]);
    } catch (err: any) {
      setQueryError(err.message || 'Failed to execute analytical query.');
    } finally {
      setIsQuerying(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans antialiased selection:bg-indigo-500 selection:text-white">
      {/* Header */}
      <Header activeTab={activeTab} setActiveTab={setActiveTab} />

      {/* Main Content */}
      <main className="flex-grow max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* TAB 1: DASHBOARD */}
        {activeTab === 'dashboard' && (
          <div>
            {!datasetProfile ? (
              <div className="space-y-8">
                {/* Landing Hero Section */}
                <div className="bg-gradient-to-b from-indigo-900/20 via-slate-900/50 to-slate-950 border border-indigo-500/20 rounded-3xl p-8 sm:p-12 text-center relative overflow-hidden shadow-2xl">
                  <div className="absolute -top-24 left-1/2 -translate-x-1/2 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />
                  
                  <span className="inline-flex items-center space-x-2 bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-xs font-semibold px-3 py-1 rounded-full mb-4">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>AI Analysis You Can Verify</span>
                  </span>

                  <h1 className="text-3xl sm:text-5xl font-extrabold text-white tracking-tight leading-tight max-w-3xl mx-auto">
                    Never Ask an LLM to Guess Your Data Numbers.
                  </h1>

                  <p className="text-slate-300 text-sm sm:text-base max-w-2xl mx-auto mt-4 leading-relaxed">
                    DataSage AI plans analytical calculations using LLM reasoning, computes exact arithmetic with deterministic Python Pandas tools, and verifies post-execution results.
                  </p>

                  <div className="flex flex-wrap items-center justify-center gap-6 mt-8 text-xs font-medium text-slate-400">
                    <div className="flex items-center space-x-2">
                      <ShieldCheck className="w-4 h-4 text-emerald-400" />
                      <span>Deterministic Computation</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Cpu className="w-4 h-4 text-indigo-400" />
                      <span>Auditable Pydantic Plans</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Database className="w-4 h-4 text-cyan-400" />
                      <span>Supports CSV & XLSX</span>
                    </div>
                  </div>
                </div>

                {/* Upload Component */}
                <FileUpload
                  onUploadSuccess={handleUploadSuccess}
                  isLoading={isLoadingFile}
                  setIsLoading={setIsLoadingFile}
                />
              </div>
            ) : (
              <div>
                {/* Dataset Overview Profile */}
                <DatasetProfileView
                  profile={datasetProfile}
                  onResetDataset={handleResetDataset}
                />

                {/* Query Input Bar */}
                <QuerySection
                  onExecuteQuery={handleExecuteQuery}
                  isQuerying={isQuerying}
                />

                {/* Query Errors */}
                {queryError && (
                  <div className="bg-rose-500/10 border border-rose-500/30 rounded-xl p-4 text-rose-300 text-xs mb-8">
                    {queryError}
                  </div>
                )}

                {/* Answer Cards Stream */}
                <div className="space-y-8">
                  {queryResponses.map((res, idx) => (
                    <AnswerCard key={idx} response={res} />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* TAB 2: ARCHITECTURE */}
        {activeTab === 'architecture' && <ArchitectureView />}

        {/* TAB 3: BENCHMARK */}
        {activeTab === 'benchmark' && <BenchmarkView />}
      </main>

      {/* Footer */}
      <footer className="bg-slate-900/80 border-t border-slate-800 py-6 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <p>© 2026 DataSage AI — Auditable Agentic Data Analyst Engine</p>
          <p className="font-mono text-slate-400">PLAN → EXECUTE → VERIFY → EXPLAIN</p>
        </div>
      </footer>
    </div>
  );
}
