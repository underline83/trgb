# @version: v1.7-invariante-matrice
# -*- coding: utf-8 -*-
"""
Tre Gobbi — Database Vini (Magazzino)
File: app/models/vini_magazzino_db.py

Gestisce:
- Tabella principale vini_magazzino
- Movimenti di magazzino (vini_magazzino_movimenti)
- Note per vino (vini_magazzino_note)

In v1.2:
- Aggiunto indice UNIQUE su id_excel per proteggere l'ID "storico" dal DB carta
- Aggiunta funzione upsert_vino_from_carta(data) per sincronizzare anagrafica/prezzi
  da app/data/vini.sqlite3 senza toccare giacenze, movimenti, note interne.
"""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any

from app.utils.locale_data import locale_data_path

# R6.5 — path tenant-aware. Modulo: vini.
DB_MAG_PATH = locale_data_path("vini_magazzino.sqlite3")


def get_magazzino_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_MAG_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    # Fix 1.11 (sessione 51) — WAL + synchronous NORMAL per resistere a SIGTERM
    # mid-write e prevenire corruzioni dello sqlite_master come nei tre incidenti
    # del 2026-04-20. WAL persiste nell'header del file, gli altri pragma sono
    # per-connessione e vanno settati ad ogni apertura.
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------
# STORICO PREZZI — helper privato (Fase 6, sessione 2026-04-20)
# ---------------------------------------------------------
# Campi prezzo tracciati nello storico. Se vuoi aggiungerne altri, aggiorna
# ANCHE il CHECK constraint su vini_prezzi_storico.campo e la migrazione.
_PREZZI_TRACCIATI = ("EURO_LISTINO", "PREZZO_CARTA", "PREZZO_CALICE", "SCONTO")


def _num_or_none(val: Any) -> Optional[float]:
    """Normalizza valore prezzo per confronto: None/'' → None, altrimenti float."""
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _log_prezzi_cambiati_conn(
    cur: sqlite3.Cursor,
    vino_id: int,
    vecchi: Dict[str, Any],
    nuovi: Dict[str, Any],
    utente: Optional[str] = None,
    origine: Optional[str] = None,
    note: Optional[str] = None,
) -> int:
    """
    Inserisce righe in vini_prezzi_storico per ogni campo prezzo cambiato.
    Usa il cursor passato (stessa connessione/transazione del chiamante).
    NON fa commit. Ritorna il numero di righe inserite.

    - `vecchi`: dict con i valori PRIMA dell'UPDATE (chiave = nome campo).
    - `nuovi`:  dict con i valori DOPO  l'UPDATE  (chiave = nome campo).
    - Solo campi presenti in `nuovi` vengono confrontati.
    - Delta < 0.01 considerato invariato (tolleranza arrotondamenti).
    - Campi NULL → numerico considerati cambio; numerico → NULL pure.
    """
    now = _now_iso()
    inserted = 0
    for campo in _PREZZI_TRACCIATI:
        if campo not in nuovi:
            continue  # campo non toccato in questa UPDATE
        v_prima = _num_or_none(vecchi.get(campo))
        v_dopo = _num_or_none(nuovi.get(campo))
        # Entrambi None → invariato
        if v_prima is None and v_dopo is None:
            continue
        # Uno dei due None → cambio
        if v_prima is None or v_dopo is None:
            pass  # log
        else:
            if abs(v_dopo - v_prima) < 0.01:
                continue  # tolleranza arrotondamenti
        cur.execute(
            """INSERT INTO vini_prezzi_storico
               (vino_id, campo, valore_prima, valore_dopo, utente, origine, note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
            (vino_id, campo, v_prima, v_dopo, utente, origine, note, now),
        )
        inserted += 1
    return inserted


def _sm_exists(cur: sqlite3.Cursor, kind: str, name: str) -> bool:
    """
    True se l'oggetto (table/index) esiste già in sqlite_master.
    Regola S52-1 (sessione 52): a regime NIENTE scritture su sqlite_master
    al boot — si crea solo se manca davvero.
    """
    row = cur.execute(
        "SELECT 1 FROM sqlite_master WHERE type=? AND name=?;", (kind, name)
    ).fetchone()
    return row is not None


def _ensure_index(cur: sqlite3.Cursor, name: str, ddl: str) -> None:
    """Crea l'indice solo se manca (check esplicito su sqlite_master, S52-1)."""
    if not _sm_exists(cur, "index", name):
        cur.execute(ddl)


def init_magazzino_database() -> None:
    """
    Init idempotente del DB magazzino vini.

    Riscritto 2026-07-12 (audit modulo vini) per rispettare la regola S52-1:
    - ogni CREATE TABLE/INDEX passa da un check esplicito su sqlite_master
      (niente 'IF NOT EXISTS' che tocca sqlite_master a ogni boot);
    - la tabella legacy `vini_magazzino` NON viene più ricreata dopo il
      cutover (mig 133): il blocco legacy gira solo se `vini_bottiglie`
      non esiste ancora (DB pre-cutover o vergine) — chiude A2-02
      (zombie ricreata a ogni boot, audit 2026-06-12);
    - i bulk-fix su `vini_bottiglie` girano solo se la tabella esiste:
      prima l'UPDATE non guardato crashava il boot su DB vergine
      (finding B1, audit 2026-07-12) — l'init gira a import-time, PRIMA
      di run_migrations();
    - il probe INSERT/DELETE per il CHECK 'MODIFICA' è sostituito da
      un'ispezione del DDL in sqlite_master (niente scritture di probe);
    - per i DB nuovi le FK delle tabelle satellite puntano a
      `vini_bottiglie(id)`, allineate a scripts/bonifica_fk_vini_magazzino.py
      (le FK non sono comunque enforced: PRAGMA foreign_keys mai attivato).
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    bottiglie_ok = _sm_exists(cur, "table", "vini_bottiglie")

    # =====================================================
    # BLOCCO LEGACY — solo DB pre-cutover o vergine.
    # Post-cutover (mig 133) la tabella live è `vini_bottiglie`:
    # NON ricreare la zombie `vini_magazzino`.
    # =====================================================
    if not bottiglie_ok:
        if not _sm_exists(cur, "table", "vini_magazzino"):
            cur.execute(
                """
                CREATE TABLE vini_magazzino (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_excel        INTEGER,

                    -- Anagrafica base
                    TIPOLOGIA       TEXT NOT NULL,
                    NAZIONE         TEXT NOT NULL,
                    CODICE          TEXT,
                    REGIONE         TEXT,

                    DESCRIZIONE     TEXT NOT NULL,
                    DENOMINAZIONE   TEXT,
                    ANNATA          TEXT,
                    VITIGNI         TEXT,
                    GRADO_ALCOLICO  REAL,
                    FORMATO         TEXT,   -- es. BT, MG, DM, ecc.

                    PRODUTTORE      TEXT,
                    DISTRIBUTORE    TEXT,

                    -- Prezzi
                    PREZZO_CARTA    REAL,
                    EURO_LISTINO    REAL,
                    SCONTO          REAL,
                    NOTE_PREZZO     TEXT,

                    -- Prezzi calice
                    PREZZO_CALICE       REAL,
                    PREZZO_CALICE_MANUALE INTEGER DEFAULT 0,

                    -- Flag di visibilità / export (INTEGER 0/1, mig 124)
                    CARTA           INTEGER,
                    IPRATICO        INTEGER,
                    BIOLOGICO       INTEGER DEFAULT 0,
                    VENDITA_CALICE  INTEGER DEFAULT 0,

                    BOTTIGLIA_APERTA INTEGER DEFAULT 0,
                    DATA_APERTURA   TEXT,
                    ABBINAMENTI     TEXT,

                    -- Stato vendite / conservazione / riordino
                    STATO_VENDITA   TEXT,
                    NOTE_STATO      TEXT,

                    -- Magazzino: locazioni e quantità
                    FRIGORIFERO     TEXT,
                    QTA_FRIGO       INTEGER DEFAULT 0,

                    LOCAZIONE_1     TEXT,
                    QTA_LOC1        INTEGER DEFAULT 0,

                    LOCAZIONE_2     TEXT,
                    QTA_LOC2        INTEGER DEFAULT 0,

                    LOCAZIONE_3     TEXT,
                    QTA_LOC3        INTEGER DEFAULT 0,

                    QTA_TOTALE      INTEGER DEFAULT 0,

                    -- Metadati
                    NOTE            TEXT,
                    CREATED_AT      TEXT,
                    UPDATED_AT      TEXT
                );
                """
            )

        # Indici legacy (check esplicito, S52-1)
        _ensure_index(cur, "idx_vm_tipologia",
                      "CREATE INDEX idx_vm_tipologia ON vini_magazzino (TIPOLOGIA);")
        _ensure_index(cur, "idx_vm_regione",
                      "CREATE INDEX idx_vm_regione ON vini_magazzino (REGIONE);")
        _ensure_index(cur, "idx_vm_produttore",
                      "CREATE INDEX idx_vm_produttore ON vini_magazzino (PRODUTTORE);")
        _ensure_index(cur, "idx_vm_descrizione",
                      "CREATE INDEX idx_vm_descrizione ON vini_magazzino (DESCRIZIONE);")

        # Nuove colonne per DB esistenti (ALTER TABLE idempotente).
        for col_def in [
            "PREZZO_CALICE REAL",
            "PREZZO_CALICE_MANUALE INTEGER DEFAULT 0",
            "BIOLOGICO INTEGER DEFAULT 0",
            "VENDITA_CALICE INTEGER DEFAULT 0",
            "ABBINAMENTI TEXT",
        ]:
            col_name = col_def.split()[0]
            try:
                cur.execute(f"ALTER TABLE vini_magazzino ADD COLUMN {col_def}")
                print(f"  ✅ Colonna {col_name} aggiunta")
            except sqlite3.OperationalError:
                pass  # Già esiste

        # Indice UNIQUE su id_excel per proteggere l'ID storico (quando non NULL)
        if not _sm_exists(cur, "index", "idx_vm_id_excel_unique"):
            try:
                cur.execute(
                    "CREATE UNIQUE INDEX idx_vm_id_excel_unique "
                    "ON vini_magazzino (id_excel);"
                )
            except sqlite3.OperationalError as e:
                print("⚠️ Impossibile creare indice UNIQUE su id_excel:", e)

        # Migrazioni leggerissime (non distruttive) — solo pre-cutover
        cur.execute("PRAGMA table_info(vini_magazzino);")
        cols = [row[1] for row in cur.fetchall()]
        if "ANNATA" not in cols:
            cur.execute("ALTER TABLE vini_magazzino ADD COLUMN ANNATA TEXT;")
        if "STATO_RIORDINO" not in cols:
            # 'O' rimosso 2026-05-11 (mig 122): il CHECK vale solo per DB nuovi.
            cur.execute(
                "ALTER TABLE vini_magazzino ADD COLUMN STATO_RIORDINO TEXT "
                "CHECK (STATO_RIORDINO IN ('D','0','A','X') OR STATO_RIORDINO IS NULL);"
            )
        if "STATO_CONSERVAZIONE" not in cols:
            cur.execute(
                "ALTER TABLE vini_magazzino ADD COLUMN STATO_CONSERVAZIONE TEXT "
                "CHECK (STATO_CONSERVAZIONE IN ('1','2','3') OR STATO_CONSERVAZIONE IS NULL);"
            )
        if "ORIGINE" not in cols:
            cur.execute(
                "ALTER TABLE vini_magazzino ADD COLUMN ORIGINE TEXT "
                "CHECK (ORIGINE IN ('EXCEL','MANUALE') OR ORIGINE IS NULL) "
                "DEFAULT NULL;"
            )
        if "RAPPRESENTANTE" not in cols:
            cur.execute("ALTER TABLE vini_magazzino ADD COLUMN RAPPRESENTANTE TEXT DEFAULT '';")
            _ensure_index(cur, "idx_vm_rappresentante",
                          "CREATE INDEX idx_vm_rappresentante ON vini_magazzino (RAPPRESENTANTE);")
        if "FORZA_PREZZO" not in cols:
            cur.execute("ALTER TABLE vini_magazzino ADD COLUMN FORZA_PREZZO INTEGER DEFAULT 0;")
        if "BOTTIGLIA_APERTA" not in cols:
            cur.execute("ALTER TABLE vini_magazzino ADD COLUMN BOTTIGLIA_APERTA INTEGER DEFAULT 0;")
        if "DATA_APERTURA" not in cols:
            cur.execute("ALTER TABLE vini_magazzino ADD COLUMN DATA_APERTURA TEXT;")
        _ensure_index(cur, "idx_vm_distributore",
                      "CREATE INDEX idx_vm_distributore ON vini_magazzino (DISTRIBUTORE);")

    # =====================================================
    # BULK-FIX su vini_bottiglie — SOLO se la tabella esiste (B1).
    # Post V-H.F (mig 128) i codici sono INTEGER 0..3:
    #   0=NON_VENDERE, 1=CONTROLLARE, 2=VENDERE, 3=SPINGERE
    # =====================================================
    if bottiglie_ok:
        cur.execute("""
            UPDATE vini_bottiglie
            SET STATO_VENDITA = 2, UPDATED_AT = datetime('now')
            WHERE STATO_VENDITA IS NULL
              AND QTA_TOTALE > 0;
        """)
        cur.execute("""
            UPDATE vini_bottiglie
            SET STATO_VENDITA = 1, UPDATED_AT = datetime('now')
            WHERE STATO_VENDITA IS NULL
              AND (QTA_TOTALE IS NULL OR QTA_TOTALE = 0);
        """)

    # -----------------------------------------------------
    # TABELLE SATELLITE (check esplicito sqlite_master, S52-1).
    # FK per DB nuovi → vini_bottiglie(id), allineate alla bonifica
    # 2026-07-10 (scripts/bonifica_fk_vini_magazzino.py). Sui DB
    # esistenti il DDL storico resta com'è: FK mai enforced.
    # -----------------------------------------------------
    if not _sm_exists(cur, "table", "vini_magazzino_movimenti"):
        cur.execute(
            """
            CREATE TABLE vini_magazzino_movimenti (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                vino_id     INTEGER NOT NULL,
                data_mov    TEXT NOT NULL,
                tipo        TEXT NOT NULL CHECK (
                                tipo IN ('CARICO','SCARICO','VENDITA','RETTIFICA','MODIFICA')
                            ),
                qta         INTEGER NOT NULL DEFAULT 0,
                locazione   TEXT,
                note        TEXT,
                origine     TEXT,
                utente      TEXT,
                created_at  TEXT NOT NULL,
                FOREIGN KEY (vino_id) REFERENCES vini_bottiglie(id)
            );
            """
        )
    _ensure_index(cur, "idx_vmm_vino_data",
                  "CREATE INDEX idx_vmm_vino_data "
                  "ON vini_magazzino_movimenti (vino_id, data_mov);")

    if not _sm_exists(cur, "table", "vini_magazzino_note"):
        cur.execute(
            """
            CREATE TABLE vini_magazzino_note (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                vino_id     INTEGER NOT NULL,
                nota        TEXT NOT NULL,
                autore      TEXT,
                created_at  TEXT NOT NULL,
                FOREIGN KEY (vino_id) REFERENCES vini_bottiglie(id)
            );
            """
        )
    _ensure_index(cur, "idx_vmn_vino",
                  "CREATE INDEX idx_vmn_vino ON vini_magazzino_note (vino_id);")

    if not _sm_exists(cur, "table", "locazioni_config"):
        cur.execute(
            """
            CREATE TABLE locazioni_config (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                campo       TEXT NOT NULL,
                nome        TEXT NOT NULL,
                spazi       TEXT NOT NULL DEFAULT '[]',
                ordine      INTEGER NOT NULL DEFAULT 0,
                tipo        TEXT NOT NULL DEFAULT 'standard',
                righe       INTEGER,
                colonne     INTEGER,
                created_at  TEXT NOT NULL,
                updated_at  TEXT NOT NULL
            );
            """
        )

    # Migrazione: aggiungi colonne tipo/righe/colonne se mancanti
    cur.execute("PRAGMA table_info(locazioni_config);")
    loc_cols = [row[1] for row in cur.fetchall()]
    if "tipo" not in loc_cols:
        cur.execute("ALTER TABLE locazioni_config ADD COLUMN tipo TEXT NOT NULL DEFAULT 'standard';")
    if "righe" not in loc_cols:
        cur.execute("ALTER TABLE locazioni_config ADD COLUMN righe INTEGER;")
    if "colonne" not in loc_cols:
        cur.execute("ALTER TABLE locazioni_config ADD COLUMN colonne INTEGER;")

    if not _sm_exists(cur, "table", "matrice_celle"):
        cur.execute(
            """
            CREATE TABLE matrice_celle (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                vino_id     INTEGER NOT NULL,
                riga        INTEGER NOT NULL,
                colonna     INTEGER NOT NULL,
                created_at  TEXT NOT NULL,
                FOREIGN KEY (vino_id) REFERENCES vini_bottiglie(id),
                UNIQUE(riga, colonna)
            );
            """
        )
    _ensure_index(cur, "idx_mc_vino",
                  "CREATE INDEX idx_mc_vino ON matrice_celle (vino_id);")

    if not _sm_exists(cur, "table", "vini_ordini_pending"):
        cur.execute(
            """
            CREATE TABLE vini_ordini_pending (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                vino_id      INTEGER NOT NULL UNIQUE,
                qta          INTEGER NOT NULL CHECK (qta > 0),
                data_ordine  TEXT NOT NULL,
                note         TEXT,
                utente       TEXT,
                created_at   TEXT NOT NULL,
                updated_at   TEXT NOT NULL,
                FOREIGN KEY (vino_id) REFERENCES vini_bottiglie(id) ON DELETE CASCADE
            );
            """
        )
    _ensure_index(cur, "idx_vop_vino",
                  "CREATE INDEX idx_vop_vino ON vini_ordini_pending (vino_id);")

    # vini_prezzi_storico — pattern S52-1 già in uso dalla sessione 53
    if not _sm_exists(cur, "table", "vini_prezzi_storico"):
        cur.execute(
            """
            CREATE TABLE vini_prezzi_storico (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                vino_id       INTEGER NOT NULL,
                campo         TEXT NOT NULL CHECK (
                                  campo IN ('EURO_LISTINO','PREZZO_CARTA','PREZZO_CALICE','SCONTO')
                              ),
                valore_prima  REAL,
                valore_dopo   REAL,
                utente        TEXT,
                origine       TEXT,
                note          TEXT,
                created_at    TEXT NOT NULL,
                FOREIGN KEY (vino_id) REFERENCES vini_bottiglie(id) ON DELETE CASCADE
            );
            """
        )
        cur.execute(
            "CREATE INDEX idx_vps_vino_data "
            "ON vini_prezzi_storico (vino_id, created_at DESC);"
        )

    # -----------------------------------------------------
    # MANUTENZIONI su vini_bottiglie (solo se esiste — B1)
    # -----------------------------------------------------
    if bottiglie_ok:
        # Auto-migrazione: ricalcola LOCAZIONE_3 con formato (col,riga)
        # per tutti i vini con celle matrice
        vino_ids_rows = cur.execute("SELECT DISTINCT vino_id FROM matrice_celle").fetchall()
        if vino_ids_rows:
            for row in vino_ids_rows:
                vid = row[0]
                celle_rows = cur.execute(
                    "SELECT riga, colonna FROM matrice_celle WHERE vino_id = ? ORDER BY colonna, riga",
                    (vid,),
                ).fetchall()
                qta = len(celle_rows)
                loc3_text = ", ".join(f"({r[1]},{r[0]})" for r in celle_rows) if celle_rows else None
                cur.execute(
                    "UPDATE vini_bottiglie SET LOCAZIONE_3 = ?, QTA_LOC3 = ? WHERE id = ?",
                    (loc3_text, qta, vid),
                )
            print(f"✅ Matrice: ricalcolate coordinate (col,riga) per {len(vino_ids_rows)} vini")

        # Pulizia: se una locazione ha un testo ma quantità = 0, svuota il testo
        loc_pairs = [
            ("FRIGORIFERO", "QTA_FRIGO"),
            ("LOCAZIONE_1", "QTA_LOC1"),
            ("LOCAZIONE_2", "QTA_LOC2"),
            ("LOCAZIONE_3", "QTA_LOC3"),
        ]
        cleaned = 0
        for loc_col, qta_col in loc_pairs:
            res = cur.execute(
                f"UPDATE vini_bottiglie SET {loc_col} = NULL "
                f"WHERE {loc_col} IS NOT NULL AND {loc_col} != '' "
                f"AND COALESCE({qta_col}, 0) = 0"
            )
            cleaned += res.rowcount
        if cleaned:
            print(f"✅ Pulizia: svuotate {cleaned} locazioni con quantità 0")

    # ----- Migration CHECK 'MODIFICA' — ispezione DDL, niente probe write -----
    # (prima: INSERT+DELETE di prova a ogni boot; ora si legge il DDL della
    # tabella da sqlite_master e si ricrea solo se il CHECK non contempla
    # 'MODIFICA' — caso ormai solo teorico su DB molto vecchi.)
    vmm_row = cur.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='vini_magazzino_movimenti';"
    ).fetchone()
    vmm_sql = (vmm_row[0] or "") if vmm_row else ""
    if vmm_sql and "'MODIFICA'" not in vmm_sql:
        print("🔄 Migration: aggiunta tipo MODIFICA alla tabella movimenti...")
        cur.execute("ALTER TABLE vini_magazzino_movimenti RENAME TO _vmm_old;")
        cur.execute(
            """
            CREATE TABLE vini_magazzino_movimenti (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                vino_id     INTEGER NOT NULL,
                data_mov    TEXT NOT NULL,
                tipo        TEXT NOT NULL CHECK (
                                tipo IN ('CARICO','SCARICO','VENDITA','RETTIFICA','MODIFICA')
                            ),
                qta         INTEGER NOT NULL DEFAULT 0,
                locazione   TEXT,
                note        TEXT,
                origine     TEXT,
                utente      TEXT,
                created_at  TEXT NOT NULL,
                FOREIGN KEY (vino_id) REFERENCES vini_bottiglie(id)
            );
            """
        )
        cur.execute(
            "INSERT INTO vini_magazzino_movimenti "
            "(id, vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at) "
            "SELECT id, vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at "
            "FROM _vmm_old;"
        )
        cur.execute("DROP TABLE _vmm_old;")
        _ensure_index(cur, "idx_vmm_vino_data",
                      "CREATE INDEX idx_vmm_vino_data "
                      "ON vini_magazzino_movimenti (vino_id, data_mov);")
        print("✅ Migration completata: tipo MODIFICA disponibile")

    conn.commit()
    conn.close()


# ---------------------------------------------------------
# UTILITÀ INTERNE QTA
# ---------------------------------------------------------
def _recalc_qta_totale(conn: sqlite3.Connection, vino_id: int) -> None:
    """
    Ricalcola QTA_TOTALE come somma delle 4 colonne di magazzino.
    Se in futuro vorrai tenere QTA_TOTALE scollegata, basterà modificare qui.
    """
    cur = conn.cursor()
    row = cur.execute(
        """
        SELECT
            COALESCE(QTA_FRIGO, 0) AS qf,
            COALESCE(QTA_LOC1, 0) AS q1,
            COALESCE(QTA_LOC2, 0) AS q2,
            COALESCE(QTA_LOC3, 0) AS q3
        FROM vini_bottiglie WHERE id = ?;
        """,
        (vino_id,),
    ).fetchone()

    if not row:
        return

    totale = row["qf"] + row["q1"] + row["q2"] + row["q3"]
    cur.execute(
        "UPDATE vini_bottiglie SET QTA_TOTALE = ? WHERE id = ?;",
        (totale, vino_id),
    )
    conn.commit()


# ---------------------------------------------------------
# CRUD BASE VINO
# ---------------------------------------------------------
def create_vino(data: Dict[str, Any]) -> int:
    """
    Crea un nuovo vino in magazzino.
    'data' deve contenere le chiavi compatibili con le colonne della tabella
    (eccetto 'id', 'CREATED_AT', 'UPDATED_AT').
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    now = _now_iso()
    data = dict(data)  # copia locale
    data.setdefault("CREATED_AT", now)
    data.setdefault("UPDATED_AT", now)
    data.setdefault("ORIGINE", "MANUALE")

    # vini 3.89: la matrice nasce dalle celle scritte in LOCAZIONE_3
    # ("(3,6), (3,7)"), una per bottiglia. Se non tornano → errore esplicito.
    try:
        celle_nuove = _prepara_loc3_creazione(cur, data)
    except ValueError:
        conn.close()
        raise

    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    values = list(data.values())

    cur.execute(
        f"INSERT INTO vini_bottiglie ({columns}) VALUES ({placeholders});",
        values,
    )
    vino_id = cur.lastrowid

    for (r, c) in celle_nuove:
        cur.execute(
            "INSERT INTO matrice_celle (vino_id, riga, colonna, created_at) VALUES (?, ?, ?, ?)",
            (vino_id, r, c, now),
        )
    if celle_nuove:
        _sync_loc3_da_matrice(cur, vino_id)

    # ricalcola totale se ci sono valori di magazzino
    _recalc_qta_totale(conn, vino_id)

    conn.close()
    return vino_id


def duplicate_vino(
    vino_id: int,
    annata: Optional[str] = None,
    overrides: Optional[Dict[str, Any]] = None,
    utente: str = "system",
) -> int:
    """
    Duplica un vino esistente: copia tutti i campi anagrafici/prezzo/stato,
    azzera giacenze e locazioni, assegna nuovo id (ultimo+1).

    Parametri:
    - vino_id: id del vino sorgente.
    - annata: se fornita, imposta ANNATA del duplicato e applica i default
      "nuova annata": STATO_RIORDINO='0' (Ordinato) e CARTA=0
      (il vino si mette in carta solo quando arriva e viene caricato).
      Se None, il comportamento è quello storico (copia esatta anagrafica).
    - overrides: dict opzionale con campi da sovrascrivere esplicitamente.
      Ha priorità sui default "nuova annata" (caso d'uso avanzato).

    Retrocompatibile con la chiamata `duplicate_vino(vino_id)` senza args.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    try:
        row = cur.execute("SELECT * FROM vini_bottiglie WHERE id = ?;", (vino_id,)).fetchone()
        if not row:
            raise ValueError(f"Vino {vino_id} non trovato")

        # Campi da NON copiare
        skip = {
            "id", "id_excel", "CREATED_AT", "UPDATED_AT", "ORIGINE",
            "FRIGORIFERO", "QTA_FRIGO",
            "LOCAZIONE_1", "QTA_LOC1",
            "LOCAZIONE_2", "QTA_LOC2",
            "LOCAZIONE_3", "QTA_LOC3",
            "QTA_TOTALE",
        }

        col_names = [desc[0] for desc in cur.description]
        data = {}
        for col in col_names:
            if col in skip:
                continue
            data[col] = row[col]

        now = _now_iso()
        data["CREATED_AT"] = now
        data["UPDATED_AT"] = now
        data["ORIGINE"] = "MANUALE"
        data["QTA_FRIGO"] = 0
        data["QTA_LOC1"] = 0
        data["QTA_LOC2"] = 0
        data["QTA_LOC3"] = 0
        data["QTA_TOTALE"] = 0

        # Override "duplica con nuova annata"
        if annata is not None and str(annata).strip() != "":
            data["ANNATA"] = str(annata).strip()
            data["STATO_RIORDINO"] = "0"   # Ordinato
            data["CARTA"] = 0              # In carta solo quando arriva (V-H.E: 'NO' → 0)

        # Override espliciti dal chiamante (ultima priorità)
        if overrides:
            for k, v in overrides.items():
                if k in skip and k not in ("ORIGINE",):
                    # non permettiamo di ripristinare id_excel, QTA_*, LOCAZIONE_*, ecc.
                    continue
                data[k] = v

        columns = ", ".join(f'"{k}"' for k in data.keys())
        placeholders = ", ".join(["?"] * len(data))
        cur.execute(
            f"INSERT INTO vini_bottiglie ({columns}) VALUES ({placeholders});",
            list(data.values()),
        )
        new_id = cur.lastrowid

        # vini 3.61 (2026-05-22): log dell'eventuale STATO_RIORDINO iniziale
        # (tipicamente '0' Ordinato sul ramo "nuova annata") nello storico
        # modifiche — così resta tracciato chi/quando/origine.
        sr_init = data.get("STATO_RIORDINO")
        if sr_init:
            cur.execute(
                """INSERT INTO vini_magazzino_movimenti
                       (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at)
                   VALUES (?, ?, 'MODIFICA', 0, NULL, ?, 'DUPLICATE-NUOVA-ANNATA', ?, ?);""",
                (
                    new_id, now,
                    f"STATO_RIORDINO: — → {sr_init} (stato iniziale duplica da vino #{vino_id})",
                    utente, now,
                ),
            )

        conn.commit()
        return new_id
    finally:
        conn.close()


def upsert_vino_from_carta(data: Dict[str, Any]) -> Optional[int]:
    """
    UPSERT di un vino di magazzino partendo dai dati della carta (DB vini).

    - Usa id_excel come chiave stabile (DEVE essere presente in data["id_excel"])
    - Se id_excel NON esiste  -> INSERT (nuovo vino, QTA_* iniziano da 0)
    - Se id_excel esiste      -> UPDATE SOLO anagrafica / prezzi / flag / note,
      lasciando intatte:
        - QTA_FRIGO / QTA_LOC* / QTA_TOTALE
        - eventuali NOTE interne già presenti
        - movimenti e note in tabelle collegate

    Restituisce l'id interno (PK) del vino interessato, oppure None se qualcosa va storto.
    """
    if "id_excel" not in data or data["id_excel"] is None:
        raise ValueError("upsert_vino_from_carta richiede sempre 'id_excel' valorizzato")

    conn = get_magazzino_connection()
    cur = conn.cursor()

    now = _now_iso()
    data = dict(data)  # copia

    data.setdefault("CREATED_AT", now)
    data.setdefault("UPDATED_AT", now)

    # Valori di default per campi anagrafici/gestionali
    for key in [
        "TIPOLOGIA", "NAZIONE", "REGIONE",
        "DESCRIZIONE", "DENOMINAZIONE", "ANNATA", "VITIGNI", "GRADO_ALCOLICO",
        "FORMATO", "PRODUTTORE", "DISTRIBUTORE",
        "PREZZO_CARTA", "EURO_LISTINO", "SCONTO", "NOTE_PREZZO",
        "CARTA", "IPRATICO",
        "STATO_VENDITA", "NOTE_STATO",
        "FRIGORIFERO",
        "LOCAZIONE_1", "LOCAZIONE_2", "LOCAZIONE_3",
        "NOTE",
    ]:
        data.setdefault(key, None)

    data.setdefault("ORIGINE", "EXCEL")

    # --- Pre-lettura prezzi per storico (solo se vino esiste già con stesso id_excel) ---
    conn.row_factory = sqlite3.Row
    row_pre = cur.execute(
        "SELECT id, PREZZO_CARTA, EURO_LISTINO, SCONTO "
        "FROM vini_bottiglie WHERE id_excel = ?;",
        (data["id_excel"],),
    ).fetchone()
    vecchi_prezzi_carta: Dict[str, Any] = {}
    if row_pre:
        vecchi_prezzi_carta = {
            "PREZZO_CARTA": row_pre["PREZZO_CARTA"],
            "EURO_LISTINO": row_pre["EURO_LISTINO"],
            "SCONTO": row_pre["SCONTO"],
        }

    cur.execute(
        """
        INSERT INTO vini_bottiglie (
            id_excel,
            TIPOLOGIA, NAZIONE, REGIONE,
            DESCRIZIONE, DENOMINAZIONE, ANNATA, VITIGNI, GRADO_ALCOLICO,
            FORMATO, PRODUTTORE, DISTRIBUTORE,
            PREZZO_CARTA, EURO_LISTINO, SCONTO, NOTE_PREZZO,
            CARTA, IPRATICO,
            STATO_VENDITA, NOTE_STATO,
            FRIGORIFERO,
            LOCAZIONE_1, LOCAZIONE_2, LOCAZIONE_3,
            NOTE,
            ORIGINE,
            CREATED_AT, UPDATED_AT
        )
        VALUES (
            :id_excel,
            :TIPOLOGIA, :NAZIONE, :REGIONE,
            :DESCRIZIONE, :DENOMINAZIONE, :ANNATA, :VITIGNI, :GRADO_ALCOLICO,
            :FORMATO, :PRODUTTORE, :DISTRIBUTORE,
            :PREZZO_CARTA, :EURO_LISTINO, :SCONTO, :NOTE_PREZZO,
            :CARTA, :IPRATICO,
            :STATO_VENDITA, :NOTE_STATO,
            :FRIGORIFERO,
            :LOCAZIONE_1, :LOCAZIONE_2, :LOCAZIONE_3,
            :NOTE,
            :ORIGINE,
            :CREATED_AT, :UPDATED_AT
        )
        ON CONFLICT(id_excel) DO UPDATE SET
            TIPOLOGIA      = excluded.TIPOLOGIA,
            NAZIONE        = excluded.NAZIONE,
            REGIONE        = excluded.REGIONE,
            DESCRIZIONE    = excluded.DESCRIZIONE,
            DENOMINAZIONE  = excluded.DENOMINAZIONE,
            ANNATA         = excluded.ANNATA,
            VITIGNI        = excluded.VITIGNI,
            GRADO_ALCOLICO = excluded.GRADO_ALCOLICO,
            FORMATO        = excluded.FORMATO,
            PRODUTTORE     = excluded.PRODUTTORE,
            DISTRIBUTORE   = excluded.DISTRIBUTORE,
            PREZZO_CARTA   = excluded.PREZZO_CARTA,
            EURO_LISTINO   = excluded.EURO_LISTINO,
            SCONTO         = excluded.SCONTO,
            NOTE_PREZZO    = excluded.NOTE_PREZZO,
            CARTA          = excluded.CARTA,
            IPRATICO       = excluded.IPRATICO,
            STATO_VENDITA  = COALESCE(excluded.STATO_VENDITA, STATO_VENDITA),
            NOTE_STATO     = COALESCE(excluded.NOTE_STATO, NOTE_STATO),
            FRIGORIFERO    = excluded.FRIGORIFERO,
            LOCAZIONE_1    = excluded.LOCAZIONE_1,
            LOCAZIONE_2    = excluded.LOCAZIONE_2,
            LOCAZIONE_3    = excluded.LOCAZIONE_3,
            NOTE           = COALESCE(excluded.NOTE, NOTE),
            UPDATED_AT     = excluded.UPDATED_AT
        ;
        """,
        data,
    )

    # Sessione 53 (2026-04-21): commit principale SUBITO dopo l'upsert.
    # Lo storico prezzi è accessorio e va in una transazione separata best-effort
    # più sotto, così se un SIGTERM cade tra upsert e log, l'upsert è comunque
    # già committato e non restano frame WAL sospese su vini_magazzino.
    conn.commit()

    # Se è un INSERT nuova, lastrowid contiene l'id;
    # se è un UPDATE, lo recuperiamo con una SELECT.
    if cur.lastrowid:
        vino_id: Optional[int] = cur.lastrowid
    else:
        row = cur.execute(
            "SELECT id FROM vini_bottiglie WHERE id_excel = ?;",
            (data["id_excel"],),
        ).fetchone()
        vino_id = row["id"] if row else None

    # --- Storico prezzi: transazione separata best-effort ---
    # Se fallisce o viene interrotta, l'upsert principale è già al sicuro.
    if vino_id and vecchi_prezzi_carta:
        nuovi_prezzi_carta = {
            "PREZZO_CARTA": data.get("PREZZO_CARTA"),
            "EURO_LISTINO": data.get("EURO_LISTINO"),
            "SCONTO": data.get("SCONTO"),
        }
        try:
            _log_prezzi_cambiati_conn(
                cur, vino_id, vecchi_prezzi_carta, nuovi_prezzi_carta,
                utente=None, origine="SYNC-CARTA", note=None,
            )
            conn.commit()
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass

    conn.close()
    return vino_id


def update_vino(
    vino_id: int,
    data: Dict[str, Any],
    utente: Optional[str] = None,
    origine: Optional[str] = None,
    note: Optional[str] = None,
) -> None:
    """
    Aggiorna i campi di un vino esistente (solo quelli passati in 'data').

    Storico prezzi (Fase 6): se `data` contiene uno tra EURO_LISTINO /
    PREZZO_CARTA / PREZZO_CALICE / SCONTO e il valore cambia effettivamente,
    viene inserita una riga in `vini_prezzi_storico` (tolleranza 0.01).
    `utente` e `origine` sono opzionali (default None): se il chiamante li
    passa vengono loggati. Se nessun campo prezzo è in data, il log non parte.
    """
    if not data:
        return

    conn = get_magazzino_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    data = dict(data)
    data["UPDATED_AT"] = _now_iso()

    # Sessione 2026-05-12: QTA_TOTALE e' un campo derivato (somma di
    # QTA_FRIGO+QTA_LOC1+QTA_LOC2+QTA_LOC3). Non deve mai essere settato
    # esplicitamente: il valore corretto viene ricalcolato dopo da
    # _recalc_qta_totale se cambia una locazione. Se arriva nel data dict
    # (chiamate dirette legacy o future imprevisti) viene scartato qui per
    # evitare divergenza DB. Il PATCH router non lo passa mai (non e' nel
    # Pydantic VinoMagazzinoUpdate), questa e' cintura + bretelle.
    data.pop("QTA_TOTALE", None)

    # vini 3.89: stessa cosa per la matrice. QTA_LOC3 e LOCAZIONE_3 sono
    # derivati da matrice_celle (una cella = una bottiglia): scriverli a mano
    # è esattamente come nascono le bottiglie fantasma (#607, 2026-09-10).
    # Si cambiano solo dalla griglia o da un movimento con le celle.
    data.pop("QTA_LOC3", None)
    data.pop("LOCAZIONE_3", None)

    # Sessione 2026-05-11: gestione DATA_APERTURA quando BOTTIGLIA_APERTA cambia.
    # - Set BOTTIGLIA_APERTA=1 e DATA_APERTURA non passata esplicitamente →
    #   valorizza DATA_APERTURA solo se la bottiglia NON era già aperta prima
    #   (così le riaperture multiple non perdono la data originale).
    # - Set BOTTIGLIA_APERTA=0 e DATA_APERTURA non passata → NULL (chiusura).
    if "BOTTIGLIA_APERTA" in data and "DATA_APERTURA" not in data:
        nuovo_flag = int(data["BOTTIGLIA_APERTA"] or 0)
        if nuovo_flag == 0:
            data["DATA_APERTURA"] = None
        else:
            # Leggi stato corrente: se era già aperta, non rinfresca la data.
            row_old = cur.execute(
                "SELECT BOTTIGLIA_APERTA, DATA_APERTURA FROM vini_bottiglie WHERE id = ?;",
                (vino_id,),
            ).fetchone()
            if not row_old or not row_old["BOTTIGLIA_APERTA"] or not row_old["DATA_APERTURA"]:
                data["DATA_APERTURA"] = data["UPDATED_AT"]

    # --- Pre-lettura valori prezzo per storico (solo se almeno un campo prezzo in data) ---
    vecchi_prezzi: Dict[str, Any] = {}
    prezzi_in_data = [k for k in _PREZZI_TRACCIATI if k in data]
    if prezzi_in_data:
        cols_sql = ", ".join(prezzi_in_data)
        row_prima = cur.execute(
            f"SELECT {cols_sql} FROM vini_bottiglie WHERE id = ?;",
            (vino_id,),
        ).fetchone()
        if row_prima:
            for c in prezzi_in_data:
                vecchi_prezzi[c] = row_prima[c]

    set_parts = [f"{k} = ?" for k in data.keys()]
    values = list(data.values())
    values.append(vino_id)

    cur.execute(
        f"UPDATE vini_bottiglie SET {', '.join(set_parts)} WHERE id = ?;",
        values,
    )

    # se vengono toccate quantità delle locazioni, ricalcola totale
    # (NB: _recalc_qta_totale fa già conn.commit() al suo interno)
    if any(k in data for k in ("QTA_FRIGO", "QTA_LOC1", "QTA_LOC2", "QTA_LOC3")):
        _recalc_qta_totale(conn, vino_id)

    # Sessione 53 (2026-04-21): commit principale SUBITO, poi il log storico
    # va in una transazione separata. Se un SIGTERM (deploy restart) cade tra
    # l'UPDATE e il log, l'UPDATE è comunque già committato e sqlite_master
    # non resta mai con scritture a metà.
    conn.commit()

    # --- Storico prezzi: transazione separata best-effort ---
    if prezzi_in_data:
        try:
            _log_prezzi_cambiati_conn(
                cur, vino_id, vecchi_prezzi, data,
                utente=utente, origine=origine, note=note,
            )
            conn.commit()
        except Exception:
            # Best-effort: se il log fallisce non rompere l'UPDATE principale
            try:
                conn.rollback()
            except Exception:
                pass

    conn.close()


def bulk_update_vini(
    updates: List[Dict[str, Any]],
    utente: Optional[str] = None,
    origine: Optional[str] = None,
    note: Optional[str] = None,
) -> int:
    """
    Aggiorna più vini in un'unica transazione.
    Ogni elemento deve avere 'id' + i campi da aggiornare.
    Ritorna il numero di vini aggiornati.

    Storico prezzi (Fase 6): per ogni vino, se vengono toccati
    EURO_LISTINO / PREZZO_CARTA / PREZZO_CALICE / SCONTO e il valore cambia,
    viene inserita una riga in `vini_prezzi_storico` (tolleranza 0.01).
    `utente` e `origine` sono opzionali — il chiamante li passa se vuole
    tracciarli (es. ricalcolo-tutti → origine="RICALCOLO-TUTTI").
    """
    if not updates:
        return 0

    conn = get_magazzino_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    now = _now_iso()
    count = 0
    recalc_ids = []

    for item in updates:
        vino_id = item.get("id")
        if not vino_id:
            continue
        data = {k: v for k, v in item.items() if k != "id"}
        if not data:
            continue

        # --- Pre-lettura valori prezzo per storico ---
        vecchi_prezzi: Dict[str, Any] = {}
        prezzi_in_data = [k for k in _PREZZI_TRACCIATI if k in data]
        if prezzi_in_data:
            cols_sql = ", ".join(prezzi_in_data)
            row_prima = cur.execute(
                f"SELECT {cols_sql} FROM vini_bottiglie WHERE id = ?;",
                (vino_id,),
            ).fetchone()
            if row_prima:
                for c in prezzi_in_data:
                    vecchi_prezzi[c] = row_prima[c]

        data["UPDATED_AT"] = now
        set_parts = [f"{k} = ?" for k in data.keys()]
        values = list(data.values())
        values.append(vino_id)

        cur.execute(
            f"UPDATE vini_bottiglie SET {', '.join(set_parts)} WHERE id = ?;",
            values,
        )
        count += cur.rowcount

        if any(k in data for k in ("QTA_FRIGO", "QTA_LOC1", "QTA_LOC2", "QTA_LOC3")):
            recalc_ids.append(vino_id)

        # --- Storico prezzi: log cambi se prezzi coinvolti ---
        if prezzi_in_data:
            try:
                _log_prezzi_cambiati_conn(
                    cur, vino_id, vecchi_prezzi, data,
                    utente=utente, origine=origine, note=note,
                )
            except Exception:
                pass

    for vid in recalc_ids:
        _recalc_qta_totale(conn, vid)

    conn.commit()
    conn.close()
    return count


def delete_vino(vino_id: int) -> bool:
    """
    Elimina un vino e tutti i suoi movimenti e note.
    Ritorna True se il vino esisteva, False altrimenti.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    row = cur.execute("SELECT id FROM vini_bottiglie WHERE id = ?;", (vino_id,)).fetchone()
    if not row:
        conn.close()
        return False

    cur.execute("DELETE FROM vini_magazzino_movimenti WHERE vino_id = ?;", (vino_id,))
    cur.execute("DELETE FROM vini_magazzino_note WHERE vino_id = ?;", (vino_id,))
    cur.execute("DELETE FROM vini_bottiglie WHERE id = ?;", (vino_id,))

    conn.commit()
    conn.close()
    return True


def get_vino_by_id(vino_id: int) -> Optional[sqlite3.Row]:
    conn = get_magazzino_connection()
    cur = conn.cursor()
    row = cur.execute(
        "SELECT * FROM vini_bottiglie WHERE id = ?;",
        (vino_id,),
    ).fetchone()
    conn.close()
    return row


def get_vino_stats(vino_id: int) -> Dict[str, Any]:
    """
    Statistiche di vendita per un singolo vino.

    Restituisce:
      - vendite_totali: somma qta tipo=VENDITA da DATA_INIZIO_STORICO a oggi
      - ultima_vendita: ISO date della piu' recente VENDITA (o None)
      - ritmo_vendita:  dict completo da `calcola_ritmo_vendita()` — vedi
                        app/utils/vini_metrics.py per la struttura
      - vendite_per_mese: array [{mese: "YYYY-MM", qta: N}] ordinato crescente
                         (utile per mini-grafico in SchedaVino)

    Alimenta la sezione "Statistiche vendita" in SchedaVino.
    """
    from app.utils.vini_metrics import calcola_ritmo_vendita, DATA_INIZIO_STORICO

    conn = get_magazzino_connection()
    cur = conn.cursor()

    # Sessione 58 (2026-04-25): il ritmo di vendita ora include sia VENDITA
    # che SCARICO. Razionale (deciso con Marco): se la bottiglia "non c'e' piu'"
    # e' considerata venduta ai fini del ritmo. Lo SCARICO copre anche i casi
    # di vendita dimenticata (segnata dopo come scarico) o uso interno
    # (rottura, omaggio). RETTIFICA resta esclusa perche' e' un valore assoluto:
    # non sappiamo se la differenza e' dovuta a vendita o a perdita reale.
    # Nel registro Movimenti i tipi restano distinti per il controllo a posteriori.
    r = cur.execute(
        """
        SELECT
            COALESCE(SUM(qta), 0) AS vendite_totali,
            MAX(data_mov)          AS ultima_vendita,
            COALESCE(SUM(CASE WHEN tipo = 'VENDITA' AND note LIKE '%[CALICI]%' THEN qta ELSE 0 END), 0) AS vendite_calici,
            COALESCE(SUM(CASE WHEN tipo = 'SCARICO' THEN qta ELSE 0 END), 0) AS scarichi
        FROM vini_magazzino_movimenti
        WHERE vino_id = ? AND tipo IN ('VENDITA','SCARICO')
          AND date(data_mov) >= ?
        """,
        (vino_id, DATA_INIZIO_STORICO),
    ).fetchone()

    vendite_totali = int((r["vendite_totali"] if r else 0) or 0)
    ultima_vendita = r["ultima_vendita"] if r else None
    vendite_calici = int((r["vendite_calici"] if r else 0) or 0)
    scarichi = int((r["scarichi"] if r else 0) or 0)

    # Serie mensile per mini-grafico. strftime('%Y-%m', data_mov) aggrega per mese.
    per_mese_rows = cur.execute(
        """
        SELECT strftime('%Y-%m', data_mov) AS mese,
               COALESCE(SUM(qta), 0)        AS qta
        FROM vini_magazzino_movimenti
        WHERE vino_id = ? AND tipo IN ('VENDITA','SCARICO')
          AND date(data_mov) >= ?
        GROUP BY mese
        ORDER BY mese ASC;
        """,
        (vino_id, DATA_INIZIO_STORICO),
    ).fetchall()

    conn.close()

    return {
        "vino_id": vino_id,
        "vendite_totali": vendite_totali,
        "ultima_vendita": ultima_vendita,
        "vendite_calici": vendite_calici,        # di cui mescita (note [CALICI])
        "scarichi": scarichi,                    # di cui scaricate non vendute
        "ritmo_vendita": calcola_ritmo_vendita(vendite_totali),
        "vendite_per_mese": [{"mese": r["mese"], "qta": int(r["qta"])} for r in per_mese_rows],
        "data_inizio_storico": DATA_INIZIO_STORICO,
    }


def search_vini(
    vino_id: Optional[int] = None,
    text: Optional[str] = None,
    tipologia: Optional[str] = None,
    nazione: Optional[str] = None,
    produttore: Optional[str] = None,
    solo_in_carta: bool = False,
    min_qta: Optional[int] = None,
) -> List[sqlite3.Row]:
    """
    Ricerca vini in magazzino con alcuni filtri base.
    Verrà usata dal frontend per la lista / ricerca.
    - Se vino_id è valorizzato, filtra per id esatto.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    where = []
    params: List[Any] = []

    # 🔍 filtro per ID diretto (più veloce)
    if vino_id is not None:
        where.append("id = ?")
        params.append(vino_id)

    if text:
        where.append(
            "(DESCRIZIONE LIKE ? OR "
            "PRODUTTORE LIKE ? OR "
            "DENOMINAZIONE LIKE ?)"
        )
        like = f"%{text}%"
        params.extend([like, like, like])

    if tipologia:
        where.append("TIPOLOGIA = ?")
        params.append(tipologia)

    if nazione:
        where.append("NAZIONE = ?")
        params.append(nazione)

    if produttore:
        where.append("PRODUTTORE LIKE ?")
        params.append(f"%{produttore}%")

    if solo_in_carta:
        where.append("CARTA = 1")

    if min_qta is not None:
        where.append("QTA_TOTALE >= ?")
        params.append(min_qta)

    where_sql = " WHERE " + " AND ".join(where) if where else ""
    sql = (
        "SELECT * FROM vini_bottiglie"
        + where_sql
        + " ORDER BY TIPOLOGIA, NAZIONE, REGIONE, PRODUTTORE, DESCRIZIONE;"
    )

    rows = cur.execute(sql, params).fetchall()
    conn.close()
    return list(rows)


# ---------------------------------------------------------
# MAGAZZINO: QUANTITÀ PER LOCAZIONE
# ---------------------------------------------------------
def aggiorna_quantita_locazioni(
    vino_id: int,
    qta_frigo: Optional[int] = None,
    qta_loc1: Optional[int] = None,
    qta_loc2: Optional[int] = None,
    qta_loc3: Optional[int] = None,
) -> None:
    """
    Aggiorna le quantità delle singole locazioni (se fornite) e
    ricalcola QTA_TOTALE.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    fields: Dict[str, Any] = {}
    if qta_frigo is not None:
        fields["QTA_FRIGO"] = qta_frigo
    if qta_loc1 is not None:
        fields["QTA_LOC1"] = qta_loc1
    if qta_loc2 is not None:
        fields["QTA_LOC2"] = qta_loc2
    if qta_loc3 is not None:
        fields["QTA_LOC3"] = qta_loc3

    if not fields:
        conn.close()
        return

    fields["UPDATED_AT"] = _now_iso()

    set_parts = [f"{k} = ?" for k in fields.keys()]
    values = list(fields.values())
    values.append(vino_id)

    cur.execute(
        f"UPDATE vini_bottiglie SET {', '.join(set_parts)} WHERE id = ?;",
        values,
    )
    conn.commit()

    _recalc_qta_totale(conn, vino_id)
    conn.close()


# ---------------------------------------------------------
# MOVIMENTI CANTINA
# ---------------------------------------------------------
MOVIMENTI_TIPI_VALIDI = {"CARICO", "SCARICO", "VENDITA", "RETTIFICA", "MODIFICA"}


LOCAZIONI_VALIDE = {"frigo", "loc1", "loc2", "loc3"}
LOCAZIONE_TO_COLUMN = {
    "frigo": "QTA_FRIGO",
    "loc1": "QTA_LOC1",
    "loc2": "QTA_LOC2",
    "loc3": "QTA_LOC3",
}


def ultimo_movimento_id(vino_id: int, tipo: str) -> Optional[int]:
    """VMF.2: id dell'ultimo movimento di un tipo per un vino (registra_movimento
    non restituisce l'id: il carico appena scritto è l'ultimo)."""
    conn = get_magazzino_connection()
    try:
        r = conn.execute(
            "SELECT MAX(id) FROM vini_magazzino_movimenti WHERE vino_id = ? AND tipo = ?",
            (vino_id, tipo),
        ).fetchone()
        return int(r[0]) if r and r[0] else None
    finally:
        conn.close()


def registra_movimento(
    vino_id: int,
    tipo: str,
    qta: int,
    utente: str,
    locazione: Optional[str] = None,
    note: Optional[str] = None,
    origine: Optional[str] = "GESTIONALE",
    data_mov: Optional[str] = None,
    celle_matrice: Optional[List[tuple]] = None,
    prezzo_unitario: Optional[float] = None,  # M2.4-5 (mig 129): snapshot prezzo per movimento
    qta_precedente: Optional[int] = None,  # vini 3.71: baseline delta per RETTIFICA post-update
) -> None:
    """
    Registra un movimento di cantina, aggiorna QTA_TOTALE e — se locazione
    è specificata — aggiorna anche la colonna QTA_<LOC> corrispondente.

    Locazioni valide: frigo, loc1, loc2, loc3
    Per VENDITA e SCARICO la locazione è obbligatoria (il frontend la impone).

    loc3 = MATRICE (vini 3.89): `celle_matrice` [(riga, colonna), …] è
    obbligatorio per CARICO (celle libere da occupare) e per SCARICO/VENDITA
    quando il vino ha celle (celle sue da svuotare), una cella per bottiglia.
    Unica eccezione: vino con QTA_LOC3 > 0 ma zero celle (residuo storico) →
    scarico diretto ammesso, per poterlo azzerare. Vedi _valida_celle_movimento_loc3.
    Per CARICO è facoltativa (se presente, incrementa la locazione).
    Per RETTIFICA non si usa locazione (è un valore assoluto globale).

    `qta_precedente` (vini 3.71, solo RETTIFICA): giacenza PRIMA della modifica.
    Serve al chiamante che ha GIÀ aggiornato le QTA sul DB (PATCH giacenze del
    router: `update_vino` → `_recalc_qta_totale` → poi registra_movimento).
    In quel caso la lettura dal DB restituisce la giacenza NUOVA, il delta
    calcolato qui verrebbe sempre 0 e il movimento veniva silenziosamente
    saltato dal guard `if delta != 0` (bug storico: giacenza aggiornata,
    nessuna RETTIFICA nello storico, nessun errore loggato).
    """
    if tipo not in MOVIMENTI_TIPI_VALIDI:
        raise ValueError(f"Tipo movimento non valido: {tipo}")

    # RETTIFICA accetta anche qta=0 (azzeramento giacenza: "ora ho 0 bottiglie"
    # è una rettifica legittima). Per CARICO/VENDITA/SCARICO/MODIFICA serve >0.
    # Fix vini 3.62 (2026-06-07): prima qta<=0 era sempre rigettato → la
    # rettifica a zero falliva silenziosamente in `update_vino_magazzino`
    # (try/except: pass nel router) e Marco non vedeva il movimento.
    if qta < 0:
        raise ValueError("La quantità qta non può essere negativa")
    if qta == 0 and tipo != "RETTIFICA":
        raise ValueError(f"Per {tipo} la quantità qta deve essere > 0")

    # Normalizza locazione
    loc = locazione.strip().lower() if locazione else None
    if loc and loc not in LOCAZIONI_VALIDE:
        raise ValueError(f"Locazione non valida: {locazione}. Valide: {', '.join(sorted(LOCAZIONI_VALIDE))}")

    # Per VENDITA e SCARICO, locazione obbligatoria
    if tipo in ("VENDITA", "SCARICO") and not loc:
        raise ValueError(f"Per movimenti di tipo {tipo} la locazione è obbligatoria.")

    if data_mov is None:
        data_mov = _now_iso()

    created_at = _now_iso()

    conn = get_magazzino_connection()
    cur = conn.cursor()

    # Legge il vino con tutte le QTA + STATO_RIORDINO (per auto-reset Ordinato)
    row = cur.execute(
        """SELECT COALESCE(QTA_TOTALE, 0) AS q,
                  COALESCE(QTA_FRIGO, 0) AS qf,
                  COALESCE(QTA_LOC1, 0) AS q1,
                  COALESCE(QTA_LOC2, 0) AS q2,
                  COALESCE(QTA_LOC3, 0) AS q3,
                  STATO_RIORDINO AS sr
           FROM vini_bottiglie WHERE id = ?;""",
        (vino_id,),
    ).fetchone()

    if not row:
        conn.close()
        raise ValueError(f"Vino id={vino_id} non trovato")

    qta_attuale = row["q"]

    # vini 3.89 — invariante matrice (QTA_LOC3 ≡ celle in matrice_celle).
    # Validazione PRIMA di scrivere qualunque cosa: se le celle non tornano
    # il movimento viene rifiutato con un messaggio chiaro, niente a metà.
    celle_loc3 = None
    if loc == "loc3" and tipo in ("CARICO", "SCARICO", "VENDITA"):
        try:
            celle_loc3 = _valida_celle_movimento_loc3(cur, vino_id, tipo, qta, celle_matrice)
        except ValueError:
            conn.close()
            raise

    # Calcolo nuova QTA_TOTALE
    if tipo == "CARICO":
        nuova_qta = qta_attuale + qta
        delta = qta
    elif tipo in ("SCARICO", "VENDITA"):
        nuova_qta = qta_attuale - qta
        delta = -qta
    else:  # RETTIFICA: qta = nuovo valore assoluto
        nuova_qta = qta
        # vini 3.71: se il chiamante ha già scritto le nuove QTA sul DB
        # (PATCH giacenze), qta_attuale è GIÀ il valore nuovo → usa la
        # baseline esplicita per non ottenere delta=0 e perdere il movimento.
        base = qta_precedente if qta_precedente is not None else qta_attuale
        delta = qta - base

    # Aggiorna QTA_TOTALE
    cur.execute(
        "UPDATE vini_bottiglie SET QTA_TOTALE = ?, UPDATED_AT = ? WHERE id = ?;",
        (nuova_qta, created_at, vino_id),
    )

    # Aggiorna la colonna locazione se specificata
    if loc and celle_loc3 is not None:
        # Matrice: le celle sono già validate. Si scrivono/svuotano in
        # matrice_celle e QTA_LOC3/LOCAZIONE_3 si riscrivono DALLE celle
        # (mai per differenza). QTA_TOTALE resta quello calcolato sopra.
        if tipo == "CARICO":
            for (r, c) in celle_loc3:
                cur.execute(
                    "INSERT INTO matrice_celle (vino_id, riga, colonna, created_at) VALUES (?, ?, ?, ?)",
                    (vino_id, r, c, created_at),
                )
        else:
            for (r, c) in celle_loc3:
                cur.execute(
                    "DELETE FROM matrice_celle WHERE vino_id = ? AND riga = ? AND colonna = ?",
                    (vino_id, r, c),
                )
        _sync_loc3_da_matrice(cur, vino_id)
    elif loc:
        col = LOCAZIONE_TO_COLUMN[loc]
        qta_loc_map = {"frigo": row["qf"], "loc1": row["q1"], "loc2": row["q2"], "loc3": row["q3"]}
        qta_loc_attuale = qta_loc_map[loc]

        if tipo in ("SCARICO", "VENDITA") and qta_loc_attuale < qta:
            conn.close()
            loc_label = loc.upper() if loc != "frigo" else "FRIGO"
            raise ValueError(
                f"Giacenza insufficiente in {loc_label}: "
                f"disponibili {qta_loc_attuale}, richieste {qta}."
            )

        if tipo == "CARICO":
            nuova_qta_loc = qta_loc_attuale + qta
        elif tipo in ("SCARICO", "VENDITA"):
            nuova_qta_loc = qta_loc_attuale - qta
        else:
            nuova_qta_loc = qta_loc_attuale  # RETTIFICA: non tocca la locazione

        cur.execute(
            f"UPDATE vini_bottiglie SET {col} = ?, UPDATED_AT = ? WHERE id = ?;",
            (nuova_qta_loc, created_at, vino_id),
        )

        # vini 3.89: loc3 senza celle (residuo storico, es. #607 post-cutover
        # maggio) — lo scarico diretto è l'unica via d'uscita e lo porta verso
        # lo zero. Arrivato a zero, via anche le coordinate rimaste nel testo.
        if loc == "loc3" and nuova_qta_loc <= 0:
            cur.execute(
                "UPDATE vini_bottiglie SET LOCAZIONE_3 = NULL WHERE id = ?;",
                (vino_id,),
            )

    # vini 3.61 (2026-05-22): auto-reset di STATO_RIORDINO='0' (Ordinato) quando
    # arriva stock — l'ordine è di fatto arrivato. Scatta su CARICO (sempre) e
    # su RETTIFICA in salita (delta > 0). La transizione è loggata nello storico
    # modifiche con un movimento MODIFICA: chi, quando, perché (origine).
    if row["sr"] == "0" and (tipo == "CARICO" or (tipo == "RETTIFICA" and delta > 0)):
        cur.execute(
            "UPDATE vini_bottiglie SET STATO_RIORDINO = NULL, UPDATED_AT = ? WHERE id = ?;",
            (created_at, vino_id),
        )
        cur.execute(
            """INSERT INTO vini_magazzino_movimenti
                   (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at)
               VALUES (?, ?, 'MODIFICA', 0, NULL, ?, ?, ?, ?);""",
            (
                vino_id,
                created_at,
                f"STATO_RIORDINO: 0 (Ordinato) → — (auto-reset {tipo})",
                f"AUTO-{tipo}",
                utente,
                created_at,
            ),
        )

    # Registra movimento solo se c'è effettivamente un delta
    if delta != 0:
        # M2.4-5: prezzo_unitario salvato come snapshot. Se non passato esplicito,
        # autopop intelligente sui tipi che hanno senso (VENDITA → PREZZO_CARTA,
        # CARICO → EURO_LISTINO della bottiglia). Per altri tipi (SCARICO/RETTIFICA/
        # MODIFICA) resta NULL.
        prezzo_da_salvare = prezzo_unitario
        if prezzo_da_salvare is None:
            if tipo == "VENDITA":
                v = cur.execute(
                    "SELECT PREZZO_CARTA FROM vini_bottiglie WHERE id = ?", (vino_id,)
                ).fetchone()
                if v and v[0] not in (None, ""):
                    try: prezzo_da_salvare = float(v[0])
                    except (TypeError, ValueError): pass
            elif tipo == "CARICO":
                v = cur.execute(
                    "SELECT EURO_LISTINO FROM vini_bottiglie WHERE id = ?", (vino_id,)
                ).fetchone()
                if v and v[0] not in (None, ""):
                    try: prezzo_da_salvare = float(v[0])
                    except (TypeError, ValueError): pass

        # vini 3.71: per RETTIFICA la qta salvata è il valore ASSOLUTO nuovo
        # (nuova_qta), coerente con tutto il resto del codice che la
        # interpreta così: replay giacenza_storica (`g = qta`), replay
        # conservativo in delete_movimento (`qta_tot = q`). Prima veniva
        # salvato abs(delta): una rettifica 10→7 salvava qta=3 e il replay
        # la rileggeva come "giacenza := 3". Per CARICO/SCARICO/VENDITA
        # abs(delta) == qta passata, quindi resta identico.
        qta_movimento = nuova_qta if tipo == "RETTIFICA" else abs(delta)
        cur.execute(
            """
            INSERT INTO vini_magazzino_movimenti
            (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at, prezzo_unitario)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (vino_id, data_mov, tipo, qta_movimento, loc, note, origine, utente, created_at, prezzo_da_salvare),
        )

    # Sessione 58 (2026-04-25): auto-on di BOTTIGLIA_APERTA quando si registra
    # una VENDITA con tag [CALICI] nelle note. Significato: la bottiglia e'
    # ora in mescita dietro al banco e deve continuare ad apparire nella carta
    # calici / nel widget "Calici disponibili" anche se QTA_TOTALE va a zero.
    # Il sommelier spegne il flag manualmente (✕ nel widget o toggle in scheda)
    # quando i calici finiscono o quando chiude la bottiglia.
    if tipo == "VENDITA" and note and "[CALICI]" in note:
        # Sessione 2026-05-11: setta DATA_APERTURA solo se la bottiglia non era
        # già aperta (preserva la data della prima apertura, non la rinfresca a
        # ogni vendita calice successiva).
        cur.execute(
            """
            UPDATE vini_bottiglie
            SET BOTTIGLIA_APERTA = 1,
                DATA_APERTURA = COALESCE(
                    CASE WHEN BOTTIGLIA_APERTA = 1 THEN DATA_APERTURA ELSE NULL END,
                    ?
                ),
                UPDATED_AT = ?
            WHERE id = ?;
            """,
            (created_at, created_at, vino_id),
        )

    conn.commit()
    conn.close()


def registra_modifica(
    vino_id: int,
    utente: str,
    campi_modificati: Dict[str, Any],
    valori_prima: Dict[str, Any],
    origine: str = "GESTIONALE-EDIT",
) -> None:
    """
    Registra una MODIFICA anagrafica nella tabella movimenti.
    Salva i campi modificati con i valori prima/dopo nelle note.
    """
    if not campi_modificati:
        return

    # Costruisci nota leggibile
    righe = []
    for campo, nuovo in campi_modificati.items():
        vecchio = valori_prima.get(campo, "")
        # Normalizza None/empty per confronto display
        v_str = str(vecchio) if vecchio not in (None, "") else "—"
        n_str = str(nuovo) if nuovo not in (None, "") else "—"
        righe.append(f"{campo}: {v_str} → {n_str}")

    nota = "; ".join(righe)
    # Tronca se troppo lunga
    if len(nota) > 1000:
        nota = nota[:997] + "..."

    now = datetime.now().isoformat(timespec="seconds")
    conn = get_magazzino_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO vini_magazzino_movimenti
            (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at)
        VALUES (?, ?, 'MODIFICA', 0, NULL, ?, ?, ?, ?);
        """,
        (vino_id, now, nota, origine, utente, now),
    )
    conn.commit()
    conn.close()


def registra_evento(
    vino_id: int,
    utente: str,
    nota: str,
    origine: str,
) -> Optional[int]:
    """
    Registra un EVENTO opaco (tipo MODIFICA, qta=0, locazione=NULL) con la
    `nota` e `origine` passate. Pensato per tracciare azioni operative
    distinte dalle modifiche anagrafiche — es. l'attivazione di una
    bottiglia per il servizio al calice da residuo (`[CALICI-RESIDUO]`).
    Ritorna l'id del movimento inserito (utile per logging/test), o None
    se non è stato possibile inserire.
    """
    if not nota:
        return None
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_magazzino_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO vini_magazzino_movimenti
                (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at)
            VALUES (?, ?, 'MODIFICA', 0, NULL, ?, ?, ?, ?);
            """,
            (vino_id, now, nota, origine, utente, now),
        )
        new_id = cur.lastrowid
        conn.commit()
        return new_id
    finally:
        conn.close()


def list_movimenti_vino(vino_id: int, limit: int = 100) -> List[sqlite3.Row]:
    """
    Restituisce gli ultimi movimenti per un vino.
    Utile per la timeline nel frontend.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT *
        FROM vini_magazzino_movimenti
        WHERE vino_id = ?
        ORDER BY datetime(data_mov) DESC, id DESC
        LIMIT ?;
        """,
        (vino_id, limit),
    ).fetchall()
    conn.close()
    return list(rows)


def giacenza_storica_vino(vino_id: int, days: int = 30) -> Dict[str, Any]:
    """
    Ricostruisce la giacenza giorno-per-giorno di una singola bottiglia negli
    ultimi `days` giorni replay-ando `vini_magazzino_movimenti` dal primo
    movimento storico in avanti.

    Regole di replay (coerenti con come `update_vino_magazzino` registra i
    movimenti):
      - CARICO              → giacenza += qta
      - SCARICO / VENDITA   → giacenza -= qta
      - RETTIFICA           → giacenza := qta  (assoluto: rappresenta la
                              quantità totale POST-rettifica)
      - MODIFICA            → no-op (modifica anagrafica/note, non giacenza)

    Snapshotting: tengo `g_by_day[d] = g` aggiornato all'ULTIMO movimento del
    giorno (giacenza a fine giornata). Poi cammino da `today - days + 1` a
    `today`, riempiendo i giorni senza movimenti col valore precedente
    (forward-fill).

    Verifica di coerenza: confronto la giacenza finale della serie con
    `vini_bottiglie.QTA_TOTALE` attuale; un `drift ≠ 0` segnala che la
    giacenza è stata modificata bypassando i movimenti.

    Args:
        vino_id: id della bottiglia in `vini_bottiglie`.
        days: ampiezza finestra in giorni (default 30). Min 1, max 3650.

    Returns:
        Dict con:
          - series: [{"data": "YYYY-MM-DD", "giacenza": int}, ...] esattamente
                    `days` elementi (uno per giorno della finestra).
          - qta_attuale: int — QTA_TOTALE corrente del vino.
          - drift: int | None — series[-1].giacenza - qta_attuale.
          - primo_movimento: "YYYY-MM-DD" | None — data del primo movimento
                              storico (utile per capire se "parziale").
          - parziale: bool — True se la finestra inizia prima del primo
                      movimento (la curva del primo segmento parte da 0).
          - min, max: int | None — estremi della serie sulla finestra.
    """
    from datetime import date, timedelta

    days = max(1, min(int(days or 30), 3650))

    conn = get_magazzino_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT data_mov, tipo, qta
            FROM vini_magazzino_movimenti
            WHERE vino_id = ?
            ORDER BY datetime(data_mov) ASC, id ASC;
            """,
            (vino_id,),
        ).fetchall()
        r = cur.execute(
            "SELECT QTA_TOTALE FROM vini_bottiglie WHERE id = ?;", (vino_id,)
        ).fetchone()
        qta_now = int(r["QTA_TOTALE"] or 0) if r else 0
    finally:
        conn.close()

    today = date.today()
    start = today - timedelta(days=days - 1)
    start_iso = start.isoformat()

    # Pre-pass: trovo la data del primo movimento storico per capire se vale
    # la pena estendere la finestra all'indietro (decisione Marco 2026-06-07:
    # "setta il primo valore alla prima data che abbiamo deciso 15/03 e da li
    # fai i calcoli" — cioè se il vino ha solo N giorni di storia, parti da
    # N giorni fa anche se sono più di `days`).
    first_mov_pre = None
    for row in rows:
        d_str = (row["data_mov"] or "")[:10]
        if d_str:
            first_mov_pre = d_str
            break  # già ordinati ASC
    if first_mov_pre and first_mov_pre < start_iso:
        start = date.fromisoformat(first_mov_pre)
        start_iso = first_mov_pre

    # 1) Forward replay: giacenza end-of-day per ogni giornata con movimenti
    g = 0
    g_by_day: Dict[str, int] = {}
    first_mov_day: Optional[str] = None
    for row in rows:
        d_str = (row["data_mov"] or "")[:10]
        if not d_str:
            continue
        if first_mov_day is None:
            first_mov_day = d_str
        tipo = row["tipo"]
        qta = int(row["qta"] or 0)
        if tipo == "CARICO":
            g += qta
        elif tipo in ("SCARICO", "VENDITA"):
            g -= qta
        elif tipo == "RETTIFICA":
            g = qta  # assoluto
        # MODIFICA: no-op
        g_by_day[d_str] = g

    # 2) Anchor a inizio finestra: ultima giacenza nota < start_iso
    cur_g = 0
    for d_str in sorted(g_by_day.keys()):
        if d_str < start_iso:
            cur_g = g_by_day[d_str]
        else:
            break

    # 3) Walk start → today con forward-fill
    series: List[Dict[str, Any]] = []
    d = start
    while d <= today:
        iso = d.isoformat()
        if iso in g_by_day:
            cur_g = g_by_day[iso]
        series.append({"data": iso, "giacenza": int(cur_g)})
        d += timedelta(days=1)

    final_g_raw = series[-1]["giacenza"] if series else None
    drift = (final_g_raw - qta_now) if final_g_raw is not None else None

    # CALIBRAZIONE: se il replay forward NON torna sul valore attuale di
    # `QTA_TOTALE` (drift != 0), lo storico movimenti è incompleto — per es.
    # il vino esisteva già prima del primo movimento registrato, con
    # bottiglie in cantina mai apparse come CARICO. Risultato senza calibrare:
    # la curva può scendere sotto zero, confondendo.
    # Soluzione: shifto ogni punto della serie di `-drift`, così l'ultimo
    # coincide esattamente con QTA_TOTALE. La FORMA della curva (sali/scendi
    # dovuti ai movimenti) resta identica — cambia solo l'ancoraggio.
    ricalibrata = drift is not None and drift != 0
    offset = -drift if ricalibrata else 0
    if offset:
        for p in series:
            p["giacenza"] = int(p["giacenza"] + offset)

    parziale = (first_mov_day is None) or (first_mov_day > start_iso)
    min_g = min((p["giacenza"] for p in series), default=None)
    max_g = max((p["giacenza"] for p in series), default=None)

    return {
        "series": series,
        "qta_attuale": qta_now,
        "drift": drift,            # quanto era fuori il replay puro
        "offset": offset,          # quanto ho shiftato la serie (= -drift)
        "ricalibrata": ricalibrata,
        "primo_movimento": first_mov_day,
        "parziale": parziale,
        "min": min_g,
        "max": max_g,
    }


def list_movimenti_globali(
    tipo: Optional[str] = None,
    text: Optional[str] = None,
    data_da: Optional[str] = None,
    data_a: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> Dict[str, Any]:
    """
    Restituisce i movimenti di tutta la cantina con filtri opzionali.
    Usata dalla pagina hub Vendite & Scarichi.
    Ritorna { items: [...], total: int }.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    where: List[str] = []
    params: List[Any] = []

    if tipo:
        # Caso speciale: tipo=VENDITA include anche le ATTIVAZIONI calici da
        # residuo (MODIFICA con marker [CALICI-RESIDUO]). Sono eventi correlati
        # al servizio al calice e li vogliamo nello storico vendite anche se
        # non sono VENDITA propriamente dette (decisione Marco 2026-06-24:
        # "non crea una vendita ma il movimento è tracciato e si può anche
        # cancellare").
        if tipo == "VENDITA":
            where.append(
                "(m.tipo = 'VENDITA' "
                "OR (m.tipo = 'MODIFICA' AND m.note LIKE '%[CALICI-RESIDUO]%'))"
            )
        else:
            where.append("m.tipo = ?")
            params.append(tipo)

    if text:
        where.append(
            "(v.DESCRIZIONE LIKE ? OR v.PRODUTTORE LIKE ? OR v.DENOMINAZIONE LIKE ?)"
        )
        like = f"%{text}%"
        params.extend([like, like, like])

    if data_da:
        where.append("date(m.data_mov) >= date(?)")
        params.append(data_da)

    if data_a:
        where.append("date(m.data_mov) <= date(?)")
        params.append(data_a)

    where_sql = " AND ".join(where) if where else "1=1"

    # Conta totale per paginazione
    total = cur.execute(
        f"""
        SELECT COUNT(*) AS cnt
        FROM vini_magazzino_movimenti m
        JOIN vini_bottiglie v ON v.id = m.vino_id
        WHERE {where_sql};
        """,
        params,
    ).fetchone()["cnt"]

    # Fetch pagina
    rows = cur.execute(
        f"""
        SELECT
            m.id, m.vino_id, m.data_mov, m.tipo, m.qta,
            m.locazione, m.note, m.utente, m.origine,
            v.DESCRIZIONE AS vino_desc,
            v.PRODUTTORE  AS vino_produttore,
            v.ANNATA      AS vino_annata,
            v.TIPOLOGIA   AS vino_tipologia
        FROM vini_magazzino_movimenti m
        JOIN vini_bottiglie v ON v.id = m.vino_id
        WHERE {where_sql}
        ORDER BY datetime(m.data_mov) DESC, m.id DESC
        LIMIT ? OFFSET ?;
        """,
        params + [limit, offset],
    ).fetchall()

    conn.close()

    return {
        "items": [dict(r) for r in rows],
        "total": total,
    }


def search_vini_autocomplete(
    text: str, limit: int = 10, solo_disponibili: bool = False
) -> List[sqlite3.Row]:
    """
    Ricerca veloce per autocompletamento — restituisce id, descrizione,
    produttore, annata, QTA_TOTALE. Usata dal form registrazione rapida.

    Se solo_disponibili=True, filtra solo vini con QTA_TOTALE > 0
    (usato dalle Vendite per non mostrare vini esauriti).
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()
    like = f"%{text}%"
    filtro_qta = "AND COALESCE(QTA_TOTALE, 0) > 0" if solo_disponibili else ""
    rows = cur.execute(
        f"""
        SELECT id, DESCRIZIONE, PRODUTTORE, ANNATA, TIPOLOGIA,
               QTA_TOTALE, EURO_LISTINO, PREZZO_CARTA,
               FRIGORIFERO, QTA_FRIGO,
               LOCAZIONE_1, QTA_LOC1,
               LOCAZIONE_2, QTA_LOC2,
               LOCAZIONE_3, QTA_LOC3
        FROM vini_bottiglie
        WHERE (DESCRIZIONE LIKE ? OR PRODUTTORE LIKE ?
           OR DENOMINAZIONE LIKE ? OR CAST(id AS TEXT) = ?)
        {filtro_qta}
        ORDER BY
            CASE WHEN DESCRIZIONE LIKE ? THEN 0 ELSE 1 END,
            DESCRIZIONE
        LIMIT ?;
        """,
        (like, like, like, text.strip(), f"{text}%", limit),
    ).fetchall()
    conn.close()
    return rows


def update_movimento_data(movimento_id: int, nuova_data_iso: str) -> bool:
    """
    Aggiorna la sola colonna `data_mov` di un movimento esistente.
    Admin-only sul router. NON tocca QTA né locazioni — è puro relabeling
    temporale (utile per correzioni "ho registrato in ritardo").

    Args:
        movimento_id: id del movimento.
        nuova_data_iso: stringa ISO 8601 "YYYY-MM-DDTHH:MM:SS" (o con secondi).
            Il valore viene scritto raw in `data_mov` (TEXT NOT NULL).

    Returns:
        True se aggiornato, False se movimento non trovato.
    """
    if not nuova_data_iso or not isinstance(nuova_data_iso, str):
        raise ValueError("nuova_data_iso obbligatoria")
    # Normalizzo formato: accetta "YYYY-MM-DDTHH:MM" e "YYYY-MM-DDTHH:MM:SS"
    s = nuova_data_iso.strip()
    if len(s) == 16:  # senza secondi (datetime-local)
        s = s + ":00"
    # Sanity check: deve cominciare con YYYY-MM-DDTHH
    if not (len(s) >= 19 and s[4] == "-" and s[7] == "-" and s[10] == "T" and s[13] == ":"):
        raise ValueError(f"Formato data invalido: {nuova_data_iso}. Atteso YYYY-MM-DDTHH:MM[:SS]")

    conn = get_magazzino_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE vini_magazzino_movimenti SET data_mov = ? WHERE id = ?;",
        (s, movimento_id),
    )
    ok = cur.rowcount > 0
    conn.commit()
    conn.close()
    return ok


def delete_movimento(movimento_id: int) -> None:
    """
    Elimina un movimento e ripristina QTA_TOTALE + QTA per locazione
    invertendo il delta del movimento cancellato.

    Approccio "delta inverso": invece di azzerare e rigiocare tutti
    i movimenti (che perderebbe lo stock iniziale importato da Excel
    senza un corrispondente CARICO), si inverte esattamente l'effetto
    del singolo movimento eliminato.

    Per RETTIFICA (valore assoluto) il ripristino esatto non è possibile
    senza conoscere il valore precedente, quindi si usa il replay
    conservativo dei movimenti rimanenti (accettando il rischio di
    perdere lo stock iniziale non tracciato).
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    # Legge i dettagli completi del movimento
    mov = cur.execute(
        "SELECT vino_id, tipo, qta, locazione "
        "FROM vini_magazzino_movimenti WHERE id = ?;",
        (movimento_id,),
    ).fetchone()

    if not mov:
        conn.close()
        return

    vino_id = mov["vino_id"]
    tipo = mov["tipo"]
    qta = mov["qta"]
    loc = mov["locazione"]

    # Cancella il movimento
    cur.execute(
        "DELETE FROM vini_magazzino_movimenti WHERE id = ?;",
        (movimento_id,),
    )

    if tipo == "RETTIFICA":
        # Caso speciale: RETTIFICA aveva settato un valore assoluto.
        # Non possiamo sapere il valore precedente, quindi facciamo
        # replay conservativo di tutti i movimenti rimasti.
        cur.execute(
            """UPDATE vini_bottiglie
               SET QTA_TOTALE = 0, QTA_FRIGO = 0, QTA_LOC1 = 0,
                   QTA_LOC2 = 0, QTA_LOC3 = 0
               WHERE id = ?;""",
            (vino_id,),
        )
        rows = cur.execute(
            """SELECT tipo, qta, locazione
               FROM vini_magazzino_movimenti
               WHERE vino_id = ?
               ORDER BY datetime(data_mov), id;""",
            (vino_id,),
        ).fetchall()

        qta_tot = 0
        qta_locs = {"frigo": 0, "loc1": 0, "loc2": 0, "loc3": 0}
        for r in rows:
            t, q, l = r["tipo"], r["qta"], r["locazione"]
            if t == "CARICO":
                qta_tot += q
                if l and l in qta_locs:
                    qta_locs[l] += q
            elif t in ("SCARICO", "VENDITA"):
                qta_tot -= q
                if l and l in qta_locs:
                    qta_locs[l] -= q
            elif t == "RETTIFICA":
                qta_tot = q

        cur.execute(
            """UPDATE vini_bottiglie
               SET QTA_TOTALE = ?, QTA_FRIGO = ?, QTA_LOC1 = ?,
                   QTA_LOC2 = ?, QTA_LOC3 = ?
               WHERE id = ?;""",
            (qta_tot, qta_locs["frigo"], qta_locs["loc1"],
             qta_locs["loc2"], qta_locs["loc3"], vino_id),
        )
        # vini 3.89: la matrice è la verità per loc3, non il replay.
        _sync_loc3_da_matrice(cur, vino_id)
    else:
        # CARICO / SCARICO / VENDITA: inversione del delta
        if tipo == "CARICO":
            # Il CARICO aveva aggiunto qta → togliamo
            delta_tot = -qta
            delta_loc = -qta
        else:
            # SCARICO / VENDITA avevano tolto qta → riaggiungiamo
            delta_tot = qta
            delta_loc = qta

        cur.execute(
            """UPDATE vini_bottiglie
               SET QTA_TOTALE = COALESCE(QTA_TOTALE, 0) + ?
               WHERE id = ?;""",
            (delta_tot, vino_id),
        )

        # Ripristina anche la locazione se specificata.
        # vini 3.89: loc3 NON si tocca per differenza — non sappiamo quali
        # celle aveva svuotato/occupato il movimento. QTA_LOC3 si riallinea
        # alle celle reali: annullare una vendita da matrice lascia quindi la
        # bottiglia "da collocare" (totale > posti), che la scheda segnala e
        # che si sistema rimettendo la cella in griglia.
        if loc == "loc3":
            _sync_loc3_da_matrice(cur, vino_id)
        elif loc and loc in LOCAZIONE_TO_COLUMN:
            col = LOCAZIONE_TO_COLUMN[loc]
            cur.execute(
                f"""UPDATE vini_bottiglie
                    SET {col} = COALESCE({col}, 0) + ?
                    WHERE id = ?;""",
                (delta_loc, vino_id),
            )

    conn.commit()
    conn.close()


# ---------------------------------------------------------
# NOTE PER VINO
# ---------------------------------------------------------
def aggiungi_nota_vino(
    vino_id: int,
    nota: str,
    autore: Optional[str] = None,
) -> None:
    """
    Aggiunge una nota operativa per un vino.
    """
    if not nota or not nota.strip():
        raise ValueError("La nota non può essere vuota")

    created_at = _now_iso()

    conn = get_magazzino_connection()
    cur = conn.cursor()

    # verifica esistenza vino (evita note orfane)
    row = cur.execute(
        "SELECT id FROM vini_bottiglie WHERE id = ?;",
        (vino_id,),
    ).fetchone()

    if not row:
        conn.close()
        raise ValueError(f"Vino id={vino_id} non trovato")

    cur.execute(
        """
        INSERT INTO vini_magazzino_note (vino_id, nota, autore, created_at)
        VALUES (?, ?, ?, ?);
        """,
        (vino_id, nota.strip(), autore, created_at),
    )

    conn.commit()
    conn.close()


def list_note_vino(vino_id: int) -> List[sqlite3.Row]:
    conn = get_magazzino_connection()
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT *
        FROM vini_magazzino_note
        WHERE vino_id = ?
        ORDER BY datetime(created_at) DESC, id DESC;
        """,
        (vino_id,),
    ).fetchall()
    conn.close()
    return list(rows)


def delete_nota(nota_id: int) -> None:
    """Elimina una nota per ID."""
    conn = get_magazzino_connection()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM vini_magazzino_note WHERE id = ?;",
        (nota_id,),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------
# STATISTICHE DASHBOARD
# ---------------------------------------------------------
def get_dashboard_stats(includi_giacenza_positiva: bool = False) -> Dict[str, Any]:
    """
    Restituisce statistiche aggregate per la dashboard operativa.
    Tutto in una sola connessione — query leggere su SQLite.

    `includi_giacenza_positiva` è **deprecato da RD.6** (2026-08-08): serviva
    solo al widget «Riordini per fornitore», assorbito dalla pagina
    /vini/ordini. Resta nella firma e nel router per non rompere una chiamata
    con la query string vecchia (browser con JS in cache), ma non ha effetto.
    """
    # Helper ritmo vendita (modulo riutilizzabile). Import a livello funzione
    # per evitare dipendenze circolari a modulo top-level.
    from app.utils.vini_metrics import calcola_ritmo_vendita, DATA_INIZIO_STORICO

    # Soglie configurabili (sessione 2026-05-12, V-H.G). Lette qui una volta
    # e interpolate nelle query SQLite sotto. Fallback ai valori storici se
    # il service non riesce a leggere il DB settings.
    try:
        from app.services.vini_widget_settings_service import get_widget_setting
        SETTING_VINI_FERMI_GIORNI = int(get_widget_setting("vini_fermi_giorni", default=30))
        SETTING_TOP_VENDUTE_GIORNI = int(get_widget_setting("top_vendute_giorni", default=30))
        SETTING_QTA_SUGG_GIORNI = int(get_widget_setting("qta_suggerita_giorni_storico", default=60))
        SETTING_QTA_SUGG_DIV = float(get_widget_setting("qta_suggerita_divisore", default=2))
    except Exception:
        SETTING_VINI_FERMI_GIORNI = 30
        SETTING_TOP_VENDUTE_GIORNI = 30
        SETTING_QTA_SUGG_GIORNI = 60
        SETTING_QTA_SUGG_DIV = 2.0

    # RD.1 (2026-08-08): il widget non guarda più la giacenza in assoluto ma la
    # COPERTURA (giorni di vendite che la giacenza residua garantisce). Una
    # soglia in bottiglie tratterebbe allo stesso modo l'ultima bottiglia di un
    # vino da 3 bt/mese e quella di un vino fermo da mesi. Logica condivisa con
    # la pagina Ordini in app/services/vini_riordino_service.py.
    from app.services.vini_riordino_service import (
        sql_da_riordinare, parametri_riordino, copertura_giorni, arricchisci_annate,
    )
    COND_RIORDINO = sql_da_riordinare("v")
    _, SETTING_COPERTURA_GG = parametri_riordino()

    conn = get_magazzino_connection()
    cur = conn.cursor()

    # KPI base
    kpi = cur.execute(
        """
        SELECT
            COUNT(*)                                                      AS total_vini,
            -- Post V-H.F (mig 128): STATO_VENDITA INTEGER 0..3
            --   0=NON_VENDERE, 1=CONTROLLARE, 2=VENDERE, 3=SPINGERE
            -- Referenze attive = tutto quello da vendere o spingere (>= 2).
            COUNT(CASE WHEN STATO_VENDITA >= 2
                       THEN 1 END)                                        AS referenze_attive,
            COALESCE(SUM(QTA_TOTALE), 0)                                  AS total_bottiglie,
            COUNT(CASE WHEN CARTA = 1 THEN 1 END)                      AS vini_in_carta,
            COUNT(CASE WHEN QTA_TOTALE > 0 THEN 1 END)                    AS vini_con_giacenza,
            COUNT(CASE WHEN (EURO_LISTINO IS NULL OR EURO_LISTINO = '')
                       THEN 1 END)                                         AS vini_senza_listino,
            COALESCE(SUM(
                CASE WHEN QTA_TOTALE > 0 AND EURO_LISTINO IS NOT NULL AND EURO_LISTINO != ''
                     THEN QTA_TOTALE * EURO_LISTINO ELSE 0 END
            ), 0)                                                          AS valore_acquisto,
            COALESCE(SUM(
                CASE WHEN QTA_TOTALE > 0 AND PREZZO_CARTA IS NOT NULL AND PREZZO_CARTA != ''
                     THEN QTA_TOTALE * PREZZO_CARTA ELSE 0 END
            ), 0)                                                          AS valore_carta
        FROM vini_bottiglie;
        """
    ).fetchone()

    # Alert: vini con stato vendita attivo (V/F/S/T) e giacenza = 0 in carta.
    # Include:
    #  - `vendite_60gg`     → per calcolare `qta_suggerita` (regola Fase A: 60gg÷2)
    #  - `vendite_totali`   → somma VENDITA da 2026-03-01 a oggi (inizio sistema)
    #                         alimenta `ritmo_vendita` via app.utils.vini_metrics
    #  - `ultima_vendita`   → MAX data_mov VENDITA, per "Finito ~Xgg fa"
    alert_carta = cur.execute(
        f"""
        SELECT v.id, v.TIPOLOGIA, v.DESCRIZIONE, v.PRODUTTORE, v.ANNATA, v.QTA_TOTALE,
               v.STATO_RIORDINO, v.STATO_CONSERVAZIONE, v.STATO_VENDITA,
               v.DISTRIBUTORE, v.RAPPRESENTANTE, v.madre_id,
               (SELECT COALESCE(SUM(m.qta), 0)
                FROM vini_magazzino_movimenti m
                WHERE m.vino_id = v.id
                  AND m.tipo = 'VENDITA'
                  AND datetime(m.data_mov) >= datetime('now', '-{SETTING_QTA_SUGG_GIORNI} days')
               ) AS vendite_60gg,
               (SELECT COALESCE(SUM(m.qta), 0)
                FROM vini_magazzino_movimenti m
                WHERE m.vino_id = v.id
                  AND m.tipo = 'VENDITA'
                  AND date(m.data_mov) >= '{DATA_INIZIO_STORICO}'
               ) AS vendite_totali,
               (SELECT MAX(m.data_mov)
                FROM vini_magazzino_movimenti m
                WHERE m.vino_id = v.id AND m.tipo = 'VENDITA'
               ) AS ultima_vendita
        FROM vini_bottiglie v
        WHERE v.CARTA = 1
          -- RD.1 (2026-08-08): esaurito OPPURE scorta che copre meno di
          -- `alert_carta_giorni_copertura` giorni al ritmo di vendita recente.
          -- Chi non ha venduto nella finestra non entra: 1 bt di un vino fermo
          -- è la sua giacenza normale, non un alert. Il FE distingue esaurito
          -- (rosso) da "in esaurimento" (ambra) e mette gli esauriti in testa.
          AND {COND_RIORDINO}
          -- Post V-H.F (mig 128): STATO_VENDITA INTEGER 0..3
          --   0=NON_VENDERE, 1=CONTROLLARE, 2=VENDERE, 3=SPINGERE
          -- Includo solo i vini "da vendere": livello >= 2.
          AND v.STATO_VENDITA >= 2
          -- Escludi gli stati di riordino "decisi". Il widget è la lista di ciò
          -- su cui NON hai ancora deciso: appena decidi, il vino esce di qui e
          -- il lavoro continua in /vini/ordini.
          -- 'D' Da ordinare   → deciso, è già nella bozza del fornitore (RD.1.1,
          --                     2026-08-08: prima restava qui e Marco lo flaggava
          --                     senza vedere nessun effetto)
          -- '0' Ordinato      → ordine già piazzato, non urgente
          -- 'A' Annata esaur. → non posso riordinare la stessa annata
          -- 'X' Non ricompr.  → decisione esplicita, fuori catalogo
          -- Resta solo: NULL/vuoto
          -- ('O' Finito/Ordina rimosso 2026-05-11, mig 122 ha migrato i dati → 'D')
          AND (v.STATO_RIORDINO IS NULL OR v.STATO_RIORDINO NOT IN ('D', 'O', '0', 'A', 'X'))
        ORDER BY
            -- Urgenza vera: chi è a zero viene prima di chi ha ancora bottiglie.
            CASE WHEN COALESCE(v.QTA_TOTALE, 0) = 0 THEN 0 ELSE 1 END,
            -- Priorità decrescente: spingere (3) prima, vendere (2) dopo.
            v.STATO_VENDITA DESC,
            COALESCE(v.QTA_TOTALE, 0),
            v.TIPOLOGIA, v.DESCRIZIONE;
        """
    ).fetchall()

    # Post-processo:
    #  - `qta_suggerita`: regola Fase A (vendite_N_giorni ÷ K, floor 1).
    #    N = qta_suggerita_giorni_storico (default 60), K = qta_suggerita_divisore
    #    (default 2). Entrambi configurabili da widget_settings.
    #  - `ritmo_vendita`: dict completo da calcola_ritmo_vendita() — alimenta
    #    il nuovo badge combo "Finito ~Xgg · N bt/mese · top/medio/poco/mai".
    def _enrich(row):
        d = dict(row)
        v60 = d.pop("vendite_60gg", 0) or 0
        try:
            v60 = int(v60)
        except (TypeError, ValueError):
            v60 = 0
        # RD.1 — la ragione per cui il vino è in lista, in chiaro: 0 = esaurito,
        # N = giorni di scorta rimasti, None = nessun ritmo (non calcolabile).
        d["copertura_giorni"] = copertura_giorni(
            d.get("QTA_TOTALE"), v60, SETTING_QTA_SUGG_GIORNI
        )
        d["vendite_finestra"] = v60
        if v60 > 0 and SETTING_QTA_SUGG_DIV > 0:
            d["qta_suggerita"] = max(1, round(v60 / SETTING_QTA_SUGG_DIV))
        else:
            d["qta_suggerita"] = None

        vtot = d.pop("vendite_totali", 0) or 0
        try:
            vtot = int(vtot)
        except (TypeError, ValueError):
            vtot = 0
        d["ritmo_vendita"] = calcola_ritmo_vendita(vtot)
        return d

    alert_carta_list = [_enrich(r) for r in alert_carta]
    # RD.2 — contesto annate: se la vendemmia successiva è già in cantina questa
    # riga non va ordinata ma archiviata. Una query di appoggio per tutte le righe.
    arricchisci_annate(cur, alert_carta_list)

    # Helper condiviso: estrae `vendite_totali` dal row e aggiunge `ritmo_vendita`.
    # Usato anche per vini_fermi e riordini_per_fornitore (aggiunti in sessione
    # 2026-04-24 per estendere il ritmo oltre il widget alert).
    def _with_ritmo(row):
        d = dict(row)
        vtot = d.get("vendite_totali", 0) or 0
        try:
            vtot = int(vtot)
        except (TypeError, ValueError):
            vtot = 0
        d["ritmo_vendita"] = calcola_ritmo_vendita(vtot)
        return d

    # KPI vendite (solo tipo=VENDITA)
    kpi_vendite = cur.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN date(data_mov) = date('now')
                              THEN qta END), 0) AS vendute_oggi,
            COALESCE(SUM(CASE WHEN datetime(data_mov) >= datetime('now', '-7 days')
                              THEN qta END), 0) AS vendute_7gg,
            COALESCE(SUM(CASE WHEN datetime(data_mov) >= datetime('now', '-30 days')
                              THEN qta END), 0) AS vendute_30gg
        FROM vini_magazzino_movimenti
        WHERE tipo = 'VENDITA';
        """
    ).fetchone()

    # KPI aperte per calici (VENDITA con tag [CALICI] nelle note)
    kpi_aperte = cur.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN date(data_mov) = date('now')
                              THEN qta END), 0) AS aperte_oggi,
            COALESCE(SUM(CASE WHEN datetime(data_mov) >= datetime('now', '-7 days')
                              THEN qta END), 0) AS aperte_7gg,
            COALESCE(SUM(CASE WHEN datetime(data_mov) >= datetime('now', '-30 days')
                              THEN qta END), 0) AS aperte_30gg
        FROM vini_magazzino_movimenti
        WHERE tipo = 'VENDITA' AND note LIKE '%[CALICI]%';
        """
    ).fetchone()

    # Ultime 8 VENDITE (per sezione vendite recenti)
    vendite_recenti = cur.execute(
        """
        SELECT
            m.id, m.data_mov, m.tipo, m.qta, m.note, m.utente,
            v.id AS vino_id, v.DESCRIZIONE AS vino_desc, v.TIPOLOGIA AS vino_tipo
        FROM vini_magazzino_movimenti m
        JOIN vini_bottiglie v ON v.id = m.vino_id
        WHERE m.tipo = 'VENDITA'
        ORDER BY datetime(m.data_mov) DESC, m.id DESC
        LIMIT 8;
        """
    ).fetchall()

    # Ultimi 6 movimenti operativi (CARICO / SCARICO / RETTIFICA)
    movimenti_operativi = cur.execute(
        """
        SELECT
            m.id, m.data_mov, m.tipo, m.qta, m.note, m.utente,
            v.id AS vino_id, v.DESCRIZIONE AS vino_desc
        FROM vini_magazzino_movimenti m
        JOIN vini_bottiglie v ON v.id = m.vino_id
        WHERE m.tipo IN ('CARICO', 'SCARICO', 'RETTIFICA')
        ORDER BY datetime(m.data_mov) DESC, m.id DESC
        LIMIT 6;
        """
    ).fetchall()

    # Top 8 vini più venduti nella finestra configurabile (default 30 giorni).
    top_venduti = cur.execute(
        f"""
        SELECT
            v.id, v.DESCRIZIONE, v.PRODUTTORE, v.ANNATA, v.TIPOLOGIA,
            SUM(m.qta) AS tot_vendute,
            v.QTA_TOTALE
        FROM vini_magazzino_movimenti m
        JOIN vini_bottiglie v ON v.id = m.vino_id
        WHERE m.tipo = 'VENDITA'
          AND datetime(m.data_mov) >= datetime('now', '-{SETTING_TOP_VENDUTE_GIORNI} days')
        GROUP BY m.vino_id
        ORDER BY tot_vendute DESC
        LIMIT 8;
        """
    ).fetchall()

    # Vini fermi: QTA_TOTALE > 0 e nessun movimento negli ultimi N giorni
    # (N = vini_fermi_giorni, default 30, configurabile via widget_settings).
    # Include anche vini che non hanno MAI avuto movimenti (LEFT JOIN + IS NULL).
    # Subquery `vendite_totali` (da 2026-03-01) per calcolare il ritmo mensile
    # in post-processing Python (helper calcola_ritmo_vendita).
    vini_fermi = cur.execute(
        f"""
        SELECT
            v.id, v.TIPOLOGIA, v.DESCRIZIONE, v.PRODUTTORE, v.ANNATA, v.QTA_TOTALE,
            MAX(m.data_mov) AS ultimo_movimento,
            (SELECT COALESCE(SUM(m2.qta), 0)
             FROM vini_magazzino_movimenti m2
             WHERE m2.vino_id = v.id
               AND m2.tipo = 'VENDITA'
               AND date(m2.data_mov) >= '{DATA_INIZIO_STORICO}'
            ) AS vendite_totali
        FROM vini_bottiglie v
        LEFT JOIN vini_magazzino_movimenti m ON m.vino_id = v.id
        WHERE v.QTA_TOTALE > 0
        GROUP BY v.id
        HAVING ultimo_movimento IS NULL
            OR datetime(ultimo_movimento) < datetime('now', '-{SETTING_VINI_FERMI_GIORNI} days')
        ORDER BY
            CASE WHEN ultimo_movimento IS NULL THEN 0 ELSE 1 END,
            v.QTA_TOTALE DESC, v.TIPOLOGIA, v.DESCRIZIONE;
        """
    ).fetchall()

    # Ultimi 10 movimenti cross-vino (tutti i tipi — per compatibilità)
    movimenti_recenti = cur.execute(
        """
        SELECT
            m.id,
            m.data_mov,
            m.tipo,
            m.qta,
            m.locazione,
            m.note,
            m.utente,
            m.origine,
            v.id   AS vino_id,
            v.DESCRIZIONE AS vino_desc
        FROM vini_magazzino_movimenti m
        JOIN vini_bottiglie v ON v.id = m.vino_id
        ORDER BY datetime(m.data_mov) DESC, m.id DESC
        LIMIT 10;
        """
    ).fetchall()

    # Lista vini senza prezzo listino (per drill-down)
    senza_listino = cur.execute(
        """
        SELECT id, TIPOLOGIA, DESCRIZIONE, PRODUTTORE, ANNATA,
               PREZZO_CARTA, EURO_LISTINO, QTA_TOTALE
        FROM vini_bottiglie
        WHERE (EURO_LISTINO IS NULL OR EURO_LISTINO = '')
        ORDER BY TIPOLOGIA, DESCRIZIONE
        LIMIT 200;
        """
    ).fetchall()

    # RD.6 (2026-08-08) — la query `riordini_per_fornitore` è stata rimossa.
    # Alimentava il widget omonimo della dashboard, che duplicava la pagina
    # /vini/ordini sugli stessi dati (buco B3 del piano O). Erano ~940 righe di
    # payload calcolate a ogni apertura della dashboard per una vista che non
    # portava a nessuna azione che non si potesse fare meglio di là.
    # Chi ha lavoro in sospeso ora lo dice `vini_ordini_db.fornitori_con_lavoro()`,
    # che è già la fonte della pagina Ordini: una lista di 32 fornitori con i
    # contatori, non 940 righe di bottiglie.


    # Distribuzione bottiglie per tipologia
    distribuzione = cur.execute(
        """
        SELECT
            TIPOLOGIA,
            COUNT(*)                         AS n_vini,
            COALESCE(SUM(QTA_TOTALE), 0)     AS tot_bottiglie
        FROM vini_bottiglie
        GROUP BY TIPOLOGIA
        ORDER BY tot_bottiglie DESC;
        """
    ).fetchall()

    conn.close()

    return {
        "total_vini":        kpi["total_vini"],
        "referenze_attive":  kpi["referenze_attive"],
        "total_bottiglie":   kpi["total_bottiglie"],
        "vini_in_carta":     kpi["vini_in_carta"],
        "vini_con_giacenza": kpi["vini_con_giacenza"],
        "vini_senza_listino": kpi["vini_senza_listino"],
        "valore_acquisto":   round(kpi["valore_acquisto"], 2),
        "valore_carta":      round(kpi["valore_carta"], 2),
        "alert_carta_senza_giacenza": alert_carta_list,
        "total_alert_carta":          len(alert_carta_list),
        # RD.1: il FE usa la soglia per il testo del banner ("meno di N giorni
        # di scorta") senza doverla richiedere a /vini/settings/widget/.
        "alert_carta_giorni_copertura": SETTING_COPERTURA_GG,
        "total_vini_fermi":           len(vini_fermi),
        "vini_senza_listino_list":    [dict(r) for r in senza_listino],
        "vendute_oggi":               kpi_vendite["vendute_oggi"],
        "vendute_7gg":                kpi_vendite["vendute_7gg"],
        "vendute_30gg":               kpi_vendite["vendute_30gg"],
        "aperte_oggi":                kpi_aperte["aperte_oggi"],
        "aperte_7gg":                 kpi_aperte["aperte_7gg"],
        "aperte_30gg":                kpi_aperte["aperte_30gg"],
        "vendite_recenti":            [dict(r) for r in vendite_recenti],
        "movimenti_operativi":        [dict(r) for r in movimenti_operativi],
        "top_venduti_30gg":           [dict(r) for r in top_venduti],
        "vini_fermi":                 [_with_ritmo(r) for r in vini_fermi],
        "movimenti_recenti":          [dict(r) for r in movimenti_recenti],
        "distribuzione_tipologie":    [dict(r) for r in distribuzione],
    }


# ---------------------------------------------------------
# RICERCA DUPLICATI PER INSERIMENTO
# ---------------------------------------------------------
def find_potential_duplicates(
    descrizione: str,
    produttore: Optional[str] = None,
    annata: Optional[str] = None,
    formato: Optional[str] = None,
    max_results: int = 20,
) -> List[sqlite3.Row]:
    """
    Cerca possibili duplicati in vini_magazzino.

    Criteri (molto conservativi, versione 1):
    - match esatto su DESCRIZIONE normalizzata (UPPER + TRIM)
    - se produttore/annata/formato sono valorizzati, li usiamo come filtri aggiuntivi.

    In futuro possiamo rendere la logica più "fuzzy" (LIKE, similarità, ecc.),
    ma per ora ci concentriamo sugli uguali veri.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    where = ["UPPER(TRIM(DESCRIZIONE)) = UPPER(TRIM(?))"]
    params: list[Any] = [descrizione]

    if produttore:
        where.append("UPPER(TRIM(PRODUTTORE)) = UPPER(TRIM(?))")
        params.append(produttore)

    if annata:
        where.append("TRIM(ANNATA) = TRIM(?)")
        params.append(annata)

    if formato:
        where.append("TRIM(FORMATO) = TRIM(?)")
        params.append(formato)

    where_sql = " AND ".join(where)

    sql = f"""
        SELECT
            id,
            DESCRIZIONE,
            PRODUTTORE,
            ANNATA,
            FORMATO,
            NAZIONE,
            REGIONE,
            COALESCE(QTA_TOTALE, 0) AS QTA_TOTALE,
            PREZZO_CARTA
        FROM vini_bottiglie
        WHERE {where_sql}
        ORDER BY NAZIONE, REGIONE, PRODUTTORE, DESCRIZIONE
        LIMIT ?;
    """

    params.append(max_results)
    rows = cur.execute(sql, params).fetchall()
    conn.close()
    return list(rows)


# ---------------------------------------------------------
# MATRICE CELLE
# ---------------------------------------------------------
def matrice_get_stato() -> Dict[str, Any]:
    """
    Ritorna lo stato completo della matrice:
    - config: righe e colonne dalla locazioni_config (tipo=matrice)
    - celle: lista di {riga, colonna, vino_id, descrizione}
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    # Carica config matrice
    config_row = cur.execute(
        "SELECT righe, colonne, nome FROM locazioni_config WHERE tipo = 'matrice' LIMIT 1"
    ).fetchone()

    if not config_row:
        conn.close()
        return {"righe": 0, "colonne": 0, "nome": "Matrice", "celle": []}

    righe = config_row["righe"] or 0
    colonne = config_row["colonne"] or 0
    nome = config_row["nome"] or "Matrice"

    # Carica celle occupate con info vino
    rows = cur.execute(
        """
        SELECT mc.riga, mc.colonna, mc.vino_id,
               v.DESCRIZIONE, v.PRODUTTORE, v.ANNATA, v.TIPOLOGIA
        FROM matrice_celle mc
        JOIN vini_bottiglie v ON v.id = mc.vino_id
        ORDER BY mc.riga, mc.colonna;
        """
    ).fetchall()
    conn.close()

    celle = [dict(r) for r in rows]
    return {"righe": righe, "colonne": colonne, "nome": nome, "celle": celle}


def matrice_get_celle_vino(vino_id: int) -> List[Dict[str, Any]]:
    """Ritorna le celle assegnate a un vino specifico."""
    conn = get_magazzino_connection()
    cur = conn.cursor()
    rows = cur.execute(
        "SELECT id, riga, colonna FROM matrice_celle WHERE vino_id = ? ORDER BY riga, colonna",
        (vino_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def matrice_assegna_cella(vino_id: int, riga: int, colonna: int) -> Dict[str, Any]:
    """
    Assegna una cella a un vino. Fallisce se la cella è già occupata (UNIQUE constraint).
    Aggiorna automaticamente QTA_LOC3 e QTA_TOTALE.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()
    now = _now_iso()

    try:
        cur.execute(
            "INSERT INTO matrice_celle (vino_id, riga, colonna, created_at) VALUES (?, ?, ?, ?)",
            (vino_id, riga, colonna, now),
        )
    except sqlite3.IntegrityError:
        # Cella già occupata — scopri da chi
        existing = cur.execute(
            """SELECT mc.vino_id, v.DESCRIZIONE
               FROM matrice_celle mc JOIN vini_bottiglie v ON v.id = mc.vino_id
               WHERE mc.riga = ? AND mc.colonna = ?""",
            (riga, colonna),
        ).fetchone()
        conn.close()
        desc = existing["DESCRIZIONE"] if existing else "?"
        raise ValueError(f"Cella ({colonna},{riga}) già occupata da: {desc}")

    # Ricalcola QTA_LOC3 per questo vino
    _recalc_qta_loc3_from_matrice(conn, cur, vino_id)
    conn.commit()
    conn.close()

    return {"ok": True, "riga": riga, "colonna": colonna}


def matrice_rimuovi_cella(vino_id: int, riga: int, colonna: int) -> Dict[str, Any]:
    """
    Rimuove una cella assegnata a un vino.
    Aggiorna automaticamente QTA_LOC3 e QTA_TOTALE.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM matrice_celle WHERE vino_id = ? AND riga = ? AND colonna = ?",
        (vino_id, riga, colonna),
    )

    _recalc_qta_loc3_from_matrice(conn, cur, vino_id)
    conn.commit()
    conn.close()

    return {"ok": True}


def matrice_set_celle_vino(vino_id: int, celle: List[Dict[str, int]]) -> Dict[str, Any]:
    """
    Imposta le celle per un vino (sostituisce tutte le assegnazioni precedenti).
    celle = [{"riga": 1, "colonna": 5}, {"riga": 1, "colonna": 6}, ...]
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()
    now = _now_iso()

    # Rimuovi celle esistenti per questo vino
    cur.execute("DELETE FROM matrice_celle WHERE vino_id = ?", (vino_id,))

    # Inserisci nuove celle
    conflitti = []
    for c in celle:
        try:
            cur.execute(
                "INSERT INTO matrice_celle (vino_id, riga, colonna, created_at) VALUES (?, ?, ?, ?)",
                (vino_id, c["riga"], c["colonna"], now),
            )
        except sqlite3.IntegrityError:
            conflitti.append(f"({c['colonna']},{c['riga']})")

    _recalc_qta_loc3_from_matrice(conn, cur, vino_id)
    conn.commit()
    conn.close()

    result: Dict[str, Any] = {"ok": True, "celle_assegnate": len(celle) - len(conflitti)}
    if conflitti:
        result["conflitti"] = conflitti
    return result


def matrice_import_from_all_locations() -> dict:
    """
    Migrazione: cerca valori con coordinate matrice in TUTTE le locazioni
    (FRIGORIFERO, LOCAZIONE_1, LOCAZIONE_2, LOCAZIONE_3).
    Per ogni vino trovato:
    1. Parsa le coordinate (N,N) dal testo
    2. Le inserisce in matrice_celle
    3. Pulisce il vecchio campo (imposta a NULL e QTA a 0)
    4. Ricalcola LOCAZIONE_3 e QTA_LOC3 dalla tabella matrice_celle

    I vecchi valori sono nel formato (colonna,riga) — col prima, riga dopo.
    Internamente matrice_celle salva (riga, colonna) come colonne separate.
    """
    import re
    conn = get_magazzino_connection()
    cur = conn.cursor()
    now = _now_iso()

    LOC_COLUMNS = {
        "FRIGORIFERO": "QTA_FRIGO",
        "LOCAZIONE_1": "QTA_LOC1",
        "LOCAZIONE_2": "QTA_LOC2",
        "LOCAZIONE_3": "QTA_LOC3",
    }

    rows = cur.execute(
        "SELECT id, DESCRIZIONE, FRIGORIFERO, QTA_FRIGO, "
        "LOCAZIONE_1, QTA_LOC1, LOCAZIONE_2, QTA_LOC2, "
        "LOCAZIONE_3, QTA_LOC3 FROM vini_bottiglie ORDER BY id"
    ).fetchall()

    existing_vino_ids = set(r[0] for r in cur.execute(
        "SELECT DISTINCT vino_id FROM matrice_celle"
    ).fetchall())

    importati = 0
    skipped = 0
    errori = []
    dettagli = []

    for row in rows:
        vino_id = row["id"]
        desc = row["DESCRIZIONE"] or "?"

        # Cerca coordinate matrice in ogni campo locazione
        all_coords = []
        campi_trovati = []
        for loc_col in LOC_COLUMNS:
            val = row[loc_col]
            if not val:
                continue
            if "matrice" in val.lower() or re.search(r'\(?\d+\s*,\s*\d+\)?', val):
                # Prima prova con parentesi, poi senza
                coords = re.findall(r'\((\d+)\s*,\s*(\d+)\)', val)
                if not coords:
                    coords = re.findall(r'(\d+)\s*,\s*(\d+)', val)
                if coords:
                    all_coords.extend(coords)
                    campi_trovati.append(loc_col)

        if not all_coords:
            continue

        if vino_id in existing_vino_ids:
            skipped += 1
            continue

        celle_importate = 0
        celle_errori = []
        for n1, n2 in all_coords:
            # Vecchio formato: (colonna, riga) — n1=colonna, n2=riga
            col_val = int(n1)
            rig_val = int(n2)
            try:
                cur.execute(
                    "INSERT INTO matrice_celle (vino_id, riga, colonna, created_at) VALUES (?, ?, ?, ?)",
                    (vino_id, rig_val, col_val, now),
                )
                celle_importate += 1
            except Exception as e:
                celle_errori.append(f"({col_val},{rig_val}): {e}")

        if celle_importate > 0:
            # Pulisci i vecchi campi che contenevano le coordinate matrice
            for loc_col in campi_trovati:
                qta_col = LOC_COLUMNS[loc_col]
                cur.execute(
                    f"UPDATE vini_bottiglie SET {loc_col} = NULL, {qta_col} = 0, UPDATED_AT = ? WHERE id = ?",
                    (now, vino_id),
                )

            # Ricalcola LOCAZIONE_3 dalla tabella matrice_celle
            _recalc_qta_loc3_from_matrice(conn, cur, vino_id)
            importati += 1
            dettagli.append({
                "vino_id": vino_id, "descrizione": desc,
                "campi_originali": campi_trovati,
                "celle_importate": celle_importate,
            })

        if celle_errori:
            errori.append({"vino_id": vino_id, "descrizione": desc, "errori_celle": celle_errori})

    conn.commit()
    conn.close()
    return {"importati": importati, "skipped": skipped, "errori": errori, "dettagli": dettagli}


def matrice_recalc_preview() -> list:
    """Mostra anteprima prima/dopo per tutti i vini con celle matrice."""
    conn = get_magazzino_connection()
    cur = conn.cursor()
    vino_ids = [r["vino_id"] for r in cur.execute(
        "SELECT DISTINCT vino_id FROM matrice_celle"
    ).fetchall()]
    results = []
    for vid in vino_ids:
        vino = cur.execute(
            "SELECT id, DESCRIZIONE, LOCAZIONE_3 FROM vini_bottiglie WHERE id = ?", (vid,)
        ).fetchone()
        celle_rows = cur.execute(
            "SELECT riga, colonna FROM matrice_celle WHERE vino_id = ? ORDER BY riga, colonna",
            (vid,),
        ).fetchall()
        new_text = ", ".join(f"({r['colonna']},{r['riga']})" for r in celle_rows)
        results.append({
            "id": vid,
            "descrizione": vino["DESCRIZIONE"] if vino else "?",
            "prima": vino["LOCAZIONE_3"] if vino else None,
            "dopo": new_text if celle_rows else None,
        })
    conn.close()
    return results


def matrice_recalc_all() -> int:
    """Ricalcola LOCAZIONE_3 (formato col,riga) per TUTTI i vini con celle matrice.
    Utile dopo migrazione formato coordinate. Ritorna il numero di vini aggiornati."""
    conn = get_magazzino_connection()
    cur = conn.cursor()
    vino_ids = [r["vino_id"] for r in cur.execute(
        "SELECT DISTINCT vino_id FROM matrice_celle"
    ).fetchall()]
    for vid in vino_ids:
        _recalc_qta_loc3_from_matrice(conn, cur, vid)
    conn.commit()
    conn.close()
    return len(vino_ids)


def _recalc_qta_loc3_from_matrice(conn: sqlite3.Connection, cur: sqlite3.Cursor, vino_id: int) -> None:
    """Ricalcola QTA_LOC3 dal conteggio celle matrice e aggiorna QTA_TOTALE."""
    count_row = cur.execute(
        "SELECT COUNT(*) AS n FROM matrice_celle WHERE vino_id = ?",
        (vino_id,),
    ).fetchone()
    qta_loc3 = count_row["n"] if count_row else 0

    # Aggiorna LOCAZIONE_3 con un riassunto e QTA_LOC3
    if qta_loc3 > 0:
        # Costruisci lista celle per il campo di testo
        celle_rows = cur.execute(
            "SELECT riga, colonna FROM matrice_celle WHERE vino_id = ? ORDER BY riga, colonna",
            (vino_id,),
        ).fetchall()
        loc3_text = ", ".join(f"({r['colonna']},{r['riga']})" for r in celle_rows)
    else:
        loc3_text = None

    cur.execute(
        "UPDATE vini_bottiglie SET LOCAZIONE_3 = ?, QTA_LOC3 = ?, UPDATED_AT = ? WHERE id = ?",
        (loc3_text, qta_loc3, _now_iso(), vino_id),
    )
    _recalc_qta_totale(conn, vino_id)


# ---------------------------------------------------------
# INVARIANTE MATRICE + COERENZA GIACENZE (vini 3.89, 2026-09-10)
#
# Regola: QTA_LOC3 ≡ numero di righe di matrice_celle per quel vino.
# loc3 È la matrice (99/99 vini al 2026-09-10): una cella = una bottiglia.
#
# Perché: il #607 (Toscana 50 e 50) aveva QTA_LOC3=1 con zero celle — la
# mig 134 del cutover di maggio aveva saltato di proposito i vini in matrice
# e nessuno li aveva riallineati. La scheda mostrava posti tutti a zero e
# totale 1, e non c'era modo di togliere la bottiglia: "Modifica giacenze"
# non tocca loc3 e la griglia non aveva celle da cliccare.
#
# Da qui in poi QTA_LOC3 non si muove mai per differenza: si riscrive dalle
# celle (movimenti con celle, griglia, creazione, delete movimento). Quello
# che resta fuori (residui storici, totale ≠ somma dei posti per carichi
# senza locazione) lo trova verifica_coerenza_giacenze(): banner in scheda
# con "Riallinea" + checker M.F `vini_giacenze_incoerenti`.
# ---------------------------------------------------------

_RE_CELLA_LOC3 = re.compile(r"\((\d+)\s*,\s*(\d+)\)")


def _fmt_cella(riga: int, colonna: int) -> str:
    """Formato mostrato ovunque in UI e in LOCAZIONE_3: (colonna,riga)."""
    return f"({colonna},{riga})"


def _celle_da_testo_loc3(testo: Any) -> List[tuple]:
    """'(3,6), (3,7)' → [(riga, colonna), …]. Il testo è in formato (colonna,riga)."""
    if not testo:
        return []
    out: List[tuple] = []
    for col, rig in _RE_CELLA_LOC3.findall(str(testo)):
        t = (int(rig), int(col))
        if t not in out:
            out.append(t)
    return out


def _normalizza_celle(celle: Optional[List[Any]]) -> List[tuple]:
    """[[r, c], (r, c), {riga, colonna}] → [(riga, colonna)] senza doppioni."""
    out: List[tuple] = []
    for x in celle or []:
        if isinstance(x, dict):
            t = (int(x["riga"]), int(x["colonna"]))
        else:
            t = (int(x[0]), int(x[1]))
        if t not in out:
            out.append(t)
    return out


def _verifica_celle_libere(cur: sqlite3.Cursor, celle: List[tuple]) -> None:
    """Solleva ValueError se una cella è fuori griglia o già occupata."""
    cfg = cur.execute(
        "SELECT righe, colonne FROM locazioni_config WHERE tipo = 'matrice' LIMIT 1"
    ).fetchone()
    if not cfg or not cfg["righe"] or not cfg["colonne"]:
        raise ValueError("Matrice non configurata (Impostazioni → Locazioni).")
    righe, colonne = int(cfg["righe"]), int(cfg["colonne"])
    for (r, c) in celle:
        if not (1 <= r <= righe and 1 <= c <= colonne):
            raise ValueError(
                f"Cella {_fmt_cella(r, c)} fuori dalla matrice ({colonne} colonne × {righe} righe)."
            )
        occ = cur.execute(
            """SELECT mc.vino_id, v.DESCRIZIONE
               FROM matrice_celle mc LEFT JOIN vini_bottiglie v ON v.id = mc.vino_id
               WHERE mc.riga = ? AND mc.colonna = ?""",
            (r, c),
        ).fetchone()
        if occ:
            raise ValueError(
                f"Cella {_fmt_cella(r, c)} già occupata da: {occ['DESCRIZIONE'] or ('vino #' + str(occ['vino_id']))}"
            )


def _sync_loc3_da_matrice(cur: sqlite3.Cursor, vino_id: int) -> None:
    """Riscrive QTA_LOC3 e LOCAZIONE_3 dalle celle del vino.
    A differenza di _recalc_qta_loc3_from_matrice NON tocca QTA_TOTALE e NON
    committa: lo usa chi gestisce il totale per conto suo (movimenti)."""
    celle = cur.execute(
        "SELECT riga, colonna FROM matrice_celle WHERE vino_id = ? ORDER BY riga, colonna",
        (vino_id,),
    ).fetchall()
    testo = ", ".join(_fmt_cella(r["riga"], r["colonna"]) for r in celle) or None
    cur.execute(
        "UPDATE vini_bottiglie SET LOCAZIONE_3 = ?, QTA_LOC3 = ?, UPDATED_AT = ? WHERE id = ?",
        (testo, len(celle), _now_iso(), vino_id),
    )


def _valida_celle_movimento_loc3(
    cur: sqlite3.Cursor, vino_id: int, tipo: str, qta: int, celle_matrice: Optional[List[Any]]
) -> Optional[List[tuple]]:
    """Regole di un movimento su loc3 (matrice). Ritorna le celle da
    occupare (CARICO) / svuotare (SCARICO, VENDITA), oppure None nel solo caso
    ammesso senza celle: scarico di un vino con QTA_LOC3 > 0 e zero celle."""
    celle = _normalizza_celle(celle_matrice)
    mie = {
        (r["riga"], r["colonna"])
        for r in cur.execute(
            "SELECT riga, colonna FROM matrice_celle WHERE vino_id = ?", (vino_id,)
        ).fetchall()
    }

    if tipo == "CARICO":
        if not celle:
            raise ValueError(
                "Per caricare in matrice scegli dalla griglia le celle libere (una per bottiglia)."
            )
        if len(celle) != qta:
            raise ValueError(
                f"Hai scelto {len(celle)} celle ma la quantità è {qta}: una cella per bottiglia."
            )
        _verifica_celle_libere(cur, celle)
        return celle

    # SCARICO / VENDITA
    if not mie:
        if celle:
            raise ValueError("Questo vino non ha celle in matrice: niente da svuotare in griglia.")
        return None  # residuo senza celle → scarico diretto (il chiamante controlla la qta)
    if not celle:
        raise ValueError(
            f"Questo vino è in matrice ({len(mie)} celle): scegli le celle da svuotare."
        )
    if len(celle) != qta:
        raise ValueError(
            f"Hai scelto {len(celle)} celle ma la quantità è {qta}: una cella per bottiglia."
        )
    estranee = [c for c in celle if c not in mie]
    if estranee:
        r, c = estranee[0]
        raise ValueError(f"La cella {_fmt_cella(r, c)} non è di questo vino.")
    return celle


def _prepara_loc3_creazione(cur: sqlite3.Cursor, data: Dict[str, Any]) -> List[tuple]:
    """Creazione vino (form, import Excel, wizard): loc3 nasce dalle celle
    scritte in LOCAZIONE_3. Azzera QTA_LOC3/LOCAZIONE_3 nel dict (li riscrive
    _sync_loc3_da_matrice dopo l'INSERT) e ritorna le celle da occupare."""
    celle = _celle_da_testo_loc3(data.get("LOCAZIONE_3"))
    q = int(data.get("QTA_LOC3") or 0)
    data["LOCAZIONE_3"] = None
    data["QTA_LOC3"] = 0
    if not celle and q == 0:
        return []
    if not celle:
        raise ValueError(
            f"Matrice: {q} bt senza celle. In LOCAZIONE_3 indica una cella per "
            "bottiglia, formato (colonna,riga), es. (3,6), (3,7)."
        )
    if q and q != len(celle):
        raise ValueError(
            f"Matrice: QTA_LOC3 = {q} ma in LOCAZIONE_3 ci sono {len(celle)} celle. "
            "Una cella per bottiglia."
        )
    _verifica_celle_libere(cur, celle)
    return celle


def verifica_coerenza_giacenze(vino_id: Optional[int] = None) -> List[Dict[str, Any]]:
    """Vini con giacenza incoerente. Due controlli:
      - matrice: QTA_LOC3 ≠ celle del vino in matrice_celle
      - totale:  QTA_TOTALE ≠ frigo + loc1 + loc2 + loc3
    Ritorna una riga per vino con `problemi` leggibili (lista vuota = tutto ok)."""
    conn = get_magazzino_connection()
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT b.id, b.DESCRIZIONE, b.ANNATA,
               COALESCE(b.QTA_TOTALE, 0) AS tot,
               COALESCE(b.QTA_FRIGO, 0) + COALESCE(b.QTA_LOC1, 0)
                 + COALESCE(b.QTA_LOC2, 0) + COALESCE(b.QTA_LOC3, 0) AS somma,
               COALESCE(b.QTA_LOC3, 0) AS loc3,
               (SELECT COUNT(*) FROM matrice_celle mc WHERE mc.vino_id = b.id) AS celle
        FROM vini_bottiglie b
        WHERE (? IS NULL OR b.id = ?)
        ORDER BY b.id
        """,
        (vino_id, vino_id),
    ).fetchall()
    conn.close()

    out: List[Dict[str, Any]] = []
    for r in rows:
        problemi = []
        if r["loc3"] != r["celle"]:
            problemi.append(
                f"matrice: la scheda conta {r['loc3']} bt, in griglia ci sono {r['celle']} celle"
            )
        # Il totale va confrontato con i posti "veri" (loc3 = celle).
        posti = r["somma"] - r["loc3"] + r["celle"]
        if r["tot"] != posti:
            diff = r["tot"] - posti
            if diff > 0:
                problemi.append(f"{diff} bt senza posizione (totale {r['tot']}, posti {posti})")
            else:
                problemi.append(f"i posti contano {-diff} bt in più del totale ({posti} contro {r['tot']})")
        if problemi:
            out.append({
                "id": r["id"],
                "descrizione": r["DESCRIZIONE"],
                "annata": r["ANNATA"],
                "qta_totale": r["tot"],
                "posti": posti,
                "qta_loc3": r["loc3"],
                "celle_matrice": r["celle"],
                "problemi": problemi,
            })
    return out


def riallinea_giacenza_vino(vino_id: int, utente: Optional[str] = None) -> Dict[str, Any]:
    """Rimette in piedi l'invariante su un vino: QTA_LOC3 := celle, poi
    QTA_TOTALE := somma dei posti. Se il totale cambia, lo storico riceve una
    RETTIFICA (chi, quando, da → a) — mai modifiche silenziose."""
    conn = get_magazzino_connection()
    cur = conn.cursor()
    row = cur.execute(
        "SELECT COALESCE(QTA_TOTALE, 0) AS q FROM vini_bottiglie WHERE id = ?", (vino_id,)
    ).fetchone()
    if not row:
        conn.close()
        raise ValueError(f"Vino id={vino_id} non trovato")
    prima = int(row["q"])
    _sync_loc3_da_matrice(cur, vino_id)
    conn.commit()
    _recalc_qta_totale(conn, vino_id)  # committa
    dopo = int(cur.execute(
        "SELECT COALESCE(QTA_TOTALE, 0) AS q FROM vini_bottiglie WHERE id = ?", (vino_id,)
    ).fetchone()["q"])
    conn.close()

    if dopo != prima:
        registra_movimento(
            vino_id=vino_id,
            tipo="RETTIFICA",
            qta=dopo,
            utente=utente or "sistema",
            note=f"Riallineamento giacenza ai posti reali (da {prima} a {dopo} bt)",
            origine="RIALLINEA",
            qta_precedente=prima,
        )
    return {"prima": prima, "dopo": dopo}


# ---------------------------------------------------------
# ORDINI PENDING (Widget Riordini — Fase 3, sessione 2026-04-20)
# Design: docs/modulo_vini_riordini.md §3.1 e §4
# Regola: un solo ordine aperto per vino (UNIQUE su vino_id).
# ---------------------------------------------------------
def list_ordini_pending() -> List[Dict[str, Any]]:
    """
    Lista completa degli ordini pending (join con vini_magazzino per
    avere descrizione, produttore, distributore già pronti lato FE).
    Ordinato per data_ordine desc.
    """
    conn = get_magazzino_connection()
    try:
        rows = conn.execute(
            """
            SELECT
              op.id             AS id,
              op.vino_id        AS vino_id,
              op.qta            AS qta,
              op.data_ordine    AS data_ordine,
              op.note           AS note,
              op.utente         AS utente,
              op.created_at     AS created_at,
              op.updated_at     AS updated_at,
              v.DESCRIZIONE     AS DESCRIZIONE,
              v.ANNATA          AS ANNATA,
              v.TIPOLOGIA       AS TIPOLOGIA,
              v.PRODUTTORE      AS PRODUTTORE,
              v.DISTRIBUTORE    AS DISTRIBUTORE,
              v.RAPPRESENTANTE  AS RAPPRESENTANTE,
              v.QTA_TOTALE      AS QTA_TOTALE
            FROM vini_ordini_pending op
            JOIN vini_bottiglie v ON v.id = op.vino_id
            ORDER BY op.data_ordine DESC, op.id DESC;
            """
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_ordine_pending(vino_id: int) -> Optional[Dict[str, Any]]:
    """Ritorna l'ordine pending di un vino (o None se non esiste)."""
    conn = get_magazzino_connection()
    try:
        row = conn.execute(
            "SELECT * FROM vini_ordini_pending WHERE vino_id = ?;",
            (vino_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def upsert_ordine_pending(
    vino_id: int,
    qta: int,
    utente: str,
    note: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Crea o aggiorna l'ordine pending per il vino.
    - qta deve essere > 0 (il CHECK DB lo garantisce ma falliamo prima con
      un messaggio chiaro).
    - Se esiste già un ordine, aggiorna qta/note/updated_at ma **mantiene**
      data_ordine e created_at originali (la data dell'ordine non cambia
      per edit di quantità).
    - Se non esiste, lo crea con data_ordine = now.

    Ritorna il record finale come dict.
    """
    if qta is None or int(qta) <= 0:
        raise ValueError("La quantità ordinata deve essere > 0")
    qta = int(qta)

    now = _now_iso()

    conn = get_magazzino_connection()
    cur = conn.cursor()
    try:
        # Verifica che il vino esista (evita FK silenziosa su SQLite
        # senza PRAGMA foreign_keys=ON)
        vino_row = cur.execute(
            "SELECT id FROM vini_bottiglie WHERE id = ?;",
            (vino_id,),
        ).fetchone()
        if not vino_row:
            raise ValueError(f"Vino id={vino_id} non trovato")

        existing = cur.execute(
            "SELECT id FROM vini_ordini_pending WHERE vino_id = ?;",
            (vino_id,),
        ).fetchone()

        if existing:
            cur.execute(
                """
                UPDATE vini_ordini_pending
                SET qta = ?, note = ?, utente = ?, updated_at = ?
                WHERE vino_id = ?;
                """,
                (qta, note, utente, now, vino_id),
            )
        else:
            cur.execute(
                """
                INSERT INTO vini_ordini_pending
                (vino_id, qta, data_ordine, note, utente, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (vino_id, qta, now, note, utente, now, now),
            )

        conn.commit()

        row = cur.execute(
            "SELECT * FROM vini_ordini_pending WHERE vino_id = ?;",
            (vino_id,),
        ).fetchone()
        return dict(row) if row else {}
    finally:
        conn.close()


def delete_ordine_pending(vino_id: int) -> bool:
    """
    Cancella l'ordine pending del vino. Ritorna True se esisteva,
    False se non c'era nulla da cancellare.
    """
    conn = get_magazzino_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "DELETE FROM vini_ordini_pending WHERE vino_id = ?;",
            (vino_id,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def conferma_arrivo_ordine_pending(
    vino_id: int,
    qta_ricevuta: int,
    utente: str,
    note: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Transazione atomica Fase 5 (sessione 2026-04-20):
    quando la merce ordinata arriva, in UNA SOLA transazione:
      1. verifica che l'ordine pending esista,
      2. aggiorna `vini_magazzino.QTA_TOTALE` sommando la qta ricevuta,
      3. registra un movimento CARICO (origine='ORDINE_ARRIVO'),
      4. cancella il record `vini_ordini_pending` del vino.

    Se qta_ricevuta ≠ qta_ordinata, la differenza finisce in coda alle
    note del movimento: "(ordinate X, ricevute Y, delta ±Z)". Così lo
    storico movimenti tiene traccia degli ammanchi/eccedenze.

    Ritorna un dict con il riepilogo dell'operazione; solleva ValueError
    in caso di vino/ordine mancanti o qta_ricevuta ≤ 0.

    Tutto dentro `vini_magazzino.sqlite3` → transazione atomica vera
    (non tocca foodcost.db). Non usa `registra_movimento` perché qui
    abbiamo bisogno del controllo fine sulla stessa conn.
    """
    if qta_ricevuta is None or int(qta_ricevuta) <= 0:
        raise ValueError("qta_ricevuta deve essere > 0")
    qta_ricevuta = int(qta_ricevuta)

    now = _now_iso()
    conn = get_magazzino_connection()
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        cur.execute("BEGIN IMMEDIATE;")

        # 1. Vino esistente?
        row = cur.execute(
            "SELECT COALESCE(QTA_TOTALE, 0) AS q FROM vini_bottiglie WHERE id = ?;",
            (vino_id,),
        ).fetchone()
        if not row:
            conn.rollback()
            raise ValueError(f"Vino id={vino_id} non trovato")

        # 2. Ordine pending esistente?
        ord_row = cur.execute(
            "SELECT id, qta FROM vini_ordini_pending WHERE vino_id = ?;",
            (vino_id,),
        ).fetchone()
        if not ord_row:
            conn.rollback()
            raise ValueError(f"Nessun ordine pending per vino id={vino_id}")

        qta_ordinata = int(ord_row["qta"])
        ordine_id = int(ord_row["id"])
        differenza = qta_ricevuta - qta_ordinata

        # 3. Aggiorna giacenza + UPDATED_AT
        nuova_qta = int(row["q"]) + qta_ricevuta
        cur.execute(
            "UPDATE vini_bottiglie SET QTA_TOTALE = ?, UPDATED_AT = ? WHERE id = ?;",
            (nuova_qta, now, vino_id),
        )

        # 4. Componi nota finale (differenza sempre loggata se ≠ 0)
        note_base = (note or "").strip()
        if differenza != 0:
            suffix = f"(ordinate {qta_ordinata}, ricevute {qta_ricevuta}, delta {differenza:+d})"
            note_finale = f"{note_base} {suffix}".strip() if note_base else suffix
        else:
            note_finale = note_base or None

        # 5. Inserisci movimento CARICO (locazione NULL: arrivo generico;
        #    l'utente può distribuirlo nelle locazioni con movimenti manuali).
        cur.execute(
            """INSERT INTO vini_magazzino_movimenti
               (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at)
               VALUES (?, ?, 'CARICO', ?, NULL, ?, 'ORDINE_ARRIVO', ?, ?);""",
            (vino_id, now, qta_ricevuta, note_finale, utente, now),
        )
        movimento_id = cur.lastrowid

        # 5-bis. vini 3.61 (2026-05-22): l'ordine è arrivato → azzero
        # STATO_RIORDINO se era '0' (Ordinato). Loggo la transizione nello
        # storico modifiche.
        sr_row = cur.execute(
            "SELECT STATO_RIORDINO FROM vini_bottiglie WHERE id = ?;", (vino_id,)
        ).fetchone()
        if sr_row and sr_row["STATO_RIORDINO"] == "0":
            cur.execute(
                "UPDATE vini_bottiglie SET STATO_RIORDINO = NULL, UPDATED_AT = ? WHERE id = ?;",
                (now, vino_id),
            )
            cur.execute(
                """INSERT INTO vini_magazzino_movimenti
                       (vino_id, data_mov, tipo, qta, locazione, note, origine, utente, created_at)
                   VALUES (?, ?, 'MODIFICA', 0, NULL, ?, 'ORDINE_ARRIVO', ?, ?);""",
                (
                    vino_id, now,
                    "STATO_RIORDINO: 0 (Ordinato) → — (auto-reset arrivo ordine)",
                    utente, now,
                ),
            )

        # 6. Cancella il pending (ultimo step: se qualcosa saltasse prima
        #    rollback → il pending resta, niente inconsistenze)
        cur.execute(
            "DELETE FROM vini_ordini_pending WHERE vino_id = ?;",
            (vino_id,),
        )

        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        conn.close()

    return {
        "ordine_id": ordine_id,
        "movimento_id": movimento_id,
        "qta_ordinata": qta_ordinata,
        "qta_ricevuta": qta_ricevuta,
        "differenza": differenza,
        "qta_totale_nuova": nuova_qta,
        "note_movimento": note_finale,
    }


# ---------------------------------------------------------
# STORICO PREZZI (Fase 6, sessione 2026-04-20)
# ---------------------------------------------------------
def list_prezzi_storico(
    vino_id: int,
    campo: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    """
    Ritorna lo storico prezzi di un vino, ordinato per data discendente (piu'
    recente prima). Se `campo` e' specificato (es. 'PREZZO_CARTA'), filtra.

    Ogni riga contiene: id, vino_id, campo, valore_prima, valore_dopo,
    utente, origine, note, created_at.
    """
    if campo and campo not in _PREZZI_TRACCIATI:
        raise ValueError(
            f"campo non valido: {campo}. Consentiti: {', '.join(_PREZZI_TRACCIATI)}"
        )
    conn = get_magazzino_connection()
    conn.row_factory = sqlite3.Row
    try:
        where = ["vino_id = ?"]
        params: List[Any] = [vino_id]
        if campo:
            where.append("campo = ?")
            params.append(campo)
        params.append(int(limit))
        sql = (
            "SELECT id, vino_id, campo, valore_prima, valore_dopo, "
            "utente, origine, note, created_at "
            "FROM vini_prezzi_storico "
            "WHERE " + " AND ".join(where) + " "
            "ORDER BY created_at DESC, id DESC LIMIT ?;"
        )
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def vendite_per_utente(
    data_da: Optional[str] = None, data_a: Optional[str] = None
) -> Dict[str, Any]:
    """
    Classifica delle vendite per utente (2026-12-05, Vendite › «Classifica»).

    Conta i movimenti VENDITA del periodo raggruppati per chi li ha registrati
    (`utente`, cioè l'utente TRGB con cui si è scaricata la bottiglia).
    Due conti SEPARATI, mai sommati (decisione Marco 2026-12-05):
    - bottiglie: bottiglie vendute intere (tutto ciò che non ha il marker [CALICI]);
    - al_calice: bottiglie aperte per la mescita (marker [CALICI]): è la bottiglia
      aperta, non il numero di calici versati, che TRGB non conosce;
    - valore: qta × prezzo_unitario (snapshot, mig 129) delle sole bottiglie intere.
      Le aperte al calice non hanno valore qui: il movimento porta il prezzo di carta
      della bottiglia, non l'incasso dei calici.
    Le ATTIVAZIONI da residuo ([CALICI-RESIDUO], tipo MODIFICA) non sono vendite
    e restano fuori. Gli utenti sono contati così come sono scritti nel
    movimento: due utenti diversi restano due righe.
    """
    where = ["m.tipo = 'VENDITA'"]
    params: List[Any] = []
    if data_da:
        where.append("date(m.data_mov) >= date(?)")
        params.append(data_da)
    if data_a:
        where.append("date(m.data_mov) <= date(?)")
        params.append(data_a)
    conn = get_magazzino_connection()
    try:
        rows = conn.execute(
            f"""
            SELECT COALESCE(NULLIF(TRIM(m.utente), ''), '—') AS utente,
                   COALESCE(SUM(CASE WHEN COALESCE(m.note, '') LIKE '%[CALICI]%' THEN 0 ELSE m.qta END), 0) AS bottiglie,
                   COALESCE(SUM(CASE WHEN COALESCE(m.note, '') LIKE '%[CALICI]%' THEN m.qta ELSE 0 END), 0) AS al_calice,
                   COUNT(*) AS movimenti,
                   ROUND(COALESCE(SUM(CASE WHEN COALESCE(m.note, '') LIKE '%[CALICI]%' THEN 0
                                           ELSE m.qta * COALESCE(m.prezzo_unitario, 0) END), 0), 2) AS valore,
                   MAX(m.data_mov) AS ultima_vendita
            FROM vini_magazzino_movimenti m
            WHERE {" AND ".join(where)}
            GROUP BY COALESCE(NULLIF(TRIM(m.utente), ''), '—')
            ORDER BY bottiglie DESC, al_calice DESC, utente ASC
            """,
            params,
        ).fetchall()
    finally:
        conn.close()
    items = [dict(r) for r in rows]
    return {
        "data_da": data_da,
        "data_a": data_a,
        "items": items,
        "totale_bottiglie": sum(i["bottiglie"] for i in items),
        "totale_al_calice": sum(i["al_calice"] for i in items),
        "totale_valore": round(sum(i["valore"] for i in items), 2),
    }
