# Modulo: acquisti — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 269 — fe_fatture.sconto_merce (2026-12-11)

Contesto (Marco, 11/12/2026, fattura Salvano 2167): 975,44 € in scadenzario,
pagati così con bonifico; 149,01 € erano righe di SCONTO MERCE (12 bottiglie
omaggio, salvagocce, cavatappi: TipoCessionePrestazione = SC, Natura N1,
«Escl. Art.15 C/1 N.2»). L'XML del fornitore diceva ImportoPagamento 826,43.
Fatture in Cloud dà come lordo e come rata il totale del documento, e TRGB lo
prendeva com'era.

Regola decisa da Marco: dal totale da pagare si tolgono SOLO le righe di
sconto merce (non le altre «escluse art. 15», che sono dovute).

Colonna nuova:
  fe_fatture.sconto_merce REAL
    NULL  = fattura non ancora controllata
    0     = controllata, nessuno sconto merce
    > 0   = valore della merce a titolo di sconto, GIÀ tolto da
            totale_fattura e imponibile_totale
  Totale del documento = totale_fattura + COALESCE(sconto_merce, 0).

Solo ADD COLUMN, senza NOT NULL e senza DEFAULT: le righe che ci sono restano
NULL e la sync FIC le controlla da sola (fase «sconto merce», a blocchi).
Nessun dato viene toccato qui. Idempotente. DB: foodcost.db.
"""
import sqlite3


def upgrade(conn: sqlite3.Connection) -> None:
    """conn = foodcost.db."""
    cur = conn.cursor()
    cols = {r[1] for r in cur.execute("PRAGMA table_info(fe_fatture)").fetchall()}
    if "sconto_merce" not in cols:
        cur.execute("ALTER TABLE fe_fatture ADD COLUMN sconto_merce REAL")
        print("  [269] aggiunta fe_fatture.sconto_merce")
    else:
        print("  [269] fe_fatture.sconto_merce già presente")
    conn.commit()
