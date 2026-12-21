import type { ReactNode } from 'react';
import type { UseQueryResult } from '@tanstack/react-query';
import { Button } from './ui';

type Props<T> = {
  query: UseQueryResult<T>;
  isEmpty: (data: T) => boolean;
  emptyText: string;
  children: (data: NonNullable<T>) => ReactNode;
};

export function QueryState<T>({
  query,
  isEmpty,
  emptyText,
  children,
}: Props<T>) {
  if (query.isPending) return <p role="status">Caricamento…</p>;
  if (query.isError)
    return (
      <div role="alert">
        <p>Caricamento non riuscito.</p>
        <Button onClick={() => query.refetch()}>Riprova</Button>
      </div>
    );
  if (isEmpty(query.data)) return <p>{emptyText}</p>;
  return <>{children(query.data as NonNullable<T>)}</>;
}
