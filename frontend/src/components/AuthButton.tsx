import { useState, useEffect } from 'react';

const KEYCLOAK_ISSUER = 'http://keycloak:8080/realms/orbit-hub';
const KEYCLOAK_CLIENT_ID = 'orbit-hub-frontend';

export function AuthButton() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [username, setUsername] = useState<string | null>(null);

  useEffect(() => {
    // Check for existing token on mount
    const token = typeof window !== 'undefined' ? localStorage.getItem('orbithub_token') : '';
    if (token) {
      // Validate the token by making a test API call
      checkAuthStatus(token).then(isValid => {
        setIsAuthenticated(isValid);
        if (isValid) {
          fetchUserInfo(token).then(info => setUsername(info.username ?? null));
        }
      });
    }
  }, []);

  const checkAuthStatus = async (token: string): Promise<boolean> => {
    try {
      const response = await fetch('/api/v1/me', {
        headers: { Authorization: `Bearer ${token}` },
      });
      return response.status === 200;
    } catch {
      return false;
    }
  };

  const fetchUserInfo = async (token: string): Promise<{username: string | null}> => {
    try {
      const response = await fetch('/api/v1/me', {
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await response.json();
      return { username: data.username ?? null };
    } catch {
      return { username: null };
    }
  };

  const login = () => {
    const state = btoa(JSON.stringify({
      random: Math.random(),
      timestamp: Date.now(),
    }));
    
    const params = new URLSearchParams({
      response_type: 'code',
      client_id: KEYCLOAK_CLIENT_ID,
      redirect_uri: window.location.origin + '/api/v1/auth/callback',
      scope: 'openid profile email',
      state: state,
    }).toString();
    
    const authUrl = `${KEYCLOAK_ISSUER}/protocol/openid-connect/auth?${params}`;
    window.location.href = authUrl;
  };

  const logout = () => {
    localStorage.removeItem('orbithub_token');
    setIsAuthenticated(false);
    setUsername(null);
    window.location.href = '/'; // Reload
  };

  return (
    <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
      {!isAuthenticated ? (
        <button
          onClick={login}
          style={{
            padding: '0.5rem 1rem',
            background: '#3b82f6',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            fontSize: '0.875rem',
          }}
        >
          Login
        </button>
      ) : (
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <span style={{ color: '#6b7280' }}>Hello, {username || 'User'}</span>
          <button
            onClick={logout}
            style={{
              padding: '0.5rem 1rem',
              background: 'white',
              color: '#ef4444',
              border: '1px solid #ef4444',
              borderRadius: '4px',
              cursor: 'pointer',
              fontSize: '0.875rem',
            }}
          >
            Logout
          </button>
        </div>
      )}
    </div>
  );
}
