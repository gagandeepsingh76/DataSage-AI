'use client';

import React, { useState } from 'react';
import { DatasetOverview, ColumnProfile, DataQualityInsight } from '@/types';
import { Layers, AlertTriangle, Table, ShieldAlert, CheckCircle2, Hash, Calendar, Tag, DollarSign, Percent, Key } from 'lucide-react';

interface DatasetProfileViewProps {
  profile: DatasetOverview;
  onResetDataset: () => void;
}

export const DatasetProfileView: React.FC<DatasetProfileViewProps> = ({ profile, onResetDataset }) => {
  const [activeTab, setActiveTab] = useState<'columns' | 'quality' | 'preview'>('columns');
  const [searchTerm, setSearchTerm] = useState('');

  const filteredColumns = profile.columns.filter((col) =>
    col.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    col.semantic_category.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getCategoryBadge = (cat: string) => {
    switch (cat) {
      case 'currency':
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"><DollarSign className="w-3 h-3 mr-1" /> Currency</span>;
      case 'numeric':
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-500/10 text-blue-400 border border-blue-500/20"><Hash className="w-3 h-3 mr-1" /> Numeric</span>;
      case 'datetime':
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-purple-500/10 text-purple-400 border border-purple-500/20"><Calendar className="w-3 h-3 mr-1" /> Datetime</span>;
      case 'categorical':
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-amber-500/10 text-amber-400 border border-amber-500/20"><Tag className="w-3 h-3 mr-1" /> Categorical</span>;
      case 'identifier':
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-cyan-500/10 text-cyan-400 border border-cyan-500/20"><Key className="w-3 h-3 mr-1" /> Identifier</span>;
      case 'percentage':
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-teal-500/10 text-teal-400 border border-teal-500/20"><Percent className="w-3 h-3 mr-1" /> Percentage</span>;
      default:
        return <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-700 text-slate-300">{cat}</span>;
    }
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl mb-8">
      {/* Top Header Card */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between border-b border-slate-800 pb-6 mb-6 gap-4">
        <div>
          <div className="flex items-center space-x-3">
            <h2 className="text-xl font-bold text-white tracking-tight">{profile.filename}</h2>
            <span className="bg-indigo-500/10 text-indigo-400 text-xs px-2.5 py-1 rounded-full border border-indigo-500/20 font-mono">
              ID: {profile.dataset_id}
            </span>
          </div>
          <p className="text-slate-400 text-xs mt-1">
            Processed {(profile.file_size_bytes / 1024).toFixed(1)} KB • {profile.row_count.toLocaleString()} Rows • {profile.column_count} Columns
          </p>
        </div>

        <button
          onClick={onResetDataset}
          className="text-xs text-slate-400 hover:text-white bg-slate-800 hover:bg-slate-700 border border-slate-700 px-3 py-1.5 rounded-lg transition-all"
        >
          Change / Upload New Dataset
        </button>
      </div>

      {/* Overview Stat Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-xl">
          <p className="text-xs text-slate-400 font-medium">Total Rows</p>
          <p className="text-2xl font-bold text-white mt-1">{profile.row_count.toLocaleString()}</p>
        </div>
        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-xl">
          <p className="text-xs text-slate-400 font-medium">Total Columns</p>
          <p className="text-2xl font-bold text-white mt-1">{profile.column_count}</p>
        </div>
        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-xl">
          <p className="text-xs text-slate-400 font-medium">Duplicate Rows</p>
          <p className={`text-2xl font-bold mt-1 ${profile.duplicated_row_count > 0 ? 'text-amber-400' : 'text-emerald-400'}`}>
            {profile.duplicated_row_count}
          </p>
        </div>
        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-xl">
          <p className="text-xs text-slate-400 font-medium">Quality Flags</p>
          <p className={`text-2xl font-bold mt-1 ${profile.quality_insights.length > 0 ? 'text-indigo-400' : 'text-emerald-400'}`}>
            {profile.quality_insights.length}
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center justify-between border-b border-slate-800 mb-4">
        <div className="flex space-x-2">
          <button
            onClick={() => setActiveTab('columns')}
            className={`pb-3 px-3 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'columns'
                ? 'border-indigo-500 text-indigo-400'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            Column Schema ({profile.columns.length})
          </button>
          <button
            onClick={() => setActiveTab('quality')}
            className={`pb-3 px-3 text-xs font-semibold border-b-2 transition-all relative ${
              activeTab === 'quality'
                ? 'border-indigo-500 text-indigo-400'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            Data Quality Insights
            {profile.quality_insights.length > 0 && (
              <span className="ml-1.5 bg-amber-500/20 text-amber-400 text-[10px] px-1.5 py-0.2 rounded-full font-mono">
                {profile.quality_insights.length}
              </span>
            )}
          </button>
          <button
            onClick={() => setActiveTab('preview')}
            className={`pb-3 px-3 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'preview'
                ? 'border-indigo-500 text-indigo-400'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            Dataset Preview
          </button>
        </div>

        {activeTab === 'columns' && (
          <input
            type="text"
            placeholder="Search column..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="bg-slate-950 border border-slate-800 text-xs text-white px-3 py-1 rounded-lg focus:outline-none focus:border-indigo-500 mb-2"
          />
        )}
      </div>

      {/* Tab Content 1: Column Schema Table */}
      {activeTab === 'columns' && (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950 text-slate-400 uppercase font-mono border-b border-slate-800">
              <tr>
                <th className="py-2.5 px-3">Column Name</th>
                <th className="py-2.5 px-3">Semantic Category</th>
                <th className="py-2.5 px-3">Data Type</th>
                <th className="py-2.5 px-3">Missing Values</th>
                <th className="py-2.5 px-3">Unique Values</th>
                <th className="py-2.5 px-3">Stats / Sample</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredColumns.map((col) => (
                <tr key={col.name} className="hover:bg-slate-800/40">
                  <td className="py-3 px-3 font-medium text-white font-mono">{col.name}</td>
                  <td className="py-3 px-3">{getCategoryBadge(col.semantic_category)}</td>
                  <td className="py-3 px-3 font-mono text-slate-400">{col.dtype}</td>
                  <td className="py-3 px-3">
                    <span className={col.missing_percentage > 0 ? 'text-amber-400 font-semibold' : 'text-slate-400'}>
                      {col.missing_count} ({col.missing_percentage}%)
                    </span>
                  </td>
                  <td className="py-3 px-3 text-slate-300 font-mono">{col.unique_count.toLocaleString()}</td>
                  <td className="py-3 px-3 text-slate-400 max-w-xs truncate">
                    {col.mean_val !== undefined && col.mean_val !== null ? (
                      <span className="font-mono text-xs">
                        μ: {col.mean_val} | min: {col.min_val} | max: {col.max_val}
                      </span>
                    ) : (
                      <span className="text-slate-500">{col.sample_values.join(', ')}</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Tab Content 2: Data Quality Insights */}
      {activeTab === 'quality' && (
        <div className="space-y-3">
          {profile.quality_insights.length === 0 ? (
            <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-xl p-4 flex items-center space-x-3 text-emerald-300 text-xs">
              <CheckCircle2 className="w-5 h-5 flex-shrink-0" />
              <span>No critical data quality issues detected! The dataset is clean and ready for analytical queries.</span>
            </div>
          ) : (
            profile.quality_insights.map((insight, idx) => (
              <div
                key={idx}
                className="bg-slate-950 border border-slate-800 rounded-xl p-4 flex items-start space-x-3"
              >
                <div className="p-2 bg-amber-500/10 text-amber-400 rounded-lg mt-0.5">
                  <AlertTriangle className="w-4 h-4" />
                </div>
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-semibold text-white uppercase font-mono">{insight.issue_type}</span>
                    {insight.column && (
                      <span className="bg-slate-800 text-indigo-300 text-[10px] px-2 py-0.5 rounded font-mono">
                        Column: {insight.column}
                      </span>
                    )}
                  </div>
                  <p className="text-slate-300 text-xs mt-1">{insight.description}</p>
                  <p className="text-slate-400 text-xs mt-1 italic">Recommendation: {insight.recommendation}</p>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* Tab Content 3: Dataset Preview */}
      {activeTab === 'preview' && (
        <div className="overflow-x-auto max-h-80 border border-slate-800 rounded-xl">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950 text-slate-400 uppercase font-mono border-b border-slate-800 sticky top-0">
              <tr>
                {profile.columns.map((c) => (
                  <th key={c.name} className="py-2.5 px-3">
                    {c.name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {profile.preview_rows.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40">
                  {profile.columns.map((c) => (
                    <td key={c.name} className="py-2 px-3 whitespace-nowrap font-mono text-slate-300">
                      {row[c.name] !== null && row[c.name] !== undefined ? String(row[c.name]) : <span className="text-slate-600">null</span>}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
