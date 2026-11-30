# -*- coding: utf-8 -*-
# @version: v2.5 — uscita «pronta», foglietti nascosti e archivio dello schermo di cucina; v2.4 — schermo di cucina (foglietti dei tavoli aperti per reparto, sola lettura); v2.3 — ristampa di un invio (ponte di stampa); 2.2: chi è al tavolo, ricerca clienti; 2.1: prenotazioni del giorno; 2.0: vai, attendi, sollecito
"""
Modulo: comande — comande prese in sala da TRGB. Doc: docs/modulo_comande.md.

Manifesto (core/moduli/comande/module.json):
    id: comande · nome: Comanda · versione: 2.0
    dipendenze platform: auth, permessi, ui_primitives, catalogo_vendita, tavoli_sala
    dipendenze opzionali: menu_carta, ricette, vini, clienti, prenotazioni (solo lettura,
                          via i servizi platform catalogo_vendita e tavoli_sala_service)
    router: comande_router · tabelle: comande_conti, comande_righe, comande_invii,
            comande_reparti, comande_gruppi_reparto, comande_config, comande_tasti_rapidi,
            comande_uscite
    DB: comande.sqlite3 · route FE: /comande · menu key: comande

Finché non c'è la Cassa ogni conto è di prova: in servizio resta iPratico
(decisione di Marco del 24/11/2026).

Endpoint (admin, capo_sala, sala, sommelier — decisione di Marco del 24/11/2026;
le impostazioni solo admin):
    GET    /comande/catalogo/                 gruppi e articoli vendibili (catalogo_vendita)
    GET    /comande/tavoli/                   tavoli per sala col conto aperto e le prenotazioni del turno
    GET    /comande/prenotazioni/             prenotazioni del giorno (?data=AAAA-MM-GG) fra cui scegliere chi è al tavolo
    GET    /comande/clienti/?q=               clienti fra cui scegliere chi è al tavolo
    GET    /comande/conti/                    conti aperti
    POST   /comande/conti/                    apre un tavolo {tavolo_id, coperti, nota, ospite: {tipo, …}}
    GET    /comande/conti/{id}                conto con righe e invii
    PATCH  /comande/conti/{id}                coperti (il coperto in conto li segue), nota, cambio tavolo, ospite (null = nessuno)
    POST   /comande/conti/{id}/coperto        coperto in omaggio o di nuovo a prezzo {omaggio}
    POST   /comande/conti/{id}/righe          aggiunge righe (prezzo dal catalogo) o un tasto rapido {tasto}
    POST   /comande/conti/{id}/invia          «Invia comanda»: tutto ai reparti, la prima uscita va, le altre attendono
    POST   /comande/conti/{id}/uscite/{n}/vai        «Vai con la preparazione»
    POST   /comande/conti/{id}/uscite/{n}/attendi    un'uscita andata torna ad attendere
    POST   /comande/conti/{id}/uscite/{n}/sollecita  sollecito al reparto
    POST   /comande/conti/{id}/via            come …/uscite/{n}/vai (nome della 1.0) {uscita}
    POST   /comande/conti/{id}/chiudi         libera il tavolo {annulla}
    PATCH  /comande/righe/{id}                quantità, uscita, nota, varianti (solo non inviate)
    DELETE /comande/righe/{id}                toglie una riga non inviata
    POST   /comande/righe/{id}/storna         storna una riga inviata {motivo}
    GET    /comande/invii/                    ultimi invii ai reparti (?reparto=cucina), con lo stato di stampa
    POST   /comande/invii/{id}/ristampa       rimanda un invio alla stampante del suo reparto
    POST   /comande/conti/{id}/uscite/{n}/pronta     la cucina segna l'uscita pronta {pronta: true|false}
    GET    /comande/schermo/                  schermo di cucina: un foglietto per tavolo aperto (?reparto=cucina&archivio=1)
    POST   /comande/schermo/nascondi          toglie un foglietto dallo schermo o lo rimette {conto_id, reparto, nascosto}
    GET    /comande/impostazioni/ · PUT       uscite, reparti, gruppo → reparto, coperto, tasti rapidi
                                              (PUT solo admin)

Logica tutta in app/services/comande_service.py: qui solo HTTP ⇄ service.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.models.comande_db import init_comande_db
from app.services import catalogo_vendita
from app.services import comande_schermo
from app.services import comande_service as svc
from app.services.permessi import richiede_ruoli, solo_admin

RUOLI_COMANDE = ("admin", "capo_sala", "sala", "sommelier")

router = APIRouter(
    prefix="/comande",
    tags=["comande"],
    dependencies=[Depends(richiede_ruoli(*RUOLI_COMANDE, cosa="le comande"))],
)

init_comande_db()


def _errori(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except svc.ComandaNonTrovata as e:
        raise HTTPException(status_code=404, detail=str(e))
    except svc.ComandaErrore as e:
        raise HTTPException(status_code=400, detail=str(e))


def _utente(user) -> Optional[str]:
    return (user or {}).get("username")


def _chi(user) -> dict:
    """Chi fa la cosa, per le scritture in Prenotazioni (che controlla i suoi ruoli)."""
    return {"username": (user or {}).get("username"), "role": (user or {}).get("role")}


class Ospite(BaseModel):
    """Chi è al tavolo. tipo: prenotazione (prenotazione_id) · walkin · cliente (cliente_id) ·
    nuovo (cognome, nome, telefono)."""
    tipo: str
    prenotazione_id: Optional[int] = None
    cliente_id: Optional[int] = None
    nome: Optional[str] = None
    cognome: Optional[str] = None
    telefono: Optional[str] = None
    etichetta: Optional[str] = None          # nome da scrivere sul conto per un cliente scelto


class ApriConto(BaseModel):
    tavolo_id: int
    coperti: int = 0
    nota: Optional[str] = None
    prenotazione_id: Optional[int] = None    # forma corta della 2.1 per «una prenotazione»
    ospite: Optional[Ospite] = None          # chi è al tavolo


class AggiornaConto(BaseModel):
    coperti: Optional[int] = None
    nota: Optional[str] = None
    tavolo_id: Optional[int] = None
    prenotazione_id: Optional[int] = None    # 2.1: mandato a null = nessuno al tavolo
    ospite: Optional[Ospite] = None          # mandato a null = nessuno al tavolo


class Riga(BaseModel):
    codice: Optional[str] = None
    tasto: Optional[int] = None          # tasto rapido (comande_tasti_rapidi.id): 0 €, avvisa un reparto
    quantita: Optional[int] = None       # se manca: 1, o la quantità proposta dal tasto rapido
    uscita: Optional[int] = None
    nota: Optional[str] = None
    varianti: Optional[List[str]] = None
    prezzo: Optional[float] = None       # solo per articoli a prezzo libero e righe fuori carta
    nome: Optional[str] = None           # riga fuori carta
    famiglia: Optional[str] = None       # riga fuori carta: food / beverage / servizio


class NuoveRighe(BaseModel):
    righe: List[Riga]


class ModificaRiga(BaseModel):
    quantita: Optional[int] = None
    uscita: Optional[int] = None
    nota: Optional[str] = None
    varianti: Optional[List[str]] = None


class Pronta(BaseModel):
    pronta: bool = True


class Nascondi(BaseModel):
    conto_id: int
    reparto: Optional[str] = None
    nascosto: bool = True


class Via(BaseModel):
    uscita: int


class CopertoOmaggio(BaseModel):
    omaggio: bool


class Chiudi(BaseModel):
    annulla: bool = False


class Storno(BaseModel):
    motivo: str


# ── catalogo e tavoli ──────────────────────────────────────────────

@router.get("/catalogo/")
def get_catalogo():
    return catalogo_vendita.catalogo()


@router.get("/tavoli/")
def get_tavoli():
    return svc.tavoli()


@router.get("/prenotazioni/")
def get_prenotazioni(data: Optional[str] = None):
    """Prenotazioni del giorno fra cui scegliere chi è al tavolo. Stessi ruoli delle comande
    (già del Planning di Prenotazioni); niente telefono né email."""
    return _errori(svc.prenotazioni, data)


@router.get("/clienti/")
def get_clienti(q: str = "", user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    """Clienti fra cui scegliere chi è al tavolo: nome, ultime quattro cifre del telefono, visite."""
    return _errori(svc.clienti, q, _chi(user))


# ── conti ──────────────────────────────────────────────────────────

@router.get("/conti/")
def get_conti():
    return svc.conti_aperti()


@router.post("/conti/")
def post_conto(body: ApriConto, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.apri_conto, body.tavolo_id, body.coperti, body.nota, _utente(user), body.prenotazione_id,
                   body.ospite.model_dump() if body.ospite else None, _chi(user))


@router.get("/conti/{conto_id}")
def get_conto(conto_id: int):
    return _errori(svc.conto, conto_id)


@router.patch("/conti/{conto_id}")
def patch_conto(conto_id: int, body: AggiornaConto, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.aggiorna_conto, conto_id, body.model_dump(exclude_unset=True), _utente(user), _chi(user))


@router.post("/conti/{conto_id}/coperto")
def post_coperto(conto_id: int, body: CopertoOmaggio, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.coperto_omaggio, conto_id, body.omaggio, _utente(user))


@router.post("/conti/{conto_id}/righe")
def post_righe(conto_id: int, body: NuoveRighe, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    righe = [r.model_dump(exclude_none=True) for r in body.righe]
    return _errori(svc.aggiungi_righe, conto_id, righe, _utente(user))


@router.post("/conti/{conto_id}/invia")
def post_invia(conto_id: int, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.invia, conto_id, _utente(user))


@router.post("/conti/{conto_id}/via")
def post_via(conto_id: int, body: Via, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.vai, conto_id, body.uscita, _utente(user))


@router.post("/conti/{conto_id}/uscite/{uscita}/vai")
def post_uscita_vai(conto_id: int, uscita: int, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.vai, conto_id, uscita, _utente(user))


@router.post("/conti/{conto_id}/uscite/{uscita}/attendi")
def post_uscita_attendi(conto_id: int, uscita: int, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.attendi, conto_id, uscita, _utente(user))


@router.post("/conti/{conto_id}/uscite/{uscita}/sollecita")
def post_uscita_sollecita(conto_id: int, uscita: int, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.sollecita, conto_id, uscita, _utente(user))


@router.post("/conti/{conto_id}/uscite/{uscita}/pronta")
def post_uscita_pronta(conto_id: int, uscita: int, body: Pronta, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.segna_pronta, conto_id, uscita, body.pronta, _utente(user))


@router.post("/conti/{conto_id}/chiudi")
def post_chiudi(conto_id: int, body: Chiudi, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.chiudi_conto, conto_id, _utente(user), body.annulla, _chi(user))


# ── righe ──────────────────────────────────────────────────────────

@router.patch("/righe/{riga_id}")
def patch_riga(riga_id: int, body: ModificaRiga):
    return _errori(svc.modifica_riga, riga_id, body.model_dump(exclude_unset=True))


@router.delete("/righe/{riga_id}")
def delete_riga(riga_id: int):
    return _errori(svc.elimina_riga, riga_id)


@router.post("/righe/{riga_id}/storna")
def post_storno(riga_id: int, body: Storno, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.storna_riga, riga_id, body.motivo, _utente(user))


# ── invii e impostazioni ───────────────────────────────────────────

@router.get("/invii/")
def get_invii(reparto: Optional[str] = None, limite: int = 50):
    return svc.invii(reparto, limite)


@router.post("/invii/{invio_id}/ristampa")
def post_ristampa(invio_id: int, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(svc.ristampa_invio, invio_id)


@router.get("/schermo/")
def get_schermo(reparto: Optional[str] = None, archivio: bool = False):
    """Schermo di cucina (o il suo archivio: i foglietti nascosti). Stessi ruoli del modulo."""
    return _errori(comande_schermo.foglietti, reparto, archivio)


@router.post("/schermo/nascondi")
def post_schermo_nascondi(body: Nascondi, user=Depends(richiede_ruoli(*RUOLI_COMANDE))):
    return _errori(comande_schermo.nascondi, body.conto_id, body.reparto, body.nascosto, _utente(user))


@router.get("/impostazioni/")
def get_impostazioni():
    return svc.impostazioni()


@router.put("/impostazioni/", dependencies=[Depends(solo_admin(cosa="le impostazioni delle comande"))])
def put_impostazioni(body: Dict[str, Any]):
    return _errori(svc.salva_impostazioni, body)
