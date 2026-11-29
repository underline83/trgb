# -*- coding: utf-8 -*-
# Modulo: prenotazioni
"""
259 — Menù particolari per data e turno (Marco 2026-11-29).

«Se in una data c'è un menù particolare, dopo aver scelto data e ora devi mostrarlo: "In questa data
è possibile scegliere solo questo menù" […] Se invece in quella data è possibile fare un menù oppure
scegliere alla carta metti entrambe le opzioni.»

- prenotazioni_menu_giorni: una riga per data e turno, col menù della libreria dei preventivi
  (clienti_menu_template) e il modo: 'solo' (solo questo menù) | 'scelta' (menù oppure alla carta).
- clienti_prenotazioni.menu_template_id / menu_nome: il menù scelto sulla prenotazione (il nome è una
  copia, così resta anche se il menù in libreria cambia nome). Non si usa menu_evento, che è dei preventivi.

Solo CREATE TABLE IF NOT EXISTS e ADD COLUMN controllati: idempotente.
"""

import sqlite3

from app.utils.locale_data import locale_data_path

CLIENTI_DB = locale_data_path("clienti.sqlite3")


def upgrade(conn):
    """conn è foodcost.db (ignorato). Apriamo clienti.sqlite3 direttamente."""
    if not CLIENTI_DB.exists():
        print("  · clienti.sqlite3 non esiste ancora, skip")
        return
    c = sqlite3.connect(str(CLIENTI_DB))
    try:
        c.execute("""
            CREATE TABLE IF NOT EXISTS prenotazioni_menu_giorni (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                data        TEXT NOT NULL,
                turno       TEXT NOT NULL CHECK (turno IN ('pranzo', 'cena')),
                menu_id     INTEGER NOT NULL,
                modo        TEXT NOT NULL DEFAULT 'solo' CHECK (modo IN ('solo', 'scelta')),
                note        TEXT,
                creato_da   TEXT,
                created_at  TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at  TEXT,
                UNIQUE (data, turno)
            )
        """)
        c.execute("CREATE INDEX IF NOT EXISTS idx_pren_menu_giorni_data ON prenotazioni_menu_giorni (data)")
        if c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clienti_prenotazioni'").fetchone():
            colonne = {r[1] for r in c.execute("PRAGMA table_info(clienti_prenotazioni)")}
            if "menu_template_id" not in colonne:
                c.execute("ALTER TABLE clienti_prenotazioni ADD COLUMN menu_template_id INTEGER")
            if "menu_nome" not in colonne:
                c.execute("ALTER TABLE clienti_prenotazioni ADD COLUMN menu_nome TEXT")
        c.commit()
        print("  + [259] prenotazioni_menu_giorni, clienti_prenotazioni.menu_template_id / menu_nome")
    finally:
        c.close()
