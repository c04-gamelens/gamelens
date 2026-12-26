import type { ReactNode } from 'react';
import type { UseQueryResult } from '@tanstack/react-query';
import { Button } from './ui';

type Props<T> = {
  query: UseQueryResult<T>;
  emptyText: string;
  loading?: ReactNode;
  children: (data: NonNullable<T>) => ReactNode;
};

export function QueryState<T>({
  query,
  emptyText,
  loading,
  children,
}: Props<T>) {
  const { data, isError, isFetching, refetch } = query;

  if (data === undefined) {
    if (isError)
      return (
        <div className="gl-state" role="alert">
          <p>Non è stato possibile caricare i contenuti. Riprova.</p>
          <Button onClick={() => refetch()} disabled={isFetching}>
            Riprova
          </Button>
        </div>
      );
    if (loading) return <>{loading}</>;
    return (
      <div className="grid" role="status" aria-label="Caricamento in corso">
        {Array.from({ length: 8 }, (_, i) => (
          <div key={i} className="gl-skeleton" />
        ))}
      </div>
    );
  }

  if (data === null || (Array.isArray(data) && data.length === 0))
    return <p className="gl-state">{emptyText}</p>;

  return <>{children(data as NonNullable<T>)}</>;
}

export default QueryState;
