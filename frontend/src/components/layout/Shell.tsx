import { Outlet, NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { Shield, AlertTriangle, ShieldCheck, BarChart3, Menu, X, LogOut } from 'lucide-react';
import { useState } from 'react';

export default function Shell() {
  const { user, isAdmin, logout } = useAuth();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const pageTitles: Record<string, string> = {
    '/alerts': 'Alertas',
    '/rules': 'Regras',
    '/dashboard': 'Dashboard',
  };

  const title = pageTitles[location.pathname] || 'FraudShield';

  const links = [
    { to: '/alerts', icon: AlertTriangle, label: 'Alertas' },
    ...(isAdmin ? [{ to: '/rules', icon: ShieldCheck, label: 'Regras' }] : []),
    { to: '/dashboard', icon: BarChart3, label: 'Dashboard' },
  ];

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className={`
        fixed inset-y-0 left-0 z-50 bg-[#1a1a2e] text-white transition-all duration-200
        ${sidebarOpen ? 'w-60' : 'w-16'}
        md:relative md:translate-x-0
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'}
      `}>
        <div className="flex items-center gap-2 p-4 border-b border-gray-700">
          <Shield className="w-6 h-6 text-blue-400 shrink-0" />
          {sidebarOpen && <span className="font-semibold text-sm">FraudShield</span>}
        </div>

        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="md:hidden absolute top-4 right-[-40px] bg-[#1a1a2e] p-2 rounded-r-lg text-white"
        >
          {sidebarOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
        </button>

        <nav className="mt-4 flex flex-col gap-1 px-2">
          {links.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                  isActive ? 'bg-blue-600 text-white' : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                }`
              }
            >
              <Icon className="w-5 h-5 shrink-0" />
              {sidebarOpen && <span>{label}</span>}
            </NavLink>
          ))}
        </nav>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 bg-white border-b flex items-center justify-between px-4 md:px-6 shrink-0">
          <div className="flex items-center gap-3">
            <button onClick={() => setSidebarOpen(!sidebarOpen)} className="md:hidden p-1">
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="text-lg font-semibold text-gray-900">{title}</h1>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-sm text-gray-500 hidden sm:inline">{user?.name}</span>
            <span className="text-xs px-2 py-1 rounded-full bg-blue-100 text-blue-700 font-medium">
              {user?.role}
            </span>
            <button onClick={logout} className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100">
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
