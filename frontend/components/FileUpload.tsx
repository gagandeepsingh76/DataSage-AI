'use client';

import React, { useState, useRef } from 'react';
import { UploadCloud, FileSpreadsheet, FileText, CheckCircle2, AlertCircle, Sparkles, Loader2 } from 'lucide-react';
import { uploadDatasetFile } from '@/lib/api';
import { DatasetOverview } from '@/types';

interface FileUploadProps {
  onUploadSuccess: (overview: DatasetOverview) => void;
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
}

export const FileUpload: React.FC<FileUploadProps> = ({ onUploadSuccess, isLoading, setIsLoading }) => {
  const [error, setError] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState<boolean>(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = async (file: File) => {
    setError(null);
    setIsLoading(true);
    try {
      const overview = await uploadDatasetFile(file);
      onUploadSuccess(overview);
    } catch (err: any) {
      setError(err.message || 'Failed to upload dataset file.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleLoadSample = async () => {
    setError(null);
    setIsLoading(true);
    try {
      // Fetch sample dataset from public/sample_data or root
      const response = await fetch('/sample_data/ecommerce_sales.csv');
      if (!response.ok) {
        throw new Error('Sample CSV file not found on server.');
      }
      const blob = await response.blob();
      const sampleFile = new File([blob], 'ecommerce_sales.csv', { type: 'text/csv' });
      await handleFile(sampleFile);
    } catch (err: any) {
      setError('Could not load sample dataset. Please upload your own CSV/XLSX file.');
      setIsLoading(false);
    }
  };

  return (
    <div className="w-full bg-slate-900/60 border border-slate-800 rounded-2xl p-6 sm:p-8 backdrop-blur-md shadow-xl">
      <div className="text-center max-w-2xl mx-auto mb-6">
        <h2 className="text-2xl font-bold text-white mb-2 tracking-tight">Upload Dataset for AI Research Analysis</h2>
        <p className="text-slate-400 text-sm">
          DataSage AI parses, profiles, and verifies your tabular data deterministically without guessing numbers.
        </p>
      </div>

      {/* Drag and Drop Zone */}
      <div
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`relative border-2 border-dashed rounded-xl p-8 sm:p-12 text-center cursor-pointer transition-all duration-200 ${
          dragActive
            ? 'border-indigo-500 bg-indigo-500/10 scale-[1.01]'
            : 'border-slate-700 hover:border-slate-500 bg-slate-950/40 hover:bg-slate-900/60'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.xlsx,.xls"
          className="hidden"
          onChange={(e) => {
            if (e.target.files && e.target.files[0]) handleFile(e.target.files[0]);
          }}
        />

        {isLoading ? (
          <div className="flex flex-col items-center justify-center space-y-4">
            <Loader2 className="w-12 h-12 text-indigo-400 animate-spin" />
            <div>
              <p className="text-white font-medium text-base">Profiling Dataset & Extracting Semantic Schema...</p>
              <p className="text-slate-400 text-xs mt-1">Calculating missing counts, statistics, and quality insights</p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center space-y-4">
            <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 group-hover:scale-110 transition-transform">
              <UploadCloud className="w-8 h-8" />
            </div>
            <div>
              <p className="text-slate-200 font-semibold text-base">
                Click to upload or drag & drop CSV or Excel files
              </p>
              <p className="text-slate-400 text-xs mt-1">
                Supports <span className="text-indigo-300 font-medium">.CSV, .XLSX, .XLS</span> (Up to 25 MB / 100,000 rows)
              </p>
            </div>
          </div>
        )}
      </div>

      {error && (
        <div className="mt-4 bg-rose-500/10 border border-rose-500/30 rounded-xl p-4 flex items-center space-x-3 text-rose-300 text-sm">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Quick Sample Dataset Action */}
      <div className="mt-6 flex flex-col sm:flex-row items-center justify-between bg-slate-800/40 border border-slate-700/60 rounded-xl p-4">
        <div className="flex items-center space-x-3 mb-3 sm:mb-0">
          <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg">
            <FileSpreadsheet className="w-5 h-5" />
          </div>
          <div>
            <p className="text-slate-200 font-medium text-xs sm:text-sm">Don't have a dataset ready?</p>
            <p className="text-slate-400 text-xs">Load our benchmark e-commerce sales dataset (150 rows)</p>
          </div>
        </div>
        <button
          onClick={(e) => {
            e.stopPropagation();
            handleLoadSample();
          }}
          disabled={isLoading}
          className="flex items-center space-x-2 bg-slate-800 hover:bg-slate-700 border border-slate-600 text-indigo-300 hover:text-white px-4 py-2 rounded-lg text-xs font-semibold transition-all shadow-sm"
        >
          <Sparkles className="w-4 h-4 text-indigo-400" />
          <span>Load Sample E-Commerce CSV</span>
        </button>
      </div>
    </div>
  );
};
