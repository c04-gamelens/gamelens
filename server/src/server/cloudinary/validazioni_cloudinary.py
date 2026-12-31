import logging
from io import BytesIO

import urllib3
from PIL import Image, UnidentifiedImageError

from server.models import FormatoImmagine

from .cloudinary_structures import (
    CARTELLA_DEFAULT,
    FORMATI_PILLOW,
    MAX_PIXELS,
    MAX_UPLOAD_BYTES,
    PUBLIC_ID_RE,
    FileTroppoGrandeError,
    FormatoNonSupportatoError,
    ImmagineNonValidaError,
    ImmaginiError,
)

logger = logging.getLogger(__name__)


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
        with Image.open(BytesIO(data), formats=list(FORMATI_PILLOW)) as img:
            if FORMATI_PILLOW.get(img.format or "") != atteso:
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
    if not PUBLIC_ID_RE.fullmatch(public_id):
        raise ImmagineNonValidaError("public_id non valido")


def _verifica_cartella(cartella_utente: str) -> None:
    """Rifiuta le cartelle con caratteri che altererebbero il `public_id`.

    Una cartella_utente e' un percorso come `utenti/42/catture`: segmenti di lettere,
    cifre, "_" e "-" separati da "/".

    Raises:
        ImmagineNonValidaError: Se la cartella_utente non ha il formato atteso o e'
            troppo lunga.
    """
    if not PUBLIC_ID_RE.fullmatch(cartella_utente):
        raise ImmagineNonValidaError("Cartella non valida")


def _componi_percorso(base: str, cartella_utente: str | None) -> str:
    """Compone il percorso completo di un upload: `<base>/<cartella_utente>`.

    Args:
        base: Prefisso fisso dell'ambiente (per esempio `dev` o `prod`), anche
            vuoto.
        cartella_utente: Cartella indicata da chi carica (per esempio
            `utenti/42/catture`); se e' `None` si usa `CARTELLA_DEFAULT`.

    Returns:
        Il percorso, senza barra iniziale o finale.
    """
    return "/".join(parte for parte in (base, cartella_utente or CARTELLA_DEFAULT) if parte)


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
