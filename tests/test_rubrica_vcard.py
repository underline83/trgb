#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test del contatto della rubrica del telefono (clienti_rubrica_service._vcard).

Dal 2026-11-24 ogni contatto ha il link «TRGB» alla scheda del cliente nel
gestionale: dal telefono non si scrive (CardDAV in sola lettura), si tocca il
link e si corregge in TRGB.

    cd /Users/underline83/trgb && python3 tests/test_rubrica_vcard.py

Solo libreria standard (niente pytest, niente fastapi).
"""

import os
import sys
import unittest
from unittest import mock

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)

from app.services import clienti_rubrica_service as rub  # noqa: E402


def _cliente(**extra):
    c = {"id": 3647, "uid": "trgb-cliente-3647", "nome": "", "cognome": "Agazzi", "telefoni": ["+393333812403"],
         "stelle": 2, "nere": 2, "argento": 0, "oro": 0, "segmento": "affezionato",
         "visite": 4, "etichette": []}
    c.update(extra)
    return c


def _righe(vcard):
    return vcard.split("\r\n")


class TestLinkTrgb(unittest.TestCase):
    def test_link_alla_scheda_con_etichetta(self):
        righe = _righe(rub._vcard(_cliente(), "TG", "https://app.tregobbi.it"))
        self.assertIn("item1.URL:https://app.tregobbi.it/clienti/3647", righe)
        self.assertIn("item1.X-ABLabel:TRGB", righe)
        # il resto del contatto non cambia
        self.assertIn("FN:TG Agazzi ★★", righe)
        self.assertIn("N:Agazzi;;;TG;★★", righe)
        self.assertEqual(righe[-2], "END:VCARD")

    def test_senza_indirizzo_niente_link(self):
        v = rub._vcard(_cliente(), "TG")
        self.assertNotIn("URL", v)
        self.assertNotIn("X-ABLabel", v)

    def test_url_app_da_env(self):
        with mock.patch.dict(os.environ, {"TRGB_APP_URL": "https://prova.example/ "}):
            self.assertEqual(rub._url_app(), "https://prova.example")

    def test_url_app_da_locale(self):
        with mock.patch.dict(os.environ, {"TRGB_APP_URL": ""}), \
             mock.patch("app.utils.locale_data.locale_info", return_value={"dominio_app": "app.tregobbi.it"}):
            self.assertEqual(rub._url_app(), "https://app.tregobbi.it")

    def test_url_app_assente(self):
        with mock.patch.dict(os.environ, {"TRGB_APP_URL": ""}), \
             mock.patch("app.utils.locale_data.locale_info", return_value={}):
            self.assertEqual(rub._url_app(), "")

    def test_locale_vero_tregobbi(self):
        # locali/tregobbi/locale.json ha dominio_app = app.tregobbi.it
        with mock.patch.dict(os.environ, {"TRGB_APP_URL": "", "TRGB_LOCALE": "tregobbi"}):
            self.assertEqual(rub._url_app(), "https://app.tregobbi.it")



class TestPrenotati(unittest.TestCase):
    """Dal 29/11/2026 (mig 260) entra anche chi ha una prenotazione, pure senza stelle."""

    def _conn(self):
        import sqlite3
        c = sqlite3.connect(":memory:")
        c.execute("CREATE TABLE clienti_prenotazioni (id INTEGER PRIMARY KEY, cliente_id INTEGER, data_pasto TEXT, stato TEXT)")
        c.executemany("INSERT INTO clienti_prenotazioni (cliente_id, data_pasto, stato) VALUES (?, ?, ?)", [
            (1, "2026-12-05", "RECORDED"),   # prenotazione futura → dentro
            (2, "2026-12-05", "CANCELED"),   # cancellata → fuori
            (3, "2026-11-27", "NO_SHOW"),    # non venuta 2 giorni fa → dentro coi 3 giorni
            (4, "2026-11-20", "RECORDED"),   # 9 giorni fa → fuori
            (5, "2026-12-01", "REFUSED"),    # rifiutata → fuori
            (None, "2026-12-01", "RECORDED"),
        ])
        return c

    def test_chi_entra(self):
        from datetime import date
        p = rub._prenotati(self._conn(), 3, oggi=date(2026, 11, 29))
        self.assertEqual(sorted(p), [1, 3])
        self.assertEqual(p[1], "2026-12-05")

    def test_spenta(self):
        from datetime import date
        self.assertEqual(rub._prenotati(self._conn(), 0, oggi=date(2026, 11, 29)), {})

    def test_contatto_senza_stelle(self):
        righe = _righe(rub._vcard(_cliente(stelle=0, nere=0, visite=0, prenotazione="2026-12-05"), "TG"))
        self.assertIn("FN:TG Agazzi", righe)
        nota = [r for r in righe if r.startswith("NOTE:")][0]
        self.assertNotIn("★", nota)
        self.assertIn("Prima prenotazione", nota)


if __name__ == "__main__":
    unittest.main(verbosity=2)
