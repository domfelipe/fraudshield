import { useState, useEffect } from 'react';
import type { DetectionRule } from '../../api/client';
import { Save, X } from 'lucide-react';

interface Props {
  rule: DetectionRule | null;
  onSave: (data: { name: string; description: string; condition: string; weight: number; threshold: number }) => Promise<void>;
  onCancel: () => void;
  saving: boolean;
}

export default function RuleForm({ rule, onSave, onCancel, saving }: Props) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [condition, setCondition] = useState('');
  const [weight, setWeight] = useState(0);
  const [threshold, setThreshold] = useState(0);

  useEffect(() => {
    if (rule) {
      setName(rule.name);
      setDescription(rule.description);
      setCondition(rule.condition);
      setWeight(rule.weight);
      setThreshold(rule.threshold);
    } else {
      setName('');
      setDescription('');
      setCondition('');
      setWeight(0);
      setThreshold(0);
    }
  }, [rule]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSave({ name, description, condition, weight, threshold });
  };

  const isNew = !rule;

  return (
    <form onSubmit={handleSubmit} className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-900">
          {isNew ? 'Nova Regra' : 'Editar Regra'}
        </h3>
        <button type="button" onClick={onCancel} className="p-1 hover:bg-gray-100 rounded">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Nome</label>
        <input
          value={name}
          onChange={e => setName(e.target.value)}
          className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Descrição</label>
        <textarea
          value={description}
          onChange={e => setDescription(e.target.value)}
          className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
          rows={2}
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Tipo de Regra
        </label>
        <select
          value={condition}
          onChange={e => setCondition(e.target.value)}
          className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
          required
        >
          <option value="">Selecione...</option>
          <option value="amount_rule">Valor atípico</option>
          <option value="location_rule">Local incomum</option>
          <option value="time_rule">Horário suspeito</option>
          <option value="pattern_rule">Padrão incomum</option>
        </select>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Peso (0-100)</label>
          <input
            type="range"
            min={0}
            max={100}
            value={weight}
            onChange={e => setWeight(Number(e.target.value))}
            className="w-full"
          />
          <span className="text-xs text-gray-500">{weight}</span>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Threshold (0-100)</label>
          <input
            type="range"
            min={0}
            max={100}
            value={threshold}
            onChange={e => setThreshold(Number(e.target.value))}
            className="w-full"
          />
          <span className="text-xs text-gray-500">{threshold}</span>
        </div>
      </div>

      <div className="flex gap-2 pt-2">
        <button
          type="submit"
          disabled={saving}
          className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white text-sm rounded-lg transition-colors"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Salvando...' : 'Salvar'}
        </button>
        <button type="button" onClick={onCancel} className="px-4 py-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
          Cancelar
        </button>
      </div>
    </form>
  );
}
