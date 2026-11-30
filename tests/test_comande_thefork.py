# -*- coding: utf-8 -*-
# Modulo: comande
"""Comanda → Prenotazioni → TheFork (comande 2.6, 2026-11-30).
Chi si siede senza prenotazione: con «anche su TheFork» spento (così nasce) la Comanda chiede a
Prenotazioni una prenotazione «solo TRGB»; acceso, una come i walk-in del Planning. Annullando il
conto, quello che Prenotazioni dice (un walk-in rimasto su TheFork) arriva sul conto come avviso.
DB comande e ponte temporanei; Prenotazioni è finta: si guarda solo che cosa le chiede la Comanda.
Il giro vero (Planning e invio a TheFork) è in tests/test_prenotazioni_solo_trgb.py.
Si lancia anche da solo: python3 tests/test_comande_thefork.py"""
import os
import sys
import tempfile
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models import comande_db, ponte_db  # noqa: E402

CHI = {"username": "anna", "role": "sala"}


@contextmanager
def _banco():
    """DB temporanei e Prenotazioni finta; all'uscita rimette a posto quello che ha sostituito."""
    cartella = tempfile.mkdtemp(prefix="trgb_comande_tf_")
    prima_db = (comande_db.DB_PATH, ponte_db.DB_PATH)
    comande_db.DB_PATH = os.path.join(cartella, "comande.sqlite3")
    ponte_db.DB_PATH = os.path.join(cartella, "ponte.sqlite3")
    comande_db.init_comande_db()
    from app.services import comande_service as cs
    pg, ts = cs.prenotazioni_giorno_service, cs.tavoli_sala_service
    prima = (pg.crea_al_tavolo, pg.togli_creata, pg.una, ts.tavolo)
    chiesto = {"crea": [], "togli": [], "risposta_togli": {"fatto": "tolta", "avviso": None}}

    def crea_al_tavolo(tavolo, pax, chi, **kw):
        chiesto["crea"].append({"tavolo": tavolo, "pax": pax, **kw})
        return {"id": 500 + len(chiesto["crea"]), "cliente_id": None, "nome": "senza nome"}

    def togli_creata(pren_id, chi=None):
        chiesto["togli"].append((pren_id, chi))
        return dict(chiesto["risposta_togli"])

    pg.crea_al_tavolo, pg.togli_creata, pg.una = crea_al_tavolo, togli_creata, lambda pren_id: None
    ts.tavolo = lambda tavolo_id: {"id": tavolo_id, "nome": str(tavolo_id), "zona": "Sala", "attivo": 1}
    try:
        yield cs, chiesto
    finally:
        pg.crea_al_tavolo, pg.togli_creata, pg.una, ts.tavolo = prima
        comande_db.DB_PATH, ponte_db.DB_PATH = prima_db


def test_spento_nasce_solo_trgb_acceso_come_il_planning():
    with _banco() as (cs, chiesto):
        imp = cs.impostazioni()
        assert imp["prenotazioni_aggiorna"] is True and imp["prenotazioni_thefork"] is False     # nasce spento

        for n, ospite in enumerate(({"tipo": "walkin"}, {"tipo": "cliente", "cliente_id": 3, "etichetta": "Rossi Mario"},
                                    {"tipo": "nuovo", "cognome": "Neri"}), start=1):
            c = cs.apri_conto(n, 2, None, "anna", ospite=ospite, chi=CHI)
            assert c["prenotazione_id"] == 500 + n and c["avviso"] is None
            assert chiesto["crea"][-1]["solo_trgb"] == cs.SOLO_TRGB, chiesto["crea"][-1]

        assert cs.salva_impostazioni({"config": {"prenotazioni_thefork": "1"}})["prenotazioni_thefork"] is True
        cs.apri_conto(7, 4, None, "anna", ospite={"tipo": "walkin"}, chi=CHI)
        assert chiesto["crea"][-1]["solo_trgb"] is None and chiesto["crea"][-1]["pax"] == 4


def test_annullando_passa_chi_lo_fa_e_riporta_l_avviso():
    with _banco() as (cs, chiesto):
        c = cs.apri_conto(5, 2, None, "anna", ospite={"tipo": "walkin"}, chi=CHI)
        r = cs.chiudi_conto(c["id"], "anna", annulla=True, chi=CHI)
        assert chiesto["togli"] == [(501, CHI)] and r["avviso"] is None and r["stato"] == "annullato" and r["prenotazione_id"] is None

        chiesto["risposta_togli"] = {"fatto": "cancellata", "avviso": "Il walk-in è cancellato in TRGB ma è rimasto su TheFork"}
        c = cs.apri_conto(6, 2, None, "anna", ospite={"tipo": "walkin"}, chi=CHI)
        r = cs.aggiorna_conto(c["id"], {"ospite": None}, "anna", chi=CHI)          # «Nessuno al tavolo»
        assert "rimasto su TheFork" in r["avviso"] and r["prenotazione_id"] is None and r["stato"] == "aperto"


def test_con_prenotazioni_spento_non_chiede_niente():
    with _banco() as (cs, chiesto):
        cs.salva_impostazioni({"config": {"prenotazioni_aggiorna": "0", "prenotazioni_thefork": "1"}})
        c = cs.apri_conto(5, 2, None, "anna", ospite={"tipo": "walkin"}, chi=CHI)
        cs.chiudi_conto(c["id"], "anna", annulla=True, chi=CHI)
        assert chiesto["crea"] == [] and chiesto["togli"] == [] and c["ospite"] == "Walk-in"


if __name__ == "__main__":
    test_spento_nasce_solo_trgb_acceso_come_il_planning()
    test_annullando_passa_chi_lo_fa_e_riporta_l_avviso()
    test_con_prenotazioni_spento_non_chiede_niente()
    print("ok")
