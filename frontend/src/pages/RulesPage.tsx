import { useState, useCallback } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useAuth } from '../hooks/useAuth';
import type { DetectionRule } from '../api/client';
import RuleList from '../components/rules/RuleList';
import RuleForm from '../components/rules/RuleForm';
import RuleTestResults from '../components/rules/RuleTestResults';
import { Plus, Play, Power, PowerOff, Loader2, ShieldCheck, RefreshCw } from 'lucide-react';
import { cn } from '../lib/utils';

interface TestResult {
  total_transactions_evaluated: number;
  would_trigger_count: number;
  would_trigger_pct: number;
  estimated_false_positives: number;
}

async function apiFetch(path: string, options: RequestInit = {}) {
  const token = localStorage.getItem('fraudshield_token');
  const res = await fetch(`/api/v1${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers as Record<string, string> || {}),
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export default function RulesPage() {
  const { isAdmin } = useAuth();
  const qc = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [mode, setMode] = useState<'view' | 'create' | 'edit'>('view');
  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState<TestResult | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  const { data: rules = [], isLoading, refetch } = useQuery<DetectionRule[]>({
    queryKey: ['rules'],
    queryFn: () => apiFetch('/rules'),
    refetchInterval: 15000,
  });

  const selectedRule = rules.find(r => r.id === selectedId) || null;

  const handleCreate = () => {
    setSelectedId(null);
    setMode('create');
    setTestResult(null);
  };

  const handleEdit = () => {
    if (selectedRule) setMode('edit');
  };

  const handleSave = useCallback(async (data: { name: string; description: string; condition: string; weight: number; threshold: number }) => {
    setSaving(true);
    try {
      if (mode === 'create') {
        await apiFetch('/rules', { method: 'POST', body: JSON.stringify(data) });
      } else if (selectedRule) {
        await apiFetch(`/rules/${selectedRule.id}`, { method: 'PUT', body: JSON.stringify(data) });
      }
      setMode('view');
      setTestResult(null);
      refetch();
      qc.invalidateQueries({ queryKey: ['rules'] });
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Erro ao salvar');
    } finally {
      setSaving(false);
    }
  }, [mode, selectedRule, refetch, qc]);

  const handleToggle = async () => {
    if (!selectedRule) return;
    setActionLoading(selectedRule.id);
    try {
      const endpoint = selectedRule.is_active ? 'deactivate' : 'activate';
      await apiFetch(`/rules/${selectedRule.id}/${endpoint}`, { method: 'POST' });
      refetch();
      qc.invalidateQueries({ queryKey: ['rules'] });
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Erro ao alterar status');
    } finally {
      setActionLoading(null);
    }
  };

  const handleTest = async () => {
    if (!selectedRule) return;
    setTesting(true);
    try {
      const result = await apiFetch(`/rules/${selectedRule.id}/test`, {
        method: 'POST',
        body: JSON.stringify({ days_back: 90 }),
      });
      setTestResult(result);
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Erro ao testar');
    } finally {
      setTesting(false);
    }
  };

  if (!isAdmin) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center p-8">
          <ShieldCheck className="w-12 h-12 text-gray-300 mx-auto mb-3" />
          <h2 className="text-lg font-semibold text-gray-700">Acesso Restrito</h2>
          <p className="text-sm text-gray-500 mt-1">Apenas administradores podem gerenciar regras</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-full">
      <div className="w-72 border-r bg-white flex flex-col shrink-0">
        <div className="p-3 border-b flex items-center justify-between">
          <h3 className="text-sm font-semibold text-gray-700">Regras ({rules.length})</h3>
          <button onClick={handleCreate} className="p-1.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
            <Plus className="w-4 h-4" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto">
          {isLoading ? (
            <div className="p-3 space-y-2 animate-pulse">
              {[1, 2, 3].map(i => <div key={i} className="h-12 bg-gray-100 rounded" />)}
            </div>
          ) : (
            <RuleList rules={rules} selectedId={selectedId} onSelect={id => { setSelectedId(id); setMode('view'); setTestResult(null); }} onRefresh={refetch} />
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto">
        {mode === 'create' || mode === 'edit' ? (
          <RuleForm
            rule={mode === 'edit' ? selectedRule : null}
            onSave={handleSave}
            onCancel={() => { setMode('view'); setTestResult(null); }}
            saving={saving}
          />
        ) : selectedRule ? (
          <div className="p-6 space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">{selectedRule.name}</h3>
                <p className="text-sm text-gray-500 mt-0.5">{selectedRule.description}</p>
              </div>
              <span className={cn(
                'text-xs px-2.5 py-1 rounded-full font-medium',
                selectedRule.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600',
              )}>
                {selectedRule.is_active ? 'Ativa' : 'Inativa'}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-4 bg-gray-50 rounded-xl p-4">
              <div>
                <p className="text-xs text-gray-500">Peso no Score</p>
                <p className="text-lg font-semibold">{selectedRule.weight}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Threshold</p>
                <p className="text-lg font-semibold">{selectedRule.threshold}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Tipo</p>
                <p className="text-sm font-medium">{selectedRule.condition}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Versão</p>
                <p className="text-sm font-medium">v{selectedRule.version}</p>
              </div>
            </div>

            <div className="flex gap-2 flex-wrap">
              <button onClick={handleEdit} className="flex items-center gap-1.5 px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm rounded-lg">
                Editar
              </button>
              <button
                onClick={handleToggle}
                disabled={actionLoading === selectedRule.id}
                className={cn(
                  'flex items-center gap-1.5 px-3 py-2 text-white text-sm rounded-lg transition-colors',
                  selectedRule.is_active
                    ? 'bg-yellow-600 hover:bg-yellow-700'
                    : 'bg-green-600 hover:bg-green-700',
                )}
              >
                {actionLoading === selectedRule.id ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : selectedRule.is_active ? (
                  <PowerOff className="w-4 h-4" />
                ) : (
                  <Power className="w-4 h-4" />
                )}
                {selectedRule.is_active ? 'Desativar' : 'Ativar'}
              </button>
              <button
                onClick={handleTest}
                disabled={testing}
                className="flex items-center gap-1.5 px-3 py-2 bg-purple-600 hover:bg-purple-700 disabled:bg-purple-400 text-white text-sm rounded-lg"
              >
                {testing ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                Testar (90d)
              </button>
            </div>

            <RuleTestResults result={testResult} loading={testing} />

            <div className="text-xs text-gray-400 space-y-1">
              <p>Criado por: {selectedRule.created_by}</p>
              <p>Criado em: {new Date(selectedRule.created_at).toLocaleString('pt-BR')}</p>
              <p>Atualizado em: {new Date(selectedRule.updated_at).toLocaleString('pt-BR')}</p>
            </div>
          </div>
        ) : (
          <div className="flex items-center justify-center h-full text-gray-400">
            <div className="text-center">
              <ShieldCheck className="w-12 h-12 mx-auto mb-3 opacity-50" />
              <p className="text-sm">Selecione uma regra ou crie uma nova</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
