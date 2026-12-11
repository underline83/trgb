# @version: v1.2 (2026-12-11) — accessi esterni (connettore_accessi) e registro delle chiamate (connettore_registro)
# v1.1 (2026-10-20) — connettore_accesso_q: i link usa-e-getta di Q nel browser
# v1.0 (2026-10-08) — nascita del connettore MCP (mattone M.K)
# -*- coding: utf-8 -*-
"""
Database del connettore MCP — TRGB Gestionale. Modulo: platform (M.K).

Le autorizzazioni OAuth con cui claude.ai entra in /mcp. Doc: docs/connettore_mcp.md.

- connettore_oauth_clienti — i client registrati da soli (Dynamic Client Registration)
- connettore_oauth_codici  — i codici dopo utente+PIN: 5 minuti, una volta sola
- connettore_oauth_token   — accesso (1 ora) e rinnovo (30 giorni, ruota a ogni uso)
- connettore_accesso_q     — i link con cui Q entra nel gestionale dal browser: due
                             minuti, una volta sola (dal 2026-10-20)
- connettore_accessi       — gli ACCESSI ESTERNI: un servizio che non è Claude né Q, con
                             un nome, un livello, le aree che può toccare e i suoi
                             indirizzi di ritorno (dal 2026-12-11, docs/connettore_accessi_esterni.md).
                             Codici e token portano `accesso_id` quando nascono da un accesso
- connettore_registro      — ogni chiamata a uno strumento: quando, chi, da quale accesso,
                             quale strumento, con che esito (dal 2026-12-11)

Codici e token si salvano come sha256, mai in chiaro. Ogni codice e token porta
lo username di chi ha autorizzato: gli strumenti rileggono il suo ruolo a ogni chiamata.

DB separato `connettore.sqlite3` nella cartella dati del locale, schema creato al
boot (CREATE TABLE IF NOT EXISTS), niente migrazioni numerate.
"""

import sqlite3

from app.utils.locale_data import locale_data_path

DB_PATH = locale_data_path("connettore.sqlite3")


def get_connettore_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


def init_connettore_db() -> None:
    conn = get_connettore_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS connettore_oauth_clienti (
            client_id   TEXT PRIMARY KEY,
            nome        TEXT,
            dati        TEXT NOT NULL,
            creato_il   TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS connettore_oauth_codici (
            hash        TEXT PRIMARY KEY,
            client_id   TEXT NOT NULL,
            username    TEXT NOT NULL,
            dati        TEXT NOT NULL,
            scade       REAL NOT NULL,
            creato_il   TEXT NOT NULL,
            usato_il    TEXT,
            famiglia    TEXT
        );
        CREATE TABLE IF NOT EXISTS connettore_oauth_token (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            hash        TEXT NOT NULL UNIQUE,
            tipo        TEXT NOT NULL CHECK (tipo IN ('accesso','rinnovo')),
            client_id   TEXT NOT NULL,
            username    TEXT NOT NULL,
            famiglia    TEXT NOT NULL,
            scade       INTEGER NOT NULL,
            creato_il   TEXT NOT NULL,
            usato_il    TEXT,
            revocato_il TEXT,
            motivo      TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_conn_token_famiglia ON connettore_oauth_token(famiglia);
        CREATE TABLE IF NOT EXISTS connettore_accesso_q (
            hash        TEXT PRIMARY KEY,
            scade       REAL NOT NULL,
            creato_da   TEXT NOT NULL,
            creato_il   TEXT NOT NULL,
            usato_il    TEXT
        );
        CREATE TABLE IF NOT EXISTS connettore_accessi (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            nome          TEXT NOT NULL,
            livello       TEXT NOT NULL,
            aree          TEXT NOT NULL,
            ritorni       TEXT NOT NULL,
            scade_il      TEXT,
            note          TEXT,
            creato_da     TEXT NOT NULL,
            creato_il     TEXT NOT NULL,
            modificato_il TEXT,
            revocato_il   TEXT,
            revocato_da   TEXT,
            motivo        TEXT
        );
        CREATE TABLE IF NOT EXISTS connettore_registro (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            ts            REAL NOT NULL,
            quando        TEXT NOT NULL,
            chi           TEXT,
            accesso_id    INTEGER,
            accesso_nome  TEXT,
            strumento     TEXT NOT NULL,
            area          TEXT,
            scrive        INTEGER NOT NULL DEFAULT 0,
            esito         TEXT NOT NULL CHECK (esito IN ('ok','errore','negato')),
            dettaglio     TEXT,
            argomenti     TEXT,
            ms            INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_conn_registro_ts ON connettore_registro(ts);
    """)
    # codici e token nati da un accesso esterno portano il suo id (NULL = Claude, come prima).
    # La colonna si aggiunge una volta sola: a regime qui non si scrive niente.
    for tabella in ("connettore_oauth_codici", "connettore_oauth_token"):
        colonne = {r["name"] for r in conn.execute(f"PRAGMA table_info({tabella})")}
        if "accesso_id" not in colonne:
            conn.execute(f"ALTER TABLE {tabella} ADD COLUMN accesso_id INTEGER")
    conn.commit()
    conn.close()
