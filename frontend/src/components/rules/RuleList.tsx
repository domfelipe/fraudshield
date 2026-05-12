import { useState } from 'react';
import type { DetectionRule } from '../../api/client';
import { getStatusBadge, cn } from '../../lib/utils';

interface Props {
  rules: DetectionRule[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onRefresh: () => void;
}

export default function RuleList({ rules, selectedId, onSelect, onRefresh }: Props) {
  if (rules.length === 0) {
    return (
      <div className="p-8 text-center text-sm text-gray-500">
        Nenhuma regra cadastrada
      </div>
    );
  }

  return (
    <div className="divide-y">
      {rules.map(rule => {
        const activeBadge = rule.is_active
          ? { label: 'Ativa', cls: 'bg-green-100 text-green-800' }
          : { label: 'Inativa', cls: 'bg-gray-100 text-gray-600' };

        return (
          <div
            key={rule.id}
            onClick={() => onSelect(rule.id)}
            className={cn(
              'flex items-center justify-between p-3 cursor-pointer transition-colors hover:bg-gray-50 border-l-4',
              selectedId === rule.id ? 'bg-blue-50 border-blue-500' : 'border-transparent',
            )}
          >
            <div>
              <p className="text-sm font-medium text-gray-900">{rule.name}</p>
              <p className="text-xs text-gray-500 mt-0.5">Peso: {rule.weight} | v{rule.version}</p>
            </div>
            <span className={cn('text-xs px-2 py-1 rounded-full font-medium', activeBadge.cls)}>
              {activeBadge.label}
            </span>
          </div>
        );
      })}
    </div>
  );
}
