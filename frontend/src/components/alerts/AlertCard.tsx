import type { AlertSummary } from '../../api/client';
import { formatCurrency, formatRelative, getScoreColor, getScoreBg, getStatusBadge, cn } from '../../lib/utils';

interface Props {
  alert: AlertSummary;
  isSelected: boolean;
  onClick: () => void;
}

export default function AlertCard({ alert, isSelected, onClick }: Props) {
  const badge = getStatusBadge(alert.status);

  return (
    <div
      onClick={onClick}
      className={cn(
        'flex items-center gap-3 p-3 cursor-pointer transition-all duration-150 border-l-4',
        isSelected ? 'bg-blue-50 border-blue-500' : 'bg-white border-transparent hover:bg-gray-50',
      )}
    >
      <div className={cn('w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold text-white shrink-0', getScoreColor(alert.score))}>
        {alert.score}
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between gap-2">
          <span className="font-semibold text-sm text-gray-900">{formatCurrency(alert.amount)}</span>
          <span className="text-xs text-gray-400 shrink-0">{formatRelative(alert.created_at)}</span>
        </div>
        <p className="text-sm text-gray-600 truncate">{alert.merchant_name}</p>
        <div className="flex items-center gap-2 mt-1">
          <span className="text-xs bg-gray-100 text-gray-600 rounded px-1.5 py-0.5">{alert.top_rule}</span>
          <span className={cn('text-xs px-1.5 py-0.5 rounded font-medium', badge.cls)}>{badge.label}</span>
        </div>
      </div>
    </div>
  );
}
