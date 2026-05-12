import { useState } from 'react';
import type { AlertFilters, AlertSummary } from '../../api/client';
import { useAlertQueue } from '../../hooks/useAlerts';
import AlertCard from './AlertCard';
import { Search, X } from 'lucide-react';

interface Props {
  selectedId: string | null;
  onSelect: (id: string) => void;
}

export default function AlertQueue({ selectedId, onSelect }: Props) {
  const [filters, setFilters] = useState<AlertFilters>({ status: 'pending' });
  const { data, isLoading, isError } = useAlertQueue(filters);

  return (
    <div className="flex flex-col h-full">
      <div className="p-3 border-b bg-white shrink-0 space-y-2">
        <div className="flex gap-2">
          <select
            value={filters.status || ''}
            onChange={(e) => setFilters(f => ({ ...f, status: e.target.value || undefined }))}
            className="text-xs border rounded-lg px-2 py-1.5 bg-white"
          >
            <option value="">Todos</option>
            <option value="pending">Pendentes</option>
            <option value="confirmed">Confirmados</option>
            <option value="false_positive">Falsos Positivos</option>
            <option value="escalated">Escalados</option>
          </select>

          <input
            type="number"
            placeholder="Score mín."
            className="text-xs border rounded-lg px-2 py-1.5 w-20"
            onChange={(e) => setFilters(f => ({ ...f, min_score: e.target.value ? Number(e.target.value) : undefined }))}
          />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto divide-y divide-gray-100">
        {isLoading && (
          <div className="p-3 space-y-3">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className="flex items-center gap-3 animate-pulse">
                <div className="w-10 h-10 rounded-full bg-gray-200" />
                <div className="flex-1 space-y-1.5">
                  <div className="h-4 bg-gray-200 rounded w-24" />
                  <div className="h-3 bg-gray-200 rounded w-32" />
                </div>
              </div>
            ))}
          </div>
        )}

        {isError && (
          <div className="p-4 text-center text-sm text-red-600">
            Erro ao carregar alertas
          </div>
        )}

        {data && data.items.length === 0 && (
          <div className="p-8 text-center">
            <Search className="w-8 h-8 text-gray-300 mx-auto mb-2" />
            <p className="text-sm text-gray-500">Nenhum alerta encontrado</p>
          </div>
        )}

        {data?.items.map(alert => (
          <AlertCard
            key={alert.id}
            alert={alert}
            isSelected={alert.id === selectedId}
            onClick={() => onSelect(alert.id)}
          />
        ))}
      </div>

      {data && (
        <div className="p-2 border-t bg-white text-xs text-gray-500 text-center shrink-0">
          {data.total} alertas
        </div>
      )}
    </div>
  );
}
