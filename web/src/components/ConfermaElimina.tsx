import { useEffect, useRef } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { api, type Post } from '../api';
import { Button } from './ui';

type Props = { post: Post; onClose: () => void };

export function ConfermaElimina({ post, onClose }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const qc = useQueryClient();
  const elimina = useMutation({
    mutationFn: () => api.deletePost(post.post_id),
    onSuccess: async () => {
      await qc.invalidateQueries({ queryKey: ['profile'] });
      await qc.invalidateQueries({ queryKey: ['posts'] });
      onClose();
    },
  });

  useEffect(() => {
    ref.current?.showModal();
  }, []);

  return (
    <dialog ref={ref} className="popup" onClose={onClose}>
      <h2>Confermi di voler eliminare il post?</h2>
      <p>
        “{post.descrizione || `Post ${post.post_id}`}” verrà eliminato
        definitivamente.
      </p>
      {elimina.isError && (
        <p className="gl-error" role="alert">
          Eliminazione non riuscita. Riprova.
        </p>
      )}
      <div className="popup__actions">
        <Button variant="outline" onClick={onClose} autoFocus>
          Annulla
        </Button>
        <Button onClick={() => elimina.mutate()} disabled={elimina.isPending}>
          Elimina
        </Button>
      </div>
    </dialog>
  );
}
