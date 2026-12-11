# Modulo: clienti (registro delle comunicazioni) — [core]
# -*- coding: utf-8 -*-
"""
Migrazione 266 — Registro delle comunicazioni col cliente + recapiti collegati (2026-12-11)

Contesto (Marco, 8-10/12, Q #496): nella scheda di ogni cliente una pagina «Comunicazioni»,
lo storico in ordine di data di tutto quello che c'è stato fra il locale e lui (mail di tutte
le caselle, WhatsApp, prenotazioni, preventivi, recensioni TheFork). Cinque decisioni sue:
  1. abbinamento: email e telefoni della scheda PIÙ i «recapiti collegati» (clienti_recapiti),
     collegati a mano; TRGB propone soltanto; chi non ha scheda resta «senza scheda»;
  2. entra tutto, anche l'automatico, con tag fissi (canale, verso, natura, argomento);
  3. un REGISTRO (clienti_comunicazioni): una riga per comunicazione, le fonti restano
     l'originale e il registro si ricostruisce da lì;
  4. si vede nella scheda (linguetta) e, col secondo passo, dentro Posta e WhatsApp;
  5. tre letture API: per scheda, per recapito, su tutti i clienti.

clienti_comunicazioni      una riga per comunicazione (chiave unica = da dove viene)
clienti_comunicazioni_chi  i recapiti della controparte di una riga (email o telefono)
clienti_recapiti           recapiti collegati a una scheda oltre a quelli dell'anagrafica
clienti_impostazioni       com_allinea_minuti, com_righe_lettura, com_frase_caratteri

Le definizioni stanno in app/models/clienti_db.py (crea_tabelle_comunicazioni), così
un'installazione nuova nasce uguale. Solo CREATE IF NOT EXISTS + INSERT se manca.
DB: clienti.sqlite3. Il registro si riempie da solo al primo allineamento.
"""

import sqlite3

from app.utils.locale_data import locale_data_path

CLIENTI_DB = locale_data_path("clienti.sqlite3")


def upgrade(conn):
    """conn e' foodcost.db (ignorato). Apriamo clienti.sqlite3 direttamente."""
    if not CLIENTI_DB.exists():
        print("  · clienti.sqlite3 non esiste ancora, skip")
        return
    from app.models.clienti_db import crea_tabelle_comunicazioni
    cconn = sqlite3.connect(str(CLIENTI_DB))
    try:
        crea_tabelle_comunicazioni(cconn)
        cconn.commit()
        print("  + [266] clienti_comunicazioni, clienti_comunicazioni_chi, clienti_recapiti")
    finally:
        cconn.close()
