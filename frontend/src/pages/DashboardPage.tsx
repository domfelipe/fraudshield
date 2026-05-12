import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { useAuth } from '../hooks/useAuth';
import MetricCard from '../components/dashboard/MetricCard';
import { Download, BarChart3, RefreshCw } from 'lucide-react';
import { cn } from '../lib/utils';

interface DashboardMetrics {
  period: string;
  total_transactions: number;
  total_alerts: number;
  fraud_rate_pct: number;
  false_positive_rate_pct: number;
  alerts_by_status: Record<string, number>;
  alerts_by_hour: { hour: number; count: number }[];
  top_triggering_rules: { rule_name: string; alert_count: number }[];
  score_distribution: Record<string, number>;
}

async function apiFetch(path: string) {
  const token = localStorage.getItem('fraudshield_token');
  const res = await fetch(`/api/v1${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  return res.json();
}

const STATUS_COLORS: Record<string, string> = {
  pending: '#3b82f6',
  confirmed: '#ef4444',
  false_positive: '#22c55e',
  escalated: '#eab308',
};

export default function DashboardPage() {
  const { isAdmin } = useAuth();
  const [period, setPeriod] = useState('24h');

  const { data, isLoading, refetch } = useQuery<DashboardMetrics>({
    queryKey: ['dashboard', period],
    queryFn: () => apiFetch(`/dashboard/metrics?period=${period}`),
    refetchInterval: 30000,
  });

  if (isLoading || !data) {
    return (
      <div className="flex items-center justify-center h-full">
        <RefreshCw className="w-6 h-6 animate-spin text-blue-500" />
      </div>
    );
  }

  const statusPie = Object.entries(data.alerts_by_status)
    .filter(([, v]) => v > 0)
    .map(([name, value]) => ({ name, value }));

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Dashboard</h2>
        <div className="flex items-center gap-2">
          {['24h', '7d', '30d', '90d'].map(p => (
            <button
              key={p}
              onClick={() => setPeriod(p)}
              className={cn(
                'px-3 py-1 text-xs rounded-lg font-medium transition-colors',
                period === p ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200',
              )}
            >
              {p}
            </button>
          ))}
          {isAdmin && (
            <a
              href={`/api/v1/dashboard/report?from_date=2026-01-01&to_date=2026-12-31&format=csv`}
              className="flex items-center gap-1 px-3 py-1 bg-green-600 text-white text-xs rounded-lg hover:bg-green-700"
            >
              <Download className="w-3 h-3" />
              CSV
            </a>
          )}
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard label="Transações" value={data.total_transactions.toLocaleString()} color="blue" />
        <MetricCard label="Alertas" value={data.total_alerts.toLocaleString()} color="red" />
        <MetricCard label="Taxa de Fraude" value={`${data.fraud_rate_pct}%`} color="yellow" />
        <MetricCard label="Falsos Positivos" value={`${data.false_positive_rate_pct}%`} color="green" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white border rounded-xl p-4">
          <h3 className="text-sm font-semibold text-gray-900 mb-4">Alertas por Hora</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={data.alerts_by_hour}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hour" tickFormatter={h => `${h}h`} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white border rounded-xl p-4">
          <h3 className="text-sm font-semibold text-gray-900 mb-4">Status dos Alertas</h3>
          {statusPie.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={statusPie}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  dataKey="value"
                  label={({ name, value }) => `${name}: ${value}`}
                >
                  {statusPie.map(entry => (
                    <Cell key={entry.name} fill={STATUS_COLORS[entry.name] || '#6b7280'} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[200px] text-sm text-gray-400">
              Sem dados
            </div>
          )}
        </div>

        <div className="bg-white border rounded-xl p-4 md:col-span-2">
          <h3 className="text-sm font-semibold text-gray-900 mb-4">Top Regras por Alertas</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={data.top_triggering_rules} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="rule_name" type="category" width={130} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="alert_count" fill="#8b5cf6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
