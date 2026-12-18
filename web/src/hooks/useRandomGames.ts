import { useQuery } from "@tanstack/react-query";
import type { Game } from "../types/game";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function fetchRandomGames(limit: number, signal: AbortSignal): Promise<Game[]> {
  const res = await fetch(`${API_URL}/api/games/random?limit=${limit}`, {
    signal,
    headers: { Accept: "application/json" },
  });
  if (!res.ok) {
    throw new Error(`Errore ${res.status}: ${res.statusText || "richiesta fallita"}`);
  }
  return res.json();
}

export function useRandomGames(limit = 10) {
  const query = useQuery({
    queryKey: ["games", "random", limit],
    queryFn: ({ signal }) => fetchRandomGames(limit, signal),
    refetchOnWindowFocus: false, // evita che i giochi cambino quando torni sulla scheda
    retry: 1,
  });

  return {
    games: query.data ?? [],
    loading: query.isFetching,
    error: query.error ? query.error.message : null,
    refetch: query.refetch,
  };
}
