# Modulo: platform (mattone M.D, scrittura) — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 268 — allegati delle bozze di posta (2026-12-11)

Contesto (Marco, 11/12/2026): una mail a un fornitore con 8 bollette PDF; posta_bozza non
aveva modo di allegare e i file li ha trascinati lui in Mail. Scelta: link di caricamento
usa-e-getta + file che TRGB ha già (email_allegati_service).

DB: email.sqlite3 nella cartella dati del locale, due tabelle nuove:
  · email_bozze_allegati  (bozza_id, nome, mime, dimensione, percorso, origine, …)
  · email_caricamenti     (impronta del segreto, bozza_id, scadenza, usato_at)
Solo CREATE TABLE IF NOT EXISTS: rieseguirla non fa niente. Lo stesso schema si crea anche
al boot, per le installazioni nuove. Le bozze che ci sono restano come sono (senza allegati).
"""

from app.models.email_db import init_email_db


def upgrade(conn):
    """conn è foodcost.db (ignorato): lo schema sta in email.sqlite3."""
    init_email_db()
    print("  · email.sqlite3: email_bozze_allegati e email_caricamenti pronte")
