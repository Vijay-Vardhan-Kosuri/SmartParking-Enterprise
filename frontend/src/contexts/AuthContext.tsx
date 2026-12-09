import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiClient } from "../services/api";
import type { RoleCode, User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (payload: {
    email: string;
    full_name: string;
    phone_number: string;
    password: string;
    password_confirm: string;
  }) => Promise<User>;
  logout: () => Promise<void>;
  hasPermission: (perm: string) => boolean;
  hasRole: (roles: RoleCode[]) => boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const loadProfile = useCallback(async () => {
    const token = localStorage.getItem("sp_access_token");
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const res = await apiClient.get<User>("/auth/profile/");
      setUser(res.data);
    } catch {
      localStorage.removeItem("sp_access_token");
      localStorage.removeItem("sp_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadProfile();
  }, [loadProfile]);

  const login = async (email: string, password: string): Promise<User> => {
    const res = await apiClient.post("/auth/login/", { email, password });
    localStorage.setItem("sp_access_token", res.data.tokens.access);
    localStorage.setItem("sp_refresh_token", res.data.tokens.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const register = async (payload: {
    email: string;
    full_name: string;
    phone_number: string;
    password: string;
    password_confirm: string;
  }): Promise<User> => {
    const res = await apiClient.post("/auth/register/", payload);
    localStorage.setItem("sp_access_token", res.data.tokens.access);
    localStorage.setItem("sp_refresh_token", res.data.tokens.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const logout = async () => {
    const refresh = localStorage.getItem("sp_refresh_token");
    try {
      await apiClient.post("/auth/logout/", { refresh });
    } catch {
      // Ignore network errors on logout
    } finally {
      localStorage.removeItem("sp_access_token");
      localStorage.removeItem("sp_refresh_token");
      setUser(null);
    }
  };

  const hasPermission = (perm: string): boolean => {
    if (!user) return false;
    if (user.primary_role === "SUPER_ADMIN") return true;
    return user.permissions?.includes(perm) ?? false;
  };

  const hasRole = (roles: RoleCode[]): boolean => {
    if (!user) return false;
    return roles.includes(user.primary_role);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, hasPermission, hasRole }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextValue => {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
};
