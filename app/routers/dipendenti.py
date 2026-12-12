# ============================================================
# FILE: app/routers/dipendenti.py
# Router Dipendenti & Turni — COMPLETO con CRUD calendario
# ============================================================

# @version: v1.1-dipendenti-router
# -*- coding: utf-8 -*-
"""
Router Dipendenti & Turni — TRGB Gestionale

Funzionalità v1:
- Anagrafica dipendenti (CRUD, soft delete)
- Tipi di turno (lista + CRUD base)
- Calendario turni (lista per periodo + inserimento / modifica / cancellazione)

Autenticazione:
- Tutti gli endpoint richiedono utente loggato (JWT),
  come per gli altri moduli del gestionale.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Body
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, EmailStr, Field

from app.models.dipendenti_db import get_dipendenti_conn, init_dipendenti_db
from app.services.auth_service import get_current_user
from app.services.permessi import ha_ruoli, verifica_ruoli
from app.utils.locale_data import locale_data_path

# R6.5 — path tenant-aware per cross-DB query verso foodcost.db
# (cg_uscite, scadenze stipendio). Modulo: dipendenti.
_FOODCOST_DB = str(locale_data_path("foodcost.db"))


router = APIRouter(prefix="/dipendenti", tags=["Dipendenti"])

# Inizializza DB alla prima importazione del router
init_dipendenti_db()


# ============================================================
# PERMESSI (2026-09-01) — Modulo: dipendenti
# ============================================================
# PRIMA di questo blocco ogni endpoint aveva solo Depends(get_current_user),
# cioe' "qualsiasi ruolo autenticato": un sommelier che apriva
# /dipendenti/buste-paga leggeva i cedolini di tutti, e GET /dipendenti/
# restituiva IBAN e codice fiscale a chiunque avesse un token valido.
#
# La matrice vive in modules.json (sotto-moduli del modulo `dipendenti`):
#   anagrafica / buste-paga / scadenze / costi / impostazioni -> superadmin+admin
#   turni                                                     -> anche sala,
#                                                                sommelier, chef,
#                                                                contabile
# Quel file pero' e' letto SOLO dal frontend (useModuleAccess): nasconde la voce
# di menu, non chiude l'endpoint. Le guardie qui sotto sono la controparte
# server-side, senza la quale basta conoscere l'URL.

RUOLI_SCRITTURA_TURNI = ("admin", "superadmin")
# ^ chi puo' assegnare / modificare / cancellare turni e tipi turno.
#   La LETTURA del foglio resta aperta a tutti i ruoli che vedono il modulo:
#   il personale deve poter guardare i turni della squadra.
#   Se domani il responsabile di sala deve compilare il foglio, si aggiunge
#   "sala" qui e in RUOLI_SCRITTURA_TURNI di turni_router.py: sono gli unici
#   due punti da toccare.

# Campi dell'anagrafica che non escono MAI verso un ruolo non-admin.
# GET /dipendenti/ non si puo' chiudere del tutto perche' serve anche alle viste
# turni (per i nomi), quindi ai non-admin si restituisce la versione ridotta.
CAMPI_ANAGRAFICA_RISERVATI = (
    "iban", "codice_fiscale", "telefono", "email",
    "indirizzo_via", "indirizzo_cap", "indirizzo_citta",
    "indirizzo_provincia", "indirizzo_paese",
    "note", "codice_comunicazione", "is_amministratore",
)


def _require_admin(user, cosa: str = "questa sezione") -> None:
    """403 se l'utente non e' admin/superadmin.

    Va su tutto cio' che tocca dati personali o retributivi: anagrafica,
    buste paga, cedolini PDF, documenti, scadenze, costi, impostazioni.
    Delega a M.G (app/services/permessi.py): la logica del 403 sta in un
    posto solo, questo resta come nome parlante dentro il router.
    """
    verifica_ruoli(user, "admin", cosa=cosa)


def _require_turni_write(user) -> None:
    """403 se l'utente non puo' scrivere sui turni. Vedi RUOLI_SCRITTURA_TURNI."""
    verifica_ruoli(user, *RUOLI_SCRITTURA_TURNI, cosa="la modifica dei turni")


def _spoglia_anagrafica(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Toglie i campi riservati dalle righe anagrafica (per i ruoli non-admin)."""
    return [
        {k: v for k, v in r.items() if k not in CAMPI_ANAGRAFICA_RISERVATI}
        for r in rows
    ]


# ============================================================
# SETTINGS HELPER (mig 118, 2026-05-11)
# ============================================================
def _get_setting_int(key: str, default: int) -> int:
    """Legge un setting intero da `dipendenti_settings`. Ritorna `default` se
    la key non esiste o il valore non è parsabile. Resiliente: errori → default."""
    try:
        conn = get_dipendenti_conn()
        row = conn.execute(
            "SELECT value FROM dipendenti_settings WHERE key = ?", (key,)
        ).fetchone()
        if row is None:
            return default
        return int(row[0])
    except Exception:
        return default


def _giorno_paga_default(conn) -> int:
    """Giorno di paga da scrivere su un dipendente NUOVO (2026-11-16, mig 235).

    Nei DB esistenti la colonna `dipendenti.giorno_paga` ha DEFAULT 27 (default
    storico sbagliato; SQLite non lo cambia senza ricreare la tabella). Ogni
    INSERT che ometteva il campo prendeva 27, e il default di Impostazioni
    (`giorno_pagamento_stipendi_default`, 15) non scattava piu': cosi' Nicoli,
    Spuri e Verderio sono nati col 27 e i loro stipendi scadevano il 27.
    Regola: OGNI INSERT in `dipendenti` passa questo valore esplicitamente.
    Legge con la connessione del chiamante (niente seconda connessione durante
    una scrittura)."""
    try:
        row = conn.execute(
            "SELECT value FROM dipendenti_settings WHERE key = ?",
            ("giorno_pagamento_stipendi_default",),
        ).fetchone()
        if row is not None:
            return int(row[0])
    except Exception:
        pass
    return 15


@router.get("/settings/", response_class=JSONResponse)
def get_dipendenti_settings(current_user: dict = Depends(get_current_user)):
    """Ritorna tutti i settings dipendenti come dict {key: value}.
    Esempio: {'giorno_pagamento_stipendi_default': '15'}.
    Default disponibili sono creati dalla mig 118."""
    _require_admin(current_user, "le impostazioni del modulo")
    conn = get_dipendenti_conn()
    # Assicura che la tabella esista (idempotente, no-op se già fatto da mig 118)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS dipendenti_settings (
            key TEXT PRIMARY KEY, value TEXT NOT NULL,
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    rows = conn.execute("SELECT key, value FROM dipendenti_settings").fetchall()
    return {r[0]: r[1] for r in rows}


@router.put("/settings/{key}", response_class=JSONResponse)
def put_dipendenti_setting(
    key: str,
    payload: dict = Body(...),
    current_user: dict = Depends(get_current_user),
):
    """Aggiorna (o crea) un singolo setting. Body: {value: <stringa>}.
    Il valore viene serializzato come stringa; cast a int/etc. è responsabilità del caller."""
    _require_admin(current_user, "le impostazioni del modulo")
    if "value" not in payload:
        raise HTTPException(400, "Campo 'value' mancante nel body")
    value = str(payload["value"])
    conn = get_dipendenti_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS dipendenti_settings (
            key TEXT PRIMARY KEY, value TEXT NOT NULL,
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.execute("""
        INSERT INTO dipendenti_settings (key, value, updated_at)
        VALUES (?, ?, datetime('now'))
        ON CONFLICT(key) DO UPDATE SET
            value = excluded.value,
            updated_at = excluded.updated_at
    """, (key, value))
    conn.commit()
    return {"ok": True, "key": key, "value": value}


# ============================================================
# MODELLI Pydantic — Dipendenti
# ============================================================
class DipendenteBase(BaseModel):
    # Sessione 40: codice reso opzionale sui modelli Create/Update.
    # Al create, se vuoto, il backend genera un progressivo DIPNNN automaticamente.
    codice: Optional[str] = Field(None, description="Codice univoco interno, es. DIP001. Se vuoto al create lo genera il backend.")
    nome: str
    cognome: str
    ruolo: str
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    indirizzo_via: Optional[str] = None
    indirizzo_cap: Optional[str] = None
    indirizzo_citta: Optional[str] = None
    indirizzo_provincia: Optional[str] = None
    indirizzo_paese: Optional[str] = None
    iban: Optional[str] = None
    nickname: Optional[str] = None     # Sessione 40: nickname usato nelle stampe turno
    note: Optional[str] = None
    attivo: bool = True
    # Turni v2
    reparto_id: Optional[int] = None
    colore: Optional[str] = None       # HEX, es. "#2E7BE8"
    a_chiamata: bool = False           # True = pagato a ore, senza contratto fisso
    # G.3 Fase E (mig 134, 2026-05-16): flag amministratore per il CE.
    # True → categoria CE 'AMMINISTRATORI' (compenso non subordinato).
    # False (default) → 'STAFF' (operai/dipendenti subordinati con TFR/ratei).
    is_amministratore: bool = False
    # Intermittenti (mig 156, 2026-07-30). `intermittente` è il contratto
    # intermittente ex art. 15 D.Lgs 81/2015 e fa scattare la comunicazione
    # preventiva delle chiamate; `a_chiamata` qui sopra è un'altra cosa
    # (extra del turismo pagato a ore) e non comporta nessun obbligo.
    codice_fiscale: Optional[str] = None
    intermittente: bool = False
    codice_comunicazione: Optional[str] = None   # codice UNILAV del rapporto
    # Reparti IN PIÙ rispetto a `reparto_id` (mig 162). None = non toccare.
    reparti_extra: Optional[List[int]] = None
    # Dimissione (mig 267, 2026-12-11): da questa data l'utente collegato vede solo le
    # proprie buste paga per N mesi (app/services/accesso_dimessi.py). Vale solo se
    # attivo = False; None = non toccare (v. _data_dimissione_da_salvare).
    data_dimissione: Optional[str] = None


def _paese_da_salvare(payload, existing):
    """indirizzo_paese nel PUT (bug del 16/10, chiuso il 2026-11-06): se il client non
    manda il campo, si tiene quello salvato invece di scriverlo NULL. Mandarlo vuoto
    lo cancella davvero."""
    inviati = getattr(payload, "model_fields_set", None) or getattr(payload, "__fields_set__", set())
    if "indirizzo_paese" not in inviati:
        return existing["indirizzo_paese"]
    return payload.indirizzo_paese.strip() if payload.indirizzo_paese else None


def _data_dimissione_da_salvare(payload, era_attivo: bool, salvata: Optional[str]) -> Optional[str]:
    """Data di dimissione da scrivere (mig 267, regola in accesso_dimessi.py).

    - resta/torna attivo            → NULL (riassunto: l'utente torna com'era)
    - il client manda una data      → quella (anche per chi era già disattivato:
                                      è il modo di riaprirgli le buste paga)
    - passa da attivo a non attivo  → oggi
    - era già non attivo, nessuna data inviata → resta com'è (NULL = «spento»:
      la regola dell'11/12/2026 non è retroattiva)
    """
    if payload.attivo:
        return None
    if payload.data_dimissione and payload.data_dimissione.strip():
        return _validate_date_str(payload.data_dimissione.strip())
    if era_attivo:
        return date.today().isoformat()
    return salvata


# ── Reparti aggiuntivi (mig 162) ────────────────────────────────────────────
# `reparto_id` resta il reparto PRINCIPALE; `dipendenti_reparti` tiene quelli in
# più, per chi lavora in due posti (es. Marco: cucina di ruolo, sala quando serve).
# Non ci si mette dentro il principale: due posti che dicono la stessa cosa
# divergono, e qui il prezzo sarebbe una persona che sparisce dal suo foglio.

def _reparti_extra(dipendente_id: int) -> List[int]:
    conn = get_dipendenti_conn()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dipendenti_reparti (
                dipendente_id INTEGER NOT NULL, reparto_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                PRIMARY KEY (dipendente_id, reparto_id)
            )
        """)
        return [r[0] for r in conn.execute(
            "SELECT reparto_id FROM dipendenti_reparti WHERE dipendente_id = ? ORDER BY reparto_id",
            (dipendente_id,),
        )]
    finally:
        conn.close()


def _mappa_reparti_extra() -> Dict[int, List[int]]:
    """Tutti gli abbinamenti in una query sola, per la lista."""
    conn = get_dipendenti_conn()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dipendenti_reparti (
                dipendente_id INTEGER NOT NULL, reparto_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                PRIMARY KEY (dipendente_id, reparto_id)
            )
        """)
        out: Dict[int, List[int]] = {}
        for dip_id, rep_id in conn.execute(
            "SELECT dipendente_id, reparto_id FROM dipendenti_reparti ORDER BY reparto_id"
        ):
            out.setdefault(dip_id, []).append(rep_id)
        return out
    finally:
        conn.close()


def _salva_reparti_extra(dipendente_id: int, reparti: Optional[List[int]], principale) -> None:
    """`None` = campo non inviato, si lascia com'è. Lista = sostituisce tutto."""
    if reparti is None:
        return
    puliti = {int(r) for r in reparti if r and int(r) != (principale or 0)}
    conn = get_dipendenti_conn()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dipendenti_reparti (
                dipendente_id INTEGER NOT NULL, reparto_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                PRIMARY KEY (dipendente_id, reparto_id)
            )
        """)
        conn.execute("DELETE FROM dipendenti_reparti WHERE dipendente_id = ?", (dipendente_id,))
        for rep in sorted(puliti):
            conn.execute(
                "INSERT OR IGNORE INTO dipendenti_reparti (dipendente_id, reparto_id) VALUES (?, ?)",
                (dipendente_id, rep),
            )
        conn.commit()
    finally:
        conn.close()


class DipendenteCreate(DipendenteBase):
    pass


class DipendenteUpdate(DipendenteBase):
    pass


def _genera_codice_dipendente(cur) -> str:
    """
    Genera il prossimo codice progressivo nella forma DIPNNN (es. DIP001, DIP012, DIP142).

    Sessione 40 — richiesta Marco: inserendo un nuovo dipendente non ha senso costringerlo
    a inventare un codice; il sistema lo assegna da solo prendendo il massimo DIP esistente
    (attivi + disattivi, per evitare collisioni quando si riattiva qualcuno) + 1.

    Se non esiste ancora alcun codice DIP, si parte da DIP001.
    Se qualcuno ha gia' usato formati custom (es. "MARIO") vengono semplicemente ignorati.
    """
    cur.execute("SELECT codice FROM dipendenti WHERE codice LIKE 'DIP%';")
    max_n = 0
    for row in cur.fetchall():
        codice = (row["codice"] if hasattr(row, "keys") else row[0]) or ""
        # estrae la parte numerica dopo "DIP"
        match = re.match(r"^DIP(\d+)$", codice.strip(), re.IGNORECASE)
        if match:
            try:
                n = int(match.group(1))
                if n > max_n:
                    max_n = n
            except ValueError:
                pass
    return f"DIP{max_n + 1:03d}"


# ============================================================
# MODELLI Pydantic — Tipi di turno
# ============================================================
class TurnoTipoBase(BaseModel):
    codice: str
    nome: str
    ruolo: str
    colore_bg: str
    colore_testo: str
    ora_inizio: str  # "HH:MM"
    ora_fine: str    # "HH:MM"
    ordine: int = 0
    attivo: bool = True
    # Turni v2
    categoria: Optional[str] = "LAVORO"     # LAVORO / RIPOSO / ASSENZA
    servizio: Optional[str] = None          # PRANZO / CENA / None=tutto-giorno
    ore_lavoro: Optional[float] = None      # se None si calcola da ora_inizio/fine
    icona: Optional[str] = None             # emoji breve


class TurnoTipoCreate(TurnoTipoBase):
    pass


class TurnoTipoUpdate(TurnoTipoBase):
    pass


# ============================================================
# MODELLI Pydantic — Calendario turni
# ============================================================
class TurnoCalendarioCreate(BaseModel):
    dipendente_id: int
    turno_tipo_id: int
    data: str  # "YYYY-MM-DD"
    ora_inizio: Optional[str] = None
    ora_fine: Optional[str] = None
    stato: str = "CONFERMATO"
    note: Optional[str] = None


class TurnoCalendarioUpdate(BaseModel):
    turno_tipo_id: Optional[int] = None
    data: Optional[str] = None
    ora_inizio: Optional[str] = None
    ora_fine: Optional[str] = None
    stato: Optional[str] = None
    note: Optional[str] = None


# ============================================================
# UTILS
# ============================================================
def _validate_date_str(d: str) -> str:
    try:
        date.fromisoformat(d)
    except Exception:
        raise HTTPException(status_code=400, detail=f"Data non valida: {d}")
    return d


# ============================================================
# ENDPOINT: Anagrafica dipendenti
# ============================================================
@router.get("/", response_class=JSONResponse)
def list_dipendenti(
    include_inactive: bool = Query(False, description="Se true include anche i disattivati"),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Elenco dipendenti.

    Aperto a tutti i ruoli autenticati perche' le viste turni hanno bisogno dei
    nomi, ma i non-admin ricevono la versione RIDOTTA: niente IBAN, codice
    fiscale, telefono, email, indirizzo, note (vedi CAMPI_ANAGRAFICA_RISERVATI).
    `include_inactive` resta riservato agli admin: l'elenco degli ex dipendenti
    non serve a chi guarda i turni.
    """
    solo_admin = ha_ruoli(current_user, "admin")
    if include_inactive and not solo_admin:
        include_inactive = False

    conn = get_dipendenti_conn()
    cur = conn.cursor()

    if include_inactive:
        cur.execute(
            """
            SELECT id, codice, nome, cognome, ruolo,
                   telefono, email,
                   indirizzo_via, indirizzo_cap, indirizzo_citta,
                   indirizzo_provincia, indirizzo_paese,
                   iban, nickname,
                   note, attivo, data_dimissione,
                   reparto_id, colore, a_chiamata,
                   COALESCE(is_amministratore, 0) AS is_amministratore,
                   codice_fiscale,
                   COALESCE(intermittente, 0) AS intermittente,
                   codice_comunicazione,
                   created_at, updated_at
            FROM dipendenti
            ORDER BY cognome, nome;
            """
        )
    else:
        cur.execute(
            """
            SELECT id, codice, nome, cognome, ruolo,
                   telefono, email,
                   indirizzo_via, indirizzo_cap, indirizzo_citta,
                   indirizzo_provincia, indirizzo_paese,
                   iban, nickname,
                   note, attivo, data_dimissione,
                   reparto_id, colore, a_chiamata,
                   COALESCE(is_amministratore, 0) AS is_amministratore,
                   codice_fiscale,
                   COALESCE(intermittente, 0) AS intermittente,
                   codice_comunicazione,
                   created_at, updated_at
            FROM dipendenti
            WHERE attivo = 1
            ORDER BY cognome, nome;
            """
        )

    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    extra = _mappa_reparti_extra()
    for r in rows:
        r["attivo"] = bool(r["attivo"])
        r["a_chiamata"] = bool(r.get("a_chiamata") or 0)
        r["intermittente"] = bool(r.get("intermittente") or 0)
        r["reparti_extra"] = extra.get(r["id"], [])
        r["is_amministratore"] = bool(r.get("is_amministratore") or 0)

    if not solo_admin:
        rows = _spoglia_anagrafica(rows)

    return JSONResponse(content=rows)


@router.post("/", response_class=JSONResponse)
def create_dipendente(
    payload: DipendenteCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    _require_admin(current_user, "l'anagrafica dipendenti")
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    # Sessione 40: auto-ID. Se il frontend non passa un codice (o passa stringa vuota),
    # il backend lo genera come progressivo DIPNNN.
    codice_da_usare = (payload.codice or "").strip()
    if not codice_da_usare:
        codice_da_usare = _genera_codice_dipendente(cur)

    # 2026-11-16: giorno di paga esplicito dal default di Impostazioni,
    # altrimenti la colonna mette il suo DEFAULT 27 (v. _giorno_paga_default).
    giorno_paga_nuovo = _giorno_paga_default(conn)

    try:
        cur.execute(
            """
            INSERT INTO dipendenti
              (codice, nome, cognome, ruolo,
               telefono, email,
               indirizzo_via, indirizzo_cap, indirizzo_citta,
               indirizzo_provincia, indirizzo_paese,
               iban, nickname,
               note, attivo,
               reparto_id, colore, a_chiamata,
               is_amministratore,
               codice_fiscale, intermittente, codice_comunicazione,
               giorno_paga)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                codice_da_usare,
                payload.nome.strip(),
                payload.cognome.strip(),
                payload.ruolo.strip(),
                payload.telefono.strip() if payload.telefono else None,
                payload.email if payload.email else None,
                payload.indirizzo_via.strip() if payload.indirizzo_via else None,
                payload.indirizzo_cap.strip() if payload.indirizzo_cap else None,
                payload.indirizzo_citta.strip() if payload.indirizzo_citta else None,
                payload.indirizzo_provincia.strip() if payload.indirizzo_provincia else None,
                payload.indirizzo_paese.strip() if payload.indirizzo_paese else None,
                payload.iban.strip() if payload.iban else None,
                payload.nickname.strip() if payload.nickname else None,
                payload.note.strip() if payload.note else None,
                1 if payload.attivo else 0,
                payload.reparto_id,
                # Inattivo = colore liberato (come nel DELETE), cosi' si puo' riassegnare.
                (payload.colore.strip() if payload.colore else None) if payload.attivo else None,
                1 if payload.a_chiamata else 0,
                1 if payload.is_amministratore else 0,
                payload.codice_fiscale.strip().upper() if payload.codice_fiscale else None,
                1 if payload.intermittente else 0,
                payload.codice_comunicazione.strip() if payload.codice_comunicazione else None,
                giorno_paga_nuovo,
            ),
        )
        new_id = cur.lastrowid
        conn.commit()
        _salva_reparti_extra(new_id, payload.reparti_extra, payload.reparto_id)
    except Exception as e:
        conn.rollback()
        if "UNIQUE constraint failed: dipendenti.codice" in str(e):
            raise HTTPException(
                status_code=400,
                detail="Codice dipendente già esistente.",
            )
        raise HTTPException(status_code=500, detail=f"Errore inserimento dipendente: {e}")
    finally:
        cur.execute(
            """
            SELECT id, codice, nome, cognome, ruolo,
                   telefono, email,
                   indirizzo_via, indirizzo_cap, indirizzo_citta,
                   indirizzo_provincia, indirizzo_paese,
                   iban, nickname,
                   note, attivo, data_dimissione,
                   reparto_id, colore, a_chiamata,
                   COALESCE(is_amministratore, 0) AS is_amministratore,
                   codice_fiscale,
                   COALESCE(intermittente, 0) AS intermittente,
                   codice_comunicazione,
                   created_at, updated_at
            FROM dipendenti
            WHERE id = ?;
            """,
            (new_id,),
        )
        row = cur.fetchone()
        conn.close()

    data = dict(row)
    data["attivo"] = bool(data["attivo"])
    data["a_chiamata"] = bool(data.get("a_chiamata") or 0)
    data["intermittente"] = bool(data.get("intermittente") or 0)
    data["reparti_extra"] = _reparti_extra(data["id"])
    data["is_amministratore"] = bool(data.get("is_amministratore") or 0)
    return JSONResponse(content=data)


@router.put("/{dipendente_id}", response_class=JSONResponse)
def update_dipendente(
    dipendente_id: int,
    payload: DipendenteUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    _require_admin(current_user, "l'anagrafica dipendenti")
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, codice, indirizzo_paese, attivo, data_dimissione FROM dipendenti WHERE id = ?;",
        (dipendente_id,),
    )
    existing = cur.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Dipendente non trovato.")

    # Sessione 40: se il frontend manda codice vuoto (es. utente ha svuotato il campo),
    # teniamo il codice esistente. Non rigeneriamo automaticamente su update: cambiarlo
    # da solo sarebbe sorprendente, e il vincolo UNIQUE ci protegge dalle collisioni.
    codice_da_usare = (payload.codice or "").strip() or existing["codice"]

    try:
        cur.execute(
            """
            UPDATE dipendenti
            SET codice = ?,
                nome = ?,
                cognome = ?,
                ruolo = ?,
                telefono = ?,
                email = ?,
                indirizzo_via = ?,
                indirizzo_cap = ?,
                indirizzo_citta = ?,
                indirizzo_provincia = ?,
                indirizzo_paese = ?,
                iban = ?,
                nickname = ?,
                note = ?,
                attivo = ?,
                data_dimissione = ?,
                reparto_id = ?,
                colore = ?,
                a_chiamata = ?,
                is_amministratore = ?,
                codice_fiscale = COALESCE(?, codice_fiscale),
                intermittente = ?,
                codice_comunicazione = COALESCE(?, codice_comunicazione)
            WHERE id = ?;
            """,
            (
                codice_da_usare,
                payload.nome.strip(),
                payload.cognome.strip(),
                payload.ruolo.strip(),
                payload.telefono.strip() if payload.telefono else None,
                payload.email if payload.email else None,
                payload.indirizzo_via.strip() if payload.indirizzo_via else None,
                payload.indirizzo_cap.strip() if payload.indirizzo_cap else None,
                payload.indirizzo_citta.strip() if payload.indirizzo_citta else None,
                payload.indirizzo_provincia.strip() if payload.indirizzo_provincia else None,
                _paese_da_salvare(payload, existing),
                payload.iban.strip() if payload.iban else None,
                payload.nickname.strip() if payload.nickname else None,
                payload.note.strip() if payload.note else None,
                1 if payload.attivo else 0,
                _data_dimissione_da_salvare(payload, bool(existing["attivo"]), existing["data_dimissione"]),
                payload.reparto_id,
                # Inattivo = colore liberato (come nel DELETE), cosi' si puo' riassegnare.
                (payload.colore.strip() if payload.colore else None) if payload.attivo else None,
                1 if payload.a_chiamata else 0,
                1 if payload.is_amministratore else 0,
                payload.codice_fiscale.strip().upper() if payload.codice_fiscale else None,
                1 if payload.intermittente else 0,
                payload.codice_comunicazione.strip() if payload.codice_comunicazione else None,
                dipendente_id,
            ),
        )
        conn.commit()
        _salva_reparti_extra(dipendente_id, payload.reparti_extra, payload.reparto_id)
    except Exception as e:
        conn.rollback()
        if "UNIQUE constraint failed: dipendenti.codice" in str(e):
            raise HTTPException(
                status_code=400,
                detail="Codice dipendente già esistente.",
            )
        raise HTTPException(status_code=500, detail=f"Errore aggiornamento dipendente: {e}")
    finally:
        cur.execute(
            """
            SELECT id, codice, nome, cognome, ruolo,
                   telefono, email,
                   indirizzo_via, indirizzo_cap, indirizzo_citta,
                   indirizzo_provincia, indirizzo_paese,
                   iban, nickname,
                   note, attivo, data_dimissione,
                   reparto_id, colore, a_chiamata,
                   COALESCE(is_amministratore, 0) AS is_amministratore,
                   codice_fiscale,
                   COALESCE(intermittente, 0) AS intermittente,
                   codice_comunicazione,
                   created_at, updated_at
            FROM dipendenti
            WHERE id = ?;
            """,
            (dipendente_id,),
        )
        row = cur.fetchone()
        conn.close()

    data = dict(row)
    data["attivo"] = bool(data["attivo"])
    data["a_chiamata"] = bool(data.get("a_chiamata") or 0)
    data["intermittente"] = bool(data.get("intermittente") or 0)
    data["reparti_extra"] = _reparti_extra(data["id"])
    data["is_amministratore"] = bool(data.get("is_amministratore") or 0)
    return JSONResponse(content=data)


@router.delete("/{dipendente_id}", response_class=JSONResponse)
def soft_delete_dipendente(
    dipendente_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Soft delete: imposta attivo = 0, non cancella i turni storici.
    Scrive la data di dimissione (oggi) se il dipendente era attivo (mig 267).

    Sessione 40 — libera anche il colore:
    quando un dipendente e' disattivato, il suo colore torna a NULL (grigio di default
    sul foglio settimana). Cosi' il colore liberato puo' essere riassegnato a un nuovo
    dipendente senza lasciare un ex-collaboratore inattivo che occupa il posto.
    """
    _require_admin(current_user, "l'anagrafica dipendenti")
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM dipendenti WHERE id = ?;", (dipendente_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Dipendente non trovato.")

    # Dimissione (mig 267): chi viene disattivato ORA prende la data di oggi (da lì
    # partono i mesi di sola lettura delle buste paga). Chi era già spento resta com'è.
    cur.execute(
        """
        UPDATE dipendenti
           SET data_dimissione = CASE WHEN attivo = 1 THEN date('now','localtime')
                                      ELSE data_dimissione END,
               attivo = 0, colore = NULL
         WHERE id = ?;
        """,
        (dipendente_id,),
    )
    conn.commit()
    conn.close()

    return JSONResponse(content={"status": "ok", "message": "Dipendente disattivato."})


# ============================================================
# ENDPOINT: Tipi di turno
# ============================================================
@router.get("/turni/tipi", response_class=JSONResponse)
def list_turni_tipi(
    include_inactive: bool = Query(False, description="Se true include anche i tipi disattivati"),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    if include_inactive:
        cur.execute(
            """
            SELECT id, codice, nome, ruolo, colore_bg, colore_testo,
                   ora_inizio, ora_fine, ordine, attivo,
                   categoria, servizio, ore_lavoro, icona,
                   created_at, updated_at
            FROM turni_tipi
            ORDER BY ordine, nome;
            """
        )
    else:
        cur.execute(
            """
            SELECT id, codice, nome, ruolo, colore_bg, colore_testo,
                   ora_inizio, ora_fine, ordine, attivo,
                   categoria, servizio, ore_lavoro, icona,
                   created_at, updated_at
            FROM turni_tipi
            WHERE attivo = 1
            ORDER BY ordine, nome;
            """
        )

    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    for r in rows:
        r["attivo"] = bool(r["attivo"])
        r["a_chiamata"] = bool(r.get("a_chiamata") or 0)

    return JSONResponse(content=rows)


@router.post("/turni/tipi", response_class=JSONResponse)
def create_turno_tipo(
    payload: TurnoTipoCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    _require_turni_write(current_user)
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            INSERT INTO turni_tipi (
              codice, nome, ruolo, colore_bg, colore_testo,
              ora_inizio, ora_fine, ordine, attivo,
              categoria, servizio, ore_lavoro, icona
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.codice.strip(),
                payload.nome.strip(),
                payload.ruolo.strip(),
                payload.colore_bg.strip(),
                payload.colore_testo.strip(),
                payload.ora_inizio.strip(),
                payload.ora_fine.strip(),
                payload.ordine,
                1 if payload.attivo else 0,
                (payload.categoria or "LAVORO").strip(),
                payload.servizio.strip() if payload.servizio else None,
                payload.ore_lavoro,
                payload.icona.strip() if payload.icona else None,
            ),
        )
        new_id = cur.lastrowid
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "UNIQUE constraint failed: turni_tipi.codice" in str(e):
            raise HTTPException(
                status_code=400,
                detail="Codice tipo turno già esistente.",
            )
        raise HTTPException(status_code=500, detail=f"Errore inserimento tipo turno: {e}")
    finally:
        cur.execute(
            """
            SELECT id, codice, nome, ruolo, colore_bg, colore_testo,
                   ora_inizio, ora_fine, ordine, attivo,
                   categoria, servizio, ore_lavoro, icona,
                   created_at, updated_at
            FROM turni_tipi
            WHERE id = ?;
            """,
            (new_id,),
        )
        row = cur.fetchone()
        conn.close()

    data = dict(row)
    data["attivo"] = bool(data["attivo"])
    data["a_chiamata"] = bool(data.get("a_chiamata") or 0)
    data["is_amministratore"] = bool(data.get("is_amministratore") or 0)
    return JSONResponse(content=data)


@router.put("/turni/tipi/{turno_tipo_id}", response_class=JSONResponse)
def update_turno_tipo(
    turno_tipo_id: int,
    payload: TurnoTipoUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    _require_turni_write(current_user)
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM turni_tipi WHERE id = ?;", (turno_tipo_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Tipo turno non trovato.")

    try:
        cur.execute(
            """
            UPDATE turni_tipi
            SET codice = ?,
                nome = ?,
                ruolo = ?,
                colore_bg = ?,
                colore_testo = ?,
                ora_inizio = ?,
                ora_fine = ?,
                ordine = ?,
                attivo = ?,
                categoria = ?,
                servizio = ?,
                ore_lavoro = ?,
                icona = ?
            WHERE id = ?;
            """,
            (
                payload.codice.strip(),
                payload.nome.strip(),
                payload.ruolo.strip(),
                payload.colore_bg.strip(),
                payload.colore_testo.strip(),
                payload.ora_inizio.strip(),
                payload.ora_fine.strip(),
                payload.ordine,
                1 if payload.attivo else 0,
                (payload.categoria or "LAVORO").strip(),
                payload.servizio.strip() if payload.servizio else None,
                payload.ore_lavoro,
                payload.icona.strip() if payload.icona else None,
                turno_tipo_id,
            ),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "UNIQUE constraint failed: turni_tipi.codice" in str(e):
            raise HTTPException(
                status_code=400,
                detail="Codice tipo turno già esistente.",
            )
        raise HTTPException(status_code=500, detail=f"Errore aggiornamento tipo turno: {e}")
    finally:
        cur.execute(
            """
            SELECT id, codice, nome, ruolo, colore_bg, colore_testo,
                   ora_inizio, ora_fine, ordine, attivo,
                   categoria, servizio, ore_lavoro, icona,
                   created_at, updated_at
            FROM turni_tipi
            WHERE id = ?;
            """,
            (turno_tipo_id,),
        )
        row = cur.fetchone()
        conn.close()

    data = dict(row)
    data["attivo"] = bool(data["attivo"])
    data["a_chiamata"] = bool(data.get("a_chiamata") or 0)
    data["is_amministratore"] = bool(data.get("is_amministratore") or 0)
    return JSONResponse(content=data)


@router.delete("/turni/tipi/{turno_tipo_id}", response_class=JSONResponse)
def delete_turno_tipo(
    turno_tipo_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Soft delete: imposta attivo = 0 per il tipo di turno.
    """
    _require_turni_write(current_user)
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM turni_tipi WHERE id = ?;", (turno_tipo_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Tipo turno non trovato.")

    cur.execute(
        "UPDATE turni_tipi SET attivo = 0 WHERE id = ?;",
        (turno_tipo_id,),
    )
    conn.commit()
    conn.close()

    return JSONResponse(content={"status": "ok", "message": "Tipo turno disattivato."})


# ============================================================
# ENDPOINT: Calendario turni — LISTA
# ============================================================
@router.get("/turni/calendario", response_class=JSONResponse)
def list_turni_calendario(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    dipendente_id: Optional[int] = None,
    ruolo: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Restituisce i turni nel periodo richiesto (settimana/mese),
    con join su dipendenti e tipi di turno.
    """
    if not from_date or not to_date:
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        sunday = monday + timedelta(days=6)
        from_date = monday.isoformat()
        to_date = sunday.isoformat()

    from_date = _validate_date_str(from_date)
    to_date = _validate_date_str(to_date)

    params: List[Any] = [from_date, to_date]
    filters = ["tc.data BETWEEN ? AND ?"]

    if dipendente_id is not None:
        filters.append("tc.dipendente_id = ?")
        params.append(dipendente_id)

    if ruolo:
        filters.append("tt.ruolo = ?")
        params.append(ruolo.strip())

    where_clause = " AND ".join(filters)

    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute(
        f"""
        SELECT
          tc.id,
          tc.data,
          COALESCE(tc.ora_inizio, tt.ora_inizio) AS ora_inizio,
          COALESCE(tc.ora_fine, tt.ora_fine)     AS ora_fine,
          tc.stato,
          tc.note,
          d.id   AS dipendente_id,
          d.nome AS dipendente_nome,
          d.cognome AS dipendente_cognome,
          d.nickname AS dipendente_nickname,
          d.ruolo AS dipendente_ruolo,
          tt.id  AS turno_tipo_id,
          tt.nome AS turno_nome,
          tt.ruolo AS turno_ruolo,
          tt.colore_bg,
          tt.colore_testo
        FROM turni_calendario tc
        JOIN dipendenti d ON d.id = tc.dipendente_id
        JOIN turni_tipi tt ON tt.id = tc.turno_tipo_id
        WHERE {where_clause}
        ORDER BY tc.data, d.cognome, d.nome, tt.ordine;
        """,
        params,
    )

    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    return JSONResponse(content=rows)


# ============================================================
# ENDPOINT: Calendario turni — CREA / MODIFICA / CANCELLA
# ============================================================
@router.post("/turni/calendario", response_class=JSONResponse)
def create_turno_calendario(
    payload: TurnoCalendarioCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Crea un nuovo turno per un dipendente in una data.
    Se ora_inizio/ora_fine non sono specificate, usa quelle del tipo di turno.
    """
    _require_turni_write(current_user)
    data_str = _validate_date_str(payload.data)

    conn = get_dipendenti_conn()
    cur = conn.cursor()

    # Controllo dipendente
    cur.execute("SELECT id, attivo FROM dipendenti WHERE id = ?;", (payload.dipendente_id,))
    dip_row = cur.fetchone()
    if not dip_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Dipendente non trovato.")
    if not bool(dip_row["attivo"]):
        conn.close()
        raise HTTPException(status_code=400, detail="Dipendente non attivo.")

    # Controllo tipo turno
    cur.execute(
        "SELECT id, ora_inizio, ora_fine, attivo FROM turni_tipi WHERE id = ?;",
        (payload.turno_tipo_id,),
    )
    tt = cur.fetchone()
    if not tt:
        conn.close()
        raise HTTPException(status_code=404, detail="Tipo turno non trovato.")
    if not bool(tt["attivo"]):
        conn.close()
        raise HTTPException(status_code=400, detail="Tipo turno non attivo.")

    ora_inizio = payload.ora_inizio.strip() if payload.ora_inizio else tt["ora_inizio"]
    ora_fine = payload.ora_fine.strip() if payload.ora_fine else tt["ora_fine"]
    stato = payload.stato.strip() if payload.stato else "CONFERMATO"
    note = payload.note.strip() if payload.note else None

    try:
        cur.execute(
            """
            INSERT INTO turni_calendario (
              dipendente_id, turno_tipo_id, data,
              ora_inizio, ora_fine, stato, note
            ) VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (
                payload.dipendente_id,
                payload.turno_tipo_id,
                data_str,
                ora_inizio,
                ora_fine,
                stato,
                note,
            ),
        )
        new_id = cur.lastrowid
        conn.commit()
    except Exception as e:
        conn.rollback()
        conn.close()
        raise HTTPException(status_code=500, detail=f"Errore inserimento turno: {e}")

    # Ricarico record con le join, stesso formato della lista
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
          tc.id,
          tc.data,
          COALESCE(tc.ora_inizio, tt.ora_inizio) AS ora_inizio,
          COALESCE(tc.ora_fine, tt.ora_fine)     AS ora_fine,
          tc.stato,
          tc.note,
          d.id   AS dipendente_id,
          d.nome AS dipendente_nome,
          d.cognome AS dipendente_cognome,
          d.nickname AS dipendente_nickname,
          d.ruolo AS dipendente_ruolo,
          tt.id  AS turno_tipo_id,
          tt.nome AS turno_nome,
          tt.ruolo AS turno_ruolo,
          tt.colore_bg,
          tt.colore_testo
        FROM turni_calendario tc
        JOIN dipendenti d ON d.id = tc.dipendente_id
        JOIN turni_tipi tt ON tt.id = tc.turno_tipo_id
        WHERE tc.id = ?;
        """,
        (new_id,),
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=500, detail="Turno creato ma non trovato in lettura.")

    return JSONResponse(content=dict(row))


@router.put("/turni/calendario/{turno_id}", response_class=JSONResponse)
def update_turno_calendario(
    turno_id: int,
    payload: TurnoCalendarioUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Aggiorna un turno esistente (data, tipo, orari, stato, note).
    """
    _require_turni_write(current_user)
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM turni_calendario WHERE id = ?;", (turno_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Turno non trovato.")

    updates: List[str] = []
    params: List[Any] = []

    if payload.turno_tipo_id is not None:
        # Validazione tipo turno
        cur.execute(
            "SELECT id, attivo FROM turni_tipi WHERE id = ?;",
            (payload.turno_tipo_id,),
        )
        tt = cur.fetchone()
        if not tt:
            conn.close()
            raise HTTPException(status_code=404, detail="Tipo turno non trovato.")
        if not bool(tt["attivo"]):
            conn.close()
            raise HTTPException(status_code=400, detail="Tipo turno non attivo.")
        updates.append("turno_tipo_id = ?")
        params.append(payload.turno_tipo_id)

    if payload.data is not None:
        data_str = _validate_date_str(payload.data)
        updates.append("data = ?")
        params.append(data_str)

    if payload.ora_inizio is not None:
        updates.append("ora_inizio = ?")
        params.append(payload.ora_inizio.strip())

    if payload.ora_fine is not None:
        updates.append("ora_fine = ?")
        params.append(payload.ora_fine.strip())

    if payload.stato is not None:
        updates.append("stato = ?")
        params.append(payload.stato.strip())

    if payload.note is not None:
        updates.append("note = ?")
        params.append(payload.note.strip() if payload.note else None)

    if not updates:
        # Niente da aggiornare → restituisco il record corrente
        cur.execute(
            """
            SELECT
              tc.id,
              tc.data,
              COALESCE(tc.ora_inizio, tt.ora_inizio) AS ora_inizio,
              COALESCE(tc.ora_fine, tt.ora_fine)     AS ora_fine,
              tc.stato,
              tc.note,
              d.id   AS dipendente_id,
              d.nome AS dipendente_nome,
              d.cognome AS dipendente_cognome,
              d.nickname AS dipendente_nickname,
              d.ruolo AS dipendente_ruolo,
              tt.id  AS turno_tipo_id,
              tt.nome AS turno_nome,
              tt.ruolo AS turno_ruolo,
              tt.colore_bg,
              tt.colore_testo
            FROM turni_calendario tc
            JOIN dipendenti d ON d.id = tc.dipendente_id
            JOIN turni_tipi tt ON tt.id = tc.turno_tipo_id
            WHERE tc.id = ?;
            """,
            (turno_id,),
        )
        row = cur.fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Turno non trovato.")
        return JSONResponse(content=dict(row))

    sql = f"UPDATE turni_calendario SET {', '.join(updates)} WHERE id = ?;"
    params.append(turno_id)

    try:
        cur.execute(sql, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        conn.close()
        raise HTTPException(status_code=500, detail=f"Errore aggiornamento turno: {e}")

    # Ricarico record aggiornato con join
    cur.execute(
        """
        SELECT
          tc.id,
          tc.data,
          COALESCE(tc.ora_inizio, tt.ora_inizio) AS ora_inizio,
          COALESCE(tc.ora_fine, tt.ora_fine)     AS ora_fine,
          tc.stato,
          tc.note,
          d.id   AS dipendente_id,
          d.nome AS dipendente_nome,
          d.cognome AS dipendente_cognome,
          d.nickname AS dipendente_nickname,
          d.ruolo AS dipendente_ruolo,
          tt.id  AS turno_tipo_id,
          tt.nome AS turno_nome,
          tt.ruolo AS turno_ruolo,
          tt.colore_bg,
          tt.colore_testo
        FROM turni_calendario tc
        JOIN dipendenti d ON d.id = tc.dipendente_id
        JOIN turni_tipi tt ON tt.id = tc.turno_tipo_id
        WHERE tc.id = ?;
        """,
        (turno_id,),
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Turno non trovato dopo aggiornamento.")

    return JSONResponse(content=dict(row))


@router.delete("/turni/calendario/{turno_id}", response_class=JSONResponse)
def delete_turno_calendario(
    turno_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Cancellazione hard del turno (non tocca l'anagrafica).
    """
    _require_turni_write(current_user)
    conn = get_dipendenti_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM turni_calendario WHERE id = ?;", (turno_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Turno non trovato.")

    try:
        cur.execute("DELETE FROM turni_calendario WHERE id = ?;", (turno_id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        conn.close()
        raise HTTPException(status_code=500, detail=f"Errore cancellazione turno: {e}")

    conn.close()
    return JSONResponse(content={"status": "ok", "message": "Turno cancellato."})


# ============================================================
# SCADENZE DOCUMENTI — HACCP, corsi, visite, permessi
# ============================================================

TIPI_SCADENZA = [
    "HACCP", "SICUREZZA_GENERALE", "SICUREZZA_SPECIFICA",
    "ANTINCENDIO", "PRIMO_SOCCORSO", "VISITA_MEDICA",
    "PERMESSO_SOGGIORNO", "ALTRO",
]

TIPI_SCADENZA_LABELS = {
    "HACCP": "HACCP",
    "SICUREZZA_GENERALE": "Sicurezza generale",
    "SICUREZZA_SPECIFICA": "Sicurezza specifica",
    "ANTINCENDIO": "Antincendio",
    "PRIMO_SOCCORSO": "Primo soccorso",
    "VISITA_MEDICA": "Visita medica",
    "PERMESSO_SOGGIORNO": "Permesso di soggiorno",
    "ALTRO": "Altro",
}

ALERT_DEFAULTS = {
    "HACCP": 30,
    "SICUREZZA_GENERALE": 60,
    "SICUREZZA_SPECIFICA": 60,
    "ANTINCENDIO": 60,
    "PRIMO_SOCCORSO": 60,
    "VISITA_MEDICA": 30,
    "PERMESSO_SOGGIORNO": 90,
    "ALTRO": 30,
}


@router.get("/scadenze")
def lista_scadenze(
    dipendente_id: Optional[int] = None,
    tipo: Optional[str] = None,
    stato: Optional[str] = None,
    current_user=Depends(get_current_user),
):
    """Lista scadenze documenti con stato calcolato dinamicamente."""
    _require_admin(current_user, "le scadenze documenti")
    conn = get_dipendenti_conn()
    query = """
        SELECT s.*, d.nome, d.cognome, d.ruolo
        FROM dipendenti_scadenze s
        JOIN dipendenti d ON d.id = s.dipendente_id
        WHERE d.attivo = 1
    """
    params = []
    if dipendente_id:
        query += " AND s.dipendente_id = ?"
        params.append(dipendente_id)
    if tipo:
        query += " AND s.tipo = ?"
        params.append(tipo)
    query += " ORDER BY s.data_scadenza ASC"

    rows = conn.execute(query, params).fetchall()
    oggi = date.today().isoformat()

    result = []
    for r in rows:
        row = dict(r)
        # Calcola stato dinamico
        alert_gg = row.get("alert_giorni") or 30
        scad = row["data_scadenza"]
        if scad < oggi:
            row["stato_calc"] = "SCADUTO"
        else:
            try:
                d_scad = date.fromisoformat(scad)
                d_alert = (d_scad - timedelta(days=alert_gg)).isoformat()
                row["stato_calc"] = "IN_SCADENZA" if oggi >= d_alert else "VALIDO"
            except ValueError:
                row["stato_calc"] = "VALIDO"
        row["tipo_label"] = TIPI_SCADENZA_LABELS.get(row["tipo"], row["tipo"])
        if stato and row["stato_calc"] != stato:
            continue
        result.append(row)

    # Riepilogo
    n_scaduti = sum(1 for r in result if r["stato_calc"] == "SCADUTO")
    n_in_scadenza = sum(1 for r in result if r["stato_calc"] == "IN_SCADENZA")
    n_validi = sum(1 for r in result if r["stato_calc"] == "VALIDO")

    conn.close()
    return {
        "scadenze": result,
        "riepilogo": {
            "totale": len(result),
            "scaduti": n_scaduti,
            "in_scadenza": n_in_scadenza,
            "validi": n_validi,
        },
        "tipi": TIPI_SCADENZA,
        "tipi_labels": TIPI_SCADENZA_LABELS,
    }


@router.post("/scadenze")
def crea_scadenza(
    payload: dict,
    current_user=Depends(get_current_user),
):
    """Crea una nuova scadenza documento."""
    _require_admin(current_user, "le scadenze documenti")
    required = ["dipendente_id", "tipo", "data_scadenza"]
    for f in required:
        if not payload.get(f):
            raise HTTPException(400, f"Campo obbligatorio mancante: {f}")

    tipo = payload["tipo"]
    if tipo not in TIPI_SCADENZA:
        raise HTTPException(400, f"Tipo scadenza non valido: {tipo}")

    alert_gg = payload.get("alert_giorni") or ALERT_DEFAULTS.get(tipo, 30)

    conn = get_dipendenti_conn()
    try:
        conn.execute("""
            INSERT INTO dipendenti_scadenze
            (dipendente_id, tipo, descrizione, data_rilascio, data_scadenza,
             ente_rilascio, alert_giorni, note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            payload["dipendente_id"], tipo,
            payload.get("descrizione"), payload.get("data_rilascio"),
            payload["data_scadenza"], payload.get("ente_rilascio"),
            alert_gg, payload.get("note"),
        ])
        conn.commit()
        scadenza_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    finally:
        conn.close()

    return {"ok": True, "id": scadenza_id}


@router.put("/scadenze/{scadenza_id}")
def modifica_scadenza(
    scadenza_id: int,
    payload: dict,
    current_user=Depends(get_current_user),
):
    """Modifica una scadenza documento."""
    _require_admin(current_user, "le scadenze documenti")
    conn = get_dipendenti_conn()
    existing = conn.execute("SELECT id FROM dipendenti_scadenze WHERE id = ?", [scadenza_id]).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(404, "Scadenza non trovata")

    allowed = ["tipo", "descrizione", "data_rilascio", "data_scadenza",
               "ente_rilascio", "alert_giorni", "note"]
    sets = []
    vals = []
    for k in allowed:
        if k in payload:
            sets.append(f"{k} = ?")
            vals.append(payload[k])

    if sets:
        vals.append(scadenza_id)
        conn.execute(f"UPDATE dipendenti_scadenze SET {', '.join(sets)} WHERE id = ?", vals)
        conn.commit()

    conn.close()
    return {"ok": True}


@router.delete("/scadenze/{scadenza_id}")
def elimina_scadenza(
    scadenza_id: int,
    current_user=Depends(get_current_user),
):
    """Elimina una scadenza documento."""
    _require_admin(current_user, "le scadenze documenti")
    conn = get_dipendenti_conn()
    conn.execute("DELETE FROM dipendenti_scadenze WHERE id = ?", [scadenza_id])
    conn.commit()
    conn.close()
    return {"ok": True}


# ============================================================
# BUSTE PAGA — Import PDF cedolini, lista, generazione scadenze
# ============================================================

MESI_IT = [
    "", "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
    "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre",
]


@router.get("/buste-paga")
def lista_buste_paga(
    dipendente_id: Optional[int] = None,
    anno: Optional[int] = None,
    mese: Optional[str] = None,
    current_user=Depends(get_current_user),
):
    """
    Lista cedolini importati.

    Filtri:
    - `dipendente_id`: un singolo dipendente
    - `anno`: anno numerico (es. 2026)
    - `mese`: "YYYY-MM" (es. "2026-04") OPPURE numero 1-12 (richiede anche `anno`)
    """
    _require_admin(current_user, "le buste paga")
    conn = get_dipendenti_conn()
    query = """
        SELECT bp.*, d.nome, d.cognome, d.ruolo, d.giorno_paga, d.telefono
        FROM buste_paga bp
        JOIN dipendenti d ON d.id = bp.dipendente_id
        WHERE 1=1
    """
    params = []
    if dipendente_id:
        query += " AND bp.dipendente_id = ?"
        params.append(dipendente_id)

    # Filtro mese: accetta "YYYY-MM" (formato ISO del FE dashboard) o numero
    mese_num = None
    if mese:
        s = str(mese).strip()
        if "-" in s and len(s) >= 7:
            try:
                y, m = s.split("-")[:2]
                # Se arriva mese YYYY-MM, anno e mese li prendo da qui (ignoro eventuale anno separato)
                anno = int(y)
                mese_num = int(m)
            except Exception:
                raise HTTPException(400, f"Formato mese non valido: {mese} (atteso YYYY-MM o 1-12)")
        else:
            try:
                mese_num = int(s)
            except Exception:
                raise HTTPException(400, f"Formato mese non valido: {mese} (atteso YYYY-MM o 1-12)")
            if mese_num < 1 or mese_num > 12:
                raise HTTPException(400, "mese numerico deve essere tra 1 e 12")

    if anno:
        query += " AND bp.anno = ?"
        params.append(anno)
    if mese_num is not None:
        query += " AND bp.mese = ?"
        params.append(mese_num)
    query += " ORDER BY bp.anno DESC, bp.mese DESC, d.cognome ASC"

    rows = conn.execute(query, params).fetchall()
    result = []
    for r in rows:
        row = dict(r)
        row["mese_label"] = MESI_IT[row["mese"]] if 1 <= row["mese"] <= 12 else str(row["mese"])
        result.append(row)

    # Riepilogo per anno
    totale_netto = sum(r["netto"] or 0 for r in result)
    totale_lordo = sum(r["lordo"] or 0 for r in result)

    conn.close()
    return {
        "buste_paga": result,
        "riepilogo": {
            "totale": len(result),
            "totale_netto": totale_netto,
            "totale_lordo": totale_lordo,
        },
    }


@router.post("/buste-paga")
def crea_busta_paga(
    payload: dict,
    current_user=Depends(get_current_user),
):
    """
    Crea (o aggiorna) una busta paga manualmente.
    Genera anche la scadenza nello scadenzario CG se richiesto.
    Body: { dipendente_id, mese, anno, netto, lordo?, contributi_inps?, irpef?,
            addizionali?, tfr_maturato?, ore_lavorate?, ore_straordinario?,
            note?, genera_scadenza?: bool }
    """
    _require_admin(current_user, "le buste paga")
    required = ["dipendente_id", "mese", "anno", "netto"]
    for f in required:
        if payload.get(f) is None:
            raise HTTPException(400, f"Campo obbligatorio mancante: {f}")

    conn = get_dipendenti_conn()
    try:
        # Check se esiste già
        existing = conn.execute(
            "SELECT id FROM buste_paga WHERE dipendente_id = ? AND mese = ? AND anno = ?",
            [payload["dipendente_id"], payload["mese"], payload["anno"]]
        ).fetchone()

        if existing:
            # Update
            conn.execute("""
                UPDATE buste_paga
                SET netto = ?, lordo = ?, contributi_inps = ?, irpef = ?,
                    addizionali = ?, tfr_maturato = ?, ore_lavorate = ?,
                    ore_straordinario = ?, note = ?
                WHERE id = ?
            """, [
                payload["netto"], payload.get("lordo"),
                payload.get("contributi_inps"), payload.get("irpef"),
                payload.get("addizionali"), payload.get("tfr_maturato"),
                payload.get("ore_lavorate"), payload.get("ore_straordinario"),
                payload.get("note"), existing["id"],
            ])
            bp_id = existing["id"]
        else:
            # Insert
            conn.execute("""
                INSERT INTO buste_paga
                (dipendente_id, mese, anno, netto, lordo, contributi_inps, irpef,
                 addizionali, tfr_maturato, ore_lavorate, ore_straordinario, note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                payload["dipendente_id"], payload["mese"], payload["anno"],
                payload["netto"], payload.get("lordo"),
                payload.get("contributi_inps"), payload.get("irpef"),
                payload.get("addizionali"), payload.get("tfr_maturato"),
                payload.get("ore_lavorate"), payload.get("ore_straordinario"),
                payload.get("note"),
            ])
            bp_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        conn.commit()

        # Genera scadenza nello scadenzario CG
        uscita_id = None
        if payload.get("genera_scadenza", True):
            uscita_id = _genera_scadenza_stipendio(conn, bp_id, payload)

    finally:
        conn.close()

    return {"ok": True, "id": bp_id, "uscita_id": uscita_id}


def _genera_scadenza_stipendio(conn_dip, bp_id, payload):
    """Genera una riga in cg_uscite (foodcost.db) per lo stipendio netto.

    Eventuali errori vengono loggati esplicitamente (prima era silent failure:
    si tornava None senza spiegazione, con il risultato che la busta paga
    veniva salvata ma l'uscita nello scadenzario CG NON veniva creata e
    nessuno se ne accorgeva — vedi bug "Iryna marzo 2026" aprile 2026).
    """
    import sqlite3 as _sqlite3
    import logging as _logging
    _log = _logging.getLogger("trgb")

    FOODCOST_DB = _FOODCOST_DB  # R6.5 — locale-aware (vedi top-of-file)

    # Recupera dati dipendente
    dip = conn_dip.execute(
        "SELECT nome, cognome, giorno_paga FROM dipendenti WHERE id = ?",
        [payload["dipendente_id"]]
    ).fetchone()
    if not dip:
        _log.error(
            "generazione scadenza stipendio saltata: dipendente id=%s non trovato "
            "(bp_id=%s mese=%s anno=%s)",
            payload.get("dipendente_id"), bp_id,
            payload.get("mese"), payload.get("anno"),
        )
        return None

    # G.8 follow-up (2026-05-11): se l'anagrafica del dipendente non ha
    # `giorno_paga` specifico, leggi il default globale dai settings dipendenti
    # (chiave 'giorno_pagamento_stipendi_default', default 15). Configurabile
    # da UI Impostazioni Dipendenti → Stipendi.
    giorno = dip["giorno_paga"] or _get_setting_int("giorno_pagamento_stipendi_default", 15)
    mese = payload["mese"]
    anno = payload["anno"]
    netto = payload["netto"]
    nome_completo = f"{dip['nome']} {dip['cognome']}"

    # Calcola data scadenza stipendio.
    # Gli stipendi del mese N vengono pagati il giorno_paga del mese N+1
    # (es. stipendio marzo 2026 → pagamento 15 aprile 2026).
    import calendar
    mese_paga = mese + 1
    anno_paga = anno
    if mese_paga > 12:
        mese_paga = 1
        anno_paga += 1
    max_gg = calendar.monthrange(anno_paga, mese_paga)[1]
    giorno_eff = min(giorno, max_gg)
    data_scadenza = f"{anno_paga}-{mese_paga:02d}-{giorno_eff:02d}"

    # Scrivi in foodcost.db
    fc_conn = _sqlite3.connect(FOODCOST_DB)
    fc_conn.row_factory = _sqlite3.Row
    try:
        # Check se esiste già per questo cedolino
        existing = fc_conn.execute("""
            SELECT id FROM cg_uscite
            WHERE fornitore_nome = ? AND data_scadenza = ? AND tipo_uscita = 'STIPENDIO'
        """, [f"Stipendio - {nome_completo}", data_scadenza]).fetchone()

        # Bug fix 2026-05-16: periodo_riferimento DEVE essere in formato YYYY-MM
        # (es. "2026-04") perché viene matchato come tale dal service Conto Economico
        # (vedi conto_economico.py: WHERE periodo_riferimento = '2026-MM'). Prima
        # produceva "Aprile 2026" e il CE non vedeva gli stipendi storici.
        # periodo_display resta in italiano per leggibilità di numero_fattura/note.
        periodo_rif = f"{anno}-{int(mese):02d}"
        periodo_display = f"{MESI_IT[mese]} {anno}"
        num_fattura = f"Stipendio {periodo_display}"

        if existing:
            # Sessione 2026-05-11 — bug fix post-G.6: era hardcoded 'DA_PAGARE'
            # (vecchio nome pre-rename mig 114) → ora 'PROGRAMMATO'. Senza il fix,
            # le buste paga caricate da G.6 in poi finivano in cg_uscite con stato
            # non più riconosciuto, quindi invisibili allo Scadenzario.
            fc_conn.execute("""
                UPDATE cg_uscite SET totale = ?, importo_pagato = 0, stato = 'PROGRAMMATO',
                    tipo_uscita = 'STIPENDIO', numero_fattura = ?, periodo_riferimento = ?
                WHERE id = ?
            """, [netto, num_fattura, periodo_rif, existing["id"]])
            uscita_id = existing["id"]
        else:
            fc_conn.execute("""
                INSERT INTO cg_uscite
                (fornitore_nome, totale, data_scadenza, stato, tipo_uscita,
                 numero_fattura, periodo_riferimento, note)
                VALUES (?, ?, ?, 'PROGRAMMATO', 'STIPENDIO', ?, ?, ?)
            """, [
                f"Stipendio - {nome_completo}",
                netto, data_scadenza,
                num_fattura, periodo_rif,
                f"Cedolino {periodo_display}",   # display italiano nelle note
            ])
            uscita_id = fc_conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        fc_conn.commit()

        # Aggiorna riferimento in buste_paga
        conn_dip.execute("UPDATE buste_paga SET uscita_netto_id = ? WHERE id = ?", [uscita_id, bp_id])
        conn_dip.commit()

        return uscita_id
    finally:
        fc_conn.close()


@router.get("/buste-paga/scadenze-mancanti")
def scadenze_stipendio_mancanti(
    anno: Optional[int] = None,
    mese: Optional[int] = None,
    current_user=Depends(get_current_user),
):
    """
    Elenca le buste paga che NON hanno una scadenza collegata nello
    scadenzario CG (cg_uscite). Usato per diagnosticare casi come "lo
    stipendio di X non compare nel scadenzario" (bug Iryna marzo 2026).

    Una busta paga e' "orfana" se:
    - `uscita_netto_id IS NULL` (non e' mai stata generata l'uscita), OPPURE
    - `uscita_netto_id` punta a un id che non esiste piu' in cg_uscite
      (uscita cancellata manualmente).
    """
    _require_admin(current_user, "le buste paga")
    import sqlite3 as _sqlite3
    FOODCOST_DB = _FOODCOST_DB  # R6.5 — locale-aware (vedi top-of-file)

    conn = get_dipendenti_conn()
    query = """
        SELECT bp.id, bp.dipendente_id, bp.mese, bp.anno, bp.netto,
               bp.uscita_netto_id, bp.note, bp.fonte,
               d.nome, d.cognome, d.giorno_paga, d.attivo
        FROM buste_paga bp
        JOIN dipendenti d ON d.id = bp.dipendente_id
        WHERE 1=1
    """
    params = []
    if anno:
        query += " AND bp.anno = ?"
        params.append(anno)
    if mese:
        query += " AND bp.mese = ?"
        params.append(mese)
    query += " ORDER BY bp.anno DESC, bp.mese DESC, d.cognome ASC"

    tutte = conn.execute(query, params).fetchall()
    conn.close()

    # Quali uscite esistono davvero?
    ids_uscita = [r["uscita_netto_id"] for r in tutte if r["uscita_netto_id"]]
    esistenti = set()
    if ids_uscita:
        fc = _sqlite3.connect(FOODCOST_DB)
        try:
            placeholders = ",".join("?" * len(ids_uscita))
            rows = fc.execute(
                f"SELECT id FROM cg_uscite WHERE id IN ({placeholders})",
                ids_uscita,
            ).fetchall()
            esistenti = {r[0] for r in rows}
        finally:
            fc.close()

    mancanti = []
    for r in tutte:
        r = dict(r)
        manca_perche = None
        if r["uscita_netto_id"] is None:
            manca_perche = "mai_generata"
        elif r["uscita_netto_id"] not in esistenti:
            manca_perche = "uscita_cancellata"
        if manca_perche:
            r["manca_perche"] = manca_perche
            r["mese_label"] = MESI_IT[r["mese"]] if 1 <= r["mese"] <= 12 else str(r["mese"])
            mancanti.append(r)

    return {
        "ok": True,
        "count": len(mancanti),
        "buste_paga": mancanti,
    }


@router.post("/buste-paga/{bp_id}/rigenera-scadenza")
def rigenera_scadenza_busta_paga(
    bp_id: int,
    current_user=Depends(get_current_user),
):
    """
    Rigenera la scadenza nello scadenzario CG per una busta paga.
    Usa la stessa logica di `_genera_scadenza_stipendio` (che fa upsert
    su fornitore_nome + data_scadenza).

    Response: { ok, uscita_id, data_scadenza }
    """
    _require_admin(current_user, "le buste paga")
    conn = get_dipendenti_conn()
    try:
        bp = conn.execute(
            "SELECT id, dipendente_id, mese, anno, netto FROM buste_paga WHERE id = ?",
            [bp_id],
        ).fetchone()
        if not bp:
            raise HTTPException(404, "Busta paga non trovata")
        bp = dict(bp)
        if bp["netto"] is None:
            raise HTTPException(400, "Busta paga senza netto: impossibile generare scadenza")

        uscita_id = _genera_scadenza_stipendio(conn, bp["id"], {
            "dipendente_id": bp["dipendente_id"],
            "mese": bp["mese"],
            "anno": bp["anno"],
            "netto": bp["netto"],
        })
        if not uscita_id:
            raise HTTPException(500, "Generazione scadenza fallita (vedi log)")

        # Rileggi data_scadenza per il response
        import sqlite3 as _sqlite3
        fc = _sqlite3.connect(_FOODCOST_DB)  # R6.5 — locale-aware
        try:
            row = fc.execute(
                "SELECT data_scadenza FROM cg_uscite WHERE id = ?",
                [uscita_id],
            ).fetchone()
            data_scad = row[0] if row else None
        finally:
            fc.close()

        return {"ok": True, "uscita_id": uscita_id, "data_scadenza": data_scad}
    finally:
        conn.close()


@router.delete("/buste-paga/{bp_id}")
def elimina_busta_paga(
    bp_id: int,
    current_user=Depends(get_current_user),
):
    """Elimina una busta paga."""
    _require_admin(current_user, "le buste paga")
    conn = get_dipendenti_conn()
    conn.execute("DELETE FROM buste_paga WHERE id = ?", [bp_id])
    conn.commit()
    conn.close()
    return {"ok": True}


@router.post("/buste-paga/test-pdf")
async def test_lul_pdf(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    """
    Endpoint di DEBUG: parsa il PDF e mostra cosa trova senza importare nulla.
    Utile per diagnosticare problemi col parser.
    """
    _require_admin(current_user, "le buste paga")
    try:
        from app.utils.parse_lul import parse_lul_pdf
        import pdfplumber
        from io import BytesIO
    except ImportError as e:
        raise HTTPException(500, f"Dipendenze mancanti: {e}")

    file_bytes = await file.read()
    # Debug: info base sul PDF
    pdf = pdfplumber.open(BytesIO(file_bytes))
    pages_info = []
    for i, page in enumerate(pdf.pages):
        text = page.extract_text() or ""
        pages_info.append({
            "pagina": i + 1,
            "chars": len(text),
            "has_mensilita": bool(__import__("re").search(r"MENSILIT", text)),
            "has_cognome_nome": "COGNOME E NOME" in text,
            "has_netto_busta": "NETTO BUSTA" in text,
            "has_totali": "TOTALI" in text.replace(" ", ""),
            "first_100_chars": text[:100].replace("\n", " | "),
        })
    pdf.close()

    # Parsing completo
    cedolini = parse_lul_pdf(file_bytes=file_bytes)

    return {
        "pdfplumber_version": pdfplumber.__version__,
        "totale_pagine": len(pages_info),
        "pagine": pages_info,
        "cedolini_trovati": len(cedolini),
        "cedolini": [
            {k: v for k, v in c.items() if k in ("cognome_nome", "codice_fiscale", "mese", "anno", "netto", "lordo", "ore_lavorate")}
            for c in cedolini
        ],
    }


# ============================================================
# UPLOAD PDF LUL — Import 2-step: anteprima + conferma
# ============================================================

def _crea_dipendente_da_cedolino(conn, ced: dict) -> Optional[dict]:
    """
    Crea un nuovo dipendente in anagrafica partendo dai dati estratti dal cedolino PDF.
    Ritorna il dict del dipendente appena creato.
    """
    cognome_nome = ced.get("cognome_nome", "")
    if not cognome_nome:
        return None

    # Split: primo token = cognome, resto = nome (formato LUL: COGNOME NOME)
    parts = cognome_nome.split()
    if len(parts) >= 2:
        cognome = parts[0].title()
        nome = " ".join(parts[1:]).title()
    else:
        cognome = cognome_nome.title()
        nome = ""

    # Genera codice progressivo
    last = conn.execute("SELECT codice FROM dipendenti ORDER BY id DESC LIMIT 1").fetchone()
    if last and last["codice"]:
        try:
            num = int(last["codice"].replace("DIP", "")) + 1
        except ValueError:
            num = conn.execute("SELECT COUNT(*) FROM dipendenti").fetchone()[0] + 1
    else:
        num = 1
    codice = f"DIP{num:03d}"

    # Ruolo dal livello/qualifica del cedolino
    qualifica = ced.get("qualifica", "")
    ruolo = qualifica.lower() if qualifica else "dipendente"
    giorno_paga_nuovo = _giorno_paga_default(conn)  # era 15 scritto fisso (2026-11-16)

    conn.execute("""
        INSERT INTO dipendenti
        (codice, nome, cognome, ruolo, iban, codice_fiscale, data_nascita,
         tipo_rapporto, livello, qualifica, attivo, giorno_paga)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
    """, [
        codice, nome, cognome, ruolo,
        ced.get("iban"),
        ced.get("codice_fiscale"),
        ced.get("data_nascita"),
        ced.get("tipo_rapporto"),
        ced.get("livello"),
        qualifica,
        giorno_paga_nuovo,
    ])
    conn.commit()
    new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    return {
        "id": new_id,
        "nome": nome,
        "cognome": cognome,
        "codice_fiscale": ced.get("codice_fiscale"),
        "giorno_paga": giorno_paga_nuovo,
    }


def _match_dipendente(conn, cedolino: dict) -> Optional[dict]:
    """Abbina un cedolino a un dipendente: prima fra gli ATTIVI, poi fra i non attivi.

    2026-12-11: fino a oggi guardava solo gli attivi. L'ultimo cedolino di chi è stato
    appena dimesso (mese lavorato, TFR) arriva DOPO la disattivazione: l'import lo
    proponeva come «nuovo dipendente» e avrebbe creato un doppione in anagrafica
    (Lentini, novembre 2026). Gli attivi restano i preferiti: un ex con lo stesso
    nome non ruba il cedolino a chi lavora. Il risultato porta `attivo`.
    """
    return _match_dipendente_fra(conn, cedolino, 1) or _match_dipendente_fra(conn, cedolino, 0)


def _match_dipendente_fra(conn, cedolino: dict, attivo: int) -> Optional[dict]:
    """
    Cerca di abbinare un cedolino PDF a un dipendente in anagrafica.
    Strategia: prima per codice_fiscale, poi per cognome+nome esatto,
    poi fuzzy matching (SequenceMatcher) contro tutti gli attivi per tollerare
    typo del parser LUL (es. "CARMINATIO MARCO" vs "CARMINATI MARCO").
    """
    cf = cedolino.get("codice_fiscale")
    if cf:
        row = conn.execute(
            "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo FROM dipendenti WHERE codice_fiscale = ? AND attivo = ?",
            [cf, attivo]
        ).fetchone()
        if row:
            return dict(row)

    # Fallback: cerca per cognome e nome
    cognome_nome = cedolino.get("cognome_nome", "")
    if not cognome_nome:
        return None

    # Il PDF ha "COGNOME NOME", splitto e cerco
    parts = cognome_nome.split()
    if len(parts) >= 2:
        # Prova: primo token = cognome, resto = nome
        cognome = parts[0]
        nome = " ".join(parts[1:])
        row = conn.execute(
            "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo FROM dipendenti WHERE UPPER(cognome) = ? AND UPPER(nome) LIKE ? AND attivo = ?",
            [cognome.upper(), nome.upper() + "%", attivo]
        ).fetchone()
        if row:
            return dict(row)

        # Prova con cognome composto (primi 2 token)
        if len(parts) >= 3:
            cognome2 = " ".join(parts[:2])
            nome2 = " ".join(parts[2:])
            row = conn.execute(
                "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo FROM dipendenti WHERE UPPER(cognome) = ? AND UPPER(nome) LIKE ? AND attivo = ?",
                [cognome2.upper(), nome2.upper() + "%", attivo]
            ).fetchone()
            if row:
                return dict(row)

    # ── Fuzzy fallback (mig 060 / problemi.md A2) ──
    # Scorre tutti i dipendenti attivi e calcola similarità "cognome nome"
    # contro il blob del PDF. Soglia 0.85 tollera typo singoli.
    from difflib import SequenceMatcher
    ced_norm = " ".join(cognome_nome.upper().split())
    ced_norm_rev = " ".join(reversed(ced_norm.split()))
    best = None
    best_ratio = 0.0
    for d in conn.execute(
        "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo FROM dipendenti WHERE attivo = ?", [attivo]
    ).fetchall():
        dip = dict(d)
        # Il PDF ha "COGNOME NOME", l'anagrafica "Nome Cognome"
        cand = f"{(dip.get('cognome') or '').upper()} {(dip.get('nome') or '').upper()}".strip()
        cand = " ".join(cand.split())
        if not cand:
            continue
        r1 = SequenceMatcher(None, ced_norm, cand).ratio()
        r2 = SequenceMatcher(None, ced_norm_rev, cand).ratio()
        r = max(r1, r2)
        if r > best_ratio:
            best_ratio = r
            best = dip
    if best and best_ratio >= 0.85:
        return best

    return None


def _detect_conflitti(dip: dict, ced: dict) -> list:
    """
    Confronta i dati del dipendente in anagrafica con quelli estratti dal cedolino PDF.
    Ritorna lista di dict {campo, valore_attuale, valore_pdf} per ogni differenza.
    """
    conflitti = []
    mappings = [
        ("iban", "iban", "IBAN"),
        ("codice_fiscale", "codice_fiscale", "Codice Fiscale"),
        ("livello", "livello", "Livello"),
        ("qualifica", "qualifica", "Qualifica"),
        ("tipo_rapporto", "tipo_rapporto", "Tipo Rapporto"),
    ]
    for campo_dip, campo_ced, label in mappings:
        val_dip = (dip.get(campo_dip) or "").strip()
        val_ced = (ced.get(campo_ced) or "").strip()
        if val_ced and val_dip and val_ced.upper() != val_dip.upper():
            conflitti.append({
                "campo": label,
                "campo_db": campo_dip,
                "valore_attuale": val_dip,
                "valore_pdf": val_ced,
            })
    return conflitti


@router.post("/buste-paga/anteprima-pdf")
async def anteprima_lul_pdf(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    """
    Step 1 del flusso import PDF: analizza il PDF e restituisce un'anteprima
    di cosa verra' importato, senza scrivere nulla nel DB.

    Returns:
        abbinati:   cedolini con dipendente gia' in anagrafica (pronti per import)
        nuovi:      cedolini per dipendenti non trovati (verranno creati in anagrafica)
        conflitti presenti dentro abbinati: campi diversi tra anagrafica e PDF
    """
    _require_admin(current_user, "le buste paga")
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Il file deve essere un PDF")

    try:
        from app.utils.parse_lul import parse_lul_pdf
    except ImportError as e:
        raise HTTPException(500, f"Parser PDF non disponibile: {e}")

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(400, "File vuoto")

    try:
        cedolini = parse_lul_pdf(file_bytes=file_bytes)
    except Exception as e:
        raise HTTPException(400, f"Errore parsing PDF: {e}")

    if not cedolini:
        raise HTTPException(400, "Nessun cedolino trovato nel PDF")

    conn = get_dipendenti_conn()
    abbinati = []
    nuovi = []

    try:
        for idx, ced in enumerate(cedolini):
            # Salta cedolini senza netto (conguagli a zero)
            if not ced.get("netto"):
                continue

            dip = _match_dipendente(conn, ced)

            cedolino_preview = {
                "idx": idx,
                "cognome_nome": ced.get("cognome_nome", "?"),
                "codice_fiscale": ced.get("codice_fiscale"),
                "mese": ced.get("mese"),
                "anno": ced.get("anno"),
                "netto": ced.get("netto"),
                "lordo": ced.get("lordo"),
                "contributi_inps": ced.get("contributi_inps"),
                "ritenute_irpef": ced.get("ritenute_irpef"),
                "ore_lavorate": ced.get("ore_lavorate"),
                "iban": ced.get("iban"),
                "livello": ced.get("livello"),
                "qualifica": ced.get("qualifica"),
                "tipo_rapporto": ced.get("tipo_rapporto"),
                "data_nascita": ced.get("data_nascita"),
                "selezionato": True,
            }

            if dip:
                # Controlla se esiste gia' busta paga per stesso mese/anno
                existing = conn.execute(
                    "SELECT id FROM buste_paga WHERE dipendente_id = ? AND mese = ? AND anno = ?",
                    [dip["id"], ced.get("mese"), ced.get("anno")]
                ).fetchone()

                # Fetch dati completi dipendente per confronto conflitti
                dip_full = conn.execute(
                    "SELECT * FROM dipendenti WHERE id = ?", [dip["id"]]
                ).fetchone()
                dip_full = dict(dip_full) if dip_full else dip

                conflitti = _detect_conflitti(dip_full, ced)

                cedolino_preview["dipendente_id"] = dip["id"]
                cedolino_preview["dipendente_label"] = f"{dip['cognome']} {dip['nome']}"
                cedolino_preview["dipendente_attivo"] = bool(dip.get("attivo", 1))
                cedolino_preview["azione"] = "aggiorna" if existing else "crea"
                cedolino_preview["conflitti"] = conflitti
                abbinati.append(cedolino_preview)
            else:
                # Dipendente non trovato: proponi creazione
                parts = (ced.get("cognome_nome") or "").split()
                if len(parts) >= 2:
                    cedolino_preview["nuovo_cognome"] = parts[0].title()
                    cedolino_preview["nuovo_nome"] = " ".join(parts[1:]).title()
                else:
                    cedolino_preview["nuovo_cognome"] = (ced.get("cognome_nome") or "").title()
                    cedolino_preview["nuovo_nome"] = ""
                nuovi.append(cedolino_preview)
    finally:
        conn.close()

    return {
        "ok": True,
        "totale_cedolini": len(cedolini),
        "abbinati": abbinati,
        "nuovi": nuovi,
    }


class ConfermaCedolino(BaseModel):
    idx: int
    selezionato: bool = True
    aggiorna_conflitti: bool = True  # se True, aggiorna anche i campi in conflitto


class ConfermaImportPayload(BaseModel):
    cedolini_raw: list  # lista completa dei cedolini dal parser (passati dall'anteprima)
    abbinati: List[ConfermaCedolino] = []
    nuovi: List[ConfermaCedolino] = []
    genera_scadenze: bool = True
    filename: str = "upload.pdf"


@router.post("/buste-paga/conferma-import")
async def conferma_import_pdf(
    file: UploadFile = File(...),
    selezione: str = Query(..., description="JSON con selezione abbinati e nuovi"),
    genera_scadenze: bool = Query(True),
    current_user=Depends(get_current_user),
):
    """
    Step 2 del flusso import PDF: riceve il file + la selezione dell'utente
    e scrive nel DB solo i cedolini confermati.
    Salva anche il PDF singolo per ogni cedolino nella cartella app/data/cedolini/.
    """
    _require_admin(current_user, "le buste paga")
    import json as _json

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Il file deve essere un PDF")

    try:
        from app.utils.parse_lul import parse_lul_pdf, estrai_pagine_pdf
    except ImportError as e:
        raise HTTPException(500, f"Parser PDF non disponibile: {e}")

    file_bytes = await file.read()
    try:
        cedolini = parse_lul_pdf(file_bytes=file_bytes)
    except Exception as e:
        raise HTTPException(400, f"Errore parsing PDF: {e}")

    try:
        sel = _json.loads(selezione)
    except Exception:
        raise HTTPException(400, "Parametro selezione non valido")

    # Mappa idx -> selezione utente
    sel_abbinati = {s["idx"]: s for s in sel.get("abbinati", []) if s.get("selezionato", True)}
    sel_nuovi = {s["idx"]: s for s in sel.get("nuovi", []) if s.get("selezionato", True)}

    conn = get_dipendenti_conn()
    importati = []
    creati = []
    errori = []

    try:
        for idx, ced in enumerate(cedolini):
            if not ced.get("netto"):
                continue

            dip = _match_dipendente(conn, ced)

            if dip and idx in sel_abbinati:
                # Import cedolino per dipendente esistente
                sel_info = sel_abbinati[idx]
                try:
                    addizionali = (ced.get("addizionale_regionale_rata") or 0) + \
                                  (ced.get("addizionale_comunale_rata") or 0)
                    mese = ced.get("mese")
                    anno = ced.get("anno")
                    netto = ced.get("netto")

                    existing = conn.execute(
                        "SELECT id FROM buste_paga WHERE dipendente_id = ? AND mese = ? AND anno = ?",
                        [dip["id"], mese, anno]
                    ).fetchone()

                    if existing:
                        conn.execute("""
                            UPDATE buste_paga
                            SET netto = ?, lordo = ?, contributi_inps = ?, irpef = ?,
                                addizionali = ?, tfr_maturato = ?, ore_lavorate = ?,
                                note = ?, fonte = 'PDF'
                            WHERE id = ?
                        """, [
                            netto, ced.get("lordo"),
                            ced.get("contributi_inps"), ced.get("ritenute_irpef"),
                            addizionali if addizionali else None,
                            ced.get("tfr_erogato"), ced.get("ore_lavorate"),
                            f"Import PDF {file.filename}",
                            existing["id"],
                        ])
                        bp_id = existing["id"]
                        azione = "aggiornato"
                    else:
                        conn.execute("""
                            INSERT INTO buste_paga
                            (dipendente_id, mese, anno, netto, lordo, contributi_inps, irpef,
                             addizionali, tfr_maturato, ore_lavorate, note, fonte)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PDF')
                        """, [
                            dip["id"], mese, anno,
                            netto, ced.get("lordo"),
                            ced.get("contributi_inps"), ced.get("ritenute_irpef"),
                            addizionali if addizionali else None,
                            ced.get("tfr_erogato"), ced.get("ore_lavorate"),
                            f"Import PDF {file.filename}",
                        ])
                        bp_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
                        azione = "creato"

                    conn.commit()

                    # Genera scadenza
                    uscita_id = None
                    if genera_scadenze:
                        uscita_id = _genera_scadenza_stipendio(conn, bp_id, {
                            "dipendente_id": dip["id"],
                            "mese": mese, "anno": anno, "netto": netto,
                        })

                    # Aggiorna anagrafica se richiesto
                    aggiorna_conflitti = sel_info.get("aggiorna_conflitti", True)
                    updates = []
                    params_upd = []
                    if ced.get("codice_fiscale") and not dip.get("codice_fiscale"):
                        updates.append("codice_fiscale = ?")
                        params_upd.append(ced["codice_fiscale"])
                    if aggiorna_conflitti:
                        # Aggiorna IBAN e altri campi dal PDF
                        if ced.get("iban"):
                            updates.append("iban = ?")
                            params_upd.append(ced["iban"])
                        for campo in ["livello", "qualifica", "tipo_rapporto"]:
                            if ced.get(campo):
                                updates.append(f"{campo} = ?")
                                params_upd.append(ced[campo])
                    if updates:
                        params_upd.append(dip["id"])
                        conn.execute(
                            f"UPDATE dipendenti SET {', '.join(updates)} WHERE id = ?",
                            params_upd
                        )
                        conn.commit()

                    # Salva PDF singolo del cedolino
                    pdf_rel = None
                    pdf_errore = None
                    if ced.get("pagine"):
                        try:
                            cognome_safe = re.sub(r"[^\w]", "_", dip["cognome"].upper())
                            nome_safe = re.sub(r"[^\w]", "_", dip["nome"].upper())
                            pdf_name = f"{cognome_safe}_{nome_safe}_{anno}_{mese:02d}.pdf"
                            pdf_rel = f"cedolini/{anno}/{pdf_name}"
                            pdf_abs = os.path.join("app", "data", pdf_rel)
                            estrai_pagine_pdf(file_bytes, ced["pagine"], pdf_abs)
                            conn.execute(
                                "UPDATE buste_paga SET pdf_path = ? WHERE id = ?",
                                [pdf_rel, bp_id]
                            )
                            conn.commit()
                        except Exception as pdf_err:
                            import logging
                            logging.getLogger("trgb").error(
                                f"Errore salvataggio PDF cedolino {dip['cognome']} {mese}/{anno}: {pdf_err}"
                            )
                            pdf_errore = str(pdf_err)
                            pdf_rel = None  # non bloccare l'import per un errore PDF

                    importati.append({
                        "dipendente_id": dip["id"],
                        "cognome_nome": f"{dip['cognome']} {dip['nome']}",
                        "mese": mese, "anno": anno,
                        "netto": netto, "lordo": ced.get("lordo"),
                        "azione": azione, "uscita_id": uscita_id,
                        "pdf_path": pdf_rel,
                        "pdf_errore": pdf_errore,
                    })
                except Exception as e:
                    errori.append({"cognome_nome": ced.get("cognome_nome", "?"), "errore": str(e)})

            elif not dip and idx in sel_nuovi:
                # Crea dipendente + importa cedolino
                try:
                    new_dip = _crea_dipendente_da_cedolino(conn, ced)
                    if not new_dip:
                        errori.append({"cognome_nome": ced.get("cognome_nome", "?"), "errore": "Creazione dipendente fallita"})
                        continue

                    addizionali = (ced.get("addizionale_regionale_rata") or 0) + \
                                  (ced.get("addizionale_comunale_rata") or 0)
                    mese = ced.get("mese")
                    anno = ced.get("anno")
                    netto = ced.get("netto")

                    conn.execute("""
                        INSERT INTO buste_paga
                        (dipendente_id, mese, anno, netto, lordo, contributi_inps, irpef,
                         addizionali, tfr_maturato, ore_lavorate, note, fonte)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PDF')
                    """, [
                        new_dip["id"], mese, anno,
                        netto, ced.get("lordo"),
                        ced.get("contributi_inps"), ced.get("ritenute_irpef"),
                        addizionali if addizionali else None,
                        ced.get("tfr_erogato"), ced.get("ore_lavorate"),
                        f"Import PDF {file.filename}",
                    ])
                    bp_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
                    conn.commit()

                    uscita_id = None
                    if genera_scadenze:
                        uscita_id = _genera_scadenza_stipendio(conn, bp_id, {
                            "dipendente_id": new_dip["id"],
                            "mese": mese, "anno": anno, "netto": netto,
                        })

                    # Salva PDF singolo del cedolino
                    pdf_rel = None
                    pdf_errore = None
                    if ced.get("pagine"):
                        try:
                            cognome_safe = re.sub(r"[^\w]", "_", new_dip["cognome"].upper())
                            nome_safe = re.sub(r"[^\w]", "_", new_dip["nome"].upper())
                            pdf_name = f"{cognome_safe}_{nome_safe}_{anno}_{mese:02d}.pdf"
                            pdf_rel = f"cedolini/{anno}/{pdf_name}"
                            pdf_abs = os.path.join("app", "data", pdf_rel)
                            estrai_pagine_pdf(file_bytes, ced["pagine"], pdf_abs)
                            conn.execute(
                                "UPDATE buste_paga SET pdf_path = ? WHERE id = ?",
                                [pdf_rel, bp_id]
                            )
                            conn.commit()
                        except Exception as pdf_err:
                            import logging
                            logging.getLogger("trgb").error(
                                f"Errore salvataggio PDF cedolino {new_dip['cognome']} {mese}/{anno}: {pdf_err}"
                            )
                            pdf_errore = str(pdf_err)
                            pdf_rel = None

                    creati.append({
                        "dipendente_id": new_dip["id"],
                        "cognome_nome": f"{new_dip['cognome']} {new_dip['nome']}",
                        "mese": mese, "anno": anno,
                        "netto": netto, "lordo": ced.get("lordo"),
                    })
                    importati.append({
                        "dipendente_id": new_dip["id"],
                        "cognome_nome": f"{new_dip['cognome']} {new_dip['nome']}",
                        "mese": mese, "anno": anno,
                        "netto": netto, "lordo": ced.get("lordo"),
                        "azione": "nuovo + creato", "uscita_id": uscita_id,
                        "pdf_path": pdf_rel,
                        "pdf_errore": pdf_errore,
                    })
                except Exception as e:
                    errori.append({"cognome_nome": ced.get("cognome_nome", "?"), "errore": str(e)})
    finally:
        conn.close()

    return {
        "ok": True,
        "totale_cedolini": len(cedolini),
        "importati": importati,
        "dipendenti_creati": creati,
        "errori": errori,
    }


# ============================================================
# DOWNLOAD PDF CEDOLINO
# ============================================================

@router.get("/buste-paga/{bp_id}/pdf")
def download_cedolino_pdf(
    bp_id: int,
    current_user=Depends(get_current_user),
):
    """Scarica il PDF del singolo cedolino."""
    _require_admin(current_user, "i cedolini")
    conn = get_dipendenti_conn()
    row = conn.execute(
        "SELECT bp.pdf_path, d.cognome, d.nome, bp.mese, bp.anno "
        "FROM buste_paga bp JOIN dipendenti d ON d.id = bp.dipendente_id "
        "WHERE bp.id = ?", [bp_id]
    ).fetchone()
    conn.close()

    if not row or not row["pdf_path"]:
        raise HTTPException(404, "PDF non disponibile per questo cedolino")

    pdf_abs = os.path.join("app", "data", row["pdf_path"])
    if not os.path.isfile(pdf_abs):
        raise HTTPException(404, "File PDF non trovato su disco")

    filename = f"Cedolino_{row['cognome']}_{row['nome']}_{row['anno']}_{row['mese']:02d}.pdf"
    return FileResponse(pdf_abs, filename=filename, media_type="application/pdf")


# ============================================================
# LE MIE BUSTE PAGA — self-service del dipendente (mig 198, 2026-10-18)
# ============================================================
# Come /turni/miei-turni: qualsiasi ruolo autenticato, ma il backend risolve
# l'utente loggato sul SUO dipendente_id (users.json) e non accetta id dal
# client. Il dipendente vede solo le proprie buste; mai quelle degli altri.
# Al PRIMO download fatto da lui si scrivono letta_il / letta_da: l'admin lo
# vede in Dipendenti › Buste Paga. I download dell'admin non segnano nulla.

def _mio_dipendente_id(user) -> int:
    dip_id = user.get("dipendente_id")
    if not dip_id:
        raise HTTPException(
            status_code=404,
            detail="Il tuo utente non è collegato a un dipendente. Contatta l'amministratore.",
        )
    return int(dip_id)


@router.get("/mie-buste-paga/")
def mie_buste_paga(current_user=Depends(get_current_user)):
    """Archivio delle buste paga dell'utente loggato (solo le sue)."""
    dip_id = _mio_dipendente_id(current_user)
    conn = get_dipendenti_conn()
    try:
        dip = conn.execute(
            "SELECT id, nome, cognome FROM dipendenti WHERE id = ?", [dip_id]
        ).fetchone()
        if not dip:
            raise HTTPException(404, "Dipendente collegato non trovato in anagrafica.")
        rows = conn.execute("""
            SELECT id, mese, anno, netto, lordo, pdf_path, letta_il
            FROM buste_paga
            WHERE dipendente_id = ?
            ORDER BY anno DESC, mese DESC
        """, [dip_id]).fetchall()
    finally:
        conn.close()

    buste = []
    for r in rows:
        r = dict(r)
        m = r["mese"] or 0
        buste.append({
            "id": r["id"],
            "mese": r["mese"],
            "anno": r["anno"],
            "mese_label": MESI_IT[m] if 1 <= m <= 12 else str(m),
            "netto": r["netto"],
            "lordo": r["lordo"],
            "ha_pdf": bool(r["pdf_path"]),
            "letta_il": r["letta_il"],
        })
    return {
        "dipendente": {"id": dip["id"], "nome": dip["nome"], "cognome": dip["cognome"]},
        "buste_paga": buste,
    }


@router.get("/mie-buste-paga/{bp_id}/pdf")
def scarica_mia_busta_paga(bp_id: int, current_user=Depends(get_current_user)):
    """Scarica il PDF di UNA propria busta paga; al primo download la segna letta."""
    dip_id = _mio_dipendente_id(current_user)
    conn = get_dipendenti_conn()
    try:
        row = conn.execute(
            "SELECT bp.id, bp.dipendente_id, bp.pdf_path, bp.letta_il, bp.mese, bp.anno, "
            "d.cognome, d.nome "
            "FROM buste_paga bp JOIN dipendenti d ON d.id = bp.dipendente_id "
            "WHERE bp.id = ?", [bp_id]
        ).fetchone()
        # Busta di un altro = 404, non 403: non si conferma nemmeno che esista.
        if not row or row["dipendente_id"] != dip_id:
            raise HTTPException(404, "Busta paga non trovata")
        if not row["pdf_path"]:
            raise HTTPException(404, "PDF non disponibile per questa busta paga")

        pdf_abs = os.path.join("app", "data", row["pdf_path"])
        if not os.path.isfile(pdf_abs):
            raise HTTPException(404, "File PDF non trovato su disco")

        if not row["letta_il"]:
            # «AND letta_il IS NULL»: due download in parallelo non spostano la data
            conn.execute(
                "UPDATE buste_paga SET letta_il = datetime('now','localtime'), letta_da = ? "
                "WHERE id = ? AND letta_il IS NULL",
                [current_user.get("username"), bp_id],
            )
            conn.commit()
    finally:
        conn.close()

    filename = f"Cedolino_{row['cognome']}_{row['nome']}_{row['anno']}_{row['mese']:02d}.pdf"
    return FileResponse(pdf_abs, filename=filename, media_type="application/pdf")


# ============================================================
# DOCUMENTI DIPENDENTE — CRUD allegati
# ============================================================

# K-bis (sessione 2026-05-04): documenti dipendenti tenant-aware via helper.
# Lookup: <TRGB_UPLOADS_DIR>/documenti_dipendenti/ → fallback app/data/documenti_dipendenti/
# NB: i 3 path PDF buste paga (cedolini/anno/file.pdf qui sopra, costruiti via
# os.path.join("app","data",pdf_rel)) NON sono toccati — coinvolgono il formato
# `pdf_path` salvato nel DB e richiedono refactor separato (K-tris) per
# evitare di rompere i record esistenti. Tracciato in roadmap.
from pathlib import Path as _Path
from app.utils.uploads import tenant_dir_with_legacy_fallback
DOCS_BASE_DIR = str(tenant_dir_with_legacy_fallback(
    "documenti_dipendenti",
    _Path("app/data/documenti_dipendenti"),
))


@router.get("/{dipendente_id}/documenti")
def lista_documenti(
    dipendente_id: int,
    current_user=Depends(get_current_user),
):
    """Lista documenti allegati a un dipendente, inclusi i cedolini PDF."""
    _require_admin(current_user, "i documenti del personale")
    conn = get_dipendenti_conn()

    # Allegati caricati manualmente
    allegati = conn.execute("""
        SELECT id, filename AS filename_originale, label AS descrizione,
               'ALLEGATO' AS origine, note, uploaded_at,
               NULL AS categoria
        FROM dipendenti_allegati
        WHERE dipendente_id = ?
        ORDER BY uploaded_at DESC
    """, [dipendente_id]).fetchall()
    docs = [dict(r) for r in allegati]

    # Cedolini PDF importati dal LUL
    cedolini = conn.execute("""
        SELECT id, pdf_path, mese, anno
        FROM buste_paga
        WHERE dipendente_id = ? AND pdf_path IS NOT NULL AND pdf_path != ''
        ORDER BY anno DESC, mese DESC
    """, [dipendente_id]).fetchall()

    for c in cedolini:
        c = dict(c)
        # MESI_IT è una lista (index 0 vuoto, 1..12 = nomi mesi), non un dict
        mese_idx = c.get("mese") or 0
        mese_label = MESI_IT[mese_idx] if 1 <= mese_idx <= 12 else "?"
        docs.append({
            "id": f"bp_{c['id']}",
            "filename_originale": f"Cedolino_{mese_label}_{c['anno']}.pdf",
            "descrizione": f"Cedolino {mese_label} {c['anno']}",
            "categoria": "CEDOLINO",
            "origine": "PDF_LUL",
            "note": None,
            "uploaded_at": None,
            "bp_id": c["id"],
        })

    conn.close()
    return docs


@router.post("/{dipendente_id}/documenti")
async def upload_documento(
    dipendente_id: int,
    file: UploadFile = File(...),
    categoria: str = Query("ALTRO"),
    descrizione: str = Query(""),
    current_user=Depends(get_current_user),
):
    """Carica un documento allegato a un dipendente."""
    _require_admin(current_user, "i documenti del personale")
    conn = get_dipendenti_conn()

    # Verifica dipendente esiste
    dip = conn.execute("SELECT id, cognome, nome FROM dipendenti WHERE id = ?", [dipendente_id]).fetchone()
    if not dip:
        conn.close()
        raise HTTPException(404, "Dipendente non trovato")

    # Salva file su disco
    safe_name = re.sub(r"[^\w.\-]", "_", file.filename)
    timestamp = date.today().isoformat().replace("-", "")
    dest_dir = os.path.join(DOCS_BASE_DIR, str(dipendente_id))
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, f"{timestamp}_{safe_name}")

    file_bytes = await file.read()
    with open(dest_path, "wb") as f:
        f.write(file_bytes)

    # Salva in DB
    label = descrizione or f"[{categoria}] {file.filename}"
    conn.execute("""
        INSERT INTO dipendenti_allegati (dipendente_id, filename, label, note)
        VALUES (?, ?, ?, ?)
    """, [dipendente_id, dest_path, label, categoria])
    conn.commit()
    new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    row = conn.execute("""
        SELECT id, filename AS filename_originale, label AS descrizione,
               note AS categoria, uploaded_at
        FROM dipendenti_allegati WHERE id = ?
    """, [new_id]).fetchone()
    conn.close()

    result = dict(row)
    result["origine"] = "ALLEGATO"
    return result


@router.delete("/documenti/{doc_id}")
def elimina_documento(
    doc_id: int,
    current_user=Depends(get_current_user),
):
    """Elimina un documento allegato."""
    _require_admin(current_user, "i documenti del personale")
    conn = get_dipendenti_conn()
    row = conn.execute("SELECT filename FROM dipendenti_allegati WHERE id = ?", [doc_id]).fetchone()
    if not row:
        conn.close()
        raise HTTPException(404, "Documento non trovato")

    # Elimina file da disco
    if row["filename"] and os.path.isfile(row["filename"]):
        try:
            os.remove(row["filename"])
        except OSError:
            pass

    conn.execute("DELETE FROM dipendenti_allegati WHERE id = ?", [doc_id])
    conn.commit()
    conn.close()
    return {"ok": True}


@router.get("/documenti/{doc_id}/download")
def download_documento(
    doc_id: int,
    current_user=Depends(get_current_user),
):
    """Scarica un documento allegato."""
    _require_admin(current_user, "i documenti del personale")
    conn = get_dipendenti_conn()
    row = conn.execute("SELECT filename, label FROM dipendenti_allegati WHERE id = ?", [doc_id]).fetchone()
    conn.close()

    if not row or not row["filename"]:
        raise HTTPException(404, "Documento non trovato")

    if not os.path.isfile(row["filename"]):
        raise HTTPException(404, "File non trovato su disco")

    orig_name = os.path.basename(row["filename"])
    return FileResponse(row["filename"], filename=orig_name)


# ════════════════════════════════════════════════════════════
# G.3 FASE E — MATCH DIPENDENTE DEDICATO PER ELAB (costo consuntivo)
# ════════════════════════════════════════════════════════════
# Il `_match_dipendente` esistente è ottimizzato per il LUL (ha CF e tronca
# cognomi sempre uguali). Per l'ELAB del consulente paghe servono:
#   - includere EX dipendenti (attivo=0): i mesi passati possono contenere
#     persone non più attive (es. stagionali licenziati, contratti scaduti)
#   - cognomi MULTI-TOKEN ≥ 3 parole (es. "ALBUQUERQUE DOS SANTOS")
#   - tolleranza per troncamenti PDF a 21-25 caratteri
# ════════════════════════════════════════════════════════════

def _match_dipendente_consuntivo(conn, cognome_nome: str) -> Optional[dict]:
    """Match cognome_nome del PDF ELAB → record dipendenti. Considera
    sia attivi che ex dipendenti. Prova split a 1, 2, 3 token cognome.
    Fallback fuzzy SequenceMatcher con soglia rilassata (0.80).
    """
    if not cognome_nome:
        return None
    parts = cognome_nome.strip().upper().split()
    if not parts:
        return None

    # ── 1. Match esatto su cognome+nome per varie posizioni di split ──
    # ELAB layout: "<COGNOME> <NOME>" dove cognome può essere 1, 2, 3 token.
    # Es: "SOLA PAOLO" → cognome=1 / nome=1
    #     "DOS SANTOS MIRLA STEFANE" → cognome=2 / nome=2
    #     "ALBUQUERQUE DOS SANTOS" → cognome=3 / nome=0 (troncato)
    for split_at in range(1, len(parts)):
        cognome_test = " ".join(parts[:split_at])
        nome_test = " ".join(parts[split_at:])
        # Match esatto (case insensitive). attivo: any.
        row = conn.execute(
            "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo "
            "FROM dipendenti WHERE UPPER(cognome) = ? AND UPPER(nome) = ?",
            (cognome_test, nome_test)
        ).fetchone()
        if row:
            return dict(row)
        # Match con LIKE sul nome (utile se PDF tronca a 21 caratteri)
        row = conn.execute(
            "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo "
            "FROM dipendenti WHERE UPPER(cognome) = ? AND UPPER(nome) LIKE ?",
            (cognome_test, nome_test + "%")
        ).fetchone()
        if row:
            return dict(row)
        # Match inverso (PDF ha solo cognome senza nome dopo troncamento)
        if not nome_test:
            continue
        # LIKE sul cognome (PDF tronca il cognome lungo)
        row = conn.execute(
            "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo "
            "FROM dipendenti WHERE UPPER(cognome) LIKE ? AND UPPER(nome) = ?",
            (cognome_test + "%", nome_test)
        ).fetchone()
        if row:
            return dict(row)

    # ── 2. Caso cognome troncato: cerca con LIKE sul whole cognome ──
    # Es. PDF "ALBUQUERQUE DOS SANTOS" (22 char, può essere il cognome intero)
    full_cog = " ".join(parts)
    row = conn.execute(
        "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo "
        "FROM dipendenti WHERE UPPER(cognome) LIKE ? || '%'",
        (full_cog,)
    ).fetchone()
    if row:
        return dict(row)

    # ── 2b. Match per SOLO cognome (primo token) se univoco ──
    # Risolve casi tipo "ALBUQUERQUE DOS SANTOS" (PDF) vs "Albuquerque" + nome
    # "Mirla Dos Santos Stefane" (DB): il PDF tronca, il primo token coincide.
    # Sicuro solo se il cognome è univoco in anagrafica (else ambiguità).
    primo_token = parts[0]
    candidates = conn.execute(
        "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo "
        "FROM dipendenti WHERE UPPER(cognome) = ?",
        (primo_token,)
    ).fetchall()
    if len(candidates) == 1:
        return dict(candidates[0])

    # ── 3. Fuzzy match con SequenceMatcher (soglia 0.80, più rilassata
    #      del LUL=0.85 perché l'ELAB tronca/concatena più aggressivamente). ──
    from difflib import SequenceMatcher
    ced_norm = " ".join(parts)
    best = None
    best_ratio = 0.0
    for d in conn.execute(
        "SELECT id, nome, cognome, codice_fiscale, giorno_paga, attivo FROM dipendenti"
    ).fetchall():
        dip = dict(d)
        cand_a = f"{(dip.get('cognome') or '').upper()} {(dip.get('nome') or '').upper()}".strip()
        cand_b = f"{(dip.get('nome') or '').upper()} {(dip.get('cognome') or '').upper()}".strip()
        # Variante "solo cognome" per troncamenti
        cand_c = (dip.get("cognome") or "").upper().strip()
        for cand in (cand_a, cand_b, cand_c):
            cand = " ".join(cand.split())
            if not cand:
                continue
            r = SequenceMatcher(None, ced_norm, cand).ratio()
            if r > best_ratio:
                best_ratio = r
                best = dip
    if best and best_ratio >= 0.80:
        return best
    return None


# ════════════════════════════════════════════════════════════
# G.3 FASE E — IMPORT PDF PAGHE: ELAB (costo consuntivo) + F24 (versamenti)
# ════════════════════════════════════════════════════════════
# Marco 2026-05-16: oltre al LUL già importato (buste paga PDF), ogni mese
# carichiamo anche ELAB (riepilogo costi azienda) e F24 (versamenti).
#
# Flusso:
#   1. Marco apre /dipendenti/buste-paga, click "Carica ELAB / F24"
#   2. Drag&drop 1-N file PDF (anche misti ELAB+F24)
#   3. Backend rileva il tipo per ogni file, chiama il parser appropriato,
#      INSERT nelle tabelle (dipendenti_costo_consuntivo per ELAB, f24_versamenti
#      per F24)
#   4. Ritorna riepilogo: file/tipo/periodo/righe-inserite
#
# Anti-doppio:
#   - dipendenti_costo_consuntivo ha UNIQUE su (anno, mese, matricola): re-import
#     stesso ELAB → INSERT OR REPLACE su matricola, no duplicati.
#   - f24_versamenti: usa raggruppamento_id che include fonte_hash; re-import
#     stesso F24 → DELETE precedente + INSERT (idempotente per hash).
# ════════════════════════════════════════════════════════════


def _detect_pdf_type(content: bytes) -> str:
    """Rileva se il PDF è LUL / ELAB / F24 dal contenuto.
    Scansiona FINO A 10 pagine (l'ELAB ha "COSTO CONSUNTIVO" in pagina 8).
    Ritorna 'ELAB' | 'F24' | 'LUL' | 'UNKNOWN'."""
    # Keyword multi-pattern per riconoscimento robusto.
    # ATTENZIONE: "FIL. DIPENDENTI" e "POSIZIONE INAIL" appaiono ANCHE nel
    # LUL → NON usarle come marker ELAB (ambiguità).
    # ELAB ha keyword univoche di pagine specifiche:
    ELAB_KEYWORDS = (
        "COSTO CONSUNTIVO",             # sezione pag.8 ELAB
        "C O S T O",                    # idem, distanziato a lettere
        "DATI USO AMMINISTRATIVO",      # pag.2 ELAB — assente nel LUL
        "RIEPILOGO PAGHE E CONTRIBUTI", # pag.3+ ELAB — assente nel LUL
        "R I E P I L O G O",            # idem, distanziato
    )
    F24_KEYWORDS = (
        "MOD. F24",
        "MODELLO DI PAGAMENTO",
        "DELEGA IRREVOCABILE",
        "SEZIONE ERARIO",               # presente solo in F24
    )
    # LUL: "MENSILITA'" è univoco (header tabella cedolino), così come
    # "CARTEL." (cartellino unità produttiva).
    LUL_KEYWORDS = (
        "LIBRO UNICO",
        "MENSILITA'",                   # header tab. cedolino LUL
        "CARTEL.",                      # "CARTEL. UNITA' PRODUTTIVA"
        "CEDOLINO",
        "BUSTA PAGA",
    )
    try:
        import pdfplumber
        import io
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            # Scansiona fino a 10 pagine (ELAB ha COSTO CONSUNTIVO in pag.8)
            sample_text = ""
            for page in pdf.pages[:10]:
                sample_text += (page.extract_text() or "") + "\n"
            sample_upper = sample_text.upper()
            # F24 check PRIMA di ELAB: il template F24 contiene "SEZIONE ERARIO"
            # che è una sezione vuota anche, ma il bollo "MOD. F24" è univoco.
            if any(k in sample_upper for k in F24_KEYWORDS):
                return "F24"
            if any(k in sample_upper for k in ELAB_KEYWORDS):
                return "ELAB"
            if any(k in sample_upper for k in LUL_KEYWORDS):
                return "LUL"
        return "UNKNOWN"
    except Exception:
        return "UNKNOWN"


def _import_elab_to_db(parsed: dict, dip_conn) -> dict:
    """Inserisce i dati di un ELAB parsato in dipendenti_costo_consuntivo.
    Cerca dipendente_id via fuzzy match su nome.
    Anti-doppio: UNIQUE (anno, mese, matricola) → INSERT OR REPLACE.
    Ritorna {inserted, replaced, skipped, dipendenti_matched, dipendenti_not_matched}.
    """
    anno = parsed.get("anno")
    mese = parsed.get("mese")
    if anno is None or mese is None:
        return {"error": "anno/mese non estratti dal PDF"}

    fonte = parsed.get("fonte_pdf")
    fonte_hash = parsed.get("fonte_hash")
    inail_mese = parsed.get("inail_mese")

    cur = dip_conn.cursor()
    inserted = 0
    matched = 0
    not_matched = []

    # 1. Righe per ogni dipendente
    for dip_row in parsed.get("dipendenti", []):
        cognome_nome = dip_row.get("cognome_nome") or ""
        matricola = dip_row.get("matricola")
        # G.3 Fase E: match dedicato per ELAB (include ex dipendenti + cognomi
        # multi-token. Vedi `_match_dipendente_consuntivo`).
        dip = _match_dipendente_consuntivo(dip_conn, cognome_nome)
        dipendente_id = dip["id"] if dip else None
        if dipendente_id:
            matched += 1
        else:
            not_matched.append(f"{matricola or '?'} {cognome_nome}")

        cur.execute("""
            INSERT OR REPLACE INTO dipendenti_costo_consuntivo
            (anno, mese, dipendente_id, matricola, cognome_nome,
             ore_lavorate, retribuzione_lorda, contributi_lordo,
             ore_straord, retribuzione_straord, contributi_straord,
             ratei_importo, contributi_su_ratei, tfr_maturato,
             inail_mese, costo_totale, fonte_pdf, fonte_hash, importato_il)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            anno, mese, dipendente_id, matricola, cognome_nome,
            dip_row.get("ore_lavorate"),
            dip_row.get("retribuzione_lorda"),
            dip_row.get("contributi_lordo"),
            dip_row.get("ore_straord"),
            dip_row.get("retribuzione_straord"),
            dip_row.get("contributi_straord"),
            dip_row.get("ratei_importo"),
            dip_row.get("contributi_su_ratei"),
            dip_row.get("tfr_maturato"),
            None,  # inail_mese su righe dipendente è NULL (sta sulla riga AZIENDA)
            dip_row.get("costo_totale"),
            fonte, fonte_hash,
        ))
        inserted += 1

    # 2. Riga sintetica AZIENDA per INAIL totale azienda (se disponibile)
    if inail_mese is not None and inail_mese > 0:
        cur.execute("""
            INSERT OR REPLACE INTO dipendenti_costo_consuntivo
            (anno, mese, dipendente_id, matricola, cognome_nome,
             costo_totale, inail_mese, fonte_pdf, fonte_hash, importato_il)
            VALUES (?, ?, NULL, 'AZIENDA', 'INAIL azienda', 0, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (anno, mese, inail_mese, fonte, fonte_hash))
        inserted += 1

    dip_conn.commit()
    return {
        "tipo": "ELAB",
        "fonte": fonte,
        "periodo": f"{mese:02d}/{anno}",
        "righe_inserite": inserted,
        "dipendenti_matched": matched,
        "dipendenti_not_matched": not_matched,
        "warnings": parsed.get("warnings", []),
    }


def _import_f24_to_db(parsed: dict, fc_conn) -> dict:
    """Inserisce i dati di un F24 parsato in f24_versamenti.
    raggruppamento_id = '<fonte_hash>_<pagina>' per legare i tributi della
    stessa delega F24.
    Anti-doppio: DELETE precedente same fonte_hash + INSERT (idempotente).
    """
    fonte = parsed.get("fonte_pdf")
    fonte_hash = parsed.get("fonte_hash")
    cur = fc_conn.cursor()

    # Anti-doppio: cancella tutto ciò che proviene da questo PDF (stesso hash)
    cur.execute("DELETE FROM f24_versamenti WHERE fonte_hash = ?", (fonte_hash,))
    deleted = cur.rowcount

    inserted = 0
    periodi_competenza = set()

    for delega in parsed.get("deleghe", []):
        pagina = delega.get("pagina_pdf")
        raggr = f"{fonte_hash}_p{pagina}"
        data_scad = delega.get("data_scadenza")
        anno_comp = delega.get("anno_competenza")
        mese_comp = delega.get("mese_competenza")
        if anno_comp and mese_comp:
            periodi_competenza.add(f"{mese_comp:02d}/{anno_comp}")

        for riga in delega.get("righe", []):
            cur.execute("""
                INSERT INTO f24_versamenti
                (raggruppamento_id, data_scadenza, anno_competenza, mese_competenza,
                 sezione, codice_tributo, descrizione_tributo,
                 periodo_rif_anno, periodo_rif_mese,
                 codice_sede, matricola_inps, codice_regione, codice_comune, codice_ente,
                 importo_debito, importo_credito, saldo,
                 fonte_pdf, fonte_hash, pagina_pdf, importato_il)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                raggr, data_scad, anno_comp, mese_comp,
                riga.get("sezione"), riga.get("codice_tributo"), riga.get("descrizione_tributo"),
                riga.get("periodo_rif_anno"), riga.get("periodo_rif_mese"),
                riga.get("codice_sede"), riga.get("matricola_inps"),
                riga.get("codice_regione"), riga.get("codice_comune"), riga.get("codice_ente"),
                riga.get("importo_debito") or 0,
                riga.get("importo_credito") or 0,
                riga.get("saldo"),
                fonte, fonte_hash, pagina,
            ))
            inserted += 1

    fc_conn.commit()
    return {
        "tipo": "F24",
        "fonte": fonte,
        "deleghe": len(parsed.get("deleghe", [])),
        "righe_inserite": inserted,
        "righe_riemesse": deleted,
        "periodi_competenza": sorted(periodi_competenza),
        "warnings": parsed.get("warnings", []),
    }


def _salva_pdf_f24(content: bytes, filename: str, parsed: dict) -> Optional[str]:
    """Conserva il PDF F24 negli upload del locale: f24/<anno>/<hash12>_<nome>.
    Fuori da /uploads pubblico (aperto solo per menu_carta): si scarica dal
    endpoint autenticato /dipendenti/buste-paga/f24/{hash}/pdf."""
    try:
        from app.utils.uploads import ensure_subdir
        scad = next((d.get("data_scadenza") for d in parsed.get("deleghe", []) if d.get("data_scadenza")), None)
        anno = (scad or date.today().isoformat())[:4]
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", filename or "f24.pdf")
        dest = ensure_subdir("f24", anno) / f"{parsed['fonte_hash'][:12]}_{safe}"
        if not dest.exists():
            dest.write_bytes(content)
        return str(dest)
    except Exception as exc:  # il PDF è un di più: l'import non si ferma
        print(f"[F24] PDF non salvato: {exc}")
        return None


@router.get("/buste-paga/f24/{fonte_hash}/pdf")
def scarica_pdf_f24(fonte_hash: str, current_user=Depends(get_current_user)):
    """PDF dell'F24 importato (link 📄 delle rate F24 nello Scadenzario).
    Admin e contabile: è il documento di un pagamento, non dati personali."""
    verifica_ruoli(current_user, "admin", "contabile", cosa="il PDF dell'F24")
    if not re.fullmatch(r"[0-9a-f]{64}", fonte_hash or ""):
        raise HTTPException(400, "Riferimento F24 non valido")
    import sqlite3 as _sq
    conn = _sq.connect(_FOODCOST_DB)
    try:
        row = conn.execute(
            "SELECT file_path, fonte_pdf FROM f24_deleghe WHERE fonte_hash = ? AND file_path IS NOT NULL LIMIT 1",
            (fonte_hash,)).fetchone()
    finally:
        conn.close()
    if not row or not os.path.isfile(row[0]):
        raise HTTPException(404, "PDF dell'F24 non trovato: ricaricalo dall'import ELAB / F24")
    return FileResponse(row[0], filename=row[1] or "F24.pdf", media_type="application/pdf")


@router.post("/buste-paga/import-paghe-pdf")
async def import_paghe_pdf(
    files: list[UploadFile] = File(...),
    current_user=Depends(get_current_user),
):
    """
    G.3 Fase E — Import PDF paghe: accetta uno o più PDF (ELAB o F24, anche misti)
    e li importa nelle tabelle dedicate.

    Flow:
      - Per ogni file: detect tipo (ELAB / F24 / LUL / UNKNOWN) dalle prime pagine
      - Per ELAB: chiama elab_parser → INSERT in dipendenti_costo_consuntivo
        + riga sintetica AZIENDA per INAIL del mese
      - Per F24: chiama f24_parser → INSERT in f24_versamenti
      - Per LUL: NOT IMPLEMENTED qui (usa endpoint legacy /buste-paga/anteprima-pdf)
      - Per UNKNOWN: skip + warning

    Ritorna riepilogo aggregato: { results: [...], summary: {tot_files, tot_ok, tot_err} }
    Anti-doppio: gestito a livello DB (UNIQUE su ELAB, DELETE+INSERT per F24).

    NB: chi tocca questo endpoint, ricordi che `dipendenti_costo_consuntivo`
    vive in dipendenti.sqlite3 e `f24_versamenti` in foodcost.db.
    """
    _require_admin(current_user, "l'import paghe")
    import sqlite3
    from pathlib import Path as _Path
    from app.utils.locale_data import locale_data_path

    if not files:
        raise HTTPException(400, "Nessun file fornito")

    # Connessioni necessarie
    dip_conn = get_dipendenti_conn()
    fc_path = locale_data_path("foodcost.db")
    fc_conn = sqlite3.connect(fc_path)
    fc_conn.row_factory = sqlite3.Row

    results = []
    tot_ok = 0
    tot_err = 0

    try:
        for f in files:
            filename = f.filename or "?"
            try:
                content = await f.read()
                if not content:
                    results.append({"file": filename, "error": "file vuoto"})
                    tot_err += 1
                    continue

                tipo = _detect_pdf_type(content)

                if tipo == "ELAB":
                    # Scrivi temporaneamente su disco (i parser leggono da path)
                    import tempfile
                    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                        tmp.write(content)
                        tmp_path = tmp.name
                    try:
                        from app.services.elab_parser import parse_elab_pdf
                        parsed = parse_elab_pdf(tmp_path)
                        # Override fonte_pdf col nome originale (non il tmp)
                        parsed["fonte_pdf"] = filename
                        r = _import_elab_to_db(parsed, dip_conn)
                        r["file"] = filename
                        results.append(r)
                        tot_ok += 1
                    finally:
                        try:
                            _Path(tmp_path).unlink(missing_ok=True)
                        except Exception:
                            pass

                elif tipo == "F24":
                    import tempfile
                    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                        tmp.write(content)
                        tmp_path = tmp.name
                    try:
                        from app.services.f24_parser import parse_f24_pdf
                        parsed = parse_f24_pdf(tmp_path)
                        parsed["fonte_pdf"] = filename
                        r = _import_f24_to_db(parsed, fc_conn)
                        r["file"] = filename
                        r["tipo_f24"] = parsed.get("tipo_f24")
                        r["saldo_da_pagare"] = parsed.get("saldo_da_pagare")
                        # 2026-10-16: PDF conservato + rate nello Scadenzario CG
                        # (servizio platform, regola 4: niente scritture cg_* qui)
                        file_path = _salva_pdf_f24(content, filename, parsed)
                        from app.services.f24_scadenzario_service import registra_f24
                        r["scadenzario"] = registra_f24(
                            fc_conn, parsed, file_path,
                            f"/dipendenti/buste-paga/f24/{parsed['fonte_hash']}/pdf",
                        )
                        fc_conn.commit()
                        results.append(r)
                        tot_ok += 1
                    finally:
                        try:
                            _Path(tmp_path).unlink(missing_ok=True)
                        except Exception:
                            pass

                elif tipo == "LUL":
                    results.append({
                        "file": filename,
                        "tipo": "LUL",
                        "skipped": True,
                        "note": "Per importare un LUL usa l'endpoint Anteprima Cedolini (flusso esistente).",
                    })

                else:
                    results.append({
                        "file": filename,
                        "tipo": "UNKNOWN",
                        "skipped": True,
                        "note": "Tipo PDF non riconosciuto (atteso: ELAB / F24 / LUL).",
                    })

            except Exception as exc:
                results.append({"file": filename, "error": str(exc)})
                tot_err += 1

    finally:
        dip_conn.close()
        fc_conn.close()

    return {
        "results": results,
        "summary": {
            "tot_files": len(files),
            "tot_ok": tot_ok,
            "tot_err": tot_err,
            "tot_skipped": len([r for r in results if r.get("skipped")]),
        },
    }


@router.get("/costi-mensili")
def costi_mensili(
    anno: int = Query(default=None, ge=2020, le=2100),
    mese: int = Query(default=None, ge=1, le=12),
    current_user=Depends(get_current_user),
):
    """G.3 Fase E (E.8) — Vista "Costi mensili" per il modulo Dipendenti.
    Ritorna per (anno, mese):
      - totali aggregati (lordo, contributi ditta, ratei, TFR, INAIL, costo_totale)
      - lista dipendenti del mese con costo per persona
      - F24 versato del mese (raggruppato per sezione)
      - cross-check coerenza ELAB vs F24 (somma INPS ELAB = DM10 F24?)

    Se anno/mese non passati → mese corrente.
    Se per il mese non c'è ELAB → ritorna `costo_consuntivo=null` (UI mostrerà "non importato").
    """
    _require_admin(current_user, "i costi del personale")
    from datetime import date as _date
    import sqlite3
    from app.utils.locale_data import locale_data_path

    oggi = _date.today()
    anno = anno or oggi.year
    mese = mese or oggi.month

    dip_conn = get_dipendenti_conn()
    fc_path = locale_data_path("foodcost.db")
    fc_conn = sqlite3.connect(fc_path)
    fc_conn.row_factory = sqlite3.Row

    try:
        # ── 1. Costo consuntivo dipendenti dal ELAB ──
        costo_consuntivo = None
        tbl = dip_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name='dipendenti_costo_consuntivo'"
        ).fetchone()
        if tbl is not None:
            dipendenti_rows = dip_conn.execute("""
                SELECT id, matricola, cognome_nome, dipendente_id, ore_lavorate,
                       retribuzione_lorda, contributi_lordo,
                       ratei_importo, contributi_su_ratei, tfr_maturato,
                       inail_mese, costo_totale, fonte_pdf
                FROM dipendenti_costo_consuntivo
                WHERE anno = ? AND mese = ?
                ORDER BY
                    CASE WHEN COALESCE(matricola, '') = 'AZIENDA' THEN 1 ELSE 0 END,
                    costo_totale DESC, matricola
            """, (anno, mese)).fetchall()

            if dipendenti_rows:
                dip_only = [d for d in dipendenti_rows
                            if (d["matricola"] or "").upper() != "AZIENDA"]
                inail_row = next(
                    (d for d in dipendenti_rows
                     if (d["matricola"] or "").upper() == "AZIENDA"),
                    None
                )
                totali = {
                    "lordo": sum(d["retribuzione_lorda"] or 0 for d in dip_only),
                    "contributi_lordo": sum(d["contributi_lordo"] or 0 for d in dip_only),
                    "ratei": sum(d["ratei_importo"] or 0 for d in dip_only),
                    "contributi_su_ratei": sum(d["contributi_su_ratei"] or 0 for d in dip_only),
                    "tfr_maturato": sum(d["tfr_maturato"] or 0 for d in dip_only),
                    "inail": (inail_row["inail_mese"] if inail_row else 0) or 0,
                    "costo_totale_dipendenti": sum(d["costo_totale"] or 0 for d in dip_only),
                }
                totali["costo_totale_azienda"] = (
                    totali["costo_totale_dipendenti"] + totali["inail"]
                )
                costo_consuntivo = {
                    "totali": {k: round(v, 2) for k, v in totali.items()},
                    "n_dipendenti": len(dip_only),
                    "dipendenti": [
                        {
                            "id": d["id"],
                            "matricola": d["matricola"],
                            "cognome_nome": d["cognome_nome"],
                            "dipendente_id": d["dipendente_id"],
                            "ore_lavorate": d["ore_lavorate"],
                            "retribuzione_lorda": d["retribuzione_lorda"],
                            "contributi_lordo": d["contributi_lordo"],
                            "ratei_importo": d["ratei_importo"],
                            "contributi_su_ratei": d["contributi_su_ratei"],
                            "tfr_maturato": d["tfr_maturato"],
                            "costo_totale": d["costo_totale"],
                        }
                        for d in dip_only
                    ],
                    "fonte_pdf": (dipendenti_rows[0]["fonte_pdf"] if dipendenti_rows else None),
                }

        # ── 2. F24 del mese (per anno_competenza/mese_competenza) ──
        f24 = None
        tbl_f24 = fc_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='f24_versamenti'"
        ).fetchone()
        if tbl_f24 is not None:
            righe_f24 = fc_conn.execute("""
                SELECT raggruppamento_id, data_scadenza, sezione, codice_tributo,
                       descrizione_tributo, periodo_rif_anno, periodo_rif_mese,
                       codice_sede, matricola_inps, codice_regione, codice_comune,
                       importo_debito, importo_credito, saldo, fonte_pdf, pagina_pdf
                FROM f24_versamenti
                WHERE anno_competenza = ? AND mese_competenza = ?
                ORDER BY sezione, codice_tributo, periodo_rif_anno, periodo_rif_mese
            """, (anno, mese)).fetchall()

            if righe_f24:
                # Aggrega per sezione
                per_sezione: dict[str, dict] = {}
                for r in righe_f24:
                    sez = r["sezione"]
                    if sez not in per_sezione:
                        per_sezione[sez] = {"sezione": sez, "righe": [],
                                            "tot_debito": 0.0, "tot_credito": 0.0}
                    per_sezione[sez]["righe"].append(dict(r))
                    per_sezione[sez]["tot_debito"] += r["importo_debito"] or 0
                    per_sezione[sez]["tot_credito"] += r["importo_credito"] or 0

                # Saldo totale
                saldo_tot = sum(
                    (r["saldo"] or 0) for r in righe_f24
                )

                # Raggruppa per delega (per scadenza UI)
                deleghe = {}
                for r in righe_f24:
                    rid = r["raggruppamento_id"]
                    if rid not in deleghe:
                        deleghe[rid] = {
                            "raggruppamento_id": rid,
                            "data_scadenza": r["data_scadenza"],
                            "fonte_pdf": r["fonte_pdf"],
                            "pagina_pdf": r["pagina_pdf"],
                            "saldo": 0.0,
                        }
                    deleghe[rid]["saldo"] += r["saldo"] or 0

                f24 = {
                    "per_sezione": [
                        {**v, "tot_debito": round(v["tot_debito"], 2),
                         "tot_credito": round(v["tot_credito"], 2)}
                        for v in per_sezione.values()
                    ],
                    "deleghe": [
                        {**d, "saldo": round(d["saldo"], 2)}
                        for d in deleghe.values()
                    ],
                    "saldo_totale": round(saldo_tot, 2),
                    "n_righe": len(righe_f24),
                }

        # ── 3. Cross-check: somma contributi ELAB (lordo+ratei) vs DM10 F24 ──
        crosscheck = None
        if costo_consuntivo and f24:
            contributi_elab = (
                costo_consuntivo["totali"]["contributi_lordo"] +
                costo_consuntivo["totali"]["contributi_su_ratei"]
            )
            # Trova totale DM10 nel F24 (sezione INPS, codice DM10)
            dm10_f24 = 0.0
            for sez in f24["per_sezione"]:
                if sez["sezione"] == "INPS":
                    for r in sez["righe"]:
                        if r["codice_tributo"] == "DM10":
                            dm10_f24 += r["importo_debito"] or 0
            crosscheck = {
                "contributi_elab": round(contributi_elab, 2),
                "dm10_f24": round(dm10_f24, 2),
                "delta": round(contributi_elab - dm10_f24, 2),
                # Tolleranza: differenza < 5€ ok (arrotondamenti)
                "match": abs(contributi_elab - dm10_f24) < 5.0,
            }

        return {
            "anno": anno,
            "mese": mese,
            "costo_consuntivo": costo_consuntivo,
            "f24": f24,
            "crosscheck": crosscheck,
        }

    finally:
        dip_conn.close()
        fc_conn.close()


@router.get("/buste-paga/stato-import-mensile")
def stato_import_mensile_paghe(
    anno: int = Query(default=None, ge=2020, le=2100),
    current_user=Depends(get_current_user),
):
    """G.3 Fase E — Stato import mensile dei 3 PDF paghe per l'anno richiesto.
    Ritorna, per ogni mese 1..12:
      - lul:  numero cedolini in `buste_paga` per (anno, mese) — è il LUL già importato
      - elab: 1 se esiste almeno una riga dipendente (matricola != 'AZIENDA') in
              `dipendenti_costo_consuntivo` per (anno, mese), 0 altrimenti
      - elab_inail: 1 se esiste la riga sintetica AZIENDA (INAIL) per il mese
      - f24:  numero righe in `f24_versamenti` con `mese_competenza = X` AND `anno_competenza = anno`
    Schema risposta: {anno, mesi: [{mese, lul, elab, elab_inail, f24}, ...],
                      elab_non_abbinati: [{cognome_nome, righe, dal, al}, ...]}
    """
    _require_admin(current_user, "l'import paghe")
    from datetime import date as _date
    from pathlib import Path as _Path
    import sqlite3
    from app.utils.locale_data import locale_data_path

    anno = anno or _date.today().year

    dip_conn = get_dipendenti_conn()
    fc_path = locale_data_path("foodcost.db")
    fc_conn = sqlite3.connect(fc_path)
    fc_conn.row_factory = sqlite3.Row

    try:
        # Conteggi LUL (buste_paga)
        lul_per_mese = {}
        for r in dip_conn.execute(
            "SELECT mese, COUNT(*) AS n FROM buste_paga WHERE anno = ? GROUP BY mese",
            (anno,)
        ).fetchall():
            lul_per_mese[r["mese"]] = r["n"]

        # Conteggi ELAB (escludendo righe AZIENDA per il count "dipendenti")
        elab_dip_per_mese = {}
        elab_inail_per_mese = {}
        # Tabella potrebbe non esistere su DB legacy
        tbl = dip_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name='dipendenti_costo_consuntivo'"
        ).fetchone()
        if tbl is not None:
            for r in dip_conn.execute("""
                SELECT mese, COUNT(*) AS n
                FROM dipendenti_costo_consuntivo
                WHERE anno = ? AND COALESCE(matricola, '') != 'AZIENDA'
                GROUP BY mese
            """, (anno,)).fetchall():
                elab_dip_per_mese[r["mese"]] = r["n"]
            for r in dip_conn.execute("""
                SELECT mese FROM dipendenti_costo_consuntivo
                WHERE anno = ? AND COALESCE(matricola, '') = 'AZIENDA'
            """, (anno,)).fetchall():
                elab_inail_per_mese[r["mese"]] = 1

        # Conteggi F24 (per mese_competenza)
        f24_per_mese = {}
        tbl = fc_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='f24_versamenti'"
        ).fetchone()
        if tbl is not None:
            for r in fc_conn.execute("""
                SELECT mese_competenza AS mese, COUNT(*) AS n
                FROM f24_versamenti
                WHERE anno_competenza = ?
                  AND mese_competenza IS NOT NULL
                GROUP BY mese_competenza
            """, (anno,)).fetchall():
                f24_per_mese[r["mese"]] = r["n"]

        # Costruisce array completo 1..12
        mesi = []
        for m in range(1, 13):
            mesi.append({
                "mese": m,
                "lul": lul_per_mese.get(m, 0),
                "elab": elab_dip_per_mese.get(m, 0),
                "elab_inail": elab_inail_per_mese.get(m, 0),
                "f24": f24_per_mese.get(m, 0),
            })

        # 2026-12-12: righe ELAB rimaste senza dipendente, di QUALSIASI anno (l'azione
        # «Abbina o crea i mancanti» lavora su tutte). Serve a far comparire il pulsante
        # in Impostazioni › Stato import paghe solo quando c'è qualcosa da sistemare.
        elab_non_abbinati = []
        if dip_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name='dipendenti_costo_consuntivo'"
        ).fetchone() is not None:
            for r in dip_conn.execute("""
                SELECT cognome_nome, COUNT(*) AS righe,
                       MIN(anno * 100 + mese) AS dal, MAX(anno * 100 + mese) AS al
                FROM dipendenti_costo_consuntivo
                WHERE dipendente_id IS NULL AND COALESCE(matricola, '') != 'AZIENDA'
                GROUP BY cognome_nome ORDER BY cognome_nome
            """).fetchall():
                elab_non_abbinati.append({
                    "cognome_nome": r["cognome_nome"], "righe": r["righe"],
                    "dal": f"{r['dal'] % 100:02d}/{r['dal'] // 100}",
                    "al": f"{r['al'] % 100:02d}/{r['al'] // 100}",
                })

        return {"anno": anno, "mesi": mesi, "elab_non_abbinati": elab_non_abbinati}
    finally:
        dip_conn.close()
        fc_conn.close()


@router.post("/buste-paga/auto-create-mancanti")
def auto_create_dipendenti_mancanti(
    current_user=Depends(get_current_user),
):
    """G.3.1c — Crea automaticamente in anagrafica `dipendenti` i placeholder
    per ogni cognome_nome distinto presente in `dipendenti_costo_consuntivo`
    con `dipendente_id IS NULL` (escluse righe AZIENDA).

    Strategia:
      - Raggruppa per (matricola, cognome_nome) distinte
      - Per ogni gruppo: ricontrolla _match_dipendente_consuntivo (può aver
        cambiato risultato dopo le ultime creazioni); se ancora None crea
        placeholder con:
          codice = "DIP-ELAB-<matricola>"
          cognome = primo token, nome = resto
          ruolo = "Auto-creato da ELAB"
          attivo = 0
          note = "Placeholder creato auto da import ELAB <fonte>"
      - UPDATE dei record `dipendenti_costo_consuntivo` orfani col nuovo id

    Ritorna {creati: [...], record_collegati, ancora_orfani}.
    """
    _require_admin(current_user, "l'import paghe")
    conn = get_dipendenti_conn()
    creati = []
    record_collegati = 0
    ancora_orfani = []
    try:
        # Raggruppa orfani per cognome_nome + matricola
        orfani = conn.execute("""
            SELECT id, matricola, cognome_nome, fonte_pdf
            FROM dipendenti_costo_consuntivo
            WHERE dipendente_id IS NULL
              AND COALESCE(matricola, '') != 'AZIENDA'
        """).fetchall()

        # Mappa: (matricola, cognome_nome) → primo record di esempio
        gruppi: dict[tuple, dict] = {}
        for r in orfani:
            key = (r["matricola"] or "", (r["cognome_nome"] or "").strip().upper())
            if key not in gruppi:
                gruppi[key] = {"sample": r, "ids": []}
            gruppi[key]["ids"].append(r["id"])

        for (matricola, cognome_nome_upper), data in gruppi.items():
            sample = data["sample"]
            ids = data["ids"]

            # Riprova il match prima di creare (può essere cambiato)
            dip = _match_dipendente_consuntivo(conn, sample["cognome_nome"] or "")
            if dip:
                # Match riuscito → solo update
                conn.execute(
                    "UPDATE dipendenti_costo_consuntivo SET dipendente_id = ? "
                    "WHERE id IN (" + ",".join(["?"] * len(ids)) + ")",
                    [dip["id"], *ids]
                )
                record_collegati += len(ids)
                continue

            # Crea placeholder
            parts = (sample["cognome_nome"] or "").strip().upper().split()
            if not parts:
                ancora_orfani.append({"matricola": matricola, "motivo": "cognome_nome vuoto"})
                continue
            new_cognome = parts[0].title()
            new_nome = " ".join(p.title() for p in parts[1:]) if len(parts) > 1 else "—"
            codice = f"DIP-ELAB-{matricola}" if matricola else f"DIP-ELAB-NULL-{len(creati)}"

            # Verifica unicità codice (per non rompere UNIQUE constraint)
            esiste = conn.execute(
                "SELECT id FROM dipendenti WHERE codice = ?", (codice,)
            ).fetchone()
            if esiste:
                # Codice già usato → aggiungi suffix random
                import random
                codice = f"{codice}-{random.randint(100, 999)}"

            cur = conn.execute("""
                INSERT INTO dipendenti
                (codice, cognome, nome, ruolo, attivo, created_at, updated_at, note, giorno_paga)
                VALUES (?, ?, ?, 'Auto-creato da ELAB', 0,
                        CURRENT_TIMESTAMP, CURRENT_TIMESTAMP,
                        ?, ?)
            """, (codice, new_cognome, new_nome,
                  f"Placeholder creato auto da import ELAB ({sample['fonte_pdf']}) — matricola paghe {matricola}",
                  _giorno_paga_default(conn)))
            new_id = cur.lastrowid

            # Update tutti i record di questo gruppo
            conn.execute(
                "UPDATE dipendenti_costo_consuntivo SET dipendente_id = ? "
                "WHERE id IN (" + ",".join(["?"] * len(ids)) + ")",
                [new_id, *ids]
            )
            record_collegati += len(ids)
            creati.append({
                "id": new_id,
                "codice": codice,
                "cognome_nome": f"{new_cognome} {new_nome}".strip(),
                "matricola": matricola,
                "record_collegati": len(ids),
            })

        conn.commit()
        return {
            "creati": creati,
            "record_collegati": record_collegati,
            "ancora_orfani": ancora_orfani,
        }
    finally:
        conn.close()


@router.post("/buste-paga/rematch-consuntivo")
def rematch_dipendenti_consuntivo(
    current_user=Depends(get_current_user),
):
    """G.3 Fase E — Re-match dipendente_id su record `dipendenti_costo_consuntivo`
    con `dipendente_id IS NULL`. Da chiamare dopo aver migliorato la funzione
    di match (`_match_dipendente_consuntivo`) o dopo aver creato/riattivato
    dipendenti che erano "ex" al momento dell'import.

    Ritorna {tentati, abbinati_ora, ancora_null}.
    Esclude le righe sintetiche AZIENDA (matricola='AZIENDA', dipendente_id resta NULL).
    """
    _require_admin(current_user, "l'import paghe")
    conn = get_dipendenti_conn()
    try:
        # Tutti i record orfani (escluse righe sintetiche AZIENDA)
        orfani = conn.execute("""
            SELECT id, cognome_nome
            FROM dipendenti_costo_consuntivo
            WHERE dipendente_id IS NULL
              AND COALESCE(matricola, '') != 'AZIENDA'
        """).fetchall()
        tentati = len(orfani)
        abbinati = 0
        non_abbinati = []
        for r in orfani:
            dip = _match_dipendente_consuntivo(conn, r["cognome_nome"] or "")
            if dip:
                conn.execute(
                    "UPDATE dipendenti_costo_consuntivo SET dipendente_id = ? WHERE id = ?",
                    (dip["id"], r["id"])
                )
                abbinati += 1
            else:
                non_abbinati.append(r["cognome_nome"])
        conn.commit()
        return {
            "tentati": tentati,
            "abbinati_ora": abbinati,
            "ancora_non_abbinati": non_abbinati,
        }
    finally:
        conn.close()


# ============================================================
# FINE FILE
# ============================================================

