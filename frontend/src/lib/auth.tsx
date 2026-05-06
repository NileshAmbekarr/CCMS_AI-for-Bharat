/**
 * JudgeAI CCMS — Auth Context & Provider
 * Manages authentication state, login/logout, and role-based access.
 */

"use client";

import React, { createContext, useContext, useState, useEffect, useCallback } from "react";
import { useRouter, usePathname } from "next/navigation";
import api from "@/lib/api";
import type { AuthUser, UserRole, LoginResponse } from "@/lib/types";

interface AuthContextType {
  user: AuthUser | null;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  hasRole: (roles: UserRole[]) => boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

// Route access rules
const ROLE_ROUTES: Record<string, UserRole[]> = {
  "/upload": ["UPLOADER", "REVIEWER"],
  "/review-queue": ["REVIEWER"],
  "/verify": ["REVIEWER"],
  "/dashboard": ["VIEWER", "REVIEWER"],
};

const PUBLIC_ROUTES = ["/login", "/"];

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  // Load user from localStorage on mount
  useEffect(() => {
    const token = localStorage.getItem("judgeai_token");
    const userData = localStorage.getItem("judgeai_user");
    if (token && userData) {
      try {
        const parsed = JSON.parse(userData) as AuthUser;
        parsed.token = token;
        setUser(parsed);
      } catch {
        localStorage.removeItem("judgeai_token");
        localStorage.removeItem("judgeai_user");
      }
    }
    setIsLoading(false);
  }, []);

  // Route guard
  useEffect(() => {
    if (isLoading) return;

    if (PUBLIC_ROUTES.includes(pathname)) return;

    if (!user) {
      router.push("/login");
      return;
    }

    // Check role access
    const matchedRoute = Object.keys(ROLE_ROUTES).find((route) =>
      pathname.startsWith(route)
    );

    if (matchedRoute) {
      const allowedRoles = ROLE_ROUTES[matchedRoute];
      if (!allowedRoles.includes(user.role)) {
        // Redirect to appropriate page
        if (user.role === "VIEWER") {
          router.push("/dashboard");
        } else if (user.role === "UPLOADER") {
          router.push("/upload");
        } else {
          router.push("/review-queue");
        }
      }
    }
  }, [user, isLoading, pathname, router]);

  const login = useCallback(async (username: string, password: string) => {
    const response = await api.post<LoginResponse>("/api/auth/login", {
      username,
      password,
    });

    const data = response.data;

    // Decode JWT to get user_id
    const tokenParts = data.access_token.split(".");
    const payload = JSON.parse(atob(tokenParts[1]));

    const authUser: AuthUser = {
      user_id: payload.sub,
      username: data.username,
      full_name: data.full_name,
      role: data.role,
      token: data.access_token,
    };

    localStorage.setItem("judgeai_token", data.access_token);
    localStorage.setItem("judgeai_user", JSON.stringify(authUser));
    setUser(authUser);

    // Redirect based on role
    switch (data.role) {
      case "UPLOADER":
        router.push("/upload");
        break;
      case "REVIEWER":
        router.push("/review-queue");
        break;
      case "VIEWER":
        router.push("/dashboard");
        break;
    }
  }, [router]);

  const logout = useCallback(() => {
    localStorage.removeItem("judgeai_token");
    localStorage.removeItem("judgeai_user");
    setUser(null);
    router.push("/login");
  }, [router]);

  const hasRole = useCallback(
    (roles: UserRole[]) => {
      return user !== null && roles.includes(user.role);
    },
    [user]
  );

  return (
    <AuthContext.Provider value={{ user, isLoading, login, logout, hasRole }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
