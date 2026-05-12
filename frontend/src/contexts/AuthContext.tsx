import { createContext, useState, useEffect, useCallback, type ReactNode } from 'react';

interface User {
  id: string;
  email: string;
  role: string;
  name: string;
}

interface AuthState {
  user: User | null;
  token: string | null;
  loading: boolean;
  isAuthenticated: boolean;
  isAdmin: boolean;
  isAnalyst: boolean;
  isSenior: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

export const AuthContext = createContext<AuthState>(null!);

function parseJWT(token: string): User | null {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return {
      id: payload.sub || '',
      email: payload.email || '',
      role: payload.role || 'analyst',
      name: (payload.email || '').split('@')[0],
    };
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem('fraudshield_token');
    if (stored) {
      const u = parseJWT(stored);
      if (u) { setUser(u); setToken(stored); }
    }
    setLoading(false);
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const form = new URLSearchParams();
    form.set('username', email);
    form.set('password', password);
    const res = await fetch('/api/v1/auth/token', { method: 'POST', body: form });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Login failed' }));
      throw new Error(err.detail || 'Login failed');
    }
    const data = await res.json();
    localStorage.setItem('fraudshield_token', data.access_token);
    const u = parseJWT(data.access_token);
    if (u) { setUser(u); setToken(data.access_token); }
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('fraudshield_token');
    setUser(null);
    setToken(null);
  }, []);

  const role = user?.role || 'analyst';

  return (
    <AuthContext.Provider value={{
      user, token, loading,
      isAuthenticated: !!token,
      isAdmin: role === 'admin',
      isAnalyst: role === 'analyst',
      isSenior: role === 'senior',
      login, logout,
    }}>
      {children}
    </AuthContext.Provider>
  );
}
