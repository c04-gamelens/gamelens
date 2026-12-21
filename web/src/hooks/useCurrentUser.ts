import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { User } from "../types/user";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const ME_KEY = ["auth", "me"] as const;

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function fetchMe(signal: AbortSignal): Promise<User | null> {
  const res = await fetch(`${API_URL}/api/auth/me`, {
    credentials: "include", // invia il cookie di sessione
    signal,
  });
  // 401 e 404: nessuna sessione utilizzabile -> visitatore, non è un errore
  if (res.status === 401 || res.status === 404) return null;
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new ApiError(res.status, body?.detail ?? "Errore di autenticazione");
  }
  return res.json();
}

export function useCurrentUser() {
  const query = useQuery({
    queryKey: ME_KEY,
    queryFn: ({ signal }) => fetchMe(signal),
    retry: false,
    staleTime: 5 * 60_000,
    refetchOnWindowFocus: false,
  });

  return {
    user: query.data ?? null,
    isAuthenticated: query.data != null,
    loading: query.isPending,
    // es. 403 (account bannato): l'interfaccia può mostrare il motivo
    error: query.error instanceof ApiError ? query.error : null,
  };
}

/** Avvia il login: è una navigazione, non una fetch, perché c'è un redirect verso Google. */
export function login(redirectTo = "/") {
  const url = new URL(`${API_URL}/api/auth/google/login`);
  url.searchParams.set("redirect_to", redirectTo);
  window.location.assign(url.toString());
}

export function useLogout() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const res = await fetch(`${API_URL}/api/auth/logout`, {
        method: "POST",
        credentials: "include",
      });
      if (!res.ok && res.status !== 401) {
        throw new ApiError(res.status, "Logout non riuscito");
      }
    },
    onSuccess: () => queryClient.setQueryData(ME_KEY, null),
  });
}
