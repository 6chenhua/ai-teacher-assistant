import React, { createContext, useContext, useState, useEffect } from 'react';
import { getCurrentUser } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      const userId = localStorage.getItem('user_id');
      if (userId) {
        try {
          const userData = await getCurrentUser(userId);
          setUser(userData);
        } catch (error) {
          localStorage.removeItem('user_id');
        }
      }
      setLoading(false);
    };

    checkAuth();
  }, []);

  const login = (userData) => {
    localStorage.setItem('user_id', userData.id);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('user_id');
    setUser(null);
  };

  const refreshUser = async () => {
    const userId = localStorage.getItem('user_id');
    if (userId) {
      try {
        const userData = await getCurrentUser(userId);
        setUser(userData);
      } catch (error) {
        console.error('Failed to refresh user data:', error);
      }
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);