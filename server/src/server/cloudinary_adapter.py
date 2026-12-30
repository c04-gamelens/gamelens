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
"""

import logging
import re
import uuid
from abc import ABC, abstractmethod
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import cache
from io import BytesIO
from typing import Any

import cloudinary.uploader
import urllib3
from cloudinary import CloudinaryImage
from PIL import Image, UnidentifiedImageError

from .config import settings
from .models import FormatoImmagine

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------
# COSTANTI
# ---------------------------------------------------------------------
# Dimensione massima accettata. Allineata al limite di `CatturaInput`.
MAX_UPLOAD_BYTES = 1024 * 1024 * 20

# Risoluzione massima (larghezza x altezza). Per controllarla l'immagine
# viene decodificata per intero: a 4 byte per pixel, 40 milioni di pixel sono
# circa 160 MB di memoria per richiesta, e coprono anche uno schermo 8K.
MAX_PIXELS = 40_000_000

# Timeout delle richieste a Cloudinary (secondi). Il `read` e' alto perche'
# comprende l'attesa della risposta dopo l'invio di un file fino a 20 MB.
TIMEOUT = urllib3.Timeout(connect=5.0, read=60.0)

# Cartella (prefisso del public_id) in cui finiscono le catture
CARTELLA_DEFAULT = "catture"

# Formati accettati da Cloudinary: controllo in piu' lato servizio
FORMATI_CLOUDINARY = ["png", "jpg", "webp"]

# Miniatura: lato massimo 512 px, proporzioni mantenute, qualita' e formato scelti da Cloudinary
MINIATURA = {
    "width": 512,
    "height": 512,
    "crop": "limit",
    "quality": "auto",
    "fetch_format": "auto",
}

# Nomi dei formati secondo Pillow -> formato dell'applicazione
_FORMATI_PILLOW = {
    "PNG": FormatoImmagine.PNG,
    "JPEG": FormatoImmagine.JPG,
    "WEBP": FormatoImmagine.WEBP,
}

# Valore di `format` nelle risposte di Cloudinary -> formato dell'applicazione
_FORMATI_DA_CLOUDINARY = {
    "png": FormatoImmagine.PNG,
    "jpg": FormatoImmagine.JPG,
    "jpeg": FormatoImmagine.JPG,
    "webp": FormatoImmagine.WEBP,
}


# Un public_id valido: segmenti di lettere, cifre, "_" e "-" separati da "/".
# Esclude ".." , "?", "#" e altri caratteri che altererebbero un URL.
_PUBLIC_ID_RE = re.compile(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*")


# ---------------------------------------------------------------------
# ECCEZIONI
# ---------------------------------------------------------------------
class ImmaginiError(Exception):
    """Base di tutte le eccezioni del servizio immagini."""


class ImmagineNonValidaError(ImmaginiError):
    """Il file o il `public_id` ricevuto non e' valido (errore del client)."""


class FileTroppoGrandeError(ImmagineNonValidaError):
    """Il file supera `MAX_UPLOAD_BYTES`."""


class FormatoNonSupportatoError(ImmagineNonValidaError):
    """Il file non e' un PNG, un JPEG o un WEBP."""


class ServizioImmaginiError(ImmaginiError):
    """Il servizio di archiviazione non ha completato l'operazione."""


class ServizioImmaginiTimeoutError(ServizioImmaginiError):
    """Il servizio di archiviazione non ha risposto in tempo."""


# ---------------------------------------------------------------------
# RISULTATI
# ---------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class ImmagineCaricata:
    """Esito di un caricamento riuscito.

    Attributes:
        public_id: Identificativo dell'immagine nell'archivio.
        url: URL HTTPS dell'immagine originale.
        formato: Formato rilevato dal contenuto del file.
        dimensione: Dimensione del file in byte.
    """

    public_id: str
    url: str
    formato: FormatoImmagine
    dimensione: int


@dataclass(frozen=True, slots=True)
class UrlImmagine:
    """URL di un'immagine gia' caricata.

    Attributes:
        originale: URL HTTPS dell'immagine originale.
        miniatura: URL HTTPS della miniatura.
    """

    originale: str
    miniatura: str


# ---------------------------------------------------------------------
# VALIDAZIONE
# ---------------------------------------------------------------------
def _rileva_formato(data: bytes) -> FormatoImmagine:
    """Riconosce il formato dai primi byte del contenuto ("magic bytes").

    E' un controllo veloce, fatto prima di interpellare Pillow: scarta subito
    i file che non sono PNG, JPEG o WEBP, senza decodificarli.

    Raises:
        ImmagineNonValidaError: Se il file e' vuoto.
        FileTroppoGrandeError: Se supera `MAX_UPLOAD_BYTES`.
        FormatoNonSupportatoError: Se non e' un PNG, JPEG o WEBP.
    """
    if not data:
        raise ImmagineNonValidaError("File vuoto")
    if len(data) > MAX_UPLOAD_BYTES:
        raise FileTroppoGrandeError("File troppo grande (massimo 20 MB)")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return FormatoImmagine.PNG
    if data.startswith(b"\xff\xd8\xff"):
        return FormatoImmagine.JPG
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return FormatoImmagine.WEBP
    raise FormatoNonSupportatoError("Formato non supportato (solo PNG, JPEG e WEBP)")


def _verifica_contenuto(data: bytes, atteso: FormatoImmagine) -> None:
    """Controlla con Pillow che il file sia davvero un'immagine integra.

    Verifica, in ordine:
        1. che Pillow riconosca il file tra i soli formati ammessi;
        2. che il formato riconosciuto coincida con quello dedotto dai primi byte (`atteso`);
        3. che la risoluzione non superi `MAX_PIXELS`, controllata sulle
           intestazioni *prima* di decodificare, per evitare le "decompression
           bomb" (file piccoli che si espandono in enormi immagini);
        4. che i dati si decodifichino per intero, cosi' un file troncato o
           corrotto viene rifiutato.

    Args:
        data: Contenuto del file.
        atteso: Formato rilevato dai primi byte.

    Raises:
        FormatoNonSupportatoError: Se Pillow non lo riconosce tra i formati
            ammessi o se il formato non coincide con quello atteso.
        FileTroppoGrandeError: Se la risoluzione e' eccessiva.
        ImmagineNonValidaError: Se l'immagine e' corrotta o non leggibile.
    """
    try:
        with Image.open(BytesIO(data), formats=list(_FORMATI_PILLOW)) as img:
            if _FORMATI_PILLOW.get(img.format or "") != atteso:
                raise FormatoNonSupportatoError("Il contenuto non corrisponde al formato del file")
            larghezza, altezza = img.size
            if larghezza * altezza > MAX_PIXELS:
                raise FileTroppoGrandeError("Risoluzione troppo alta")
            img.load()  # decodifica completa: scopre file troncati o corrotti
    except ImmaginiError:
        raise
    except UnidentifiedImageError as exc:
        raise FormatoNonSupportatoError("Formato non supportato (solo PNG, JPEG e WEBP)") from exc
    except Image.DecompressionBombError as exc:
        raise FileTroppoGrandeError("Risoluzione troppo alta") from exc
    except Exception as exc:
        # I decoder di Pillow, davanti a dati malformati, possono sollevare
        # eccezioni di tipo diverso (OSError, SyntaxError, ValueError, ...):
        # per un file non fidato le tratto tutte come "immagine non valida".
        logger.info("Immagine rifiutata da Pillow: %s", exc)
        raise ImmagineNonValidaError("Immagine corrotta o non leggibile") from exc


def valida_immagine(data: bytes) -> FormatoImmagine:
    """Controlla che i byte ricevuti siano un'immagine accettata e integra.

    Combina due controlli. Prima il formato si riconosce dai primi byte del
    contenuto, non dal nome o dal tipo MIME dichiarati dal client, che si
    possono falsificare. Poi Pillow decodifica l'immagine per verificare che
    sia integra, abbia lo stesso formato e una risoluzione ragionevole.

    L'analisi con Pillow e' un lavoro di CPU (da qualche decina a qualche
    centinaio di millisecondi per i file piu' grandi): va bene in un
    endpoint FastAPI sincrono, che gira in un thread separato, ma non in uno
    `async def` senza `run_in_threadpool`.

    Args:
        data: Contenuto del file.

    Returns:
        Il formato rilevato (`PNG`, `JPG` o `WEBP`).

    Raises:
        ImmagineNonValidaError: Se il file e' vuoto, corrotto o non leggibile.
        FileTroppoGrandeError: Se supera `MAX_UPLOAD_BYTES` o `MAX_PIXELS`.
        FormatoNonSupportatoError: Se non e' un PNG, JPEG o WEBP, o se il
            contenuto non corrisponde al formato.
    """
    formato = _rileva_formato(data)
    _verifica_contenuto(data, formato)
    return formato


def _verifica_public_id(public_id: str) -> None:
    """Rifiuta i `public_id` con caratteri che altererebbero l'URL.

    Raises:
        ImmagineNonValidaError: Se il `public_id` non ha il formato atteso.
    """
    if not _PUBLIC_ID_RE.fullmatch(public_id):
        raise ImmagineNonValidaError("public_id non valido")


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
    def upload(self, data: bytes) -> ImmagineCaricata:
        """Salva un'immagine gia' validata e ne restituisce i dati.

        Args:
            data: Contenuto del file.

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
def _e_un_timeout(errore: BaseException | None) -> bool:
    """Dice se un errore, o una sua causa, e' un timeout.

    L'SDK di Cloudinary avvolge gli errori di rete in una propria eccezione
    generica, quindi il timeout va cercato risalendo la catena delle cause.

    `NewConnectionError` di urllib3 (connessione rifiutata o rete non
    raggiungibile) eredita da `TimeoutError` per ragioni storiche, ma non e' un
    timeout: va escluso prima del controllo.
    """
    visti: set[int] = set()
    while errore is not None and id(errore) not in visti:
        if isinstance(errore, urllib3.exceptions.NewConnectionError):
            return False
        if isinstance(errore, (TimeoutError, urllib3.exceptions.TimeoutError)):
            return True
        visti.add(id(errore))
        errore = errore.__cause__ or errore.__context__
    return False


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
        cartella: str = CARTELLA_DEFAULT,
        timeout: urllib3.Timeout | float = TIMEOUT,
        opzioni_sdk: dict[str, Any] | None = None,
    ) -> None:
        """Memorizza le credenziali e le impostazioni di ogni chiamata.

        Args:
            cloud_name: Nome del cloud Cloudinary.
            api_key: Chiave API.
            api_secret: Segreto API, usato dall'SDK solo per firmare.
            cartella: Prefisso dove vengono memorizzate le cattura.
            timeout: Timeout delle richieste, in secondi o come `urllib3.Timeout`.
            opzioni_sdk: Opzioni aggiuntive da passare all'SDK a ogni
                chiamata (per esempio `upload_prefix` nei test).
        """
        self._cartella = cartella
        self._timeout = timeout
        self._opzioni: dict[str, Any] = {
            "cloud_name": cloud_name,
            "api_key": api_key,
            "api_secret": api_secret,
            "secure": True,
            **(opzioni_sdk or {}),
        }

    def upload(self, data: bytes) -> ImmagineCaricata:
        """Carica l'immagine su Cloudinary e ne restituisce i dati.

        Args:
            data: Contenuto del file, gia' validato.

        Returns:
            Un `ImmagineCaricata` con `public_id`, URL HTTPS (`secure_url`),
            formato e dimensione, letti dalla risposta di Cloudinary.

        Raises:
            ServizioImmaginiTimeoutError: Se Cloudinary non risponde in tempo.
            ServizioImmaginiError: Per ogni altro errore di rete o del
                servizio, o se la risposta e' incompleta.
        """
        with _traduci_errori("il caricamento"):
            risultato = cloudinary.uploader.upload(
                data,
                asset_folder=CARTELLA_DEFAULT,
                public_id_prefix=CARTELLA_DEFAULT,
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
            `True` se l'immagine e' stata rimossa, `False` se non esisteva
            gia' piu'.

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

    def _a_immagine_caricata(self, risultato: dict[str, Any]) -> ImmagineCaricata:
        """Converte la risposta di un upload nel tipo del progetto.

        Se la risposta e' incompleta il file potrebbe essere stato comunque
        salvato: lo rimuove, per non lasciare un'immagine orfana.

        Raises:
            ServizioImmaginiError: Se mancano URL HTTPS, `public_id`,
                formato riconosciuto o dimensione.
        """
        url = risultato.get("secure_url")
        pid = risultato.get("public_id")
        formato = _FORMATI_DA_CLOUDINARY.get(str(risultato.get("format", "")).lower())
        byte = risultato.get("bytes")

        if not (
            isinstance(url, str)
            and url.startswith("https://")
            and isinstance(pid, str)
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

        return ImmagineCaricata(public_id=pid, url=url, formato=formato, dimensione=byte)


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

    def __init__(self) -> None:
        """Crea un archivio vuoto."""
        self.file: dict[str, bytes] = {}

    def upload(self, data: bytes) -> ImmagineCaricata:
        """Salva i byte in memoria e restituisce dati simili a quelli reali."""
        formato = _rileva_formato(data)
        public_id = f"{CARTELLA_DEFAULT}/{uuid.uuid4().hex}"
        self.file[public_id] = data
        return ImmagineCaricata(
            public_id=public_id,
            url=f"https://immagini.test/{public_id}",
            formato=formato,
            dimensione=len(data),
        )

    def get_urls(self, public_id: str) -> UrlImmagine:
        """Restituisce URL finti ma ben formati."""
        base = f"https://immagini.test/{public_id}"
        return UrlImmagine(originale=base, miniatura=f"{base}?miniatura")

    def delete(self, public_id: str) -> bool:
        """Rimuove il file; `False` se non c'era."""
        return self.file.pop(public_id, None) is not None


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

    def upload(self, data: bytes) -> ImmagineCaricata:
        """Valida un file e lo salva nell'archivio.

        Il caricamento avviene *prima* di qualsiasi scrittura nel database:
        se fallisce, non resta nulla da annullare. Se invece e' il salvataggio
        successivo nel database a fallire, il chiamante deve cancellare
        l'immagine con `delete_quietly`.

        Args:
            data: Contenuto del file (PNG, JPEG o WEBP, fino a 20 MB).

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
        return self._archivio.upload(data)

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


# ---------------------------------------------------------------------
# FACTORY (per Depends)
# ---------------------------------------------------------------------
@cache
def get_servizio_immagini() -> ServizioImmagini:
    """Restituisce l'istanza condivisa del servizio, con l'adapter Cloudinary.

    Creata una volta sola con le credenziali di `settings`. Si usa come
    dipendenza FastAPI: `Depends(get_servizio_immagini)`. Nei test si
    sostituisce con `app.dependency_overrides`, restituendo un
    `ServizioImmagini(ArchivioInMemoria())`.
    """
    return ServizioImmagini(
        CloudinaryAdapter(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
        )
    )
