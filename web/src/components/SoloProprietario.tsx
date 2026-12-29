import type { ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api, useProfile, type Profilo } from '../api';
import { QueryState } from './QueryState';

type Props = { id?: number; children: (profilo: Profilo) => ReactNode };

/** Mostra il contenuto solo all'utente loggato (e, se c'è id, al proprietario). */
export function SoloProprietario({ id, children }: Props) {
  const me = useQuery({ queryKey: ['me'], queryFn: api.getMe });
  const userId = me.data?.account_id;
  const profilo = useProfile(userId ?? 0);

  if (me.isPending) return <p className="gl-state">Caricamento…</p>;
  if (userId === undefined || (id !== undefined && id !== userId))
    return <p className="gl-state">Non puoi modificare questo contenuto.</p>;

  return (
    <QueryState query={profilo} emptyText="Profilo non trovato.">
      {children}
    </QueryState>
  );
}
