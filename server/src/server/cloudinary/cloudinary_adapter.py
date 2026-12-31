"""Gestione delle immagini (catture) con il pattern Adapter.

Struttura:
    ArchivioImmagini    Interfaccia (il "Target" del pattern): le tre
                        operazioni che l'applicazione conosce.
    CloudinaryAdapter   L'Adapter: traduce quelle operazioni nelle chiamate
                        dell'SDK ufficiale di Cloudinary (l'"Adaptee") e
                        converte risultati ed errori dell'SDK nei tipi del progetto.
    ArchivioInMemoria   Seconda implementazione, in memoria, per i test.
    ServizioImmagini    Il "Client": valida i file e delega a un
                        `ArchivioImmagini`, senza sapere quale sia.

Gli endpoint dipendono solo da `ServizioImmagini`. Per cambiare fornitore
(S3, disco locale, ...) basta scrivere un nuovo adapter, senza toccare ne'
gli endpoint ne' la validazione.

Variabili d'ambiente richieste (da aggiungere a `Settings`):
    CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET.
Facolattivi
    cloudinary_folder_base ("")            prefisso dell'ambiente, es. dev o prod
"""

import logging
import uuid
from abc import ABC, abstractmethod
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

import cloudinary.uploader
import urllib3
from cloudinary import CloudinaryImage

from .cloudinary_structures import (
    CARTELLA_DEFAULT,
    FORMATI_CLOUDINARY,
    FORMATI_DA_CLOUDINARY,
    MINIATURA,
    TIMEOUT,
    ImmagineCaricata,
    ImmaginiError,
    ServizioImmaginiError,
    ServizioImmaginiTimeoutError,
    UrlImmagine,
)
from .validazioni_cloudinary import _componi_percorso, _e_un_timeout, _rileva_formato

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# TARGET: l'interfaccia che l'applicazione conosce
# ---------------------------------------------------------------------
class ArchivioImmagini(ABC):
    """Interfaccia di un archivio di immagini (il Target del pattern Adapter).

    Ogni fornitore di archiviazione la implementa con un proprio adapter.
    Le implementazioni si limitano a salvare, leggere e cancellare: la
    validazione dei file non e' compito loro, ma di `ServizioImmagini`.

    Tutte le operazioni segnalano i problemi con `ServizioImmaginiError`
    (o `ServizioImmaginiTimeoutError`), mai con le eccezioni del fornitore.
    """

    @abstractmethod
    def upload(self, data: bytes, cartella_utente: str | None = None) -> ImmagineCaricata:
        """Salva un'immagine gia' validata e ne restituisce i dati.

        Args:
            data: Contenuto del file.
            cartella_utente: Cartella in cui salvarla, come percorso gia' controllato
                (per esempio `utenti/42/catture`). Se e' `None` si usa quella
                predefinita. Si passa a ogni chiamata, e non al costruttore,
                perche' l'istanza e' condivisa da tutte le richieste.

        Returns:
            Un `ImmagineCaricata` con `public_id`, URL HTTPS, formato e dimensione.

        Raises:
            ServizioImmaginiTimeoutError: Se il servizio non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore, o se la risposta e' incompleta.
        """

    @abstractmethod
    def get_urls(self, public_id: str) -> UrlImmagine:
        """Restituisce gli URL dell'originale e della miniatura.

        Args:
            public_id: Identificativo dell'immagine generato da cloudinary.

        Returns:
            Un `UrlImmagine` con URL HTTPS di originale e miniatura.
        """

    @abstractmethod
    def delete(self, public_id: str) -> bool:
        """Rimuove un'immagine. L'operazione e' idempotente.

        Args:
            public_id: Identificativo dell'immagine generato da cloudinary.

        Returns:
            `True` se l'immagine e' stata rimossa, `False` se non esisteva gia' piu'.

        Raises:
            ServizioImmaginiTimeoutError: Se il servizio non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore.
        """


# ---------------------------------------------------------------------
# ADAPTER: Cloudinary (SDK ufficiale) -> ArchivioImmagini
# ---------------------------------------------------------------------


@contextmanager
def _traduci_errori(operazione: str) -> Generator[None]:
    """Converte le eccezioni dell'SDK nelle eccezioni del progetto.

    Il dettaglio dell'errore va solo nel log, con il traceback: non viene mai
    mostrato al client. Si cattura `Exception` perche' e' il confine verso una
    libreria esterna, che puo' sollevare tipi diversi (errori di rete, errori
    di Cloudinary, configurazione mancante).

    Args:
        operazione: Nome dell'operazione, per il messaggio e per il log.

    Raises:
        ServizioImmaginiTimeoutError: Se l'errore e' un timeout.
        ServizioImmaginiError: Per ogni altro errore.
    """
    try:
        yield
    except ImmaginiError:
        raise
    except Exception as exc:
        if _e_un_timeout(exc):
            logger.warning("Timeout di Cloudinary durante %s", operazione)
            raise ServizioImmaginiTimeoutError(
                f"Cloudinary non ha risposto in tempo ({operazione})"
            ) from exc
        logger.exception("Errore di Cloudinary durante %s", operazione)
        raise ServizioImmaginiError(f"Errore di Cloudinary durante {operazione}") from exc


class CloudinaryAdapter(ArchivioImmagini):
    """Adapter che espone l'SDK di Cloudinary come `ArchivioImmagini`.

    Le credenziali vengono passate a ogni chiamata dell'SDK e non alla sua
    configurazione globale, cosi' l'adapter non modifica lo stato condiviso della libreria.
    """

    def __init__(
        self,
        cloud_name: str,
        api_key: str,
        api_secret: str,
        *,
        cartella_base: str = CARTELLA_DEFAULT,
        timeout: urllib3.Timeout | float = TIMEOUT,
        opzioni_sdk: dict[str, Any] | None = None,
    ) -> None:
        """Memorizza le credenziali e le impostazioni di ogni chiamata.

        Args:
            cloud_name: Nome del cloud Cloudinary.
            api_key: Chiave API.
            api_secret: Segreto API, usato dall'SDK solo per firmare.
            cartella_base: Prefisso dove vengono memorizzate le cattura.
            timeout: Timeout delle richieste, in secondi o come `urllib3.Timeout`.
            opzioni_sdk: Opzioni aggiuntive da passare all'SDK a ogni
                chiamata (per esempio `upload_prefix` nei test).
        """
        self._cartella_base = cartella_base
        self._timeout = timeout
        self._opzioni: dict[str, Any] = {
            "cloud_name": cloud_name,
            "api_key": api_key,
            "api_secret": api_secret,
            "asset_cartella": cartella_base,
            "secure": True,
            **(opzioni_sdk or {}),
        }

    def upload(self, data: bytes, cartella_utente: str | None = None) -> ImmagineCaricata:
        """Carica l'immagine su Cloudinary e ne restituisce i dati.

        Args:
            data: Contenuto del file, gia' validato.
            cartella_utente: Cartella gia' controllata (per esempio
                `utenti/42/catture`); se e' `None` si usa quella predefinita.

        Returns:
            Un `ImmagineCaricata` con `public_id`, URL HTTPS (`secure_url`),
            formato e dimensione, letti dalla risposta di Cloudinary.

        Raises:
            ServizioImmaginiTimeoutError: Se Cloudinary non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore di rete o del
                servizio, o se la risposta e' incompleta.
        """
        percorso = _componi_percorso(self._cartella_base, cartella_utente)
        with _traduci_errori("il caricamento"):
            risultato = cloudinary.uploader.upload(
                data,
                asset_folder=percorso,
                public_id_prefix=self._cartella_base,
                allowed_formats=FORMATI_CLOUDINARY,
                resource_type="image",
                timeout=self._timeout,
                **self._opzioni,
            )
        return self._a_immagine_caricata(risultato)

    def get_urls(self, public_id: str) -> UrlImmagine:
        """Costruisce gli URL di originale e miniatura, senza chiamate di rete.

        Se sull'account e' attiva l'opzione "strict transformations", la
        trasformazione della miniatura va prima autorizzata sul pannello di
        Cloudinary.

        Args:
            public_id: Identificativo dell'immagine, gia' controllato.

        Returns:
            Un `UrlImmagine` con URL HTTPS di originale e miniatura.
        """
        immagine = CloudinaryImage(public_id)
        opzioni = {"cloud_name": self._opzioni["cloud_name"], "secure": True}
        return UrlImmagine(
            originale=immagine.build_url(**opzioni),
            miniatura=immagine.build_url(transformation=MINIATURA, **opzioni),
        )

    def delete(self, public_id: str) -> bool:
        """Rimuove l'immagine da Cloudinary e invalida la cache della CDN.

        Args:
            public_id: Identificativo dell'immagine, gia' controllato.

        Returns:
            `True` se l'immagine e' stata rimossa, `False` se non esisteva gia' piu'.

        Raises:
            ServizioImmaginiTimeoutError: Se Cloudinary non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore, o se l'esito
                restituito e' inatteso.
        """
        with _traduci_errori("la cancellazione"):
            risultato = cloudinary.uploader.destroy(
                public_id,
                invalidate=True,
                timeout=self._timeout,
                **self._opzioni,
            )

        esito = risultato.get("result")
        if esito == "ok":
            return True
        if esito == "not found":
            return False
        logger.error("Esito inatteso dalla cancellazione di %s: %r", public_id, esito)
        raise ServizioImmaginiError("Esito inatteso dalla cancellazione")

    def _a_immagine_caricata(self, risultato: dict[str, str | int]) -> ImmagineCaricata:
        """Converte la risposta di un upload nel tipo del progetto.

        Se la risposta e' incompleta il file potrebbe essere stato comunque
        salvato: lo rimuove, per non lasciare un'immagine orfana.

        Raises:
            ServizioImmaginiError: Se mancano URL HTTPS, `public_id`,
                formato riconosciuto,dimensione,altezza e larghezza immagine
        """

        url = risultato.get("secure_url")
        pid = risultato.get("public_id")
        formato = FORMATI_DA_CLOUDINARY.get(str(risultato.get("format", "")).lower())
        w = risultato.get("width")
        h = risultato.get("height")
        byte = risultato.get("bytes")

        if not (
            isinstance(url, str)
            and url.startswith("https://")
            and isinstance(pid, str)
            and isinstance(w, int)
            and isinstance(h, int)
            and pid
            and formato is not None
            and isinstance(byte, int)
            and byte > 0
        ):
            logger.error("Risposta di upload Cloudinary incompleta per %s", pid)
            if isinstance(pid, str) and pid:
                try:
                    self.delete(pid)
                except ImmaginiError:
                    logger.exception("Impossibile cancellare l'immagine orfana %s", pid)
            raise ServizioImmaginiError("Risposta di Cloudinary incompleta")
        return ImmagineCaricata(
            public_id=pid, url=url, formato=formato, dimensione=byte, width=w, height=h
        )


# ---------------------------------------------------------------------
# SECONDO ADAPTER: in memoria, per i test
# ---------------------------------------------------------------------
class ArchivioInMemoria(ArchivioImmagini):
    """Archivio che tiene i file in un dizionario, senza rete.

    Serve nei test degli endpoint e dei servizi: si crea
    `ServizioImmagini(ArchivioInMemoria())` e non si chiama mai Cloudinary.

    Attributes:
        file: Contenuto dei file salvati, per `public_id`.
    """

    def __init__(self, cartella_utente: str = "") -> None:
        """Crea un archivio vuoto.

        Args:
            cartella_base: Prefisso fisso dei percorsi, come nell'adapter reale.
        """
        self._cartella_utente = cartella_utente
        self.file: dict[str, bytes] = {}

    def upload(self, data: bytes, cartella_utente: str | None = None) -> ImmagineCaricata:
        """Salva i byte in memoria e restituisce dati simili a quelli reali."""
        formato = _rileva_formato(data)
        percorso = _componi_percorso(self._cartella_utente, cartella_utente)
        public_id = f"{percorso}/{uuid.uuid4().hex}"
        self.file[public_id] = data
        return ImmagineCaricata(
            public_id=public_id,
            url=f"https://immagini.test/{public_id}",
            formato=formato,
            dimensione=len(data),
            width=512,
            height=512,
        )

    def get_urls(self, public_id: str) -> UrlImmagine:
        """Restituisce URL finti ma ben formati."""
        base = f"https://immagini.test/{public_id}"
        return UrlImmagine(originale=base, miniatura=f"{base}?miniatura")

    def delete(self, public_id: str) -> bool:
        """Rimuove il file; `False` se non c'era."""
        return self.file.pop(public_id, None) is not None
