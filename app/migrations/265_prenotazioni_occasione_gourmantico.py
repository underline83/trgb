# -*- coding: utf-8 -*-
# Modulo: prenotazioni
"""
265 — Occasione «Gourmantico» sulle prenotazioni vecchie (Marco 2026-12-08).

«mettila anche nelle vecchie, così riusciamo a "ricercarle"». Dal 2024 «Gourmantico» veniva
scritto solo nelle note (dello staff o del cliente). Qui diventa l'occasione della prenotazione,
quando l'occasione è vuota. Le note non si toccano.

Solo UPDATE su righe con occasione vuota: idempotente. In un locale senza queste note non fa niente.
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
        if not c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clienti_prenotazioni'").fetchone():
            return
        cur = c.execute(
            """
            UPDATE clienti_prenotazioni
               SET occasione = 'Gourmantico'
             WHERE TRIM(COALESCE(occasione, '')) = ''
               AND (LOWER(COALESCE(nota_ristorante, '')) LIKE '%gourmant%'
                    OR LOWER(COALESCE(nota_cliente, '')) LIKE '%gourmant%')
            """
        )
        c.commit()
        print(f"  + [265] occasione «Gourmantico» su {cur.rowcount} prenotazioni")
    finally:
        c.close()
