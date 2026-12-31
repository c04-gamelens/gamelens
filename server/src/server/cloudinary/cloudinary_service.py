import logging

from .cloudinary_adapter import ArchivioImmagini
from .cloudinary_structures import (
    ImmagineCaricata,
    ImmaginiError,
    UrlImmagine,
)
from .validazioni_cloudinary import _verifica_cartella, _verifica_public_id, valida_immagine

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# CLIENT: il servizio usato dagli endpoint
# ---------------------------------------------------------------------
class ServizioImmagini:
    """Servizio usato dagli endpoint per caricare, leggere e cancellare immagini.

    Aggiunge ai servizi di un `ArchivioImmagini` cio' che non dipende dal
    fornitore: la validazione dei file e dei `public_id`, e la cancellazione
    "silenziosa" per ripulire dopo un errore.
    """

    def __init__(self, archivio: ArchivioImmagini) -> None:
        """Memorizza l'archivio a cui delegare.

        Args:
            archivio: Implementazione di `ArchivioImmagini` da usare.
        """
        self._archivio = archivio

    def upload(self, data: bytes, cartella_utente: str | None = None) -> ImmagineCaricata:
        """Valida un file e lo salva nell'archivio.

        Il caricamento avviene *prima* di qualsiasi scrittura nel database:
        se fallisce, non resta nulla da annullare. Se invece e' il salvataggio
        successivo nel database a fallire, il chiamante deve cancellare
        l'immagine con `delete_quietly`.

        Args:
            data: Contenuto del file (PNG, JPEG o WEBP, fino a 20 MB).
            cartella_utente: Cartella in cui salvarlo, per esempio `utenti/42/catture`
            (segmenti di lettere, cifre, `_` e `-` separati da `/`). Se e'
            `None` si usa quella predefinita.
        Returns:
            Un `ImmagineCaricata` con `public_id`, URL HTTPS, formato e
            dimensione.

        Raises:
            ImmagineNonValidaError: Se il file e' vuoto, corrotto o non
                leggibile.
            FileTroppoGrandeError: Se supera il limite di dimensione o di
                risoluzione.
            FormatoNonSupportatoError: Se il formato non e' ammesso.
            ServizioImmaginiTimeoutError: Se l'archivio non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore dell'archivio.
        """

        valida_immagine(data)
        if cartella_utente is not None:
            _verifica_cartella(cartella_utente)

        return self._archivio.upload(data, cartella_utente)

    def get_urls(self, public_id: str) -> UrlImmagine:
        """Restituisce gli URL dell'originale e della miniatura.

        Args:
            public_id: Identificativo dell'immagine.

        Returns:
            Un `UrlImmagine` con URL HTTPS di originale e miniatura.

        Raises:
            ImmagineNonValidaError: Se il `public_id` non e' valido.
        """
        _verifica_public_id(public_id)
        return self._archivio.get_urls(public_id)

    def delete(self, public_id: str) -> bool:
        """Rimuove un'immagine dall'archivio. L'operazione e' idempotente.

        Args:
            public_id: Identificativo dell'immagine da rimuovere.

        Returns:
            `True` se l'immagine e' stata rimossa, `False` se non esisteva
            gia' piu'.

        Raises:
            ImmagineNonValidaError: Se il `public_id` non e' valido.
            ServizioImmaginiTimeoutError: Se l'archivio non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore dell'archivio.
        """
        _verifica_public_id(public_id)
        return self._archivio.delete(public_id)

    def delete_quietly(self, public_id: str) -> None:
        """Prova a cancellare un'immagine senza mai sollevare errori.

        Serve per ripulire dopo un fallimento (per esempio un salvataggio nel
        database andato male), quando non si vuole mascherare l'errore
        originale con un secondo errore. Se anche la cancellazione fallisce,
        l'errore viene solo scritto nel log.

        Args:
            public_id: Identificativo dell'immagine da rimuovere.
        """
        try:
            self.delete(public_id)
        except ImmaginiError:
            logger.exception("Impossibile cancellare l'immagine orfana %s", public_id)
