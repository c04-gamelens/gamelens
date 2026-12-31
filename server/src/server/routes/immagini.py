"""Router di prova per il servizio immagini. SOLO PER SVILUPPO.

Espone caricamento, recupero e cancellazione direttamente sul servizio, senza
database e senza autenticazione, cosi' si possono provare dal front end di
prova. Va tolto (o protetto con `get_current_user`) prima di andare in
produzione: chiunque potrebbe caricare e cancellare immagini.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from server.cloudinary.cloudinary_adapter import (
    ImmagineCaricata,
    ImmaginiError,
    ServizioImmaginiTimeoutError,
    UrlImmagine,
)
from server.cloudinary.cloudinary_service import ServizioImmagini
from server.cloudinary.cloudinary_structures import (
    MAX_UPLOAD_BYTES,
    FileTroppoGrandeError,
    FormatoNonSupportatoError,
    ImmagineNonValidaError,
)
from server.dependencies import get_servizio_immagini

router = APIRouter(prefix="/immagini", tags=["immagini (solo prova)"])

Servizio = Annotated[ServizioImmagini, Depends(get_servizio_immagini)]


def _a_http(errore: ImmaginiError) -> HTTPException:
    """Converte un errore del servizio nella risposta HTTP corrispondente.

    Args:
        errore: Eccezione sollevata dal servizio immagini.

    Returns:
        Un `HTTPException` con il codice adatto: 413 file troppo grande, 415
        formato non supportato, 422 file o `public_id` non validi, 504
        timeout del servizio, 502 ogni altro errore del servizio.
    """
    if isinstance(errore, FileTroppoGrandeError):
        stato = 413
    elif isinstance(errore, FormatoNonSupportatoError):
        stato = 415
    elif isinstance(errore, ImmagineNonValidaError):
        stato = 422
    elif isinstance(errore, ServizioImmaginiTimeoutError):
        stato = 504
    else:
        stato = 502
    return HTTPException(status_code=stato, detail=str(errore))


@router.post("/{utente_id}", status_code=201)
def carica(utente_id: str, file: UploadFile, servizio: Servizio) -> ImmagineCaricata:
    """Valida e carica un'immagine, restituendo `public_id` e URL."""
    # Leggo un byte in piu' del limite: basta a capire che e' troppo grande,
    # senza caricare in memoria un file enorme.
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    try:
        return servizio.upload(data, utente_id)
    except ImmaginiError as exc:
        raise _a_http(exc) from exc


@router.get("/{public_id:path}")
def recupera(public_id: str, servizio: Servizio) -> UrlImmagine:
    """Restituisce gli URL dell'originale e della miniatura."""
    try:
        return servizio.get_urls(public_id)
    except ImmaginiError as exc:
        raise _a_http(exc) from exc


@router.delete("/{public_id:path}")
def elimina(public_id: str, servizio: Servizio) -> dict[str, bool]:
    """Cancella un'immagine; `rimossa` e' `False` se non esisteva piu'."""
    try:
        return {"rimossa": servizio.delete(public_id)}
    except ImmaginiError as exc:
        raise _a_http(exc) from exc
