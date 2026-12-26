import { useEffect, useRef } from 'react';

// Chiude un menu <details> con un click fuori, con Esc o scegliendo una voce.
export function useCloseMenu(closeOn?: string) {
  const ref = useRef<HTMLDetailsElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      const menu = ref.current;
      if (!menu?.open) return;
      const target = e.target as Element;
      if (!menu.contains(target) || (closeOn && target.closest(closeOn)))
        menu.open = false;
    };
    const onKeyDown = (e: KeyboardEvent) => {
      const menu = ref.current;
      if (e.key !== 'Escape' || !menu?.open) return;
      if (menu.contains(document.activeElement))
        menu.querySelector('summary')?.focus();
      menu.open = false;
    };
    document.addEventListener('click', onClick);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('click', onClick);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [closeOn]);

  return ref;
}
