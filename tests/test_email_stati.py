#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test degli stati degli SCAMBI di posta (email_stati_service, mattone M.D, mig 263).
Gira su file temporanei con caselle IMAP finte: non tocca produzione, non va in rete.

    cd /Users/underline83/trgb && python3 tests/test_email_stati.py

Solo libreria standard (niente pytest, niente fastapi).
"""

import base64
import json
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
TMP = tempfile.mkdtemp(prefix="trgb_email_stati_")
PW_INFO = "Info-Segreta-9!"

_ld = types.ModuleType("app.utils.locale_data")
_ld.locale_data_path = lambda n: __import__("pathlib").Path(TMP) / n
_ld.locale_data_dir = lambda: __import__("pathlib").Path(TMP)
_ld.locale_timezone = lambda: ZoneInfo("Europe/Rome")
_ld.locale_info = lambda: {}
sys.modules["app.utils.locale_data"] = _ld


class _FernetFinto:
    def encrypt(self, b):
        return b"F:" + base64.b64encode(b[::-1])

    def decrypt(self, b):
        assert b.startswith(b"F:")
        return base64.b64decode(b[2:])[::-1]


CHIAVE = {"c": _FernetFinto()}
_es = types.ModuleType("app.services.email_service")
_es._cfg = lambda: {"host": "smtps.aruba.it", "port": "465", "user": "trgb@tregobbi.it",
                    "password": "x", "from_addr": "trgb@tregobbi.it", "from_name": "Osteria"}
_es.mancanti = lambda: []
_es._fernet = lambda: CHIAVE["c"]
_es.genera_chiave = lambda: "CHIAVE-NUOVA"
sys.modules["app.services.email_service"] = _es
_ns = types.ModuleType("app.services.notifiche_service")
_ns.crea_notifica = lambda **k: 1
sys.modules["app.services.notifiche_service"] = _ns

import app.services  # noqa: E402
app.services.email_service = _es
app.services.notifiche_service = _ns

from app.services import email_in_service as E    # noqa: E402
from app.services import email_caselle_service as C  # noqa: E402
from app.models.email_db import init_email_db, get_email_conn  # noqa: E402

TZ = ZoneInfo("Europe/Rome")

from app.services import email_stati_service as S  # noqa: E402

N = {"n": 0}


def metti(mid, mittente, data, casella="info-tregobbi-it", ruolo="in_arrivo", irt=None, refs=None,
          oggetto="Prenotazione", letta=0, pec_tipo=None, massiva=0):
    """Una riga di email_posta scritta a mano: qui si prova lo stato, non la lettura IMAP."""
    N["n"] += 1
    conn = get_email_conn()
    cur = conn.execute(
        """INSERT INTO email_posta (casella, cartella, ruolo, uid, uidvalidity, message_id, in_reply_to, riferimenti,
               mittente, a, oggetto, data, testo, letta, pec_tipo, massiva, primo_import, ricevuta_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)""",
        (casella, {"in_arrivo": "INBOX", "inviata": "INBOX.Sent", "cestino": "INBOX.Trash"}[ruolo], ruolo, N["n"], 1,
         mid, irt, refs, mittente, "info@tregobbi.it", oggetto, data, "Buongiorno", letta, pec_tipo, massiva, data))
    conn.commit()
    conn.close()
    return cur.lastrowid


def stato_a(scambio_mid, stato, at, nota=None, riguarda_il=None):
    """Uno stato messo «a quell'ora» (imposta() usa l'ora di adesso)."""
    conn = get_email_conn()
    conn.execute("INSERT OR REPLACE INTO email_posta_stati (scambio, stato, nota, riguarda_il, da, at) VALUES (?,?,?,?,?,?)",
                 (scambio_mid, stato, nota, riguarda_il, "marco", at))
    conn.commit()
    conn.close()


def riga(mid):
    return next(m for m in C.elenco(giorni=3650, dove=["in_arrivo", "cestino", "inviata"], anche_trgb=False)["mail"]
                if m["id"] == ID[mid])


ID = {}


class Base(unittest.TestCase):
    def setUp(self):
        for f in os.listdir(TMP):
            if f.startswith("email"):
                os.remove(os.path.join(TMP, f))
        CHIAVE["c"] = _FernetFinto()
        init_email_db()
        C.salva_casella({"indirizzo": "info@tregobbi.it", "nome": "info@", "imap_host": "imaps.aruba.it", "password": "x"})
        C.salva_casella({"indirizzo": "prenotazioni@tregobbi.it", "imap_host": "imaps.aruba.it", "password": "y"})
        ID.clear()


class TestScambio(Base):
    def test_genitore_e_radice(self):
        self.assertEqual(S.genitore("<b@x>", "<a@x> <b@x>"), "<a@x>")
        self.assertEqual(S.genitore("<b@x>", None), "<b@x>")
        self.assertIsNone(S.genitore(None, ""))
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        ID["b"] = metti("<b@x>", "info@tregobbi.it", "2026-12-01 11:00:00", ruolo="inviata", irt="<a@x>")
        # il terzo cita solo il secondo (niente References): si risale fino alla radice
        ID["c"] = metti("<c@x>", "cliente@x.it", "2026-12-01 12:00:00", irt="<b@x>")
        ID["z"] = metti("<z@x>", "altro@y.it", "2026-12-01 09:00:00")
        a, c, z = riga("a"), riga("c"), riga("z")
        self.assertEqual(a["scambio"], c["scambio"])
        self.assertNotEqual(a["scambio"], z["scambio"])
        self.assertEqual(c["scambio_n"], 3)
        self.assertNotIn("scambio_n", z)

    def test_scambio_fra_caselle_e_raggruppa(self):
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        ID["a2"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00", casella="prenotazioni-tregobbi-it")
        ID["c"] = metti("<c@x>", "cliente@x.it", "2026-12-01 12:00:00", casella="prenotazioni-tregobbi-it", refs="<a@x>")
        tutte = C.elenco(giorni=3650, anche_trgb=False)["mail"]
        self.assertEqual(len(tutte), 3)
        self.assertEqual(len({m["scambio"] for m in tutte}), 1)
        gruppi = C.elenco(giorni=3650, anche_trgb=False, raggruppa=True)["mail"]
        self.assertEqual(len(gruppi), 1)
        self.assertEqual(gruppi[0]["id"], ID["c"])            # la più recente
        self.assertEqual(gruppi[0]["scambio_altre"], 2)
        mail = C.leggi(ID["c"])
        self.assertEqual([x["id"] for x in mail["scambio_mail"]], [ID["a"], ID["c"]])
        self.assertTrue(mail["scambio_mail"][1]["questa"])


class TestStato(Base):
    def test_senza_stato(self):
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        st = riga("a")["stato"]
        self.assertEqual((st["valore"], st["auto"], st["da_riguardare"]), ("da_guardare", True, True))
        # parte la nostra risposta: aspetto loro, da solo, e il giro non la riguarda
        ID["b"] = metti("<b@x>", "info@tregobbi.it", "2026-12-01 11:00:00", ruolo="inviata", irt="<a@x>")
        st = riga("a")["stato"]
        self.assertEqual((st["valore"], st["auto"], st["da_riguardare"]), ("aspetto_loro", True, False))
        # il cliente riscrive: di nuovo da guardare
        ID["c"] = metti("<c@x>", "cliente@x.it", "2026-12-01 12:00:00", refs="<a@x> <b@x>")
        self.assertEqual(riga("c")["stato"]["valore"], "da_guardare")

    def test_imposta_e_validazioni(self):
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        r = S.imposta(ID["a"], "tocca_a_me", "marco", nota="firmare il PDF")
        self.assertEqual((r["stato"]["valore"], r["stato"]["auto"], r["stato"]["nota"]), ("tocca_a_me", False, "firmare il PDF"))
        self.assertEqual(riga("a")["stato"]["da"], "marco")
        r = S.imposta(ID["a"], "aspetto_loro", "Q", riguarda_il="2099-01-01")
        self.assertFalse(r["stato"]["da_riguardare"])
        r = S.imposta(ID["a"], "aspetto_loro", "Q", riguarda_il="2020-01-01")
        self.assertTrue(r["stato"]["da_riguardare"])           # la data è arrivata
        self.assertEqual(S.imposta(ID["a"], "chiusa", "marco")["stato"]["valore"], "chiusa")
        self.assertEqual(S.imposta(ID["a"], "da_guardare", "marco")["stato"]["valore"], "da_guardare")
        self.assertIsNone(S.imposta(999999, "chiusa", "marco"))
        for sbagliato in (dict(stato="boh"), dict(stato="chiusa", nota="x" * 301),
                          dict(stato="aspetto_loro", riguarda_il="domani"),
                          dict(stato="aspetto_loro", riguarda_il="2026-13-40"),
                          dict(stato="tocca_a_me", riguarda_il="2026-12-10")):
            with self.assertRaises(S.ErroreStato):
                S.imposta(ID["a"], sbagliato.pop("stato"), "marco", **sbagliato)
        with self.assertRaises(ValueError):
            C.elenco(giorni=10, stati=["boh"])

    def test_vale_per_tutto_lo_scambio(self):
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        ID["c"] = metti("<c@x>", "cliente@x.it", "2026-12-01 12:00:00", casella="prenotazioni-tregobbi-it", refs="<a@x>")
        S.imposta(ID["c"], "chiusa", "marco", nota="sentito al telefono")
        self.assertEqual(riga("a")["stato"]["valore"], "chiusa")
        self.assertEqual(riga("a")["stato"]["nota"], "sentito al telefono")

    def test_riapre_da_solo_e_segue_la_risposta(self):
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        stato_a("<a@x>", "chiusa", "2026-12-01 10:30:00", nota="a posto")
        self.assertEqual(riga("a")["stato"]["valore"], "chiusa")
        ID["c"] = metti("<c@x>", "cliente@x.it", "2026-12-02 09:00:00", irt="<a@x>")
        st = riga("c")["stato"]
        self.assertEqual((st["valore"], st["auto"]), ("tocca_a_me", True))
        self.assertIn("ha riscritto", st["perche"])
        self.assertEqual(st["nota"], "a posto")                 # la nota resta
        ID["d"] = metti("<d@x>", "info@tregobbi.it", "2026-12-02 10:00:00", ruolo="inviata", irt="<c@x>")
        st = riga("c")["stato"]
        self.assertEqual((st["valore"], st["auto"]), ("aspetto_loro", True))
        self.assertIn("risposta partita", st["perche"])

    def test_tocca_a_me_resta_finche_non_si_risponde(self):
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00")
        stato_a("<a@x>", "tocca_a_me", "2026-12-01 10:30:00")
        self.assertEqual(riga("a")["stato"]["valore"], "tocca_a_me")
        self.assertTrue(riga("a")["stato"]["da_riguardare"])

    def test_messa_da_parte_gestita_e_ricevute_pec(self):
        ID["a"] = metti("<a@x>", "venditore@x.it", "2026-12-01 10:00:00", ruolo="cestino", letta=1)
        st = riga("a")["stato"]
        self.assertEqual(st["valore"], "chiusa")
        self.assertIn("messa da parte", st["perche"])
        ID["b"] = metti("<b@x>", "cliente@x.it", "2026-12-01 10:00:00")
        C.segna_gestita(ID["b"], True, "marco")
        self.assertEqual(riga("b")["stato"]["valore"], "chiusa")
        ID["r"] = metti("<r@x>", "posta-certificata@pec.aruba.it", "2026-12-01 10:00:00", pec_tipo="ricevuta")
        self.assertEqual(riga("r")["stato"]["valore"], "chiusa")
        # uno stato messo a mano vince su «messa da parte»
        S.imposta(ID["a"], "tocca_a_me", "marco")
        self.assertEqual(riga("a")["stato"]["valore"], "tocca_a_me")

    def test_mittente_falsificato_non_e_una_nostra_risposta(self):
        # phishing: «da info@» arrivata a info@, senza rispondere a niente
        ID["f"] = metti("<f@spam>", "info@tregobbi.it", "2026-12-01 10:00:00", oggetto="Dominio sospeso")
        self.assertEqual(riga("f")["stato"]["valore"], "da_guardare")
        # la copia di una nostra mail arrivata a un'altra casella è nostra davvero
        ID["a"] = metti("<a@x>", "cliente@x.it", "2026-12-01 10:00:00", casella="prenotazioni-tregobbi-it")
        ID["n"] = metti("<n@x>", "info@tregobbi.it", "2026-12-01 11:00:00", casella="prenotazioni-tregobbi-it", irt="<a@x>")
        self.assertEqual(riga("a")["stato"]["valore"], "aspetto_loro")

    def test_filtri_dell_elenco(self):
        ID["a"] = metti("<a@x>", "uno@x.it", "2026-12-01 10:00:00")
        ID["b"] = metti("<b@x>", "due@x.it", "2026-12-01 10:05:00")
        ID["c"] = metti("<c@x>", "tre@x.it", "2026-12-01 10:10:00")
        ID["d"] = metti("<d@x>", "quattro@x.it", "2026-12-01 10:15:00")
        S.imposta(ID["b"], "chiusa", "marco")
        S.imposta(ID["c"], "aspetto_loro", "marco", riguarda_il="2099-01-01")
        S.imposta(ID["d"], "aspetto_loro", "marco", riguarda_il="2020-01-01")
        ids = lambda **k: sorted(m["id"] for m in C.elenco(giorni=3650, anche_trgb=False, **k)["mail"])   # noqa: E731
        self.assertEqual(ids(stati=["chiusa"]), [ID["b"]])
        self.assertEqual(ids(stati=["aspetto_loro", "da_guardare"]), sorted([ID["a"], ID["c"], ID["d"]]))
        self.assertEqual(ids(da_riguardare=True), sorted([ID["a"], ID["d"]]))
        # «da rispondere» della pagina: fuori ciò che qualcuno ha chiuso o messo in attesa
        self.assertEqual(ids(solo_da_rispondere=True), [ID["a"]])

    def test_massive_senza_stato(self):
        metti("<m@x>", "newsletter@x.it", "2026-12-01 10:00:00", massiva=1)
        res = C.elenco(giorni=3650, anche_trgb=False)
        self.assertEqual(res["quante"], 0)
        self.assertNotIn("stato", res["massive"][0])

    def test_automatica_con_stato_a_mano_sale_fra_le_vere(self):
        ID["m"] = metti("<m@x>", "noreply@inps.it", "2026-12-01 10:00:00", massiva=1, oggetto="SEND")
        metti("<n@x>", "newsletter@x.it", "2026-12-01 10:01:00", massiva=1)
        S.imposta(ID["m"], "tocca_a_me", "Q", nota="da pagare")
        for k in ({}, {"anche_massive": False}, {"da_riguardare": True}, {"stati": ["tocca_a_me"]}, {"raggruppa": True}):
            res = C.elenco(giorni=3650, anche_trgb=False, **k)
            self.assertEqual([m["id"] for m in res["mail"]], [ID["m"]], k)
            self.assertTrue(res["mail"][0]["automatica"])
            self.assertEqual(res["mail"][0]["stato"]["nota"], "da pagare")
            self.assertNotIn(ID["m"], [m["id"] for m in res["massive"]])
        self.assertEqual(C.elenco(giorni=3650, anche_trgb=False)["n_massive"], 1)
        S.imposta(ID["m"], "da_guardare", "marco")          # tolto lo stato: torna fra le automatiche
        res = C.elenco(giorni=3650, anche_trgb=False)
        self.assertEqual(res["quante"], 0)
        self.assertEqual(res["n_massive"], 2)


if __name__ == "__main__":
    unittest.main()
