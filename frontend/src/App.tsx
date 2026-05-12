import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import Shell from './components/layout/Shell';
import { ProtectedRoute, AdminRoute } from './components/layout/ProtectedRoute';
import LoginPage from './pages/LoginPage';
import AlertsPage from './pages/AlertsPage';

function Placeholder({ title }: { title: string }) {
  return (
    <div className="flex items-center justify-center h-full">
      <div className="text-center p-8 bg-white rounded-xl shadow-sm border">
        <div className="text-4xl mb-3">🚧</div>
        <h2 className="text-lg font-semibold text-gray-700">{title}</h2>
        <p className="text-sm text-gray-500 mt-1">Em desenvolvimento</p>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route element={<ProtectedRoute />}>
          <Route element={<Shell />}>
            <Route path="/" element={<Navigate to="/alerts" replace />} />
            <Route path="/alerts" element={<AlertsPage />} />
            <Route element={<AdminRoute />}>
              <Route path="/rules" element={<Placeholder title="Gestão de Regras" />} />
            </Route>
            <Route path="/dashboard" element={<Placeholder title="Dashboard" />} />
          </Route>
        </Route>
      </Routes>
    </AuthProvider>
  );
}
