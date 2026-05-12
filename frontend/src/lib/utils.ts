import { clsx } from 'clsx';
export const cn = (...args: Parameters<typeof clsx>) => clsx(args);

export function formatCurrency(value: number): string {
  return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value);
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
}

export function formatRelative(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  const min = Math.floor(diff / 60000);
  if (min < 1) return 'agora';
  if (min < 60) return `há ${min} min`;
  const h = Math.floor(min / 60);
  if (h < 24) return `há ${h}h`;
  const d = Math.floor(h / 24);
  return `há ${d}d`;
}

export function getScoreColor(score: number): string {
  if (score <= 30) return 'bg-green-500';
  if (score <= 60) return 'bg-yellow-500';
  if (score <= 80) return 'bg-orange-500';
  return 'bg-red-500';
}

export function getScoreBg(score: number): string {
  if (score <= 30) return 'bg-green-100 text-green-800';
  if (score <= 60) return 'bg-yellow-100 text-yellow-800';
  if (score <= 80) return 'bg-orange-100 text-orange-800';
  return 'bg-red-100 text-red-800';
}

export function getStatusBadge(status: string): { label: string; cls: string } {
  const map: Record<string, { label: string; cls: string }> = {
    pending: { label: 'Pendente', cls: 'bg-blue-100 text-blue-800' },
    confirmed: { label: 'Fraude', cls: 'bg-red-100 text-red-800' },
    false_positive: { label: 'Falso Positivo', cls: 'bg-green-100 text-green-800' },
    escalated: { label: 'Escalado', cls: 'bg-yellow-100 text-yellow-800' },
  };
  return map[status] || { label: status, cls: 'bg-gray-100 text-gray-800' };
}
