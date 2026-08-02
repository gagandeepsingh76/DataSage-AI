'use client';

import React from 'react';
import { VisualizationSpec } from '@/types';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  ScatterChart,
  Scatter,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

interface ChartViewProps {
  spec: VisualizationSpec;
}

const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#06b6d4'];

export const ChartView: React.FC<ChartViewProps> = ({ spec }) => {
  if (!spec || !spec.data || spec.data.length === 0) return null;

  const renderChart = () => {
    switch (spec.type) {
      case 'bar':
        return (
          <BarChart data={spec.data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey={spec.x_axis_key || undefined} stroke="#94a3b8" fontSize={11} />
            <YAxis stroke="#94a3b8" fontSize={11} />
            <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '12px' }} />
            <Legend wrapperStyle={{ fontSize: '12px', color: '#cbd5e1' }} />
            {spec.series.map((s, idx) => (
              <Bar key={s.data_key} dataKey={s.data_key} name={s.name} fill={COLORS[idx % COLORS.length]} radius={[4, 4, 0, 0]} />
            ))}
          </BarChart>
        );

      case 'line':
        return (
          <LineChart data={spec.data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey={spec.x_axis_key || undefined} stroke="#94a3b8" fontSize={11} />
            <YAxis stroke="#94a3b8" fontSize={11} />
            <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '12px' }} />
            <Legend wrapperStyle={{ fontSize: '12px', color: '#cbd5e1' }} />
            {spec.series.map((s, idx) => (
              <Line key={s.data_key} type="monotone" dataKey={s.data_key} name={s.name} stroke={COLORS[idx % COLORS.length]} strokeWidth={2.5} dot={{ r: 4 }} />
            ))}
          </LineChart>
        );

      case 'pie':
        return (
          <PieChart>
            <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '12px' }} />
            <Legend wrapperStyle={{ fontSize: '12px', color: '#cbd5e1' }} />
            <Pie
              data={spec.data}
              dataKey={spec.series[0]?.data_key || spec.y_axis_keys[0]}
              nameKey={spec.x_axis_key || undefined}
              cx="50%"
              cy="50%"
              outerRadius={90}
              innerRadius={45}
              label={({ name, percent }: { name?: string; percent?: number }) => `${name}: ${((percent || 0) * 100).toFixed(1)}%`}
            >
              {spec.data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
          </PieChart>
        );

      case 'scatter':
      case 'histogram':
      default:
        return (
          <BarChart data={spec.data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey={spec.x_axis_key || undefined} stroke="#94a3b8" fontSize={11} />
            <YAxis stroke="#94a3b8" fontSize={11} />
            <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '12px' }} />
            <Legend wrapperStyle={{ fontSize: '12px', color: '#cbd5e1' }} />
            {spec.y_axis_keys.map((key, idx) => (
              <Bar key={key} dataKey={key} fill={COLORS[idx % COLORS.length]} radius={[4, 4, 0, 0]} />
            ))}
          </BarChart>
        );
    }
  };

  return (
    <div className="bg-slate-950/80 border border-slate-800 rounded-xl p-4 mt-6">
      <h4 className="text-sm font-semibold text-slate-200 mb-4 flex items-center justify-between">
        <span>{spec.title}</span>
        <span className="text-[10px] font-mono text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20 uppercase">
          {spec.type} chart
        </span>
      </h4>
      <div className="w-full h-64">
        <ResponsiveContainer width="100%" height="100%">
          {renderChart()}
        </ResponsiveContainer>
      </div>
    </div>
  );
};
