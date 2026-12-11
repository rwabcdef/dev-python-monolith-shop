import { createContext, useContext, useMemo, type ReactNode } from 'react';
import { keycloak } from './keycloak';

interface AuthState {
  authenticated: boolean;
  username?: string;
  name?: string;
  isAdmin: boolean;
  login: () => void;
  register: () => void;
  logout: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const value = useMemo<AuthState>(() => {
    const token = keycloak.tokenParsed as
      | { preferred_username?: string; name?: string; realm_access?: { roles?: string[] } }
      | undefined;
    return {
      authenticated: !!keycloak.authenticated,
      username: token?.preferred_username,
      name: token?.name,
      isAdmin: !!token?.realm_access?.roles?.includes('shop-admin'),
      login: () => keycloak.login(),
      register: () => keycloak.register(),
      logout: () => keycloak.logout({ redirectUri: window.location.origin }),
    };
  }, []);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
