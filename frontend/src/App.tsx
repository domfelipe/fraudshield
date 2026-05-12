import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import Shell from './components/layout/Shell';
import { ProtectedRoute, AdminRoute } from './components/layout/ProtectedRoute';
import LoginPage from './pages/LoginPage';
import AlertsPage from './pages/AlertsPage';
import RulesPage from './pages/RulesPage';
import DashboardPage from './pages/DashboardPage';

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
              <Route path="/rules" element={<RulesPage />} />
            </Route>
            <Route path="/dashboard" element={<DashboardPage />} />
          </Route>
        </Route>
      </Routes>
    </AuthProvider>
  );
}
