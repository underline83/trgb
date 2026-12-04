#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test di «Ore del mese» (turni_ore_mese_service): bozza, export che ufficializza,
correzione dopo l'ufficiale, «Torna al programmato».
Gira su una COPIA temporanea di dipendenti.sqlite3: non tocca produzione, non va in rete.

    cd /Users/underline83/trgb && python3 tests/test_turni_ore_mese.py

Solo libreria standard (niente pytest, niente fastapi).
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
TMP = Path(tempfile.mkdtemp(prefix="trgb_ore_mese_"))
SRC = Path(RADICE) / "locali" / "tregobbi" / "data" / "dipendenti.sqlite3"
DB = TMP / "dipendenti.sqlite3"
ORIG = TMP / "originale.sqlite3"

for dest in (DB, ORIG):
    a = sqlite3.connect(f"file:{SRC}?mode=ro", uri=True)
    b = sqlite3.connect(dest)
    a.backup(b)
    a.close(); b.close()


def _conn():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    return c


from app.services import turni_service  # noqa: E402
from app.services import turni_ore_mese_service as svc  # noqa: E402

turni_service.get_dipendenti_conn = _conn
turni_service.giorni_chiusi_nel_range = lambda date_list: []
svc.get_dipendenti_conn = _conn

_c = _conn()
svc._assicura_tabelle(_c)
_c.execute("CREATE TABLE IF NOT EXISTS dipendenti_settings "
           "(key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT)")
_c.execute("INSERT OR IGNORE INTO dipendenti_settings (key, value) VALUES "
           "('ore_mese_festivi_fissi', '01-01,11-01,12-25')")
_c.commit(); _c.close()

Q_TURNI = ("SELECT id, dipendente_id, data, ora_inizio, ora_fine, stato, ore_effettive, "
           "slot_index, origine FROM turni_calendario ORDER BY id")
Q_ASSENZE = "SELECT dipendente_id, data, tipo FROM assenze ORDER BY 1, 2"


def _foto(path):
    c = sqlite3.connect(path)
    try:
        return c.execute(Q_TURNI).fetchall(), c.execute(Q_ASSENZE).fetchall()
    finally:
        c.close()


def _mese_con_turni():
    c = _conn()
    r = c.execute("SELECT substr(data,1,7) m, COUNT(*) n FROM turni_calendario "
                  "WHERE stato = 'CONFERMATO' GROUP BY 1 ORDER BY n DESC LIMIT 1").fetchone()
    c.close()
    a, m = r["m"].split("-")
    return int(a), int(m)


ANNO, MESE = _mese_con_turni()


def _dip(g, dip_id):
    return next(d for d in g["dipendenti"] if d["id"] == dip_id)


class OreDelMese(unittest.TestCase):
    def test_giro_completo(self):
        g0 = svc.griglia(ANNO, MESE)
        self.assertFalse(g0["stato"]["ufficiale"])
        self.assertEqual(g0["correzioni_in_bozza"], 0)

        d0 = next(d for d in g0["dipendenti"]
                  if sum(1 for c in d["celle"].values() if c["righe"] and not c["assenza"]) >= 2)
        giorni = [k for k, c in d0["celle"].items() if c["righe"] and not c["assenza"]]
        g_a, g_b = giorni[0], giorni[1]
        cella_a = d0["celle"][g_a]

        # 1) BOZZA: orario diverso + un turno in più. I turni veri non cambiano.
        riga = dict(cella_a["righe"][0], ora_inizio="18:00", ora_fine="23:00")
        altro = "PRANZO" if riga["servizio"] == "CENA" else "CENA"
        in_piu = {"turno_id": None, "servizio": altro, "lavorato": True,
                  "ora_inizio": "12:00" if altro == "PRANZO" else "19:00",
                  "ora_fine": "15:00" if altro == "PRANZO" else "23:00"}
        esito = svc.salva_correzione(d0["id"], g_a, [riga, in_piu], None, "prova", "test")
        self.assertFalse(esito["applicata"])
        self.assertEqual(_foto(DB), _foto(ORIG), "in bozza i turni veri devono restare uguali")
        g1 = svc.griglia(ANNO, MESE)
        self.assertEqual(g1["correzioni_in_bozza"], 1)
        c1 = _dip(g1, d0["id"])["celle"][g_a]
        self.assertTrue(c1["bozza"] and c1["corretta"])
        self.assertNotEqual(c1["ore"], cella_a["ore"])

        # 2) BOZZA: malattia su un altro giorno → 0 ore
        svc.salva_correzione(d0["id"], g_b, d0["celle"][g_b]["righe"], "MALATTIA", None, "test")
        g2 = svc.griglia(ANNO, MESE)
        self.assertEqual(_dip(g2, d0["id"])["celle"][g_b]["ore"], 0)
        self.assertEqual(_dip(g2, d0["id"])["totali"]["malattia"], 1)

        # 3) EXPORT = ufficiale: le bozze vanno sui turni veri, i numeri restano quelli della bozza
        esito = svc.ufficializza(ANNO, MESE, "test", "pdf")
        self.assertEqual(esito["correzioni_applicate"], 2)
        self.assertTrue(esito["ufficiale"])
        g3 = svc.griglia(ANNO, MESE)
        self.assertEqual(g3["correzioni_in_bozza"], 0)
        self.assertEqual(_dip(g3, d0["id"])["totali"], _dip(g2, d0["id"])["totali"])
        self.assertNotEqual(_foto(DB), _foto(ORIG))
        c = _conn()
        self.assertEqual(c.execute(
            "SELECT COUNT(*) FROM turni_calendario WHERE origine = 'ORE_MESE'").fetchone()[0], 1)
        self.assertEqual(c.execute(
            "SELECT tipo FROM assenze WHERE dipendente_id = ? AND data = ?",
            (d0["id"], g_b)).fetchone()[0], "MALATTIA")
        c.close()

        # 4) secondo export: non riapplica niente, la data ufficiale non cambia
        ancora = svc.ufficializza(ANNO, MESE, "altro", "xlsx")
        self.assertEqual(ancora["correzioni_applicate"], 0)
        self.assertEqual(ancora["ufficiale_il"], esito["ufficiale_il"])
        self.assertEqual(ancora["ufficiale_da"], "test")

        # 5) correzione a mese ufficiale: va subito sul turno vero
        righe = [dict(r) for r in _dip(g3, d0["id"])["celle"][g_a]["righe"]]
        righe[0]["ora_fine"] = "22:00"
        self.assertTrue(svc.salva_correzione(d0["id"], g_a, righe, None, None, "test")["applicata"])
        c = _conn()
        self.assertEqual(c.execute("SELECT ora_fine FROM turni_calendario WHERE id = ?",
                                   (righe[0]["turno_id"],)).fetchone()[0], "22:00")
        c.close()

        # 6) «Torna al programmato» su tutte e due: DB identico all'originale
        self.assertTrue(svc.annulla_correzione(d0["id"], g_a)["ripristinati_turni"])
        self.assertTrue(svc.annulla_correzione(d0["id"], g_b)["ripristinati_turni"])
        self.assertEqual(_foto(DB), _foto(ORIG))
        self.assertEqual(_dip(svc.griglia(ANNO, MESE), d0["id"])["totali"], d0["totali"])

    def test_orari_sbagliati(self):
        g = svc.griglia(ANNO, MESE)
        d = next(x for x in g["dipendenti"] if x["celle"])
        giorno = next(iter(d["celle"]))
        with self.assertRaises(svc.OreMeseErrore):
            svc.salva_correzione(d["id"], giorno, [
                {"turno_id": None, "servizio": "CENA", "ora_inizio": "25:00",
                 "ora_fine": "23:00", "lavorato": True}], None, None, "test")
        with self.assertRaises(svc.OreMeseErrore):
            svc.salva_correzione(d["id"], giorno, [
                {"turno_id": 999999999, "servizio": "CENA", "ora_inizio": "19:00",
                 "ora_fine": "23:00", "lavorato": True}], None, None, "test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
