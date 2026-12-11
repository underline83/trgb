# @version: v1.1 (2026-12-11) — quadro: scadenza di ogni autorizzazione e «registro_dal»; il riepilogo del registro segue accesso e utente
# v1.0 (2026-12-11) — pannello «Connettore» delle Impostazioni: chi è collegato, accessi esterni, registro
# -*- coding: utf-8 -*-
"""
Router del pannello «Connettore» — TRGB Gestionale. Modulo: platform (M.K).
Doc: docs/connettore_accessi_esterni.md.

Decisione di Marco dell'11/12/2026: il pannello per gestire il connettore MCP sta dentro
TRGB («è il suo connettore»), in Impostazioni Sistema › Connettore. Queste rotte sono le
stesse funzioni di app/connettore/accessi.py che usano gli strumenti accessi_esterni_* e
scripts/connettore.py: qui non c'è logica propria.

Solo superadmin, tutte. Il lettore generale del connettore (trgb_leggi) non le legge:
«/connettore» è fra i percorsi esclusi, così un accesso esterno non arriva al registro
né all'elenco degli accessi passando di lì.

  GET  /connettore/                              chi è collegato: accessi esterni, autorizzazioni
                                                 di Claude, Q; aree e livelli possibili
  POST /connettore/accessi/                      nuovo accesso esterno (sola lettura)
  PUT  /connettore/accessi/{id}                  aree, indirizzi di ritorno, scadenza, note
  POST /connettore/accessi/{id}/revoca           chiude l'accesso e le sue autorizzazioni
  POST /connettore/autorizzazioni/{famiglia}/revoca   chiude un'autorizzazione (anche di Claude)
  GET  /connettore/registro/                     le chiamate, coi filtri, e chi ha fatto quanto
"""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.connettore import accessi
from app.models.connettore_db import init_connettore_db
from app.services.permessi import solo_superadmin

router = APIRouter(prefix="/connettore", tags=["connettore"])

init_connettore_db()        # le tabelle ci sono anche se il connettore MCP non è partito

_SUPERADMIN = solo_superadmin(cosa="gestire il connettore")


def _chi(user: Any) -> str:
    nome = user.get("username") if isinstance(user, dict) else getattr(user, "username", None)
    return nome or "?"


def _fai(funzione, *a, **k):
    """Gli errori di accessi.py come li vuole la pagina: 400 col messaggio, 404 se non c'è."""
    try:
        return funzione(*a, **k)
    except accessi.AccessoNonTrovato as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except accessi.AccessoErrore as e:
        raise HTTPException(status_code=400, detail=str(e)) from None


def _q_configurato() -> bool:
    try:
        from app.connettore.oauth import chiave_q
        return bool(chiave_q())
    except Exception:                               # noqa: BLE001 — senza il pacchetto mcp il connettore non c'è
        return False


class NuovoAccesso(BaseModel):
    nome: str = Field(min_length=1, max_length=60)
    ritorni: List[str] = Field(min_length=1)
    aree: List[str] = Field(min_length=1)
    scade_il: Optional[str] = None
    note: Optional[str] = None


class CambiaAccesso(BaseModel):
    aree: Optional[List[str]] = None
    ritorni: Optional[List[str]] = None
    scade_il: Optional[str] = None
    togli_scadenza: bool = False
    note: Optional[str] = None


class Motivo(BaseModel):
    motivo: Optional[str] = None


@router.get("/")
def quadro(current_user: Dict[str, Any] = Depends(_SUPERADMIN)):
    """Chi è collegato al connettore: gli accessi esterni (anche chiusi), le autorizzazioni
    aperte di Claude con chi le ha date, Q, e le aree e i livelli che si possono dare."""
    aperte = accessi.autorizzazioni()
    return {
        "accessi": accessi.elenco(tutti=True),
        "claude": [a for a in aperte if a["accesso_id"] is None],
        "q": {"configurato": _q_configurato(), "ultimo_uso": accessi.ultimo_uso("Q")},
        "registro_dal": accessi.registro_dal(),
        "aree": accessi.AREE,
        "mai_agli_esterni": accessi.RISERVATE,
        "livelli": accessi.LIVELLI,
    }


@router.post("/accessi/")
def crea_accesso(dati: NuovoAccesso, current_user: Dict[str, Any] = Depends(_SUPERADMIN)):
    """Un accesso esterno nuovo, in sola lettura. Non apre niente finché il servizio non si
    collega e un amministratore non lo autorizza con utente e PIN."""
    return _fai(accessi.crea, dati.nome, dati.ritorni, dati.aree, creato_da=_chi(current_user),
                scade_il=dati.scade_il, note=dati.note)


@router.put("/accessi/{accesso_id}")
def cambia_accesso(accesso_id: int, dati: CambiaAccesso,
                   current_user: Dict[str, Any] = Depends(_SUPERADMIN)):
    """Cambia aree, indirizzi di ritorno, scadenza o note: vale dalla chiamata dopo."""
    return _fai(accessi.modifica, accesso_id, da=_chi(current_user), aree=dati.aree, ritorni=dati.ritorni,
                scade_il=dati.scade_il, togli_scadenza=dati.togli_scadenza, note=dati.note)


@router.post("/accessi/{accesso_id}/revoca")
def revoca_accesso(accesso_id: int, dati: Optional[Motivo] = None,
                   current_user: Dict[str, Any] = Depends(_SUPERADMIN)):
    """Chiude l'accesso esterno e tutte le sue autorizzazioni. Non si riapre."""
    return _fai(accessi.revoca, accesso_id, da=_chi(current_user), motivo=dati.motivo if dati else None)


@router.post("/autorizzazioni/{famiglia}/revoca")
def revoca_autorizzazione(famiglia: str, current_user: Dict[str, Any] = Depends(_SUPERADMIN)):
    """Chiude un'autorizzazione: chi la usava (Claude su un dispositivo, un servizio) deve
    farsi autorizzare di nuovo con utente e PIN."""
    return {"token_chiusi": _fai(accessi.revoca_autorizzazione, famiglia, da=_chi(current_user))}


@router.get("/registro/")
def registro(
    giorni: int = Query(7, ge=1, le=3650),
    accesso_id: Optional[int] = Query(None, ge=1),
    solo_esterni: bool = False,
    chi: Optional[str] = None,
    strumento: Optional[str] = None,
    esito: Optional[str] = Query(None, pattern="^(ok|errore|negato)$"),
    solo_scritture: bool = False,
    limite: int = Query(100, ge=1, le=500),
    current_user: Dict[str, Any] = Depends(_SUPERADMIN),
):
    """Le chiamate agli strumenti del connettore, dalla più recente, e chi ha fatto quanto
    nello stesso periodo."""
    r = accessi.registro(giorni=giorni, accesso_id=accesso_id, solo_esterni=solo_esterni, chi=chi,
                         strumento=strumento, esito=esito, solo_scritture=solo_scritture, limite=limite)
    return {"riepilogo": accessi.riepilogo(giorni, solo_esterni=solo_esterni, accesso_id=accesso_id, chi=chi), **r}
