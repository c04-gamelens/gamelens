"""Salvataggio delle catture: immagine su Cloudinary e riga nella tabella `cattura`.

L'ordine delle operazioni e' scelto in modo che un errore, in qualunque punto,
non lasci mai dati a meta' ne' nel database ne' su Cloudinary:

Creazione
    1. caricamento su Cloudinary: se fallisce, il database non e' stato toccato;
    2. riga `Cattura` salvata con un commit;
    3. se il salvataggio fallisce, l'immagine appena caricata viene cancellata.

Cancellazione
    1. riga `Cattura` cancellata e commit;
    2. solo dopo il commit, l'immagine viene cancellata da Cloudinary. Se questo
       passo fallisce resta al massimo un file orfano su Cloudinary (segnalato
       nel log), mai una riga che punta a un'immagine inesistente.
"""

import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from server.models import Cattura

from .cloudinary_adapter import ImmaginiError
from .cloudinary_service import ServizioImmagini

logger = logging.getLogger(__name__)


class CatturaError(Exception):
    """Base degli errori di logica delle catture."""


class CatturaNonTrovataError(CatturaError):
    """La cattura indicata non esiste."""


class CatturaInUsoError(CatturaError):
    """La cattura e' collegata ad altri dati (per esempio a un post)."""


def crea_cattura(
    db: Session, servizio: ServizioImmagini, data: bytes, *, cartella: str | None = None
) -> Cattura:
    """Carica un'immagine e ne salva i dati nella tabella `cattura`.

    Args:
        db: Sessione del database.
        servizio: Servizio immagini.
        data: Contenuto del file (PNG, JPEG o WEBP, fino a 20 MB).
        cartella: Cartella in cui caricarla, per esempio quella restituita da
            `cartella_utente`. Se e' `None` si usa quella predefinita.

    Returns:
        La `Cattura` salvata, con `id`, formato, dimensione, `public_id` e URL.

    Raises:
        ImmaginiError: Se il file non e' valido o il caricamento fallisce
            (in questi casi il database non viene toccato).
        Exception: Qualunque errore del database durante il salvataggio, dopo
            aver annullato la transazione e cancellato l'immagine caricata.
    """
    # 1. Caricamento. Se fallisce l'eccezione esce da qui: nulla da annullare.
    immagine = servizio.upload(data, cartella)

    # 2. Salvataggio nel database
    try:
        cattura = Cattura(
            formato_immagine=immagine.formato,
            dimensione=immagine.dimensione,
            cloudinary_public_id=immagine.public_id,
            cloudinary_url=immagine.url,
            width=immagine.width,
            height=immagine.height,
        )
        db.add(cattura)
        db.commit()
    except Exception:
        # 3. Annullo la transazione e rimuovo l'immagine appena caricata
        db.rollback()
        servizio.delete_quietly(immagine.public_id)
        raise
    return cattura


def get_cattura(db: Session, cattura_id: int) -> Cattura:
    """Restituisce una cattura dal suo id.

    Raises:
        CatturaNonTrovataError: Se non esiste.
    """
    cattura = db.get(Cattura, cattura_id)
    if cattura is None:
        raise CatturaNonTrovataError("Cattura non trovata")
    return cattura


def elimina_cattura(db: Session, servizio: ServizioImmagini, cattura_id: int) -> bool:
    """Elimina una cattura dal database e la sua immagine da Cloudinary.

    Args:
        db: Sessione del database.
        servizio: Servizio immagini.
        cattura_id: Id della cattura da eliminare.

    Returns:
        `True` se anche l'immagine e' stata rimossa da Cloudinary, `False` se
        la rimozione e' fallita (la riga e' comunque eliminata, e sul servizio
        resta un file orfano, segnalato nel log).

    Raises:
        CatturaNonTrovataError: Se la cattura non esiste.
        CatturaInUsoError: Se e' collegata ad altri dati (per esempio a un
            post): in questo caso non viene cancellato nulla.
    """
    cattura = get_cattura(db, cattura_id)
    public_id = cattura.cloudinary_public_id

    # 1. Database
    try:
        db.delete(cattura)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise CatturaInUsoError("La cattura e' usata da un post e non si puo' eliminare") from exc
    except Exception:
        db.rollback()
        raise

    # 2. Solo ora Cloudinary: la riga non esiste piu', quindi nessun dato nel
    # database puo' puntare a un'immagine cancellata.
    try:
        servizio.delete(public_id)
    except ImmaginiError:
        logger.exception(
            "Cattura %s eliminata, ma l'immagine %s e' rimasta su Cloudinary", cattura_id, public_id
        )
        return False
    return True
