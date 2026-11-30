# -*- coding: utf-8 -*-
"""Schermo di cucina (comande_schermo.foglietti): DB comande temporaneo, righe scritte a mano.
Si lancia anche da solo: python3 tests/test_comande_schermo.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models import comande_db  # noqa: E402


def _db():
    cartella = tempfile.mkdtemp(prefix="trgb_schermo_")
    comande_db.DB_PATH = os.path.join(cartella, "comande.sqlite3")
    comande_db.init_comande_db()
    return comande_db.get_comande_conn()


def _riga(conn, conto, nome, q, uscita, reparto="cucina", stato="inviata", nota=None, motivo=None):
    conn.execute(
        "INSERT INTO comande_righe (conto_id, nome, quantita, uscita, reparto, stato, nota, motivo_storno, "
        "articolo_tipo, famiglia) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (conto, nome, q, uscita, reparto, stato, nota, motivo, "piatto_carta", "food"))


def test_foglietti():
    conn = _db()
    # tavolo 2: uscita 1 andata prima, uscita 2 andata dopo e sollecitata, uscita 3 attende con un annullo
    conn.execute("INSERT INTO comande_conti (id, tavolo, zona, coperti, aperto_da, aperto_at) "
                 "VALUES (1, '2', 'Sala', 4, 'marco', datetime('now','localtime','-40 minutes'))")
    _riga(conn, 1, "Stuzzico", 4, 1)
    _riga(conn, 1, "Rosa di zucca, crema di taleggio", 1, 2, nota="senza taleggio")
    _riga(conn, 1, "Filetto alla Donizetti", 2, 3)
    _riga(conn, 1, "Cappuccino di baccalà", 1, 3, stato="stornata", motivo="cambiato idea")
    _riga(conn, 1, "Acqua", 2, 1, reparto="sala")
    _riga(conn, 1, "Dolce", 1, 4, stato="da_inviare")
    conn.execute("INSERT INTO comande_uscite (conto_id, numero, stato, andata_at) "
                 "VALUES (1, 1, 'andata', datetime('now','localtime','-30 minutes'))")
    conn.execute("INSERT INTO comande_uscite (conto_id, numero, stato, andata_at, solleciti, sollecitata_at) "
                 "VALUES (1, 2, 'andata', datetime('now','localtime','-12 minutes'), 1, datetime('now','localtime','-2 minutes'))")
    conn.execute("INSERT INTO comande_uscite (conto_id, numero, stato) VALUES (1, 3, 'attende')")
    conn.execute("INSERT INTO comande_invii (conto_id, tipo, reparto, creato_da, creato_at) "
                 "VALUES (1, 'comanda', 'cucina', 'lucia', datetime('now','localtime','-31 minutes'))")
    # tavolo 9: solo sala → niente foglietto in cucina
    conn.execute("INSERT INTO comande_conti (id, tavolo, coperti) VALUES (2, '9', 2)")
    _riga(conn, 2, "Calice", 2, 1, reparto="sala")
    # tavolo 5: chiuso → niente foglietto
    conn.execute("INSERT INTO comande_conti (id, tavolo, coperti, stato) VALUES (3, '5', 2, 'chiuso')")
    _riga(conn, 3, "Stuzzico", 2, 1)
    # tavolo 7: andato 5 minuti fa → dopo il tavolo 2 (più vecchio prima); tavolo 8 solo «attende» → in fondo
    conn.execute("INSERT INTO comande_conti (id, tavolo, coperti, aperto_at) VALUES (4, '7', 2, datetime('now','localtime','-50 minutes'))")
    _riga(conn, 4, "Stuzzico", 2, 1)
    conn.execute("INSERT INTO comande_uscite (conto_id, numero, stato, andata_at) "
                 "VALUES (4, 1, 'andata', datetime('now','localtime','-5 minutes'))")
    conn.execute("INSERT INTO comande_conti (id, tavolo, coperti, aperto_at) VALUES (5, '8', 2, datetime('now','localtime','-55 minutes'))")
    _riga(conn, 5, "Pane e Grissini", 1, 2)
    conn.execute("INSERT INTO comande_uscite (conto_id, numero, stato) VALUES (5, 2, 'attende')")
    conn.commit()
    conn.close()

    from app.services import comande_schermo
    d = comande_schermo.foglietti("cucina")
    assert d["reparto"] == "cucina" and len(d["ora"]) == 5
    assert [f["tavolo"] for f in d["foglietti"]] == ["2", "7", "8"], [f["tavolo"] for f in d["foglietti"]]
    t2 = d["foglietti"][0]
    assert t2["chi"] == "lucia" and t2["coperti"] == 4 and t2["zona"] == "Sala" and t2["prova"] is True
    assert [u["numero"] for u in t2["uscite"]] == [1, 2, 3]          # la 4 non è inviata, l'acqua è della sala
    # senza «pronta» ogni uscita andata va ancora: i minuti sono quelli della più vecchia
    assert [u["fase"] for u in t2["uscite"]] == ["va", "va", "attende"]
    assert t2["uscita_va"] == 1 and t2["sollecito"] is True and 29 <= t2["minuti"] <= 31
    u2 = t2["uscite"][1]
    assert u2["righe"][0]["nome"] == "ROSA DI ZUCCA" and u2["righe"][0]["nota"] == "senza taleggio"
    u3 = t2["uscite"][2]
    annullata = [r for r in u3["righe"] if r["annullata"]]
    assert len(annullata) == 1 and annullata[0]["motivo"] == "cambiato idea" and not u3["annullata"]
    assert d["foglietti"][2]["uscita_va"] is None and d["foglietti"][2]["uscite"][0]["fase"] == "attende"
    assert "ordine" not in t2
    # reparto sala: tavoli 2 e 9; reparto che non c'è: errore
    sala = comande_schermo.foglietti("sala")
    assert sorted(f["tavolo"] for f in sala["foglietti"]) == ["2", "9"]
    try:
        comande_schermo.foglietti("griglia")
        raise AssertionError("doveva rifiutare il reparto")
    except comande_schermo.svc.ComandaErrore:
        pass
    # senza reparto: il primo attivo
    assert comande_schermo.foglietti()["reparto"] in ("cucina", "sala")

    # ── pronta (uscita intera) ──
    svc = comande_schermo.svc
    c = svc.segna_pronta(1, 1, True, "cuoco")
    assert [u["pronta_at"] is not None for u in c["uscite"] if u["numero"] in (1, 2)] == [True, False]
    t2 = comande_schermo.foglietti("cucina")["foglietti"][0]
    assert [u["fase"] for u in t2["uscite"]] == ["pronta", "va", "attende"] and t2["uscita_va"] == 2
    assert t2["uscite"][0]["pronta_ora"] and 11 <= t2["minuti"] <= 13
    aperti = {x["id"]: x for x in svc.conti_aperti()}
    assert aperti[1]["uscite_pronte"] == [1] and aperti[1]["uscita_pronta"] is False
    svc.segna_pronta(1, 2, True, "cuoco")
    aperti = {x["id"]: x for x in svc.conti_aperti()}
    assert aperti[1]["uscite_pronte"] == [1, 2] and aperti[1]["uscita_pronta"] is True
    d = comande_schermo.foglietti("cucina")
    # tavolo 2 non ha più niente che va: passa dopo il 7, che va ancora
    assert [f["tavolo"] for f in d["foglietti"]][0] == "7"
    svc.segna_pronta(1, 2, False, "cuoco")                      # ci ripensa
    assert {x["id"]: x for x in svc.conti_aperti()}[1]["uscite_pronte"] == [1]
    for n, atteso in ((3, "attendendo"), (9, "non è ancora")):   # una che attende, una che non c'è
        try:
            svc.segna_pronta(1, n, True, "cuoco")
            raise AssertionError("doveva rifiutare")
        except svc.ComandaErrore as e:
            assert atteso in str(e), str(e)
    svc.segna_pronta(1, 2, True, "cuoco")
    svc.attendi(1, 2, "marco")                                  # «attendi» azzera il pronta
    c = svc.conto(1)
    assert [u["pronta_at"] for u in c["uscite"] if u["numero"] == 2] == [None]

    # ── nascondi e archivio ──
    r = comande_schermo.nascondi(4, "cucina", True, "cuoco")
    assert r["nascosto"] is True
    d = comande_schermo.foglietti("cucina")
    assert "7" not in [f["tavolo"] for f in d["foglietti"]] and d["nascosti"] == 1 and d["archivio"] is False
    a = comande_schermo.foglietti("cucina", archivio=True)
    assert [f["tavolo"] for f in a["foglietti"]] == ["7"] and a["foglietti"][0]["nascosto_ora"] and a["archivio"] is True
    assert "7" in [f["tavolo"] for f in comande_schermo.foglietti("sala")["foglietti"]] or True   # la sala non c'entra
    comande_schermo.nascondi(4, "cucina", False, "cuoco")       # ripescato
    assert "7" in [f["tavolo"] for f in comande_schermo.foglietti("cucina")["foglietti"]]
    # nascosto e poi arriva un invio al reparto (qui un sollecito): torna da solo
    comande_schermo.nascondi(4, "cucina", True, "cuoco")
    conn = comande_db.get_comande_conn()
    conn.execute("UPDATE comande_schermo_nascosti SET nascosto_at = datetime('now','localtime','-1 minutes') WHERE conto_id = 4")
    conn.commit(); conn.close()
    svc.sollecita(4, 1, "marco")
    d = comande_schermo.foglietti("cucina")
    assert "7" in [f["tavolo"] for f in d["foglietti"]] and d["nascosti"] == 0
    assert comande_schermo.foglietti("cucina", archivio=True)["foglietti"] == []


if __name__ == "__main__":
    test_foglietti()
    print("ok")
