#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Modulo: prenotazioni
"""
«Solo in TRGB» (2026-11-30): chi inserisce una prenotazione può dire che a TheFork non deve
andare (`solo_trgb` = il perché). Lo usa la Comanda per i tavoli aperti senza prenotazione,
finché il suo interruttore «anche su TheFork» è spento. Stesso banco del percorso unico:
DB su file temporaneo, TheFork finto, niente rete.

    cd /Users/underline83/trgb && python3 tests/test_prenotazioni_solo_trgb.py
"""

import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_prenotazioni_percorso_unico import DOMANI, Base, ins, invio  # noqa: E402

PERCHE = "tavolo aperto dalla Comanda"


class SoloTrgb(Base):
    def _post(self):
        return [c for c in self.chiamate if c[0] == "POST"]

    def test_resta_in_trgb_col_suo_perche(self):
        r = self.dal_form(canale="Walk-in", solo_trgb=PERCHE)
        p = self.riga(r["id"])
        self.assertEqual((p["thefork_invio"], p["thefork_booking_id"]), ("no", None))
        self.assertEqual(p["thefork_invio_nota"], f"Solo in TRGB: {PERCHE}")
        self.assertEqual(r["thefork"]["stato"], "no")
        self.assertEqual(self._post(), [])

    def test_non_parte_nemmeno_dopo(self):
        """Seduta oggi, modificata, giro della coda: una «solo TRGB» non la riprende nessuno."""
        r = self.dal_form(canale="Walk-in", solo_trgb=PERCHE)
        c = self.conn()
        c.execute("UPDATE clienti_prenotazioni SET stato = 'SEATED', data_pasto = ? WHERE id = ?",
                  (date.today().isoformat(), r["id"]))
        c.commit()
        c.close()
        invio.dopo_modifica(r["id"], {"stato": "RECORDED", "pax": 3})
        self.assertEqual(invio.giro_coda(), {"provate": 0, "inviate": 0})
        self.assertEqual(self.riga(r["id"])["thefork_invio"], "no")
        self.assertEqual(self.chiamate, [])

    def test_senza_dirlo_il_walk_in_parte(self):
        r = self.dal_form(canale="Walk-in")
        self.assertEqual(self.riga(r["id"])["thefork_invio"], "inviata")
        self.assertEqual(len(self._post()), 1)

    def test_dal_sito_non_vale(self):
        """È una scelta dell'operatore: la porta pubblica non può tenere una prenotazione fuori da TheFork."""
        r = ins.inserisci({"data_pasto": DOMANI, "ora_pasto": "20:00", "pax": 2, "nome": "Giulia", "cognome": "Neri",
                           "telefono": "333 111 2222", "email": "giulia@esempio.it", "lingua": "it",
                           "solo_trgb": PERCHE}, ins.CLIENTE)
        self.assertEqual(self.riga(r["id"])["thefork_invio"], "inviata")

    def test_invio_a_thefork_spento_nessun_segno(self):
        c = self.conn()
        c.execute("UPDATE prenotazioni_config SET valore = '0' WHERE chiave = 'thefork_invio_attivo'")
        c.commit()
        c.close()
        r = self.dal_form(canale="Walk-in", solo_trgb=PERCHE)
        self.assertIsNone(self.riga(r["id"])["thefork_invio"])
        self.assertEqual(self.chiamate, [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
