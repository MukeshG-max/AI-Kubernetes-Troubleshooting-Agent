"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import { insforge } from "@/lib/insforge";

type AuthUser = {
  id: string;
  email: string;
  emailVerified?: boolean;
  profile?: { name?: string | null; avatar_url?: string | null } | null;
};

function toAuthUser(
  user: {
    id: string;
    email: string;
    emailVerified?: boolean;
    profile?: { name?: string | null; avatar_url?: string | null } | null;
  } | null,
): AuthUser | null {
  if (!user) {
    return null;
  }

  return {
    id: user.id,
    email: user.email,
    emailVerified: user.emailVerified,
    profile: user.profile ?? undefined,
  };
}

type AuthContextValue = {
  user: AuthUser | null;
  isLoaded: boolean;
  signIn: (email: string, password: string) => Promise<string | null>;
  signUp: (email: string, password: string, name?: string) => Promise<string | null>;
  signOut: () => Promise<void>;
  signInWithOAuth: (provider: "github" | "google") => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoaded, setIsLoaded] = useState(false);

  useEffect(() => {
    let active = true;

    async function loadUser() {
      const { data } = await insforge.auth.getCurrentUser();
      if (active) {
        setUser(toAuthUser(data.user ?? null));
        setIsLoaded(true);
      }
    }

    loadUser();
    return () => {
      active = false;
    };
  }, []);

  const signIn = useCallback(async (email: string, password: string) => {
    const { data, error } = await insforge.auth.signInWithPassword({
      email,
      password,
    });

    if (error) {
      return error.message ?? "Sign in failed";
    }

    setUser(toAuthUser(data?.user ?? null));
    return null;
  }, []);

  const signUp = useCallback(
    async (email: string, password: string, name?: string) => {
      const { data, error } = await insforge.auth.signUp({
        email,
        password,
        name,
        redirectTo: `${window.location.origin}/sign-in`,
      });

      if (error) {
        return error.message ?? "Sign up failed";
      }

      if (data?.requireEmailVerification) {
        return "Check your email for a verification code, then sign in.";
      }

      setUser(toAuthUser(data?.user ?? null));
      return null;
    },
    [],
  );

  const signOut = useCallback(async () => {
    await insforge.auth.signOut();
    setUser(null);
  }, []);

  const signInWithOAuth = useCallback(async (provider: "github" | "google") => {
    await insforge.auth.signInWithOAuth(provider, {
      redirectTo: `${window.location.origin}/dashboard`,
    });
  }, []);

  const value = useMemo(
    () => ({
      user,
      isLoaded,
      signIn,
      signUp,
      signOut,
      signInWithOAuth,
    }),
    [user, isLoaded, signIn, signUp, signOut, signInWithOAuth],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
