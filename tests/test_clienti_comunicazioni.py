#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test del registro delle comunicazioni col cliente (clienti_comunicazioni_service, mig 266).
DB temporanei con posta, WhatsApp, prenotazioni e recensioni finte: non tocca produzione,
non va in rete.

    cd /Users/underline83/trgb && python3 tests/test_clienti_comunicazioni.py

Solo libreria standard (niente pytest, niente fastapi).
"""

import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import time
import types
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
TMP = tempfile.mkdtemp(prefix="trgb_comunicazioni_")

_ld = types.ModuleType("app.utils.locale_data")
_ld.locale_data_path = lambda n: Path(TMP) / n
_ld.locale_data_dir = lambda: Path(TMP)
_ld.locale_timezone = lambda: ZoneInfo("Europe/Rome")
_ld.locale_info = lambda: {}
sys.modules["app.utils.locale_data"] = _ld

_es = types.ModuleType("app.services.email_service")
_es._cfg = lambda: {"host": "smtps.aruba.it", "port": "465", "user": "trgb@osteria.test",
                    "password": "x", "from_addr": "trgb@osteria.test", "from_name": "Osteria"}
_es.mancanti = lambda: []
sys.modules["app.services.email_service"] = _es
import app.services  # noqa: E402
app.services.email_service = _es

(Path(TMP) / "email_caselle.json").write_text(json.dumps({"caselle": [
    {"indirizzo": "info@osteria.test", "id": "info"},
    {"indirizzo": "prenotazioni@osteria.test", "id": "pren"},
    {"indirizzo": "osteria@pec.it", "id": "pec", "pec": True},
]}), encoding="utf-8")

from app.models.clienti_db import get_clienti_conn, init_clienti_db  # noqa: E402
from app.models.email_db import get_email_conn, init_email_db  # noqa: E402

init_clienti_db()
init_email_db()


def _migra(nome):
    spec = importlib.util.spec_from_file_location("m" + nome[:3], os.path.join(RADICE, "app", "migrations", nome))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.upgrade(None)
    return m


_migra("224_clienti_whatsapp.py")
_migra("244_clienti_wa_gestite.py")
m266 = _migra("266_clienti_comunicazioni.py")
m266.upgrade(None)      # idempotente

_c = get_clienti_conn()
_c.executescript("""
    CREATE TABLE IF NOT EXISTS prenotazioni_stati (codice TEXT PRIMARY KEY, etichetta TEXT, emoji TEXT, tono TEXT,
        ordine INTEGER, occupa INTEGER, venuto INTEGER, fuori INTEGER, incerta INTEGER, solo_trgb INTEGER);
    INSERT OR IGNORE INTO prenotazioni_stati (codice, etichetta, occupa, venuto, fuori) VALUES
        ('RECORDED', 'Prenotato', 1, 0, 0), ('SEATED', 'Seduto', 1, 1, 0), ('CANCELED', 'Cancellata', 0, 0, 1),
        ('NO_SHOW', 'No-show', 0, 0, 1);
    CREATE TABLE IF NOT EXISTS thefork_recensioni (id INTEGER PRIMARY KEY, review_uuid TEXT UNIQUE, valida INTEGER,
        cliente_id INTEGER, prenotazione_id INTEGER, data_pasto TEXT, voto REAL, commento TEXT, risposta TEXT,
        risposta_at TEXT, creata_ts TEXT, sincronizzata_at TEXT);
""")
_c.commit()
_c.close()

from app.services import clienti_comunicazioni_service as srv  # noqa: E402

OGGI = date.today()
FRA_5 = (OGGI + timedelta(days=5)).isoformat()
FRA_6 = (OGGI + timedelta(days=6)).isoformat()
IERI = (OGGI - timedelta(days=1)).isoformat()
_n = {"mail": 0, "wa": 0}


def cliente(nome, cognome, email=None, telefono=None):
    c = get_clienti_conn()
    try:
        i = c.execute("INSERT INTO clienti (nome, cognome, email, telefono) VALUES (?,?,?,?)",
                      (nome, cognome, email, telefono)).lastrowid
        c.commit()
        srv._indice_cache["v"] = None
        return i
    finally:
        c.close()


def mail(casella, ruolo, mittente, a, oggetto, quando, testo="Buongiorno", massiva=0, mid=None, risponde_a=None,
         pec_tipo=None):
    _n["mail"] += 1
    mid = mid or f"<m{_n['mail']}@test>"
    e = get_email_conn()
    try:
        e.execute(
            """INSERT INTO email_posta (casella, cartella, ruolo, message_id, in_reply_to, mittente, a, oggetto, data,
                                        testo, massiva, pec_tipo, presente, letta, ricevuta_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1,0,?)""",
            (casella, "INBOX" if ruolo == "in_arrivo" else "Sent", ruolo, mid, risponde_a, mittente, a, oggetto,
             quando, testo, massiva, pec_tipo, quando))
        e.commit()
        return mid
    finally:
        e.close()


def wa(numero, direzione, testo, ts, tipo="text"):
    _n["wa"] += 1
    c = get_clienti_conn()
    try:
        c.execute("INSERT INTO clienti_wa_messaggi (wamid, numero, direzione, tipo, testo, ts, fonte) VALUES (?,?,?,?,?,?,?)",
                  (f"w{_n['wa']}", numero, direzione, tipo, testo, ts, "webhook" if direzione == "in" else "eco"))
        c.commit()
    finally:
        c.close()


def prenotazione(cid, giorno, ora="20:00", pax=2, stato="RECORDED", canale="Telefono", fonte="manuale"):
    c = get_clienti_conn()
    try:
        i = c.execute(
            """INSERT INTO clienti_prenotazioni (cliente_id, data_pasto, ora_pasto, stato, pax, canale, fonte, turno,
                                                 data_prenotazione) VALUES (?,?,?,?,?,?,?,?,?)""",
            (cid, giorno, ora, stato, pax, canale, fonte, "cena", srv.adesso())).lastrowid
        c.commit()
        return i
    finally:
        c.close()


def sql(q, *p):
    c = get_clienti_conn()
    try:
        c.execute(q, p)
        c.commit()
    finally:
        c.close()


def righe(cid, **k):
    return srv.leggi_cliente(cid, k.pop("filtri", None), k.pop("vista", None), limite=200, **k)


def frasi(out):
    return [r["frase"] for r in out["righe"]]


class Registro(unittest.TestCase):

    def test_01_posta(self):
        rota = cliente("Giulia", "Rota", "giulia.rota@mail.test", "333 111 2222")
        self.__class__.rota = rota
        m1 = mail("info", "in_arrivo", "Giulia Rota <giulia.rota@mail.test>", "info@osteria.test",
                  "Cena aziendale", "2026-12-04 10:00:00", "Buongiorno, saremmo in dodici il 22.")
        mail("info", "inviata", "info@osteria.test", "giulia.rota@mail.test", "Re: Cena aziendale",
             "2026-12-05 09:00:00", "Certo, le mando il menù.\n\nIl giorno 4 dic 2026 Giulia ha scritto:\n> Buongiorno", risponde_a=m1)
        mail("info", "in_arrivo", "prenotazioni@osteria.test", "info@osteria.test", "giro interno", "2026-12-05 11:00:00")
        mail("info", "in_arrivo", "news@fornitore.test", "info@osteria.test", "Offerte", "2026-12-05 12:00:00", massiva=1)
        mail("info", "in_arrivo", "giulia.rota@mail.test", "info@osteria.test", "Inoltro automatico",
             "2026-12-06 12:00:00", massiva=1)
        stessa = mail("info", "in_arrivo", "giulia.rota@mail.test", "info@osteria.test, prenotazioni@osteria.test",
                      "A due caselle", "2026-12-07 08:00:00")
        mail("pren", "in_arrivo", "giulia.rota@mail.test", "info@osteria.test, prenotazioni@osteria.test",
             "A due caselle", "2026-12-07 08:00:00", mid=stessa)
        r = srv.allinea(completo=True)
        self.assertNotIn("errori", r)
        out = righe(rota)
        self.assertEqual(out["cliente"]["nome"], "Giulia Rota")
        self.assertEqual(len(out["righe"]), 4)                      # 3 sue + 1 nostra; interna e newsletter no
        per = {r["frase"].split(" — ")[0]: r for r in out["righe"]}
        self.assertEqual(per["Cena aziendale"]["verso"], "da_lui")
        self.assertIn("saremmo in dodici", per["Cena aziendale"]["frase"])
        nostra = [r for r in out["righe"] if r["verso"] == "da_noi"][0]
        self.assertIn("le mando il menù", nostra["frase"])
        self.assertNotIn("ha scritto", nostra["frase"])             # la citazione non entra nella frase
        self.assertEqual(nostra["presso"], "info@osteria.test")
        self.assertEqual(per["Inoltro automatico"]["natura"], "a_mano")   # automatica ma da un recapito di scheda
        self.assertEqual(per["A due caselle"]["apri"]["cosa"], "mail")
        c = get_clienti_conn()
        self.assertEqual(c.execute("SELECT caselle FROM clienti_comunicazioni WHERE rif = ?", (stessa,)).fetchone()[0],
                         ",info,pren,")
        self.assertEqual(c.execute("SELECT natura FROM clienti_comunicazioni WHERE recapito = 'news@fornitore.test'")
                         .fetchone()[0], "automatica")
        self.assertIsNone(c.execute("SELECT 1 FROM clienti_comunicazioni WHERE frase LIKE 'giro interno%'").fetchone())
        c.close()
        self.assertEqual(srv.allinea()["nuove"], 0)                 # un secondo giro non aggiunge niente

    def test_02_chi_aspetta_chi(self):
        out = righe(self.rota)
        prima = out["righe"][0]
        self.assertEqual(prima["frase"].split(" — ")[0], "A due caselle")
        self.assertEqual(prima["aspetta"], "noi")                   # ha scritto lei per ultima
        self.assertEqual(prima["stato_posta"], "Nuova")
        self.assertTrue(out["riassunto"]["aspetta_noi"])
        scambio = [r for r in out["righe"] if r["frase"].startswith("Cena aziendale")]
        self.assertEqual(len({r["collegamento"]["scambio"] for r in scambio}), 1)   # domanda e risposta: stesso scambio
        self.assertEqual(scambio[0]["aspetta"], "lui")              # l'ultima dello scambio è nostra
        noi = srv.cerca(aspetta="noi")
        self.assertEqual([r["cliente"]["id"] for r in noi["righe"]], [self.rota])
        lui = srv.cerca(aspetta="lui")
        self.assertEqual(len(lui["righe"]), 1)
        self.assertEqual(lui["righe"][0]["verso"], "da_noi")

    def test_03_whatsapp(self):
        t = int(time.mktime(datetime(2026, 12, 8, 10, 0).timetuple()))
        wa("393331112222", "in", "Buongiorno, avete posto sabato?", t)
        wa("393331112222", "in", "", t + 30, tipo="reaction")
        wa("393331112222", "out", "Sì, a che ora?", t + 600)
        wa("393331112222", "in", "Alle 20", t + 900)
        wa("393339998888", "in", "Siete aperti a Natale?", t + 3600)
        srv.allinea()
        out = righe(self.rota, filtri={"canale": "whatsapp"})
        self.assertEqual(len(out["righe"]), 1)                      # una riga per giorno
        r = out["righe"][0]
        self.assertEqual((r["messaggi"], r["verso"], r["aspetta"]), (3, "da_lui", "noi"))
        self.assertIn("avete posto sabato", r["frase"])
        self.assertEqual(r["apri"]["pagina"], "/clienti/whatsapp?n=%2B393331112222")
        ignoto = srv.leggi_recapito(telefono="+39 333 999 8888")
        self.assertFalse(ignoto["scheda"])
        self.assertEqual(len(ignoto["righe"]), 1)
        self.assertIn("nessuna scheda", ignoto["nota"])
        suo = srv.leggi_recapito(telefono="3331112222")             # il numero di una scheda: storico della scheda
        self.assertTrue(suo["scheda"])
        self.assertEqual(suo["cliente"]["id"], self.rota)
        # i messaggi si cancellano dopo la conservazione: la riga resta, senza chat da aprire
        sql("DELETE FROM clienti_wa_messaggi WHERE numero = '393331112222'")
        wa("393339998888", "in", "Grazie", int(time.time()))
        srv.allinea()
        r = righe(self.rota, filtri={"canale": "whatsapp"})["righe"][0]
        self.assertTrue(r["fonte_sparita"])
        self.assertNotIn("apri", r)
        self.assertNotIn("aspetta", r)

    def test_04_prenotazioni(self):
        pid = prenotazione(self.rota, FRA_5, "20:00", 3)
        walk = prenotazione(self.rota, IERI, "13:00", 2, stato="SEATED", canale="Walk-in")
        srv.allinea()
        out = righe(self.rota, filtri={"argomento": "prenotazione"})
        gm = f"{int(FRA_5[8:10])}/{int(FRA_5[5:7])}"
        self.assertIn(f"Prenota per il {gm} alle 20:00, 3 persone (Telefono)", frasi(out))
        self.assertIn("Visita: cena, 2 persone", frasi(out))        # il walk-in: solo la visita
        self.assertEqual(len(out["righe"]), 2)
        self.assertEqual(out["riassunto"]["prossima_prenotazione"]["id"], pid)
        # cambia giorno e coperti: una riga in più, la prima resta com'era
        sql("UPDATE clienti_prenotazioni SET data_pasto = ?, pax = 4 WHERE id = ?", FRA_6, pid)
        srv.allinea()
        srv.allinea()
        out = righe(self.rota, filtri={"argomento": "prenotazione"})
        cambi = [f for f in frasi(out) if f.startswith("Prenotazione cambiata")]
        self.assertEqual(len(cambi), 1)
        self.assertIn("3 persone a ", cambi[0])
        self.assertIn("4 persone", cambi[0])
        self.assertIn(f"Prenota per il {gm} alle 20:00, 3 persone (Telefono)", frasi(out))
        # disdice: nasce l'esito; torna prenotata: l'esito sparisce
        sql("UPDATE clienti_prenotazioni SET stato = 'CANCELED' WHERE id = ?", pid)
        srv.allinea()
        self.assertTrue(any(f.startswith("Cancellata: prenotazione del") for f in frasi(righe(self.rota))))
        sql("UPDATE clienti_prenotazioni SET stato = 'RECORDED' WHERE id = ?", pid)
        srv.allinea()
        self.assertFalse(any(f.startswith("Cancellata") for f in frasi(righe(self.rota))))
        apri = [r for r in righe(self.rota)["righe"] if r["frase"].startswith("Prenota per")][0]["apri"]
        self.assertEqual(apri["pagina"], f"/prenotazioni/planning/{FRA_6}?apri={pid}")
        self.assertTrue(walk)

    def test_05_recensione(self):
        sql("""INSERT INTO thefork_recensioni (review_uuid, valida, cliente_id, data_pasto, voto, commento, creata_ts,
                                               sincronizzata_at) VALUES ('u1', 1, ?, '2026-11-14', 9, 'Tutto perfetto',
                                               '2026-11-15T20:30:00.000Z', ?)""", self.rota, srv.adesso())
        srv.allinea()
        r = [x for x in righe(self.rota)["righe"] if x["argomento"] == "recensione"]
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["frase"], "Recensione TheFork 9/10: «Tutto perfetto»")
        self.assertEqual((r[0]["canale"], r[0]["quando"]), ("thefork", "2026-11-15 21:30"))   # ora del locale

    def test_06_recapiti_collegati(self):
        mail("info", "in_arrivo", "g.rota@studio.test", "info@osteria.test", "Dallo studio", "2026-12-09 09:00:00")
        srv.allinea()
        self.assertNotIn("Dallo studio", " ".join(frasi(righe(self.rota))))
        ignoto = srv.leggi_recapito(email="G.Rota@studio.test")
        self.assertFalse(ignoto["scheda"])
        r = srv.collega_recapito(self.rota, "email", " G.Rota@Studio.test ", da="marco")
        self.assertIn(("email", "g.rota@studio.test", "collegato"),
                      [(x["tipo"], x["valore"], x["origine"]) for x in r["recapiti"]])
        self.assertIn("Dallo studio", " ".join(frasi(righe(self.rota))))       # il passato entra nella scheda
        self.assertTrue(srv.leggi_recapito(email="g.rota@studio.test")["scheda"])
        with self.assertRaises(srv.ErroreComunicazioni):
            srv.collega_recapito(self.rota, "email", "g.rota@studio.test", da="marco")     # già suo
        with self.assertRaises(srv.ErroreComunicazioni):
            srv.collega_recapito(self.rota, "email", "non-una-mail", da="marco")
        # lo stesso numero su due schede (marito e moglie): segnato, e per recapito non si sceglie da soli
        marito = cliente("Paolo", "Rota", None, "+39 333 111 2222")
        rec = [x for x in righe(self.rota)["recapiti"] if x["tipo"] == "telefono"][0]
        self.assertEqual(rec["condiviso_con"], [marito])
        doppio = srv.leggi_recapito(telefono="3331112222")
        self.assertFalse(doppio["scheda"])
        self.assertEqual(sorted(s["id"] for s in doppio["schede"]), sorted([self.rota, marito]))
        rid = [x for x in r["recapiti"] if x["origine"] == "collegato"][0]["id"]
        srv.scollega_recapito(self.rota, rid)
        self.assertNotIn("Dallo studio", " ".join(frasi(righe(self.rota))))

    def test_07_cosa_vede_chi_legge(self):
        tutto = righe(self.rota)
        senza = righe(self.rota, vista={"caselle": set(), "posta_trgb": False, "whatsapp": False})
        self.assertFalse([r for r in senza["righe"] if r["canale"] in ("mail", "whatsapp")])
        self.assertEqual(senza["totale"] + senza["nascoste"], tutto["totale"])
        self.assertGreater(senza["nascoste"], 0)
        solo_pren = righe(self.rota, vista={"caselle": {"pren"}, "posta_trgb": False, "whatsapp": True})
        self.assertEqual([r["frase"].split(" — ")[0] for r in solo_pren["righe"] if r["canale"] == "mail"],
                         ["A due caselle"])                         # l'unica arrivata anche a prenotazioni@
        mail("pec", "in_arrivo", "giulia.rota@mail.test", "osteria@pec.it", "Diffida", "2026-12-10 09:00:00")
        srv.allinea()
        self.assertEqual([r["canale"] for r in righe(self.rota)["righe"] if r["frase"].startswith("Diffida")], ["pec"])
        self.assertFalse([r for r in righe(self.rota, vista={"caselle": {"info", "pren"}, "posta_trgb": True,
                                                              "whatsapp": True})["righe"] if r["canale"] == "pec"])

    def test_08_argomento_e_frase_di_chi_legge(self):
        r = [x for x in righe(self.rota)["righe"] if x["frase"].startswith("Cena aziendale") and x["verso"] == "da_lui"][0]
        d = srv.annota(r["id"], da="claude", argomento="preventivo", frase="Chiede una cena aziendale per 12 il 22/12")
        self.assertEqual((d["argomento"], d["argomento_da"], d["frase_da"]), ("preventivo", "claude", "claude"))
        srv.allinea(completo=True)                                  # la ricostruzione non la riporta indietro
        d = [x for x in righe(self.rota)["righe"] if x["id"] == r["id"]][0]
        self.assertEqual((d["argomento"], d["frase"]), ("preventivo", "Chiede una cena aziendale per 12 il 22/12"))
        self.assertEqual(len(righe(self.rota, filtri={"argomento": "preventivo"})["righe"]), 1)
        with self.assertRaises(srv.ErroreComunicazioni):
            srv.annota(r["id"], da="marco", argomento="gruppi")
        with self.assertRaises(srv.ErroreComunicazioni):
            righe(self.rota, filtri={"canale": "piccione"})

    def test_09_filtri_e_pagine(self):
        tutte = righe(self.rota)
        a_mano = righe(self.rota, filtri={"natura": "a_mano", "canale": "mail,pec", "verso": "da_lui"})
        self.assertTrue(a_mano["righe"])
        self.assertTrue(all(r["verso"] == "da_lui" and r["canale"] in ("mail", "pec") for r in a_mano["righe"]))
        prima = srv.leggi_cliente(self.rota, limite=2)
        self.assertEqual((len(prima["righe"]), prima["altre"]), (2, tutte["totale"] - 2))
        dopo = srv.leggi_cliente(self.rota, limite=2, offset=2)
        self.assertEqual(dopo["righe"][0]["id"], tutte["righe"][2]["id"])
        self.assertEqual([r["quando"] for r in tutte["righe"]], sorted((r["quando"] for r in tutte["righe"]), reverse=True))
        self.assertIsNone(srv.leggi_cliente(999999))
        senza = srv.cerca({"canale": "whatsapp"}, con_scheda=False)
        self.assertTrue(senza["righe"])
        self.assertTrue(all(r.get("senza_scheda") for r in senza["righe"]))
        st = srv.stato()
        self.assertEqual(st["righe"], sum(st["per_canale"].values()))
        self.assertEqual(st["tag"]["verso"], ["da_lui", "da_noi"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
