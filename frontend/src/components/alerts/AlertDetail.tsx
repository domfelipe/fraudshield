import { useState } from 'react';
import type { AlertDetail } from '../../api/client';
import { useAlertDetail, useDecideAlert } from '../../hooks/useAlerts';
import { formatCurrency, formatDate, getScoreColor, getScoreBg, getStatusBadge, cn } from '../../lib/utils';
import { ShieldOff, CheckCircle, ArrowUp, Loader2, FileText } from 'lucide-react';

interface Props {
  alertId: string | null;
}

export default function AlertDetailPanel({ alertId }: Props) {
  const { data: alert, isLoading } = useAlertDetail(alertId);
  const { mutate: doDecide } = useDecideAlert();
  const [decision, setDecision] = useState<string | null>(null);
  const [justification, setJustification] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!alertId) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400">
        <div className="text-center">
          <FileText className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p className="text-sm">Selecione um alerta para ver os detalhes</p>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-6 h-6 animate-spin text-blue-500" />
      </div>
    );
  }

  if (!alert) {
    return <div className="p-4 text-center text-red-500 text-sm">Alerta não encontrado</div>;
  }

  const badge = getStatusBadge(alert.status);
  const isPending = alert.status === 'pending';

  const handleDecide = async (d: string) => {
    if (d === 'confirmed') {
      setSubmitting(true);
      try {
        await doDecide(alert.id, { decision: d });
      } finally {
        setSubmitting(false);
      }
      return;
    }
    setDecision(d);
  };

  const submitWithJustification = async () => {
    if (!decision) return;
    setSubmitting(true);
    try {
      await doDecide(alert.id, { decision, justification });
    } finally {
      setSubmitting(false);
      setDecision(null);
      setJustification('');
    }
  };

  return (
    <div className="p-6 space-y-5 overflow-y-auto h-full">
      
      <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-xl">
        <div className={cn('w-16 h-16 rounded-full flex items-center justify-center text-xl font-bold text-white', getScoreColor(alert.score))}>
          {alert.score}
        </div>
        <div>
          <p className="text-sm font-medium text-gray-900">Score de Risco</p>
          <p className="text-xs text-gray-500">de 100 pontos</p>
        </div>
      </div>

      
      <div className="bg-white border rounded-xl p-4 space-y-2">
        <h3 className="text-sm font-semibold text-gray-900 mb-2">Transação</h3>
        <Row label="Valor" value={formatCurrency(alert.amount || 0)} />
        <Row label="Estabelecimento" value={alert.merchant_name || '-'} />
        <Row label="Categoria" value={alert.merchant_category || '-'} />
        <Row label="Canal" value={alert.channel || '-'} />
      </div>

      
      {alert.triggered_rules && alert.triggered_rules.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-gray-900">Regras Acionadas</h3>
          {alert.triggered_rules.map((rule, i) => (
            <div key={i} className="bg-white border rounded-xl p-3">
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium text-gray-900">{rule.rule_name}</span>
                <span className={cn('text-xs px-2 py-0.5 rounded-full font-medium', getScoreBg(rule.score))}>
                  +{rule.score}
                </span>
              </div>
              <p className="text-xs text-gray-600">{rule.explanation}</p>
            </div>
          ))}
        </div>
      )}

      
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
        <p className="text-sm text-blue-900 whitespace-pre-line">{alert.explanation}</p>
      </div>

      
      {isPending && !decision && (
        <div className="flex gap-2 pt-2">
          <button
            onClick={() => handleDecide('confirmed')}
            disabled={submitting}
            className="flex-1 flex items-center justify-center gap-1.5 py-2.5 bg-red-600 hover:bg-red-700 disabled:bg-red-400 text-white text-sm font-medium rounded-lg transition-colors"
          >
            {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <ShieldOff className="w-4 h-4" />}
            Confirmar Fraude
          </button>
          <button
            onClick={() => handleDecide('false_positive')}
            className="flex-1 flex items-center justify-center gap-1.5 py-2.5 bg-green-600 hover:bg-green-700 text-white text-sm font-medium rounded-lg transition-colors"
          >
            <CheckCircle className="w-4 h-4" />
            Falso Positivo
          </button>
          <button
            onClick={() => handleDecide('escalated')}
            className="flex-1 flex items-center justify-center gap-1.5 py-2.5 bg-yellow-500 hover:bg-yellow-600 text-white text-sm font-medium rounded-lg transition-colors"
          >
            <ArrowUp className="w-4 h-4" />
            Escalar
          </button>
        </div>
      )}

      
      {decision && decision !== 'confirmed' && (
        <div className="border rounded-xl p-4 space-y-3">
          <h4 className="text-sm font-medium text-gray-900">
            Justificativa para "{decision === 'false_positive' ? 'Falso Positivo' : 'Escalar'}"
          </h4>
          <textarea
            value={justification}
            onChange={(e) => setJustification(e.target.value)}
            className="w-full border rounded-lg p-2 text-sm"
            rows={3}
            placeholder="Descreva o motivo da decisão..."
          />
          <div className="flex gap-2">
            <button
              onClick={submitWithJustification}
              disabled={submitting || !justification.trim()}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white text-sm rounded-lg"
            >
              {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Confirmar'}
            </button>
            <button onClick={() => setDecision(null)} className="px-4 py-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
              Cancelar
            </button>
          </div>
        </div>
      )}

      
      {!isPending && alert.decision && (
        <div className="border rounded-xl p-4 space-y-2 bg-gray-50">
          <div className="flex items-center gap-2">
            <span className={cn('text-sm px-3 py-1 rounded-full font-medium', getStatusBadge(alert.status).cls)}>
              {getStatusBadge(alert.status).label}
            </span>
          </div>
          {alert.decided_by && (
            <p className="text-xs text-gray-500">
              Decidido por <span className="font-medium">{alert.decided_by}</span>
              {alert.decided_at && ` em ${formatDate(alert.decided_at)}`}
            </p>
          )}
          {alert.justification && (
            <p className="text-sm text-gray-600 italic mt-1">{alert.justification}</p>
          )}
        </div>
      )}
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between text-sm">
      <span className="text-gray-500">{label}</span>
      <span className="text-gray-900 font-medium">{value}</span>
    </div>
  );
}
