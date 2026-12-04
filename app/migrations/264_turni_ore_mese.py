# Modulo: dipendenti (sotto-modulo turni) — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 264 — Turni: «Ore del mese» per lo studio paghe (2026-12-04)

Contesto (Marco): i turni in TRGB sono quelli programmati e non tornano con le
ore lavorate davvero. Prima di mandare le ore allo studio paghe le sistema in
una schermata «Ore del mese» e poi esporta PDF + Excel. Le correzioni restano
in bozza finché il mese non viene esportato: l'export lo rende «ufficiale» e
riporta le correzioni sui turni veri. Dopo, ogni correzione va subito sul turno.

turni_ore_mese                 — stato del mese
  anno, mese         PK
  ufficiale_il       quando è stato esportato la prima volta (NULL = bozza)
  ufficiale_da       username
  ultimo_export_il / ultimo_export_da / ultimo_export_formato

turni_ore_mese_correzioni      — una riga per cella (dipendente × giorno) corretta
  dipendente_id, data   UNIQUE
  righe_json       i turni della giornata come devono risultare:
                   [{turno_id|null, servizio, ora_inizio, ora_fine, lavorato}]
  assenza_tipo     '' = nessuna assenza, FERIE / MALATTIA / PERMESSO
  note
  originale_json   fotografia dei turni e dell'assenza veri PRIMA di applicare
                   (serve a «Torna al programmato»); NULL finché è in bozza
  applicata_il     quando è finita sui turni veri (NULL = bozza)
  creato_da, creato_il, aggiornato_il

dipendenti_settings
  ore_mese_festivi_fissi   festività a data fissa (MM-GG separati da virgola),
                           contate insieme alle domeniche nella colonna
                           «dom./festivi». Pasquetta si calcola da sola.
                           Il patrono del comune si aggiunge qui.

Solo CREATE IF NOT EXISTS + INSERT OR IGNORE: idempotente.
DB toccato: dipendenti.sqlite3.
"""

import sqlite3

from app.utils.locale_data import locale_data_path

# Festività nazionali a data fissa (L. 260/1949; 4 ottobre dalla L. 151/2025).
FESTIVI_NAZIONALI = "01-01,01-06,04-25,05-01,06-02,08-15,10-04,11-01,12-08,12-25,12-26"


def upgrade(conn):
    dip_path = locale_data_path("dipendenti.sqlite3")
    dconn = sqlite3.connect(dip_path)
    try:
        dconn.execute("""
            CREATE TABLE IF NOT EXISTS turni_ore_mese (
                anno                  INTEGER NOT NULL,
                mese                  INTEGER NOT NULL,
                ufficiale_il          TEXT,
                ufficiale_da          TEXT,
                ultimo_export_il      TEXT,
                ultimo_export_da      TEXT,
                ultimo_export_formato TEXT,
                PRIMARY KEY (anno, mese)
            )
        """)
        dconn.execute("""
            CREATE TABLE IF NOT EXISTS turni_ore_mese_correzioni (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                dipendente_id  INTEGER NOT NULL,
                data           TEXT NOT NULL,
                righe_json     TEXT NOT NULL DEFAULT '[]',
                assenza_tipo   TEXT NOT NULL DEFAULT '',
                note           TEXT,
                originale_json TEXT,
                applicata_il   TEXT,
                creato_da      TEXT,
                creato_il      TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                aggiornato_il  TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                UNIQUE (dipendente_id, data)
            )
        """)
        dconn.execute(
            "CREATE INDEX IF NOT EXISTS idx_turni_ore_mese_corr_data "
            "ON turni_ore_mese_correzioni(data)"
        )
        dconn.execute("""
            CREATE TABLE IF NOT EXISTS dipendenti_settings (
                key TEXT PRIMARY KEY, value TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        dconn.execute(
            "INSERT OR IGNORE INTO dipendenti_settings (key, value) VALUES (?, ?)",
            ("ore_mese_festivi_fissi", FESTIVI_NAZIONALI),
        )
        dconn.commit()
        print("  [264] turni_ore_mese + correzioni + festivi pronti")
    finally:
        dconn.close()
