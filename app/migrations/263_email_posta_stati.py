# Modulo: platform (mattone M.D, posta in arrivo) — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 263 — stati degli scambi di posta (2026-12-03)

Contesto (Marco, 3/12/2026): la memoria del giro della posta stava in un file sul Mac
(STATO_APERTI.md). «La cosa migliore è tenerlo direttamente sul VPS, nella pagina Posta, con
degli stati per le singole email»; e raggruppate per scambio, «se riusciamo».

DB: email.sqlite3 nella cartella dati del locale, tabella nuova email_posta_stati
(scambio, stato, nota, riguarda_il, da, at): una riga per scambio a cui qualcuno ha messo
uno stato a mano (tocca_a_me, aspetto_loro, chiusa). «Da guardare» è l'assenza della riga.
Solo CREATE TABLE IF NOT EXISTS: rieseguirla non fa niente. Lo stesso schema si crea anche
al boot (main.py), per le installazioni nuove. Le mail già segnate «✓ gestita» (mig 262)
restano dove sono: lo stato le legge come «chiusa» senza copiarle.
"""

from app.models.email_db import init_email_db


def upgrade(conn):
    """conn è foodcost.db (ignorato): lo schema sta in email.sqlite3."""
    init_email_db()
    print("  · email.sqlite3: email_posta_stati pronta")
