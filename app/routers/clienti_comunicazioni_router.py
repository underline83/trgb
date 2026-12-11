# @version: v1.0 (2026-12-11) — comunicazioni col cliente: lettura per scheda, per recapito, su tutti; recapiti collegati
# Modulo: clienti — [core]
# -*- coding: utf-8 -*-
"""
Comunicazioni col cliente — router (mig 266, service clienti_comunicazioni_service)

Endpoint prefix: /clienti (rotte /clienti/comunicazioni/… e /clienti/{id}/comunicazioni, /recapiti)
Tabelle: clienti_comunicazioni, clienti_comunicazioni_chi, clienti_recapiti
         (+ chiavi com_* in clienti_impostazioni)
Frontend: scheda cliente › linguetta «Comunicazioni» (ComunicazioniCliente.jsx)
Dipendenze platform: M.G permessi, M.D posta (stati degli scambi), M.K connettore (trgb_leggi)
Dipendenze opzionali: prenotazioni, recensioni TheFork

  GET    /clienti/{id}/comunicazioni          lo storico di una scheda: riassunto, recapiti, righe
  GET    /clienti/comunicazioni/recapito      lo stesso per un'email o un telefono (anche senza scheda)
  GET    /clienti/comunicazioni/cerca         il registro su tutti i clienti, per tag e date
  GET    /clienti/comunicazioni/stato         quante righe, ultimo allineamento, i tag
  PUT    /clienti/comunicazioni/{riga}        riscrive argomento o frase corta di una riga
  POST   /clienti/comunicazioni/ricostruisci  rifà il registro dalle fonti (admin)
  POST   /clienti/{id}/recapiti               collega un'altra email o un altro numero alla scheda
  DELETE /clienti/{id}/recapiti/{recapito}    lo scollega

Filtri delle tre letture (valori separati da virgola): canale (mail, whatsapp, pec, thefork,
trgb), verso (da_lui, da_noi), natura (a_mano, automatica), argomento (prenotazione, preventivo,
recensione, newsletter, altro), dal / al (AAAA-MM-GG), q (parole nella frase), limite, offset.
Solo `cerca`: aspetta (noi | lui), con_scheda (true | false).

Chi può (M.G): gli stessi ruoli della scheda cliente. COSA vede dipende dalle fonti: le righe
di posta solo delle caselle che può aprire (Clienti › Posta, «Posta · PEC», casella personale),
le chat solo con Clienti › WhatsApp. Le righe che non vede sono contate in `nascoste`.
Montato PRIMA di clienti_router, che ha le rotte /clienti/{id}.
"""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.services import clienti_comunicazioni_service as srv
from app.services.permessi import ha_sotto_modulo, richiede_ruoli

router = APIRouter(prefix="/clienti", tags=["Clienti · Comunicazioni"])

_LEGGE = richiede_ruoli("admin", "contabile", "sala", "sommelier", "capo_sala", cosa="le comunicazioni dei clienti")
_ADMIN = richiede_ruoli("admin", cosa="la ricostruzione del registro delle comunicazioni")


class RecapitoIn(BaseModel):
    tipo: str
    valore: str
    nota: Optional[str] = None


class RigaIn(BaseModel):
    argomento: Optional[str] = None
    frase: Optional[str] = None


def _vista(user: Dict[str, Any]) -> Dict[str, Any]:
    """Cosa può vedere chi legge, con le stesse regole di Posta e di WhatsApp."""
    locale = ha_sotto_modulo(user, "clienti", "posta")
    caselle: Optional[set] = set()
    try:
        from app.services import email_caselle_service
        if user.get("role") == "superadmin":
            caselle = None                        # tutte, anche quelle scollegate nel frattempo
        else:
            caselle = email_caselle_service.consentite(user, locali=locale,
                                                       pec=ha_sotto_modulo(user, "clienti", "posta_pec"))
    except Exception:                             # noqa: BLE001 — posta non configurata: niente righe di posta
        caselle = set()
    return {"caselle": caselle, "posta_trgb": locale, "whatsapp": ha_sotto_modulo(user, "clienti", "whatsapp")}


def _filtri(canale, verso, natura, argomento, dal, al, q) -> Dict[str, Any]:
    return {"canale": canale, "verso": verso, "natura": natura, "argomento": argomento, "dal": dal, "al": al, "q": q}


def _errore(e: Exception):
    raise HTTPException(status_code=404 if "(404)" in str(e) else 400, detail=str(e).replace("(404) ", ""))


@router.get("/comunicazioni/cerca")
def cerca_ep(canale: Optional[str] = Query(None), verso: Optional[str] = Query(None),
             natura: Optional[str] = Query(None), argomento: Optional[str] = Query(None),
             dal: Optional[str] = Query(None), al: Optional[str] = Query(None), q: Optional[str] = Query(None),
             aspetta: Optional[str] = Query(None, description="noi | lui: scambi e chat ancora aperti"),
             con_scheda: Optional[bool] = Query(None), limite: Optional[int] = Query(None, ge=1, le=500),
             offset: int = Query(0, ge=0), user: Dict[str, Any] = Depends(_LEGGE)):
    """Il registro delle comunicazioni su TUTTI i clienti, dalla più recente: per tag, date,
    parole, chi aspetta chi. Ogni riga porta il cliente (se il recapito è di una scheda)."""
    try:
        return srv.cerca(_filtri(canale, verso, natura, argomento, dal, al, q), _vista(user),
                         aspetta=aspetta, con_scheda=con_scheda, limite=limite, offset=offset)
    except srv.ErroreComunicazioni as e:
        _errore(e)


@router.get("/comunicazioni/recapito")
def recapito_ep(email: Optional[str] = Query(None), telefono: Optional[str] = Query(None),
                canale: Optional[str] = Query(None), verso: Optional[str] = Query(None),
                natura: Optional[str] = Query(None), argomento: Optional[str] = Query(None),
                dal: Optional[str] = Query(None), al: Optional[str] = Query(None), q: Optional[str] = Query(None),
                limite: Optional[int] = Query(None, ge=1, le=500), offset: int = Query(0, ge=0),
                user: Dict[str, Any] = Depends(_LEGGE)):
    """Lo storico di chi scrive da un'email o da un numero: se è di una scheda risponde con lo
    storico della scheda, altrimenti con le righe di quel recapito («senza scheda»)."""
    try:
        return srv.leggi_recapito(email=email, telefono=telefono,
                                  filtri=_filtri(canale, verso, natura, argomento, dal, al, q),
                                  vista=_vista(user), limite=limite, offset=offset)
    except srv.ErroreComunicazioni as e:
        _errore(e)


@router.get("/comunicazioni/stato")
def stato_ep(user: Dict[str, Any] = Depends(_LEGGE)):
    """Quante righe ha il registro, quando si è allineato l'ultima volta, i valori dei tag."""
    return srv.stato()


@router.post("/comunicazioni/ricostruisci")
def ricostruisci_ep(user: Dict[str, Any] = Depends(_ADMIN)):
    """Rifà il registro dalle fonti. Non svuota: aggiunge e corregge."""
    return srv.ricostruisci()


@router.put("/comunicazioni/{riga_id}")
def riga_ep(riga_id: int, body: RigaIn, user: Dict[str, Any] = Depends(_LEGGE)):
    """Riscrive l'argomento o la frase corta di una riga; resta scritto chi l'ha fatto."""
    try:
        return srv.annota(riga_id, da=user["username"], argomento=body.argomento, frase=body.frase)
    except srv.ErroreComunicazioni as e:
        _errore(e)


@router.get("/{cliente_id}/comunicazioni")
def cliente_ep(cliente_id: int, canale: Optional[str] = Query(None), verso: Optional[str] = Query(None),
               natura: Optional[str] = Query(None), argomento: Optional[str] = Query(None),
               dal: Optional[str] = Query(None), al: Optional[str] = Query(None), q: Optional[str] = Query(None),
               limite: Optional[int] = Query(None, ge=1, le=500), offset: int = Query(0, ge=0),
               user: Dict[str, Any] = Depends(_LEGGE)):
    """Lo storico di un cliente, dalla riga più recente: in testa il riassunto (ultimo contatto,
    chi aspetta chi, visite, prossima prenotazione), poi i recapiti e le righe coi tag."""
    try:
        out = srv.leggi_cliente(cliente_id, _filtri(canale, verso, natura, argomento, dal, al, q), _vista(user),
                                limite=limite, offset=offset)
    except srv.ErroreComunicazioni as e:
        _errore(e)
    if out is None:
        raise HTTPException(status_code=404, detail="Cliente non trovato")
    return out


@router.post("/{cliente_id}/recapiti")
def recapito_collega_ep(cliente_id: int, body: RecapitoIn, user: Dict[str, Any] = Depends(_LEGGE)):
    """Collega alla scheda un'altra email o un altro numero: le sue comunicazioni, anche passate,
    entrano nello storico del cliente."""
    try:
        return srv.collega_recapito(cliente_id, body.tipo, body.valore, da=user["username"], nota=body.nota)
    except srv.ErroreComunicazioni as e:
        _errore(e)


@router.delete("/{cliente_id}/recapiti/{recapito_id}")
def recapito_scollega_ep(cliente_id: int, recapito_id: int, user: Dict[str, Any] = Depends(_LEGGE)):
    try:
        return srv.scollega_recapito(cliente_id, recapito_id)
    except srv.ErroreComunicazioni as e:
        _errore(e)
