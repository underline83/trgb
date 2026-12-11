# Modulo: dipendenti (+ platform auth) — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 267 — Dipendenti: data di dimissione e accesso dei dimessi (2026-12-11)

Contesto (Marco, 11/12/2026): una volta dimesso, l'utente del dipendente resta attivo
per 6 mesi solo per leggere le proprie buste paga; tutto il resto è bloccato.
La regola NON è retroattiva: chi è già disattivato oggi resta senza data, cioè spento.
Logica in app/services/accesso_dimessi.py.

dipendenti
  data_dimissione            'AAAA-MM-GG'; scritta quando il dipendente viene disattivato
                             (NULL = attivo, oppure disattivato prima di questa regola)
dipendenti_settings
  dimessi_mesi_buste_paga    mesi di sola lettura delle buste paga dopo la dimissione (6)

Solo ADD COLUMN con controllo + INSERT OR IGNORE: idempotente, non tocca un valore già
impostato e non scrive nessuna data sui dipendenti esistenti. DB: dipendenti.sqlite3.
"""

import sqlite3

from app.utils.locale_data import locale_data_path


def upgrade(conn):
    dip_path = locale_data_path("dipendenti.sqlite3")
    dconn = sqlite3.connect(dip_path)
    try:
        cols = {r[1] for r in dconn.execute("PRAGMA table_info(dipendenti)")}
        if cols and "data_dimissione" not in cols:
            dconn.execute("ALTER TABLE dipendenti ADD COLUMN data_dimissione TEXT")
        dconn.execute("""
            CREATE TABLE IF NOT EXISTS dipendenti_settings (
                key TEXT PRIMARY KEY, value TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        dconn.execute(
            "INSERT OR IGNORE INTO dipendenti_settings (key, value) VALUES ('dimessi_mesi_buste_paga', '6')"
        )
        dconn.commit()
        print("  [267] dipendenti.data_dimissione + dimessi_mesi_buste_paga pronti")
    finally:
        dconn.close()
