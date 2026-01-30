import { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in on mount
    const token = localStorage.getItem('access_token');
    const username = localStorage.getItem('username');
    const demoMode = localStorage.getItem('demo_mode');
    
    if (demoMode === 'true' && username) {
      setUser({ username, isDemo: true });
    } else if (token && username) {
      setUser({ username });
    }
    setLoading(false);
  }, []);

  const login = async (username, password) => {
    try {
      const response = await authAPI.login({ username, password });
      const { access, refresh } = response.data;
      
      localStorage.setItem('access_token', access);
      localStorage.setItem('refresh_token', refresh);
      localStorage.setItem('username', username);
      
      setUser({ username });
      return { success: true };
    } catch (error) {
      const message = error.response?.data?.detail || 'Login failed. Please try again.';
      return { success: false, error: message };
    }
  };

  const register = async (username, email, password) => {
    try {
      await authAPI.register({ username, email, password });
      return { success: true };
    } catch (error) {
      const message = error.response?.data?.username?.[0] || 
                      error.response?.data?.email?.[0] ||
                      error.response?.data?.password?.[0] ||
                      'Registration failed. Please try again.';
      return { success: false, error: message };
    }
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('username');
    localStorage.removeItem('demo_mode');
    setUser(null);
  };

  const demoLogin = () => {
    // Demo mode - bypass authentication
    localStorage.setItem('demo_mode', 'true');
    localStorage.setItem('username', 'Demo User');
    setUser({ username: 'Demo User', isDemo: true });
    return { success: true };
  };

  const value = {
    user,
    loading,
    login,
    register,
    logout,
    demoLogin,
    isAuthenticated: !!user,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
