#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test dell'accesso dei dimessi (app/services/accesso_dimessi.py, mig 267).
DB temporaneo con dipendenti finti: non tocca produzione, non va in rete.

    cd /Users/underline83/trgb && python3 tests/test_accesso_dimessi.py

Le prove della regola usano solo la libreria standard. L'ultima (get_current_user e
login veri) parte solo se fastapi è installato, altrimenti si salta.
"""

import importlib.util
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from datetime import date
from pathlib import Path

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
TMP = tempfile.mkdtemp(prefix="trgb_dimessi_")

_ld = types.ModuleType("app.utils.locale_data")
_ld.locale_data_path = lambda n: Path(TMP) / n
_ld.locale_data_dir = lambda: Path(TMP)
sys.modules["app.utils.locale_data"] = _ld

DB = Path(TMP) / "dipendenti.sqlite3"


def _crea_db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE dipendenti (id INTEGER PRIMARY KEY, nome TEXT, attivo INTEGER NOT NULL DEFAULT 1)")
    c.executemany("INSERT INTO dipendenti (id, nome, attivo) VALUES (?,?,?)",
                  [(1, "attivo", 1), (2, "spento da prima", 0), (3, "dimesso ora", 1),
                   (4, "dimesso da un anno", 1)])
    c.commit()
    c.close()


def _migra():
    nome = "267_dipendenti_data_dimissione.py"
    spec = importlib.util.spec_from_file_location("m267", os.path.join(RADICE, "app", "migrations", nome))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.upgrade(None)


def _sql(q, *a):
    c = sqlite3.connect(DB)
    c.execute(q, a)
    c.commit()
    c.close()


_crea_db()

from app.services import accesso_dimessi as ad  # noqa: E402


class A_PrimaDellaMigrazione(unittest.TestCase):
    def test_0_colonna_assente_nessun_blocco(self):
        # DB senza data_dimissione (push a metà): non si chiude fuori nessuno
        self.assertEqual(ad.stato_dipendente(2)["stato"], ad.PIENO)


class B_Regola(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _migra()
        _migra()  # idempotente
        _sql("UPDATE dipendenti SET attivo=0, data_dimissione=? WHERE id=3", "2026-12-11")
        _sql("UPDATE dipendenti SET attivo=0, data_dimissione=? WHERE id=4", "2025-12-01")

    def test_migrazione(self):
        c = sqlite3.connect(DB)
        self.assertIn("data_dimissione", {r[1] for r in c.execute("PRAGMA table_info(dipendenti)")})
        self.assertEqual(c.execute(
            "SELECT value FROM dipendenti_settings WHERE key='dimessi_mesi_buste_paga'").fetchone()[0], "6")
        # non retroattiva: chi era già spento resta senza data
        self.assertIsNone(c.execute("SELECT data_dimissione FROM dipendenti WHERE id=2").fetchone()[0])
        c.close()

    def test_attivo_pieno(self):
        self.assertEqual(ad.stato_dipendente(1), {"stato": ad.PIENO, "fino": None})

    def test_spento_da_prima(self):
        self.assertEqual(ad.stato_dipendente(2), {"stato": ad.SPENTO, "fino": None})

    def test_dimesso_ora_solo_buste_sei_mesi(self):
        s = ad.stato_dipendente(3, oggi=date(2026, 12, 11))
        self.assertEqual(s, {"stato": ad.SOLO_BUSTE, "fino": "2027-06-11"})
        self.assertEqual(ad.stato_dipendente(3, oggi=date(2027, 6, 11))["stato"], ad.SOLO_BUSTE)
        self.assertEqual(ad.stato_dipendente(3, oggi=date(2027, 6, 12))["stato"], ad.SPENTO)

    def test_dimesso_da_un_anno_spento(self):
        self.assertEqual(ad.stato_dipendente(4, oggi=date(2026, 12, 11))["stato"], ad.SPENTO)

    def test_mesi_da_impostazione(self):
        _sql("UPDATE dipendenti_settings SET value='12' WHERE key='dimessi_mesi_buste_paga'")
        try:
            self.assertEqual(ad.stato_dipendente(3, oggi=date(2027, 9, 1)),
                             {"stato": ad.SOLO_BUSTE, "fino": "2027-12-11"})
        finally:
            _sql("UPDATE dipendenti_settings SET value='6' WHERE key='dimessi_mesi_buste_paga'")

    def test_fine_mese(self):
        self.assertEqual(ad._piu_mesi(date(2026, 8, 31), 6), date(2027, 2, 28))
        self.assertEqual(ad._piu_mesi(date(2026, 12, 11), 0), date(2026, 12, 11))

    def test_admin_e_non_collegati_mai_bloccati(self):
        self.assertEqual(ad.stato_utente("admin", 2)["stato"], ad.PIENO)
        self.assertEqual(ad.stato_utente("superadmin", 2)["stato"], ad.PIENO)
        self.assertEqual(ad.stato_utente("sala", None)["stato"], ad.PIENO)
        self.assertEqual(ad.stato_utente("sala", 2)["stato"], ad.SPENTO)
        self.assertEqual(ad.stato_utente("sala", 999)["stato"], ad.PIENO)  # collegamento orfano

    def test_percorsi(self):
        ok = ad.percorso_permesso
        self.assertTrue(ok("GET", "/dipendenti/mie-buste-paga/", "gino"))
        self.assertTrue(ok("GET", "/dipendenti/mie-buste-paga/12/pdf", "gino"))
        self.assertTrue(ok("POST", "/auth/refresh", "gino"))
        self.assertTrue(ok("POST", "/auth/verifica-pin", "gino"))
        self.assertTrue(ok("PUT", "/auth/users/gino/password", "gino"))
        self.assertFalse(ok("PUT", "/auth/users/marco/password", "gino"))
        self.assertFalse(ok("GET", "/dipendenti/", "gino"))
        self.assertFalse(ok("GET", "/dipendenti/buste-paga/12/pdf", "gino"))
        self.assertFalse(ok("GET", "/turni/miei-turni", "gino"))
        self.assertFalse(ok("POST", "/dipendenti/mie-buste-paga/", "gino"))
        self.assertFalse(ok("GET", "/dashboard/home", "gino"))


try:
    import fastapi  # noqa: F401
    HA_FASTAPI = True
except Exception:
    HA_FASTAPI = False


@unittest.skipUnless(HA_FASTAPI, "fastapi non installato")
class C_DentroAuth(unittest.TestCase):
    """get_current_user e login veri, con una mini-app."""

    @classmethod
    def setUpClass(cls):
        _migra()
        _sql("UPDATE dipendenti SET attivo=0, data_dimissione=date('now','localtime') WHERE id=3")
        from fastapi import Depends, FastAPI
        from fastapi.testclient import TestClient
        from app.core import security
        from app.services import auth_service as au
        cls.au = au
        h = security.hash_password("1234") if hasattr(security, "hash_password") else security.get_password_hash("1234")
        au.USERS.clear()
        au.USERS.update({
            "vivo":   {"password_hash": h, "role": "sala", "dipendente_id": 1},
            "spento": {"password_hash": h, "role": "sala", "dipendente_id": 2},
            "buste":  {"password_hash": h, "role": "sala", "dipendente_id": 3},
            "capo":   {"password_hash": h, "role": "admin", "dipendente_id": 2},
            "boss":   {"password_hash": h, "role": "superadmin"},
        })
        au._save_users = lambda u: None
        app = FastAPI()

        @app.get("/dipendenti/mie-buste-paga/")
        def mie(u=Depends(au.get_current_user)):
            return u

        @app.get("/vini/")
        def vini(u=Depends(au.get_current_user)):
            return u

        cls.c = TestClient(app)

    def _tok(self, nome):
        return {"Authorization": "Bearer " + self.au.authenticate_user(nome, "1234")["access_token"]}

    def test_attivo_e_admin_passano_ovunque(self):
        for nome in ("vivo", "capo"):
            self.assertEqual(self.c.get("/vini/", headers=self._tok(nome)).status_code, 200)

    def test_spento_non_entra(self):
        from fastapi import HTTPException
        with self.assertRaises(HTTPException) as e:
            self.au.authenticate_user("spento", "1234")
        self.assertEqual(e.exception.status_code, 403)
        self.assertNotIn("spento", [t["username"] for t in self.au.list_tiles()])
        self.assertIn("buste", [t["username"] for t in self.au.list_tiles()])

    def test_token_vecchio_di_uno_spento_non_vale(self):
        from datetime import timedelta
        from app.core import security
        t = security.create_access_token({"sub": "spento", "role": "sala"}, timedelta(minutes=5))
        r = self.c.get("/dipendenti/mie-buste-paga/", headers={"Authorization": "Bearer " + t})
        self.assertEqual(r.status_code, 401)

    def test_solo_buste(self):
        out = self.au.authenticate_user("buste", "1234")
        self.assertEqual(out["accesso"], "solo_buste")
        self.assertTrue(out["accesso_fino"])
        h = {"Authorization": "Bearer " + out["access_token"]}
        r = self.c.get("/dipendenti/mie-buste-paga/", headers=h)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["accesso"], "solo_buste")
        self.assertEqual(self.c.get("/vini/", headers=h).status_code, 403)

    def test_vedi_come_un_dimesso(self):
        # «Vedi come» una persona dimessa: stesso blocco che ha lei
        from fastapi import HTTPException
        from app.services import vedi_come
        boss = {"username": "boss", "role": "superadmin"}
        out = vedi_come.inizia(boss, "buste", None)
        self.assertEqual(out["accesso"], "solo_buste")
        h = {"Authorization": "Bearer " + out["access_token"]}
        r = self.c.get("/dipendenti/mie-buste-paga/", headers=h)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["dipendente_id"], 3)
        self.assertEqual(self.c.get("/vini/", headers=h).status_code, 403)
        # chi non entra più non si può «vedere»: lo dice
        with self.assertRaises(HTTPException) as e:
            vedi_come.inizia(boss, "spento", None)
        self.assertEqual(e.exception.status_code, 400)
        # una persona attiva e un ruolo vuoto: come prima
        out = vedi_come.inizia(boss, "vivo", None)
        self.assertEqual(out["accesso"], "pieno")
        self.assertEqual(self.c.get("/vini/", headers={"Authorization": "Bearer " + out["access_token"]}).status_code, 200)
        self.assertEqual(vedi_come.inizia(boss, None, "sala")["accesso"], "pieno")

    def test_chiamata_a_mano_senza_request(self):
        from fastapi import HTTPException
        tok = self.au.authenticate_user("buste", "1234")["access_token"]
        with self.assertRaises(HTTPException) as e:
            self.au.get_current_user(tok)
        self.assertEqual(e.exception.status_code, 403)
        self.assertEqual(self.au.get_current_user(
            self.au.authenticate_user("vivo", "1234")["access_token"])["accesso"], "pieno")


if __name__ == "__main__":
    unittest.main(verbosity=1)
