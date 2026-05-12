interface Props {
  label: string;
  value: string | number;
  sub?: string;
  color?: string;
}

export default function MetricCard({ label, value, sub, color = 'blue' }: Props) {
  const colors: Record<string, string> = {
    blue: 'border-blue-200 bg-blue-50',
    red: 'border-red-200 bg-red-50',
    green: 'border-green-200 bg-green-50',
    yellow: 'border-yellow-200 bg-yellow-50',
    purple: 'border-purple-200 bg-purple-50',
  };

  return (
    <div className={`border rounded-xl p-4 ${colors[color] || colors.blue}`}>
      <p className="text-xs text-gray-500 mb-1">{label}</p>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
      {sub && <p className="text-xs text-gray-500 mt-1">{sub}</p>}
    </div>
  );
}
