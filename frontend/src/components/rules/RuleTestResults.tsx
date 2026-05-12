import { BarChart3 } from 'lucide-react';

interface Props {
  result: {
    total_transactions_evaluated: number;
    would_trigger_count: number;
    would_trigger_pct: number;
    estimated_false_positives: number;
  } | null;
  loading: boolean;
}

export default function RuleTestResults({ result, loading }: Props) {
  if (loading) {
    return (
      <div className="p-4 border rounded-xl bg-white">
        <div className="animate-pulse space-y-3">
          <div className="h-4 bg-gray-200 rounded w-48" />
          <div className="h-8 bg-gray-200 rounded w-32" />
          <div className="h-4 bg-gray-200 rounded w-64" />
        </div>
      </div>
    );
  }

  if (!result) return null;

  return (
    <div className="p-4 border rounded-xl bg-white space-y-3">
      <div className="flex items-center gap-2">
        <BarChart3 className="w-4 h-4 text-blue-600" />
        <h4 className="text-sm font-semibold text-gray-900">Resultado do Teste</h4>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">Transações avaliadas</p>
          <p className="text-lg font-semibold text-gray-900">{result.total_transactions_evaluated.toLocaleString()}</p>
        </div>
        <div className="bg-yellow-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">Disparariam</p>
          <p className="text-lg font-semibold text-yellow-700">{result.would_trigger_count.toLocaleString()}</p>
        </div>
        <div className="bg-blue-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">% de transações</p>
          <p className="text-lg font-semibold text-blue-700">{result.would_trigger_pct}%</p>
        </div>
        <div className="bg-red-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">Est. falsos positivos</p>
          <p className="text-lg font-semibold text-red-700">{result.estimated_false_positives}</p>
        </div>
      </div>
    </div>
  );
}
