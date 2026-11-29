# Modulo: clienti — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 260 — Rubrica del telefono: anche chi ha una prenotazione (2026-11-29)

Marco (29/11/2026): in rubrica entravano solo i clienti con almeno una stella, e
la prima stella arriva dopo la prima visita: chi prenota per la prima volta sul
telefono era solo un numero (riconferme, chiamate). «Se ha una prenotazione lo
metterei… se non raggiunge la stella (vuol dire che non è venuta) si cancella in
pochi giorni.»

clienti_impostazioni:
  rubrica_giorni_prenotazione '3' — entra in rubrica anche chi ha una prenotazione
      non cancellata da (oggi − N giorni) in avanti; 0 = spento (solo le stelle).
      Chi viene prende la stella e resta; chi cancella esce subito; chi non si
      presenta esce N giorni dopo la data.

Solo INSERT OR IGNORE, idempotente. DB: clienti.sqlite3.
"""

import sqlite3

from app.utils.locale_data import locale_data_path

CLIENTI_DB = locale_data_path("clienti.sqlite3")


def upgrade(conn):
    """conn e' foodcost.db (ignorato). Apriamo clienti.sqlite3 direttamente."""
    if not CLIENTI_DB.exists():
        print("  · clienti.sqlite3 non esiste ancora, skip")
        return
    cconn = sqlite3.connect(str(CLIENTI_DB))
    try:
        if cconn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='clienti_impostazioni'"
        ).fetchone():
            cconn.execute(
                "INSERT OR IGNORE INTO clienti_impostazioni (chiave, valore, descrizione) VALUES (?, ?, ?)",
                ("rubrica_giorni_prenotazione", "3",
                 "Rubrica telefono: entra anche chi ha una prenotazione non cancellata, fino a N giorni "
                 "dopo la data (0 = solo chi ha le stelle)"),
            )
            print("  + [260] clienti_impostazioni.rubrica_giorni_prenotazione = 3")
        cconn.commit()
    finally:
        cconn.close()
