import { useCallback, useEffect, useRef, useState } from "react";
import type { Game } from "../types/game";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

interface State {
  games: Game[];
  loading: boolean;
  error: string | null;
}

export function useRandomGames(limit = 10) {
  const [state, setState] = useState<State>({ games: [], loading: true, error: null });
  const controllerRef = useRef<AbortController | null>(null);

  const fetchGames = useCallback(async () => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;

    setState((s) => ({ ...s, loading: true, error: null }));

    try {
      const res = await fetch(`${API_URL}/api/games/random?limit=${limit}`, {
        signal: controller.signal,
        headers: { Accept: "application/json" },
      });
      if (!res.ok) {
        throw new Error(`Errore ${res.status}: ${res.statusText || "richiesta fallita"}`);
      }
      const data: Game[] = await res.json();
      setState({ games: data, loading: false, error: null });
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") return;
      setState({
        games: [],
        loading: false,
        error: err instanceof Error ? err.message : "Errore sconosciuto",
      });
    }
  }, [limit]);

  useEffect(() => {
    fetchGames();
    return () => controllerRef.current?.abort();
  }, [fetchGames]);

  return { ...state, refetch: fetchGames };
}