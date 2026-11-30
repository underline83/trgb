# -*- coding: utf-8 -*-
# Modulo: prenotazioni
"""
261 — Provenienza delle prenotazioni dal widget (Marco 2026-11-29).

«sì registriamo cosa arriva da instagram, e se riusciamo a vedere meglio le divisioni da altri canali
ancor meglio». Il widget del sito sa da dove arriva chi prenota (link con ?da=instagram, utm_source,
o il sito da cui viene): lo scrive su clienti_prenotazioni.provenienza
(instagram / facebook / google / sito / whatsapp / newsletter / qr / altro).
Le prenotazioni di TheFork e quelle scritte dallo staff restano senza: il loro canale è in `canale`.

Solo ADD COLUMN controllato: idempotente.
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
        if c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clienti_prenotazioni'").fetchone():
            colonne = {r[1] for r in c.execute("PRAGMA table_info(clienti_prenotazioni)")}
            if "provenienza" not in colonne:
                c.execute("ALTER TABLE clienti_prenotazioni ADD COLUMN provenienza TEXT")
        c.commit()
        print("  + [261] clienti_prenotazioni.provenienza")
    finally:
        c.close()
