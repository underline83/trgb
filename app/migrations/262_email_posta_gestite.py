# Modulo: platform (mattone M.D, posta in arrivo) — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 262 — «✓ Gestita» sulle mail delle altre caselle (2026-12-02)

Contesto (Marco, 2/12/2026): «su trgb hai messo il sistema "da gestire", sulle altre non
l'hai previsto». Le altre caselle prendevano lo stato solo dal server di posta (letta,
risposta, cancellata): una mail a cui non serve rispondere per iscritto restava «da
rispondere» finché non veniva cancellata in Mail, e tornava in ogni giro.

DB: email.sqlite3 nella cartella dati del locale, tabella nuova email_posta_gestite
(casella, message_id, da, at). Solo CREATE TABLE IF NOT EXISTS: rieseguirla non fa niente.
Lo stesso schema si crea anche al boot (main.py), per le installazioni nuove.
"""

from app.models.email_db import init_email_db


def upgrade(conn):
    """conn è foodcost.db (ignorato): lo schema sta in email.sqlite3."""
    init_email_db()
    print("  · email.sqlite3: email_posta_gestite pronta")
