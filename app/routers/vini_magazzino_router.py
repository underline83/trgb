# @version: v1.6-coerenza-giacenza
# -*- coding: utf-8 -*-
"""
Tre Gobbi — Router Vini Magazzino
File: app/routers/vini_magazzino_router.py

API per il nuovo DB di magazzino vini:
- Lista / ricerca vini
- Dettaglio singolo vino
- Creazione / aggiornamento vino
- Movimenti di cantina (carico/scarico/vendita/rettifica) con utente
- Note operative per vino
- Controllo duplicati in fase di inserimento

⚠️ Questo router lavora SOLO su 'vini_magazzino.sqlite3' tramite
    app.models.vini_magazzino_db
    e NON tocca il vecchio DB 'vini.sqlite3' usato per la carta da Excel.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional, List, Any, Dict, Literal

from fastapi import APIRouter, Body, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field

from app.services.auth_service import get_current_user, is_admin, is_vini_manager
from app.services.wine_pricing import calcola_prezzo_carta, _round_to_half
from app.models import vini_magazzino_db as db


from app.services.permessi import richiede_ruoli

# PERMESSI (2026-09-01, M.G) — cantina e magazzino vini
# Modulo Vini: ruoli invariati rispetto a oggi (decisione Marco 2026-09-01 — sala e sommelier scrivono davvero: carta staff, cantina mobile, vendite, creazione vini). La guardia chiude la porta a chi il modulo non ce l'ha: cucina, contabile, viewer.
# Ruoli da modules.json (`vini`): admin, sala, sommelier (+superadmin implicito).
# Contesto: docs/audit_permessi_2026-09-01.md
router = APIRouter(
    prefix="/vini/magazzino",
    tags=["Vini Magazzino"],
    dependencies=[
        Depends(richiede_ruoli("admin", "sala", "sommelier", "capo_sala", cosa="cantina e magazzino vini")),
    ],
)


# Helper prezzo calice default (sessione 2026-05-12, V-H.G): single source of
# truth nel service vini_widget_settings_service. Importato qui come alias
# per leggibilità.
from app.services.vini_widget_settings_service import (
    calcola_prezzo_calice_default as _prezzo_calice_da_carta,
)


# ---------------------------------------------------------
# SCHEMI Pydantic
# ---------------------------------------------------------
class VinoMagazzinoBase(BaseModel):
    id_excel: Optional[int] = Field(None, description="ID del vino nel DB Excel (se collegato)")

    TIPOLOGIA: str = Field(..., description="Tipologia (lista controllata)")
    NAZIONE: str = Field(..., description="Nazione (lista controllata)")

    REGIONE: Optional[str] = None

    DESCRIZIONE: str = Field(..., description="Descrizione vino")
    DENOMINAZIONE: Optional[str] = None
    ANNATA: Optional[str] = None
    VITIGNI: Optional[str] = None
    GRADO_ALCOLICO: Optional[float] = None
    FORMATO: Optional[str] = Field(
        None,
        description="Formato bottiglia (lista controllata in vini_model.FORMATO_VALIDI: 0.75, MG=1.5L, JE=3L, ecc.)",
    )

    PRODUTTORE: Optional[str] = None
    DISTRIBUTORE: Optional[str] = None
    RAPPRESENTANTE: Optional[str] = None

    PREZZO_CARTA: Optional[float] = None
    EURO_LISTINO: Optional[float] = None
    SCONTO: Optional[float] = None
    NOTE_PREZZO: Optional[str] = None

    PREZZO_CALICE: Optional[float] = None
    PREZZO_CALICE_MANUALE: Optional[int] = 0

    # Flag normalizzati a INTEGER 0/1 (sessione 2026-05-12, V-H.E, mig 124).
    # DISCONTINUATO rimosso: ridondante con STATO_RIORDINO='X' (Non ricomprare).
    CARTA: Optional[int] = Field(
        None,
        description="Flag pubblicazione in carta (0/1)",
    )
    IPRATICO: Optional[int] = Field(
        None,
        description="Flag esportazione iPratico (0/1)",
    )
    BIOLOGICO: Optional[int] = Field(
        0,
        description="Flag vino biologico (0/1)",
    )
    VENDITA_CALICE: Optional[int] = Field(
        0,
        description="Flag vendita al calice (0/1)",
    )
    FORZA_PREZZO: Optional[int] = Field(
        0,
        description="Flag forza prezzo (0=no, 1=prezzo fissato manualmente, ignora markup)",
    )
    BOTTIGLIA_APERTA: Optional[int] = Field(
        0,
        description="Flag bottiglia aperta in mescita (0=no, 1=si). Sessione 58. "
                    "Quando 1, il vino appare nella carta calici anche con QTA_TOTALE=0.",
    )
    ABBINAMENTI: Optional[str] = Field(
        None,
        description="Abbinamenti consigliati (testo libero). Mostrato in carta "
                    "cliente solo per i vini al calice (VENDITA_CALICE=1 o "
                    "BOTTIGLIA_APERTA=1). Sessione 2026-05-04.",
    )

    STATO_VENDITA: Optional[int] = Field(
        None,
        ge=0, le=3,
        description="Comportamento commerciale (INTEGER 0..3 post V-H.F mig 128): "
                    "0=NON_VENDERE (bloccato), 1=CONTROLLARE (verifica), "
                    "2=VENDERE (default), 3=SPINGERE (promuovere)",
    )
    STATO_RIORDINO: Optional[str] = Field(
        None,
        description="Gestione stock: D=Da ordinare, 0=Ordinato, A=Annata esaurita, X=Non ricomprare. ('O' Finito/ordinare rimosso 2026-05-11 — ridondante con D, mig 122 ha migrato i dati storici)",
    )
    STATO_CONSERVAZIONE: Optional[str] = Field(
        None,
        description="Condizione bottiglia: 1=Difficile/urgente, 2=Buona/vendere, 3=Perfetta/non urgente",
    )
    NOTE_STATO: Optional[str] = None

    FRIGORIFERO: Optional[str] = None
    QTA_FRIGO: Optional[int] = 0

    LOCAZIONE_1: Optional[str] = None
    QTA_LOC1: Optional[int] = 0

    LOCAZIONE_2: Optional[str] = None
    QTA_LOC2: Optional[int] = 0

    LOCAZIONE_3: Optional[str] = None
    QTA_LOC3: Optional[int] = 0

    NOTE: Optional[str] = None


class VinoMagazzinoCreate(VinoMagazzinoBase):
    """Schema per creazione: eredita tutto da base."""
    pass


class VinoMagazzinoUpdate(BaseModel):
    """Tutti i campi opzionali per PATCH parziale."""
    id_excel: Optional[int] = None

    TIPOLOGIA: Optional[str] = None
    NAZIONE: Optional[str] = None

    REGIONE: Optional[str] = None

    DESCRIZIONE: Optional[str] = None
    DENOMINAZIONE: Optional[str] = None
    ANNATA: Optional[str] = None
    VITIGNI: Optional[str] = None
    GRADO_ALCOLICO: Optional[float] = None
    FORMATO: Optional[str] = None

    PRODUTTORE: Optional[str] = None
    DISTRIBUTORE: Optional[str] = None
    RAPPRESENTANTE: Optional[str] = None

    PREZZO_CARTA: Optional[float] = None
    PREZZO_CALICE: Optional[float] = None
    PREZZO_CALICE_MANUALE: Optional[int] = None
    EURO_LISTINO: Optional[float] = None
    SCONTO: Optional[float] = None
    NOTE_PREZZO: Optional[str] = None

    # Flag INTEGER 0/1 (sessione 2026-05-12, V-H.E). DISCONTINUATO rimosso.
    CARTA: Optional[int] = None
    IPRATICO: Optional[int] = None
    BIOLOGICO: Optional[int] = None
    VENDITA_CALICE: Optional[int] = None
    FORZA_PREZZO: Optional[int] = None
    BOTTIGLIA_APERTA: Optional[int] = None
    ABBINAMENTI: Optional[str] = None

    STATO_VENDITA: Optional[int] = Field(None, ge=0, le=3)  # 0..3 post V-H.F mig 128
    STATO_RIORDINO: Optional[str] = None
    STATO_CONSERVAZIONE: Optional[str] = None
    NOTE_STATO: Optional[str] = None

    FRIGORIFERO: Optional[str] = None
    QTA_FRIGO: Optional[int] = None

    LOCAZIONE_1: Optional[str] = None
    QTA_LOC1: Optional[int] = None

    LOCAZIONE_2: Optional[str] = None
    QTA_LOC2: Optional[int] = None

    LOCAZIONE_3: Optional[str] = None
    QTA_LOC3: Optional[int] = None

    NOTE: Optional[str] = None


class MovimentoCreate(BaseModel):
    tipo: Literal["CARICO", "SCARICO", "VENDITA", "RETTIFICA"]
    qta: int = Field(..., gt=0)
    locazione: Optional[str] = None
    note: Optional[str] = None
    origine: Optional[str] = "GESTIONALE"
    data_mov: Optional[str] = Field(
        None,
        description="ISO datetime string; se None usa ora corrente del server",
    )
    celle_matrice: Optional[list] = Field(
        None,
        description="Lista di [riga, colonna] da svuotare per vendita/scarico da matrice",
    )
    # M2.4-5 (mig 129): snapshot prezzo per movimento.
    # Se None → autopop sul backend: VENDITA → PREZZO_CARTA, CARICO → EURO_LISTINO.
    # Per SCARICO/RETTIFICA resta NULL salvo override esplicito.
    prezzo_unitario: Optional[float] = Field(
        None, ge=0,
        description="€/unità di questo movimento. Se omesso, autopop per VENDITA (prezzo carta) e CARICO (listino).",
    )
    # VMF.2 (mig 225, 2026-11-02): da chi arriva un CARICO. Con un prezzo
    # esplicito diventa un «pagato» di quel fornitore e può cambiare il costo
    # (regola: ultimo pagato). Senza prezzo il movimento si registra e basta.
    fornitore_id: Optional[int] = Field(None, description="Solo CARICO: fornitore da cui arriva")


class NotaCreate(BaseModel):
    nota: str


# --------- DUPLICATI ------------------------------------------------
class VinoMagazzinoDuplicateCheckRequest(BaseModel):
    DESCRIZIONE: str
    PRODUTTORE: Optional[str] = None
    ANNATA: Optional[str] = None
    FORMATO: Optional[str] = None


class VinoMagazzinoDuplicate(BaseModel):
    id: int
    DESCRIZIONE: str
    PRODUTTORE: Optional[str] = None
    ANNATA: Optional[str] = None
    FORMATO: Optional[str] = None
    NAZIONE: Optional[str] = None
    REGIONE: Optional[str] = None
    QTA_TOTALE: int = 0
    PREZZO_CARTA: Optional[float] = None


class VinoMagazzinoDuplicateCheckResponse(BaseModel):
    duplicates: List[VinoMagazzinoDuplicate]


# ---------------------------------------------------------
# HELPER PER UTENTE CORRENTE
# ---------------------------------------------------------
def _get_username(current_user: Any) -> str:
    """
    Prova a ricavare un nome utente leggibile dal payload JWT o dal dict utente.
    Fallback sicuro se la struttura è diversa da quella prevista.
    """
    if isinstance(current_user, dict):
        return (
            current_user.get("username")
            or current_user.get("sub")
            or "unknown"
        )
    # se fosse un oggetto Pydantic o simile
    for attr in ("username", "sub"):
        if hasattr(current_user, attr):
            val = getattr(current_user, attr)
            if val:
                return str(val)
    return "unknown"


# ---------------------------------------------------------
# INIZIALIZZAZIONE DB (una volta al load del router)
# ---------------------------------------------------------
db.init_magazzino_database()


# ---------------------------------------------------------
# ENDPOINT: LISTA / RICERCA VINI
# ---------------------------------------------------------
@router.get("/", summary="Lista / ricerca vini magazzino")
def list_vini_magazzino(
    id: Optional[int] = Query(None, ge=1, description="Ricerca diretta per ID vino"),
    q: Optional[str] = Query(None, description="Ricerca libera (descrizione/produttore/denominazione)"),
    tipologia: Optional[str] = Query(None),
    nazione: Optional[str] = Query(None),
    produttore: Optional[str] = Query(None),
    solo_in_carta: bool = Query(False),
    min_qta: Optional[int] = Query(None, ge=0),
    current_user: Any = Depends(get_current_user),
):
    rows = db.search_vini(
        vino_id=id,
        text=q,
        tipologia=tipologia,
        nazione=nazione,
        produttore=produttore,
        solo_in_carta=solo_in_carta,
        min_qta=min_qta,
    )
    return [dict(r) for r in rows]


# ---------------------------------------------------------
# ENDPOINT: CHECK DUPLICATI PRIMA DELL'INSERIMENTO
# ---------------------------------------------------------
@router.post(
    "/check-duplicati",
    summary="Controlla possibili duplicati prima di inserire un nuovo vino",
    response_model=VinoMagazzinoDuplicateCheckResponse,
)
def check_duplicati_vino_magazzino(
    payload: VinoMagazzinoDuplicateCheckRequest,
    current_user: Any = Depends(get_current_user),
):
    """
    NON inserisce nulla, restituisce solo una lista sintetica di vini
    che hanno stessa DESCRIZIONE e (se presenti) stesso PRODUTTORE/ANNATA/FORMATO.
    Usata dal frontend 'Nuovo Vino' per avvisare di possibili doppioni.
    """
    rows = db.find_potential_duplicates(
        descrizione=payload.DESCRIZIONE,
        produttore=payload.PRODUTTORE,
        annata=payload.ANNATA,
        formato=payload.FORMATO,
        max_results=20,
    )

    duplicates = [
        VinoMagazzinoDuplicate(
            id=row["id"],
            DESCRIZIONE=row["DESCRIZIONE"],
            PRODUTTORE=row["PRODUTTORE"],
            ANNATA=row["ANNATA"],
            FORMATO=row["FORMATO"],
            NAZIONE=row["NAZIONE"],
            REGIONE=row["REGIONE"],
            QTA_TOTALE=row["QTA_TOTALE"],
            PREZZO_CARTA=row["PREZZO_CARTA"],
        )
        for row in rows
    ]

    return VinoMagazzinoDuplicateCheckResponse(duplicates=duplicates)


# ---------------------------------------------------------
# ENDPOINT: CREAZIONE VINO
# ---------------------------------------------------------
@router.post("/", summary="Crea un nuovo vino in magazzino")
def create_vino_magazzino(
    payload: VinoMagazzinoCreate,
    current_user: Any = Depends(get_current_user),
):
    # Creazione vino = gestione catalogo: admin + sommelier. Sala/viewer: sola lettura.
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_vini_manager(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata ad admin, capo sala e sommelier.",
        )

    data: Dict[str, Any] = payload.dict(exclude_unset=True)

    # Regola semplice: almeno una locazione NON vuota
    if not any(
        [
            data.get("FRIGORIFERO"),
            data.get("LOCAZIONE_1"),
            data.get("LOCAZIONE_2"),
            data.get("LOCAZIONE_3"),
        ]
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deve essere specificata almeno una locazione (FRIGORIFERO o LOCAZIONE_1/2/3).",
        )

    # Auto-calcolo PREZZO_CARTA se EURO_LISTINO presente e PREZZO_CARTA non impostato
    euro = data.get("EURO_LISTINO")
    pc = data.get("PREZZO_CARTA")
    if euro and euro > 0 and not pc:
        data["PREZZO_CARTA"] = calcola_prezzo_carta(euro)

    vino_id = db.create_vino(data)
    row = db.get_vino_by_id(vino_id)
    return dict(row) if row else {"id": vino_id}


# ---------------------------------------------------------
# ENDPOINT: DASHBOARD OPERATIVA
# ---------------------------------------------------------
@router.get("/dashboard", summary="Statistiche aggregate per la dashboard")
def get_dashboard(
    current_user: Any = Depends(get_current_user),
    includi_giacenza_positiva: bool = False,
):
    """
    Restituisce in un'unica chiamata:
    - KPI (totale vini, bottiglie, in carta, con giacenza, senza listino)
    - Monitor riordino: vini in carta esauriti o con copertura sotto soglia
      (RD.1: `alert_carta_senza_giacenza` + `alert_carta_giorni_copertura`)
    - Ultimi 10 movimenti cross-vino
    - Distribuzione bottiglie per tipologia

    `includi_giacenza_positiva` è **deprecato da RD.6**: alimentava il widget
    «Riordini per fornitore», assorbito da `/vini/ordini`. Accettato per
    retrocompatibilità, ignorato. Per "chi ha lavoro in sospeso" usare
    `GET /vini/ordini/fornitori/`.
    """
    return db.get_dashboard_stats(includi_giacenza_positiva=includi_giacenza_positiva)


# ---------------------------------------------------------
# ENDPOINT: BULK UPDATE + DELETE (solo admin)
# ⚠️ Dichiarati PRIMA di /{vino_id} per evitare conflitti path
# ---------------------------------------------------------
@router.patch("/bulk-update", summary="Aggiornamento massivo vini (solo admin)")
def bulk_update(
    payload: Dict[str, Any],
    current_user: Any = Depends(get_current_user),
):
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_admin(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata agli admin.",
        )

    updates = payload.get("updates", [])
    if not updates or not isinstance(updates, list):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campo 'updates' mancante o vuoto.",
        )

    count = db.bulk_update_vini(updates)
    return {"status": "ok", "updated": count}


@router.post("/{vino_id}/duplica", summary="Duplica un vino esistente (copia anagrafica, azzera giacenze)")
def duplicate_vino_endpoint(
    vino_id: int,
    request_body: Optional[dict] = Body(default=None),
    current_user: Any = Depends(get_current_user),
):
    """
    Body opzionale:
    - `annata` (str): se presente, imposta ANNATA del duplicato e applica i
      default "nuova annata" → STATO_RIORDINO='0' (Ordinato), CARTA=0.
      Usato dal widget "Riordini per fornitore" per duplicare un vino con
      un'annata nuova senza aprire il dettaglio.
    - `overrides` (dict): override avanzati di altri campi.

    Senza body (o body vuoto) → comportamento storico: copia esatta
    anagrafica, giacenze a zero.
    """
    # Duplica vino = gestione catalogo: admin + sommelier. Sala/viewer: sola lettura.
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_vini_manager(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata ad admin, capo sala e sommelier.",
        )

    annata = None
    overrides = None
    if isinstance(request_body, dict):
        annata = request_body.get("annata")
        overrides = request_body.get("overrides")

    utente = _get_username(current_user)
    try:
        new_id = db.duplicate_vino(vino_id, annata=annata, overrides=overrides, utente=utente)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Errore duplicazione: {e}")
    row = db.get_vino_by_id(new_id)
    return dict(row) if row else {"id": new_id}


@router.post("/bulk-duplicate", summary="Duplica più vini in una volta (copia anagrafica, azzera giacenze)")
def bulk_duplicate_vini(
    request_body: dict = Body(...),
    current_user: Any = Depends(get_current_user),
):
    """
    Duplica più vini. Body: { "ids": [1, 2, 3] }
    Ogni vino viene duplicato con giacenze a zero.
    """
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_admin(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata agli admin.",
        )
    ids = request_body.get("ids", [])
    if not ids:
        raise HTTPException(status_code=400, detail="Nessun id fornito")

    utente = _get_username(current_user)
    created = []
    errors = []
    for vino_id in ids:
        try:
            new_id = db.duplicate_vino(vino_id, utente=utente)
            created.append({"original_id": vino_id, "new_id": new_id})
        except Exception as e:
            errors.append({"id": vino_id, "error": str(e)})

    return {
        "status": "ok",
        "duplicati": len(created),
        "errori": len(errors),
        "created": created,
        "errors": errors,
        "msg": f"Duplicati {len(created)} vini" + (f", {len(errors)} errori" if errors else ""),
    }


@router.delete("/delete-vino/{vino_id}", summary="Elimina un vino e tutti i dati collegati (admin/sommelier)")
def delete_vino_endpoint(
    vino_id: int,
    current_user: Any = Depends(get_current_user),
):
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_vini_manager(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata ad admin, capo sala e sommelier.",
        )

    deleted = db.delete_vino(vino_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    return {"status": "ok", "deleted_id": vino_id}


# ---------------------------------------------------------
# ENDPOINT: MOVIMENTI GLOBALI (hub vendite)
# ---------------------------------------------------------
@router.get("/movimenti-globali", summary="Lista movimenti globali con filtri e paginazione")
def list_movimenti_globali(
    tipo: Optional[str] = Query(None, description="Filtra per tipo: CARICO, SCARICO, VENDITA, RETTIFICA"),
    text: Optional[str] = Query(None, description="Ricerca per descrizione/produttore vino"),
    data_da: Optional[str] = Query(None, description="Data inizio (YYYY-MM-DD)"),
    data_a: Optional[str] = Query(None, description="Data fine (YYYY-MM-DD)"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    current_user: Any = Depends(get_current_user),
):
    return db.list_movimenti_globali(
        tipo=tipo, text=text, data_da=data_da, data_a=data_a,
        limit=limit, offset=offset,
    )


# Classifica vendite per utente (2026-12-05): chi ha registrato quante bottiglie nel
# periodo. Stessi ruoli della pagina Vendite (guardia del router): la vedono i ragazzi.
@router.get("/vendite-per-utente", summary="Vendite per utente nel periodo (classifica)")
def vendite_per_utente(
    data_da: Optional[str] = Query(None, description="Data inizio (YYYY-MM-DD)"),
    data_a: Optional[str] = Query(None, description="Data fine (YYYY-MM-DD)"),
):
    return db.vendite_per_utente(data_da=data_da, data_a=data_a)


@router.get("/autocomplete", summary="Ricerca vini per autocompletamento")
def autocomplete_vini(
    q: str = Query(..., min_length=1, description="Testo da cercare"),
    limit: int = Query(10, ge=1, le=30),
    solo_disponibili: bool = Query(False, description="Se true, mostra solo vini con giacenza > 0"),
    current_user: Any = Depends(get_current_user),
):
    rows = db.search_vini_autocomplete(q, limit=limit, solo_disponibili=solo_disponibili)
    return [dict(r) for r in rows]


# ---------------------------------------------------------
# ENDPOINT: CALICI DISPONIBILI (sessione 58 — 2026-04-25)
# Lista compatta dei vini con BOTTIGLIA_APERTA=1, per il widget rapido in
# Vendite e in Home Sala/Sommelier (toggle on/off al volo).
# ---------------------------------------------------------
@router.get("/carta-staff/", summary="Vini in carta — vista sommelier (locazione, prezzo calice, status)")
def list_carta_staff(current_user: Any = Depends(get_current_user)):
    """
    Sessione 58 fase 2 (2026-04-25). Lista flat dei vini in carta per la
    pagina staff `/vini/carta-staff`. Include tutti i campi utili al
    sommelier: locazioni con quantita', prezzo bottiglia + calice
    (con fallback PREZZO_CARTA/5 arrotondato a 0.50), flag in_mescita,
    status calcolato.
    """
    conn = db.get_magazzino_connection()
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT id, id_excel, TIPOLOGIA, NAZIONE, REGIONE, PRODUTTORE, DESCRIZIONE,
               DENOMINAZIONE, ANNATA, VITIGNI, GRADO_ALCOLICO, FORMATO,
               PREZZO_CARTA, PREZZO_CALICE, VENDITA_CALICE, BOTTIGLIA_APERTA,
               FRIGORIFERO, QTA_FRIGO,
               LOCAZIONE_1, QTA_LOC1,
               LOCAZIONE_2, QTA_LOC2,
               LOCAZIONE_3, QTA_LOC3,
               QTA_TOTALE, STATO_VENDITA, STATO_RIORDINO
          FROM vini_bottiglie
         WHERE CARTA = 1
           AND TIPOLOGIA IS NOT NULL AND TIPOLOGIA <> 'ERRORE'
        ORDER BY TIPOLOGIA, NAZIONE, REGIONE, PRODUTTORE, DESCRIZIONE
        """
    ).fetchall()
    conn.close()

    out = []
    for r in rows:
        d = dict(r)
        qta_tot = int(d.get("QTA_TOTALE") or 0)
        bottiglia_aperta = bool(d.get("BOTTIGLIA_APERTA") or 0)
        # Prezzo calice effettivo (fallback configurabile da widget_settings,
        # default PREZZO_CARTA / 5 step 0.5)
        prezzo_calice = d.get("PREZZO_CALICE")
        if prezzo_calice is None or prezzo_calice == 0:
            prezzo_calice = _prezzo_calice_da_carta(d.get("PREZZO_CARTA"))
        is_calice = bool(d.get("VENDITA_CALICE") or 0) or bottiglia_aperta
        # Locazioni con qta non zero.
        # vini 3.72 (CartaStaff v2): ogni voce include anche `slot`
        # (frigo|loc1|loc2|loc3), la chiave locazione che il banco di
        # servizio passa a POST /{id}/movimenti per la VENDITA one-tap.
        # Campo additivo: i consumer esistenti che leggono solo nome/qta
        # non cambiano comportamento.
        loc_list = []
        for slot, label, q in [
            ("frigo", d.get("FRIGORIFERO"), d.get("QTA_FRIGO")),
            ("loc1", d.get("LOCAZIONE_1"), d.get("QTA_LOC1")),
            ("loc2", d.get("LOCAZIONE_2"), d.get("QTA_LOC2")),
            ("loc3", d.get("LOCAZIONE_3"), d.get("QTA_LOC3")),
        ]:
            qn = int(q or 0)
            if qn > 0 and label:
                loc_list.append({"nome": label, "qta": qn, "slot": slot})
        # Status semantico
        if qta_tot == 0 and not bottiglia_aperta:
            status = "esaurita"
        elif bottiglia_aperta:
            status = "in_mescita"
        elif qta_tot <= 2:
            status = "scarsa"
        else:
            status = "in_carta"
        out.append({
            "id": d["id"],
            "codice": d.get("id_excel"),
            "tipologia": d.get("TIPOLOGIA"),
            "nazione": d.get("NAZIONE"),
            "regione": d.get("REGIONE"),
            "produttore": d.get("PRODUTTORE"),
            "descrizione": d.get("DESCRIZIONE"),
            "denominazione": d.get("DENOMINAZIONE"),
            "annata": d.get("ANNATA"),
            "vitigni": d.get("VITIGNI"),
            "grado_alcolico": d.get("GRADO_ALCOLICO"),
            "formato": d.get("FORMATO"),
            "prezzo_carta": d.get("PREZZO_CARTA"),
            "prezzo_calice": prezzo_calice if is_calice else None,
            "vendita_calice": bool(d.get("VENDITA_CALICE") or 0),
            "in_mescita": bottiglia_aperta,
            "locazioni": loc_list,
            "qta_totale": qta_tot,
            "stato_vendita": d.get("STATO_VENDITA"),
            "stato_riordino": d.get("STATO_RIORDINO"),
            "status": status,
        })
    return out


@router.get("/calici-disponibili/", summary="Vini con bottiglia aperta in mescita")
def list_calici_disponibili(current_user: Any = Depends(get_current_user)):
    """
    Lista vini con BOTTIGLIA_APERTA=1.

    Sessione 2026-05-11: campo `data_apertura` dalla colonna `DATA_APERTURA`
    (mig 121). Settata automaticamente sia da auto-VENDITA [CALICI] (in
    `register_movimento`) che da toggle manuale dell'endpoint PATCH (in
    `update_vino`). Resa NULL quando BOTTIGLIA_APERTA torna a 0.
    Frontend usa il campo per mostrare alert ⚠ se aperta da >36h.
    """
    conn = db.get_magazzino_connection()
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT id, DESCRIZIONE, ANNATA, TIPOLOGIA, PRODUTTORE, REGIONE,
               PREZZO_CALICE, PREZZO_CARTA, QTA_TOTALE, BOTTIGLIA_APERTA,
               VENDITA_CALICE,
               DATA_APERTURA AS data_apertura
        FROM vini_bottiglie
        WHERE BOTTIGLIA_APERTA = 1
          AND (TIPOLOGIA IS NOT NULL AND TIPOLOGIA <> 'ERRORE')
        ORDER BY TIPOLOGIA, DESCRIZIONE;
        """
    ).fetchall()
    conn.close()

    # Sessione 2026-05-11: fallback PREZZO_CALICE = PREZZO_CARTA / N (step K)
    # quando manca o è 0. Sessione 2026-05-12 (V-H.G): divisore e step
    # configurabili via widget_settings, helper _prezzo_calice_da_carta.
    out = []
    for r in rows:
        d = dict(r)
        if not d.get("PREZZO_CALICE"):
            pc = _prezzo_calice_da_carta(d.get("PREZZO_CARTA"))
            if pc is not None:
                d["PREZZO_CALICE"] = pc
        out.append(d)
    return out


# ---------------------------------------------------------
# ENDPOINT: DETTAGLIO VINO
# ---------------------------------------------------------
@router.get("/{vino_id}", summary="Dettaglio singolo vino")
def get_vino_magazzino(
    vino_id: int,
    current_user: Any = Depends(get_current_user),
):
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    return dict(row)


@router.get("/{vino_id}/stats", summary="Statistiche di vendita per il vino")
def get_vino_stats_endpoint(
    vino_id: int,
    current_user: Any = Depends(get_current_user),
):
    """
    Ritorna vendite_totali, ultima_vendita, ritmo_vendita (dict completo) e
    vendite_per_mese per il singolo vino. Alimenta la sezione "Statistiche"
    in SchedaVino.
    """
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    return db.get_vino_stats(vino_id)


# ---------------------------------------------------------
# ENDPOINT: UPDATE VINO
# ---------------------------------------------------------
@router.patch("/{vino_id}", summary="Aggiorna parzialmente un vino")
def update_vino_magazzino(
    vino_id: int,
    payload: VinoMagazzinoUpdate,
    current_user: Any = Depends(get_current_user),
):
    # Modifica scheda bottiglia = gestione catalogo: admin + sommelier.
    # Sala e viewer hanno sola lettura sul modulo Vini.
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_vini_manager(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata ad admin, capo sala e sommelier.",
        )

    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    data = payload.dict(exclude_unset=True)
    if not data:
        return {"status": "no_changes"}

    # Auto-calcolo PREZZO_CARTA se EURO_LISTINO cambia e PREZZO_CARTA non è nel payload
    if "EURO_LISTINO" in data and "PREZZO_CARTA" not in data:
        euro = data["EURO_LISTINO"]
        if euro and euro > 0:
            data["PREZZO_CARTA"] = calcola_prezzo_carta(euro)

    # Salva valori prima dell'aggiornamento per il log
    qta_prima = int(row["QTA_TOTALE"] or 0)
    qta_fields = {"QTA_FRIGO", "QTA_LOC1", "QTA_LOC2", "QTA_LOC3", "QTA_TOTALE"}
    loc_fields = {"FRIGORIFERO", "LOCAZIONE_1", "LOCAZIONE_2", "LOCAZIONE_3"}
    skip_fields = qta_fields | loc_fields  # loggati separatamente come RETTIFICA

    # Individua campi anagrafica effettivamente cambiati
    campi_modificati = {}
    valori_prima = {}
    for campo, nuovo_val in data.items():
        if campo in skip_fields:
            continue
        vecchio_val = row[campo] if campo in row.keys() else None
        # Normalizza per confronto (None vs "" vs 0)
        v_norm = vecchio_val if vecchio_val not in (None, "") else None
        n_norm = nuovo_val if nuovo_val not in (None, "") else None
        # Confronto numerico se possibile
        try:
            if float(v_norm) == float(n_norm):
                continue
        except (TypeError, ValueError):
            pass
        if str(v_norm) != str(n_norm):
            campi_modificati[campo] = nuovo_val
            valori_prima[campo] = vecchio_val

    utente = _get_username(current_user)
    db.update_vino(vino_id, data, utente=utente, origine="GESTIONALE-EDIT")
    updated = db.get_vino_by_id(vino_id)

    # Log MODIFICA per campi anagrafica
    if campi_modificati:
        try:
            db.registra_modifica(
                vino_id=vino_id,
                utente=utente,
                campi_modificati=campi_modificati,
                valori_prima=valori_prima,
                origine="GESTIONALE-EDIT",
            )
        except Exception:
            pass  # Il salvataggio è già avvenuto; il log fallisce silenziosamente

    # Se sono stati toccati campi QTA_*, registra RETTIFICA automatica.
    # `qta_dopo` è il nuovo QTA_TOTALE (calcolato da `_recalc_qta_totale`
    # dentro `db.update_vino`); può essere 0 — RETTIFICA accetta 0 (vedi
    # `registra_movimento`).
    if qta_fields.intersection(data.keys()):
        qta_dopo = int((updated["QTA_TOTALE"] if updated else 0) or 0)
        if qta_dopo != qta_prima:
            try:
                db.registra_movimento(
                    vino_id=vino_id,
                    tipo="RETTIFICA",
                    qta=qta_dopo,
                    utente=utente,
                    note=f"Aggiornamento diretto giacenze (da {qta_prima} a {qta_dopo} bt)",
                    origine="GESTIONALE-EDIT",
                    # vini 3.71: baseline esplicita. Il DB a questo punto ha GIÀ
                    # la giacenza nuova (update_vino → _recalc_qta_totale), quindi
                    # senza questa il delta interno veniva 0 e l'INSERT del
                    # movimento era saltato in silenzio (bug "giacenza salvata,
                    # nessun movimento" — segnalato da Marco 2026-07-18).
                    qta_precedente=qta_prima,
                )
                # Rilegge dopo la rettifica per avere QTA_TOTALE aggiornata
                updated = db.get_vino_by_id(vino_id)
            except Exception as e:
                # Vini 3.62: prima era `pass` silenzioso → bug Marco
                # 2026-06-07: la rettifica a 0 falliva senza dirlo a nessuno
                # e nessun movimento veniva registrato. Ora almeno logghiamo:
                # il salvataggio della giacenza resta valido (gli importa),
                # ma il warning finisce nel journalctl così il problema è
                # tracciabile.
                import logging
                logging.getLogger("vini.magazzino").warning(
                    "RETTIFICA automatica fallita per vino %s (qta %s→%s): %s",
                    vino_id, qta_prima, qta_dopo, e,
                )

    return dict(updated) if updated else {"id": vino_id}


# ---------------------------------------------------------
# ENDPOINT: TOGGLE MESCITA AL CALICE (operativo — accessibile a sala)
# ---------------------------------------------------------
class CaliciToggleUpdate(BaseModel):
    """Payload del toggle "bottiglia in mescita" — azione OPERATIVA di servizio
    al calice, NON modifica del catalogo. Accetta solo i campi legati al
    servizio al calice; niente prezzi carta, anagrafica o giacenze."""
    BOTTIGLIA_APERTA: int = Field(..., ge=0, le=1)
    VENDITA_CALICE: Optional[int] = Field(None, ge=0, le=1)
    PREZZO_CALICE: Optional[float] = Field(None, ge=0)
    PREZZO_CALICE_MANUALE: Optional[int] = Field(None, ge=0, le=1)
    NOTE: Optional[str] = None


@router.patch(
    "/{vino_id}/bottiglia-aperta",
    summary="Apri/chiudi una bottiglia per il servizio al calice (operativo: admin/sommelier/sala)",
)
def update_bottiglia_aperta(
    vino_id: int,
    payload: CaliciToggleUpdate,
    current_user: Any = Depends(get_current_user),
):
    """
    Endpoint dedicato al toggle "bottiglia in mescita" usato dal widget Calici,
    dalla Carta vini e da Vendite. È un'azione OPERATIVA di servizio (non
    gestione catalogo): perciò è accessibile anche a `sala`, oltre a
    sommelier/admin. La modifica del catalogo/giacenze resta su `PATCH /{id}`
    (gatato `is_vini_manager`). `DATA_APERTURA` è gestita in automatico dal
    layer DB quando `BOTTIGLIA_APERTA` cambia.
    """
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not (is_vini_manager(role) or role == "sala"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata ad admin, capo sala, sommelier e sala.",
        )

    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    data = payload.dict(exclude_unset=True)
    utente = _get_username(current_user)
    era_aperta = int(row["BOTTIGLIA_APERTA"] or 0)
    db.update_vino(vino_id, data, utente=utente, origine="CALICI-TOGGLE")

    # Traccia l'attivazione 0→1 come MODIFICA con marker [CALICI-RESIDUO].
    # Scopo (Marco 2026-06-24): rendere visibile nello storico vendite e nei
    # movimenti del vino il momento in cui una bottiglia entra in mescita,
    # con la possibilità di annullare l'azione (vedi delete_movimento, che
    # chiude la bottiglia se cancelli un MODIFICA [CALICI-RESIDUO]).
    nuovo_flag = int(payload.BOTTIGLIA_APERTA)
    if era_aperta == 0 and nuovo_flag == 1:
        try:
            db.registra_evento(
                vino_id=vino_id,
                utente=utente,
                nota="[CALICI-RESIDUO] Bottiglia aperta per servizio al calice",
                origine="CALICI-RESIDUO",
            )
        except Exception as e:
            import logging
            logging.getLogger("vini.magazzino").warning(
                "Tracking [CALICI-RESIDUO] fallito per vino %s: %s", vino_id, e,
            )

    updated = db.get_vino_by_id(vino_id)
    return dict(updated) if updated else {"id": vino_id}


# ---------------------------------------------------------
# ENDPOINT: RIGENERA TIMER APERTURA (solo admin/superadmin)
# ---------------------------------------------------------
@router.post(
    "/{vino_id}/bottiglia-aperta/rigenera",
    summary="Rigenera il tempo di apertura di una bottiglia in mescita (solo admin/superadmin)",
)
def rigenera_data_apertura(
    vino_id: int,
    current_user: Any = Depends(
        richiede_ruoli("admin", cosa="il timer di apertura delle bottiglie in mescita")
    ),
):
    """
    Riporta `DATA_APERTURA` ad adesso: il contatore "aperta da Xh" riparte da
    zero e la riga torna in zona verde nel widget Calici.

    Serve quando la data registrata non corrisponde alla realta': bottiglia
    rabboccata/sostituita con una nuova dello stesso vino, apertura registrata
    in ritardo, o mescita riattivata su un residuo vecchio. NON e' una vendita
    e non tocca giacenze: scrive solo la data.

    Permesso: admin + superadmin (implicito in `richiede_ruoli("admin")`).
    Sala e sommelier aprono/chiudono la bottiglia ma non riscrivono il timer,
    che e' il dato su cui si basa l'alert di bottiglia vecchia.

    L'azione e' tracciata come MODIFICA `[CALICI-RESET]` nello storico
    movimenti del vino, con l'eta' che aveva la bottiglia prima del reset.
    """
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    if not int(row["BOTTIGLIA_APERTA"] or 0):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La bottiglia non e' in mescita: non c'e' nessun tempo di apertura da rigenerare.",
        )

    # Eta' precedente, solo per la nota di storico (best effort).
    eta_txt = "sconosciuta"
    vecchia = row["DATA_APERTURA"] if "DATA_APERTURA" in row.keys() else None
    if vecchia:
        try:
            delta = datetime.now() - datetime.fromisoformat(str(vecchia))
            ore = delta.total_seconds() / 3600
            eta_txt = f"{ore:.0f}h" if ore < 24 else f"{ore / 24:.1f}g"
        except Exception:
            pass

    utente = _get_username(current_user)
    adesso = datetime.now().isoformat(timespec="seconds")
    db.update_vino(
        vino_id,
        {"DATA_APERTURA": adesso},
        utente=utente,
        origine="CALICI-RESET",
    )

    try:
        db.registra_evento(
            vino_id=vino_id,
            utente=utente,
            nota=f"[CALICI-RESET] Timer apertura rigenerato (era aperta da {eta_txt})",
            origine="CALICI-RESET",
        )
    except Exception as e:
        import logging
        logging.getLogger("vini.magazzino").warning(
            "Tracking [CALICI-RESET] fallito per vino %s: %s", vino_id, e,
        )

    updated = db.get_vino_by_id(vino_id)
    return dict(updated) if updated else {"id": vino_id, "DATA_APERTURA": adesso}


# ---------------------------------------------------------
# ENDPOINT: MOVIMENTI PER VINO
# ---------------------------------------------------------
@router.get("/{vino_id}/movimenti", summary="Lista movimenti per vino")
def list_movimenti(
    vino_id: int,
    limit: int = Query(100, ge=1, le=1000),
    current_user: Any = Depends(get_current_user),
):
    # verifica vino
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    movs = db.list_movimenti_vino(vino_id, limit=limit)
    return [dict(m) for m in movs]


@router.get(
    "/{vino_id}/giacenza-storica",
    summary="Andamento giacenza giorno-per-giorno (replay movimenti)",
)
def get_giacenza_storica(
    vino_id: int,
    days: int = Query(30, ge=1, le=3650, description="Ampiezza finestra in giorni"),
    current_user: Any = Depends(get_current_user),
):
    """
    Ricostruisce la giacenza giornaliera di una bottiglia replay-ando lo storico
    di `vini_magazzino_movimenti` dal primo movimento ad oggi e finestrando agli
    ultimi `days` giorni (default 30).

    Regole replay: CARICO `+= qta`, SCARICO/VENDITA `-= qta`, RETTIFICA `:= qta`
    (assoluto), MODIFICA no-op. I giorni senza movimenti riportano la giacenza
    a fine giornata precedente (forward-fill).

    Restituisce `series` con UN punto per ogni giorno della finestra,
    `qta_attuale` (QTA_TOTALE oggi) e `drift` rispetto alla giacenza finale
    della serie — un drift ≠ 0 indica che la giacenza è stata modificata
    bypassando i movimenti. `parziale=True` quando la finestra inizia prima
    del primo movimento storico (la curva del primo segmento parte da 0).
    """
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    return db.giacenza_storica_vino(vino_id, days=days)


@router.get(
    "/{vino_id}/coerenza-giacenza",
    summary="Controllo coerenza giacenza: matrice (QTA_LOC3 vs celle) e totale vs posti",
)
def coerenza_giacenza(vino_id: int):
    """vini 3.89. `ok=False` + `problemi` quando la scheda conta bottiglie che
    i posti non spiegano (o viceversa). La scheda lo mostra come banner con il
    pulsante "Riallinea". Stesso controllo del checker M.F
    `vini_giacenze_incoerenti` (app/services/alert_engine.py)."""
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    righe = db.verifica_coerenza_giacenze(vino_id)
    if not righe:
        return {"ok": True, "problemi": []}
    return {"ok": False, **righe[0]}


@router.post(
    "/{vino_id}/riallinea-giacenza",
    summary="Riallinea la giacenza ai posti reali (QTA_LOC3 := celle, totale := somma posti)",
)
def riallinea_giacenza(
    vino_id: int,
    current_user: Any = Depends(get_current_user),
):
    """vini 3.89. Via d'uscita per le giacenze incoerenti: la matrice diventa
    la verità per loc3 e il totale la somma dei posti. Se il totale cambia
    viene registrata una RETTIFICA (origine RIALLINEA) nello storico."""
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    try:
        esito = db.riallinea_giacenza_vino(vino_id, utente=_get_username(current_user))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    updated = db.get_vino_by_id(vino_id)
    return {
        "vino": dict(updated) if updated else None,
        "prima": esito["prima"],
        "dopo": esito["dopo"],
    }


@router.post("/{vino_id}/movimenti", summary="Registra un movimento di cantina")
def crea_movimento(
    vino_id: int,
    payload: MovimentoCreate,
    current_user: Any = Depends(get_current_user),
):
    # verifica vino
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    utente = _get_username(current_user)

    try:
        # Converti celle_matrice da [[r,c], ...] a [(r,c), ...]
        celle = None
        if payload.celle_matrice:
            celle = [(int(pair[0]), int(pair[1])) for pair in payload.celle_matrice]
        db.registra_movimento(
            vino_id=vino_id,
            tipo=payload.tipo,
            qta=payload.qta,
            utente=utente,
            locazione=payload.locazione,
            note=payload.note,
            origine=payload.origine,
            data_mov=payload.data_mov,
            celle_matrice=celle,
            prezzo_unitario=payload.prezzo_unitario,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    # VMF.2 — carico da un fornitore con prezzo vero → «pagato» (spec D3)
    costo_vmf = None
    if (payload.tipo or "").upper() == "CARICO" and payload.fornitore_id and payload.prezzo_unitario:
        try:
            from app.services import vini_fornitori_service as vmf
            mov_id = db.ultimo_movimento_id(vino_id, "CARICO")
            costo_vmf = vmf.registra_prezzo(
                vino_id, int(payload.fornitore_id), float(payload.prezzo_unitario),
                tipo="pagato", data=(payload.data_mov or None), fonte="carico",
                movimento_id=mov_id, utente=utente,
            )
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Carico registrato, prezzo no: {e}")

    # ritorna vino aggiornato + ultimi movimenti
    updated = db.get_vino_by_id(vino_id)
    movs = db.list_movimenti_vino(vino_id, limit=50)

    return {
        "vino": dict(updated) if updated else None,
        "movimenti": [dict(m) for m in movs],
        "costo": costo_vmf,
        # VMF.2: id del movimento appena scritto, per legarlo a un ordine
        "movimento_id": db.ultimo_movimento_id(vino_id, (payload.tipo or "").upper()),
    }


@router.delete("/movimenti/{movimento_id}", summary="Elimina un movimento e ricalcola QTA_TOTALE")
def delete_movimento(
    movimento_id: int,
    current_user: Any = Depends(get_current_user),
):
    # Solo admin, sommelier o sala possono eliminare movimenti
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not (is_admin(role) or role in ("sommelier", "capo_sala", "sala")):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operazione riservata ad admin, capo sala, sommelier o sala.",
        )

    # Pre-fetch per capire se sto cancellando un'ATTIVAZIONE CALICI DA RESIDUO
    # (MODIFICA con marker [CALICI-RESIDUO]): in quel caso, oltre a eliminare
    # il movimento, in atomico chiudo la bottiglia (BOTTIGLIA_APERTA=0) — il
    # delete è semanticamente "annulla l'attivazione". Vedi update_bottiglia_aperta.
    is_calici_apertura = False
    target_vino_id: Optional[int] = None
    try:
        _conn = db.get_magazzino_connection()
        _mov = _conn.cursor().execute(
            "SELECT vino_id, tipo, note FROM vini_magazzino_movimenti WHERE id = ?",
            (movimento_id,),
        ).fetchone()
        _conn.close()
        if _mov:
            target_vino_id = _mov["vino_id"]
            is_calici_apertura = (
                _mov["tipo"] == "MODIFICA"
                and "[CALICI-RESIDUO]" in (_mov["note"] or "")
            )
    except Exception:
        pass  # Se il pre-fetch fallisce procedo col delete senza rollback

    db.delete_movimento(movimento_id)

    if is_calici_apertura and target_vino_id is not None:
        utente = _get_username(current_user)
        # db.update_vino setta DATA_APERTURA=NULL automaticamente quando
        # BOTTIGLIA_APERTA va a 0 (vedi vini_magazzino_db.py:930-933).
        db.update_vino(
            target_vino_id,
            {"BOTTIGLIA_APERTA": 0},
            utente=utente,
            origine="CALICI-RESIDUO-UNDO",
        )

    return {"status": "ok"}


class MovimentoDataUpdate(BaseModel):
    data_mov: str = Field(..., description="Nuova data/ora ISO 'YYYY-MM-DDTHH:MM[:SS]'")


@router.patch("/movimenti/{movimento_id}/data", summary="Modifica data/ora di un movimento (admin-only)")
def update_movimento_data_endpoint(
    movimento_id: int,
    payload: MovimentoDataUpdate,
    current_user: Any = Depends(get_current_user),
):
    """
    Aggiorna solo `data_mov` di un movimento esistente. NON tocca QTA né
    locazioni (puro relabeling temporale per correzioni "registrato in ritardo").
    Admin-only (decisione Marco 2026-05-19: data è dato storico delicato).
    """
    role = (
        current_user.get("role") if isinstance(current_user, dict)
        else getattr(current_user, "role", None)
    )
    if not is_admin(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Modifica data movimento riservata agli admin.",
        )
    try:
        ok = db.update_movimento_data(movimento_id, payload.data_mov)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not ok:
        raise HTTPException(status_code=404, detail="Movimento non trovato")
    return {"status": "ok", "movimento_id": movimento_id, "data_mov": payload.data_mov}


# ---------------------------------------------------------
# ENDPOINT: ORDINI PENDING  (Widget Riordini — Fase 3, sessione 2026-04-20)
# Design: docs/modulo_vini_riordini.md §4
# Un solo ordine aperto per vino (UNIQUE su vino_id lato DB).
# ---------------------------------------------------------
class OrdinePendingCreate(BaseModel):
    qta: int = Field(..., ge=1, description="Bottiglie ordinate (> 0)")
    note: Optional[str] = Field(None, description="Note opzionali sull'ordine")


@router.get("/ordini-pending/", summary="Lista ordini pending (un record per vino con ordine aperto)")
def list_ordini_pending_endpoint(
    current_user: Any = Depends(get_current_user),
):
    return db.list_ordini_pending()


@router.post("/{vino_id}/ordine-pending", summary="Crea o aggiorna l'ordine pending per un vino (upsert)")
def upsert_ordine_pending_endpoint(
    vino_id: int,
    payload: OrdinePendingCreate,
    current_user: Any = Depends(get_current_user),
):
    utente = _get_username(current_user)
    try:
        rec = db.upsert_ordine_pending(
            vino_id=vino_id,
            qta=payload.qta,
            utente=utente,
            note=payload.note,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return {"status": "ok", "ordine": rec}


@router.delete("/{vino_id}/ordine-pending", summary="Cancella l'ordine pending di un vino")
def delete_ordine_pending_endpoint(
    vino_id: int,
    current_user: Any = Depends(get_current_user),
):
    existed = db.delete_ordine_pending(vino_id)
    if not existed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nessun ordine pending da cancellare per questo vino.",
        )
    return {"status": "ok"}


# ---------------------------------------------------------
# ENDPOINT: ARRIVO ORDINE (Fase 5, sessione 2026-04-20)
# Design: docs/modulo_vini_riordini.md §5
# Transazione atomica: cancella pending + crea CARICO nel movimenti.
# ---------------------------------------------------------
class ConfermaArrivoPayload(BaseModel):
    qta_ricevuta: int = Field(..., ge=1, description="Bottiglie effettivamente arrivate (> 0)")
    note: Optional[str] = Field(None, description="Note opzionali da allegare al movimento CARICO")


@router.post(
    "/{vino_id}/ordine-pending/conferma-arrivo",
    summary="Conferma arrivo merce: chiude il pending e registra CARICO in atomica",
)
def conferma_arrivo_ordine_pending_endpoint(
    vino_id: int,
    payload: ConfermaArrivoPayload,
    current_user: Any = Depends(get_current_user),
):
    utente = _get_username(current_user)
    try:
        result = db.conferma_arrivo_ordine_pending(
            vino_id=vino_id,
            qta_ricevuta=payload.qta_ricevuta,
            utente=utente,
            note=payload.note,
        )
    except ValueError as e:
        msg = str(e)
        low = msg.lower()
        if "non trovato" in low or "nessun ordine pending" in low:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)
    return {"status": "ok", **result}


# ---------------------------------------------------------
# ENDPOINT: STORICO PREZZI (Fase 6, sessione 2026-04-20)
# ---------------------------------------------------------
_PREZZI_CAMPI_VALIDI = ("EURO_LISTINO", "PREZZO_CARTA", "PREZZO_CALICE", "SCONTO")


@router.get(
    "/{vino_id}/prezzi-storico/",
    summary="Storico cambi prezzo di un vino (ordinato dal piu' recente)",
)
def list_prezzi_storico_endpoint(
    vino_id: int,
    campo: Optional[str] = None,
    limit: int = 200,
    current_user: Any = Depends(get_current_user),
):
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")
    if campo and campo not in _PREZZI_CAMPI_VALIDI:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"campo non valido. Ammessi: {', '.join(_PREZZI_CAMPI_VALIDI)}",
        )
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="limit deve essere tra 1 e 1000",
        )
    try:
        rows = db.list_prezzi_storico(vino_id=vino_id, campo=campo, limit=limit)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return {"vino_id": vino_id, "count": len(rows), "items": rows}


# ---------------------------------------------------------
# ENDPOINT: NOTE
# ---------------------------------------------------------
@router.get("/{vino_id}/note", summary="Lista note per vino")
def list_note(
    vino_id: int,
    current_user: Any = Depends(get_current_user),
):
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    note = db.list_note_vino(vino_id)
    return [dict(n) for n in note]


@router.post("/{vino_id}/note", summary="Aggiungi nota per vino")
def aggiungi_nota(
    vino_id: int,
    payload: NotaCreate,
    current_user: Any = Depends(get_current_user),
):
    if not payload.nota.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La nota non può essere vuota")

    autore = _get_username(current_user)

    db.aggiungi_nota_vino(
        vino_id=vino_id,
        nota=payload.nota,
        autore=autore,
    )

    note = db.list_note_vino(vino_id)
    return [dict(n) for n in note]


@router.delete("/{vino_id}/note/{nota_id}", summary="Elimina una nota")
def elimina_nota(
    vino_id: int,
    nota_id: int,
    current_user: Any = Depends(get_current_user),
):
    # Verifica che il vino esista
    row = db.get_vino_by_id(vino_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vino non trovato")

    db.delete_nota(nota_id)

    note = db.list_note_vino(vino_id)
    return [dict(n) for n in note]