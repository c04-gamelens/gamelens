import re
from dataclasses import dataclass

import urllib3

from server.models import FormatoImmagine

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
FORMATI_PILLOW = {
    "PNG": FormatoImmagine.PNG,
    "JPEG": FormatoImmagine.JPG,
    "WEBP": FormatoImmagine.WEBP,
}

# Valore di `format` nelle risposte di Cloudinary -> formato dell'applicazione
FORMATI_DA_CLOUDINARY = {
    "png": FormatoImmagine.PNG,
    "jpg": FormatoImmagine.JPG,
    "jpeg": FormatoImmagine.JPG,
    "webp": FormatoImmagine.WEBP,
}


# Un public_id valido: segmenti di lettere, cifre, "_" e "-" separati da "/".
# Esclude ".." , "?", "#" e altri caratteri che altererebbero un URL.
PUBLIC_ID_RE = re.compile(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*")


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
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class UrlImmagine:
    """URL di un'immagine gia' caricata.

    Attributes:
        originale: URL HTTPS dell'immagine originale.
        miniatura: URL HTTPS della miniatura.
    """

    originale: str
    miniatura: str
