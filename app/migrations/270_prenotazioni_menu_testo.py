# -*- coding: utf-8 -*-
# Modulo: prenotazioni
"""
270 — Il menù messo a mano su una prenotazione (Marco 2026-12-12).

«Aggiungi un modo per mettere un menu; magari leggendo sia tra i template dei preventivi che farlo nuovo.»

clienti_prenotazioni.menu_testo / menu_prezzo: i piatti e il prezzo a persona del menù della prenotazione,
scritti a mano o copiati da un menù della libreria (clienti_menu_template). Sono una copia: se il menù in
libreria cambia, la prenotazione resta com'era. Il nome sta già in menu_nome, il legame con la libreria in
menu_template_id (mig 259). Non si usa menu_evento, che è dei preventivi confermati.

Solo ADD COLUMN controllati: idempotente.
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
            if "menu_testo" not in colonne:
                c.execute("ALTER TABLE clienti_prenotazioni ADD COLUMN menu_testo TEXT")
            if "menu_prezzo" not in colonne:
                c.execute("ALTER TABLE clienti_prenotazioni ADD COLUMN menu_prezzo TEXT")
        c.commit()
        print("  + [270] clienti_prenotazioni.menu_testo / menu_prezzo")
    finally:
        c.close()
