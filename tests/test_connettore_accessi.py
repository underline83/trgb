#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test degli ACCESSI ESTERNI del connettore e del REGISTRO delle chiamate
(app/connettore/accessi.py, oauth.py 1.3, server.py 1.31 — docs/connettore_accessi_esterni.md).

Lavora su un connettore.sqlite3 vuoto in una cartella temporanea: non tocca i dati del
locale e non va in rete. Quattro gruppi:

  · TestAccessi      — accessi.py da solo (solo sqlite: gira anche senza FastAPI né mcp)
  · TestStrumenti    — il controllo di area e livello davanti a ogni strumento e il registro
  · TestOAuth        — indirizzi di ritorno, token legati all'accesso, revoca
  · TestDaFuori      — un giro vero su /mcp con un token: elenco filtrato e chiamata negata

    cd /Users/underline83/trgb && python3 tests/test_connettore_accessi.py
"""

import asyncio
import json
import os
import sys
import tempfile
import time
import types
import unittest
from datetime import date, timedelta
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
TMP = tempfile.mkdtemp(prefix="trgb_conn_accessi_")

_ld = types.ModuleType("app.utils.locale_data")
_ld.locale_data_path = lambda n: __import__("pathlib").Path(TMP) / n
_ld.locale_data_dir = lambda: __import__("pathlib").Path(TMP)
_ld.assert_locale_data_exists = lambda n: __import__("pathlib").Path(TMP) / n
_ld.locale_timezone = lambda: ZoneInfo("Europe/Rome")
_ld.locale_info = lambda: {}
sys.modules["app.utils.locale_data"] = _ld

from app.models.connettore_db import get_connettore_conn, init_connettore_db  # noqa: E402
from app.connettore import accessi  # noqa: E402

init_connettore_db()
init_connettore_db()            # due volte: la colonna accesso_id si aggiunge una volta sola

try:
    import mcp  # noqa: F401
    import fastapi  # noqa: F401
    CON_MCP = True
except Exception:               # noqa: BLE001 — sulla VM remota mancano: si provano solo gli accessi
    CON_MCP = False

RITORNO = "https://agente.esempio.com/oauth/ritorno"
FRA_UN_MESE = (date.today() + timedelta(days=30)).isoformat()
IERI = (date.today() - timedelta(days=1)).isoformat()


def pulisci():
    c = get_connettore_conn()
    for t in ("connettore_accessi", "connettore_registro", "connettore_oauth_token",
              "connettore_oauth_codici", "connettore_oauth_clienti"):
        c.execute(f"DELETE FROM {t}")
    c.commit()
    c.close()


def nuovo(nome="Agente di prova", ritorni=(RITORNO,), aree=("prenotazioni", "pratiche"), **k):
    return accessi.crea(nome, list(ritorni), list(aree), creato_da="marco", **k)


class TestAccessi(unittest.TestCase):
    def setUp(self):
        pulisci()

    def test_crea_e_rilegge(self):
        a = nuovo(scade_il=FRA_UN_MESE, note="prova")
        self.assertTrue(a["attivo"])
        self.assertEqual(a["livello"], "lettura")
        self.assertEqual(a["aree"], ["pratiche", "prenotazioni"])       # nell'ordine di AREE
        self.assertEqual(a["ritorni"], [RITORNO])
        self.assertEqual(accessi.leggi(a["id"])["nome"], "Agente di prova")
        self.assertEqual([x["id"] for x in accessi.elenco()], [a["id"]])

    def test_dati_sbagliati(self):
        for k in (dict(nome=" "), dict(aree=()), dict(aree=("vini",)), dict(aree=("browser",)),
                  dict(aree=("connettore",)), dict(ritorni=()), dict(ritorni=("http://agente.esempio.com/r",)),
                  dict(ritorni=("https://agente.esempio.com/r#x",)), dict(ritorni=("https://*.esempio.com/r",)),
                  dict(ritorni=("https://claude.ai/api/mcp/auth_callback",)),
                  dict(ritorni=("https://sub.claude.com/r",)), dict(scade_il=IERI), dict(scade_il="domani"),
                  dict(livello="completo")):
            with self.assertRaises(accessi.AccessoErrore, msg=str(k)):
                nuovo(**k)
        self.assertEqual(accessi.elenco(tutti=True), [])

    def test_nome_e_ritorno_non_si_ripetono(self):
        nuovo()
        with self.assertRaises(accessi.AccessoErrore):
            nuovo(nome="agente DI prova", ritorni=("https://altro.esempio.com/r",))
        with self.assertRaises(accessi.AccessoErrore):
            nuovo(nome="Un altro", ritorni=("HTTPS://Agente.Esempio.com/oauth/ritorno",))

    def test_per_ritorno(self):
        a = nuovo()
        self.assertEqual(accessi.per_ritorno(RITORNO)["id"], a["id"])
        self.assertEqual(accessi.per_ritorno("https://AGENTE.esempio.com/oauth/ritorno")["id"], a["id"])
        self.assertIsNone(accessi.per_ritorno(RITORNO + "/altro"))
        self.assertIsNone(accessi.per_ritorno("https://agente.esempio.com.finto.it/oauth/ritorno"))
        self.assertIsNone(accessi.per_ritorno("non è un indirizzo"))
        accessi.revoca(a["id"], da="marco")
        self.assertIsNone(accessi.per_ritorno(RITORNO))

    def test_permesso(self):
        a = nuovo()
        può = lambda area, sola: accessi.permesso(accessi.leggi(a["id"]), area, sola)
        self.assertIsNone(accessi.permesso(None, "browser", False))          # Claude e Q: come prima
        self.assertIsNone(può("prenotazioni", True))
        self.assertIn("sola lettura", può("prenotazioni", False))
        self.assertIn("non comprende", può("posta", True))
        for area in ("browser", "connettore", accessi.SENZA_AREA, None, "inventata"):
            self.assertIn("non si apre", può(area, True))
        c = get_connettore_conn()
        c.execute("UPDATE connettore_accessi SET livello = 'completo' WHERE id = ?", (a["id"],))
        c.commit(); c.close()
        self.assertIn("non conosce", può("prenotazioni", True))               # livello ignoto: no

    def test_scadenza(self):
        a = nuovo(scade_il=date.today().isoformat())                          # oggi compreso
        self.assertTrue(accessi.leggi(a["id"])["attivo"])
        c = get_connettore_conn()
        c.execute("UPDATE connettore_accessi SET scade_il = ? WHERE id = ?", (IERI, a["id"]))
        c.commit(); c.close()
        scaduto = accessi.leggi(a["id"])
        self.assertTrue(scaduto["scaduto"])
        self.assertFalse(scaduto["attivo"])
        self.assertIn("chiuso o è scaduto", accessi.permesso(scaduto, "prenotazioni", True))
        self.assertEqual(accessi.elenco(), [])
        self.assertEqual(len(accessi.elenco(tutti=True)), 1)

    def test_modifica(self):
        a = nuovo()
        b = accessi.modifica(a["id"], da="marco", aree=["incassi"], scade_il=FRA_UN_MESE, note="x")
        self.assertEqual((b["aree"], b["scade_il"], b["note"]), (["incassi"], FRA_UN_MESE, "x"))
        self.assertIsNone(accessi.modifica(a["id"], da="marco", togli_scadenza=True)["scade_il"])
        with self.assertRaises(accessi.AccessoErrore):
            accessi.modifica(a["id"], da="marco", aree=["browser"])
        self.assertEqual(accessi.modifica(a["id"], da="marco", ritorni=[RITORNO])["ritorni"], [RITORNO])
        with self.assertRaises(accessi.AccessoNonTrovato):
            accessi.modifica(9999, da="marco", note="x")

    def test_revoca_chiude_i_token(self):
        a, altro = nuovo(), nuovo(nome="Altro", ritorni=("https://altro.esempio.com/r",))
        c = get_connettore_conn()
        for i, acc in enumerate((a["id"], a["id"], altro["id"], None)):
            c.execute("""INSERT INTO connettore_oauth_token (hash, tipo, client_id, username, famiglia, scade, creato_il, accesso_id)
                         VALUES (?,?,?,?,?,?,?,?)""", (f"h{i}", "rinnovo", "c", "marco", f"f{i}", int(time.time()) + 999, "ora", acc))
        c.commit(); c.close()
        self.assertEqual(accessi.elenco()[1]["autorizzazioni_aperte"], 2)
        r = accessi.revoca(a["id"], da="marco", motivo="finita la prova")
        self.assertEqual((r["token_chiusi"], r["attivo"], r["motivo"]), (2, False, "finita la prova"))
        c = get_connettore_conn()
        aperti = [x["hash"] for x in c.execute("SELECT hash FROM connettore_oauth_token WHERE revocato_il IS NULL ORDER BY hash")]
        c.close()
        self.assertEqual(aperti, ["h2", "h3"])                                # gli altri restano
        with self.assertRaises(accessi.AccessoErrore):
            accessi.modifica(a["id"], da="marco", note="x")
        nuovo(nome="Agente di prova")                                         # nome e ritorno tornano liberi

    def test_registro(self):
        a = nuovo()
        accessi.registra("prenotazioni_giorno", "prenotazioni", "marco", a, "ok", 12,
                         {"data": "2026-12-11", "turno": None}, "3 risultati")
        accessi.registra("prenotazione_crea", "prenotazioni", "marco", a, "negato", 1,
                         {"data": "2026-12-11", "note": "x" * 500, "codice": "ABC123"}, "sola lettura", scrive=True)
        accessi.registra("pratica_passo", "pratiche", "Q", None, "ok", 30, {"id": 7, "testo": "PEC arrivata"}, scrive=True)
        accessi.registra("strano", None, None, None, "boh")                   # esito ignoto: errore, non alza
        tutto = accessi.registro()
        self.assertEqual(tutto["quante"], 4)
        self.assertEqual(tutto["chiamate"][0]["esito"], "errore")
        est = accessi.registro(accesso_id=a["id"])
        self.assertEqual([r["strumento"] for r in est["chiamate"]], ["prenotazione_crea", "prenotazioni_giorno"])
        negata = est["chiamate"][0]
        self.assertEqual(negata["argomenti"]["codice"], "[nascosto]")
        self.assertTrue(negata["argomenti"]["note"].endswith("(+380)"))
        self.assertEqual(est["chiamate"][1]["argomenti"], {"data": "2026-12-11"})   # i vuoti non si scrivono
        self.assertEqual(accessi.registro(solo_esterni=True)["quante"], 2)
        self.assertEqual(accessi.registro(esito="negato")["quante"], 1)
        self.assertEqual(accessi.registro(solo_scritture=True)["quante"], 2)
        self.assertEqual(accessi.registro(chi="q")["quante"], 1)
        self.assertEqual(accessi.registro(strumento="pratica_passo", limite=1)["mostrate"], 1)
        riep = {(r.get("accesso_nome"), r.get("chi")): r for r in accessi.riepilogo()}
        self.assertEqual(riep[("Agente di prova", "marco")]["chiamate"], 2)
        self.assertEqual(riep[("Agente di prova", "marco")]["negate"], 1)
        self.assertEqual(riep[(None, "Q")]["scritture"], 1)
        self.assertEqual([r["chi"] for r in accessi.riepilogo(chi="q")], ["Q"])       # segue i filtri
        self.assertEqual(len(accessi.riepilogo(accesso_id=a["id"])), 1)
        self.assertIsNotNone(accessi.registro_dal())


@unittest.skipUnless(CON_MCP, "mancano mcp o fastapi: si provano solo gli accessi")
class TestStrumenti(unittest.TestCase):
    """Il controllo davanti a ogni strumento, con due strumenti finti in un'area vera."""

    @classmethod
    def setUpClass(cls):
        from mcp.server.mcpserver import MCPServer
        from app.connettore import server
        cls.server = server
        cls._accesso_vero = server._accesso
        cls.mcp = MCPServer(name="prova")
        cls.mcp.trgb_strumenti = {}
        server._AREA = "prenotazioni"
        try:
            @server._strumento(cls.mcp, server.SOLA_LETTURA)
            def leggo(giorno: str = "oggi") -> list:
                """Legge."""
                return [{"giorno": giorno}, {"giorno": giorno}]

            @server._strumento(cls.mcp, server.SCRIVE)
            def scrivo(testo: str) -> dict:
                """Scrive."""
                return {"scritto": testo}

            @server._strumento(cls.mcp, server.SOLA_LETTURA)
            def rompo() -> dict:
                """Si rompe."""
                from fastapi import HTTPException
                raise HTTPException(status_code=404, detail="Non c'è")
        finally:
            server._AREA = None

        @server._strumento(cls.mcp, server.SOLA_LETTURA)
        def senza_area() -> dict:
            """Registrato fuori da un gruppo."""
            return {}

    @classmethod
    def tearDownClass(cls):
        cls.server._accesso = cls._accesso_vero

    def setUp(self):
        pulisci()
        self.server._accesso = lambda: None

    def come(self, accesso_id):
        self.server._accesso = lambda: accessi.leggi(accesso_id)

    def chiama(self, nome, **arg):
        res = asyncio.run(self.mcp.call_tool(nome, arg))
        return json.loads(res.content[0].text)

    def negata(self, nome, **arg):
        from mcp.server.mcpserver.exceptions import ToolError
        with self.assertRaises(ToolError) as e:
            asyncio.run(self.mcp.call_tool(nome, arg))
        return str(e.exception)

    def test_claude_e_q_come_prima(self):
        self.assertEqual(self.chiama("leggo")["quante"], 2)
        self.assertEqual(self.chiama("scrivo", testo="ciao"), {"scritto": "ciao"})
        self.assertEqual(self.chiama("senza_area"), {})
        r = accessi.registro()["chiamate"]
        self.assertEqual([(x["strumento"], x["esito"], x["scrive"]) for x in r],
                         [("senza_area", "ok", False), ("scrivo", "ok", True), ("leggo", "ok", False)])
        self.assertEqual(r[2]["dettaglio"], "2 risultati")
        self.assertNotIn("accesso_id", r[0])

    def test_esterno_in_sola_lettura(self):
        a = nuovo()
        self.come(a["id"])
        self.assertEqual(self.chiama("leggo", giorno="domani")["risultati"][0], {"giorno": "domani"})
        self.assertIn("sola lettura. (403)", self.negata("scrivo", testo="ciao"))
        self.assertIn("non si apre agli accessi esterni", self.negata("senza_area"))
        self.assertIn("Non c'è (404)", self.negata("rompo"))
        r = accessi.registro(accesso_id=a["id"])["chiamate"]
        self.assertEqual([(x["strumento"], x["esito"]) for x in r],
                         [("rompo", "errore"), ("senza_area", "negato"), ("scrivo", "negato"), ("leggo", "ok")])
        self.assertEqual(r[2]["argomenti"], {"testo": "ciao"})
        self.assertEqual(r[3]["accesso_nome"], "Agente di prova")

    def test_area_non_data_e_revoca(self):
        a = nuovo(aree=("incassi",))
        self.come(a["id"])
        self.assertIn("non comprende l'area «prenotazioni»", self.negata("leggo"))
        accessi.modifica(a["id"], da="marco", aree=["prenotazioni"])           # vale dalla chiamata dopo
        self.assertEqual(self.chiama("leggo")["quante"], 2)
        accessi.revoca(a["id"], da="marco")
        self.assertIn("chiuso o è scaduto", self.negata("leggo"))

    def test_vetrina(self):
        a = nuovo()
        v = self.server.Vetrina(self.mcp.trgb_strumenti)
        acc = accessi.leggi(a["id"])
        self.assertEqual([n for n in self.mcp.trgb_strumenti if v.puo(acc, n)], ["leggo", "rompo"])
        self.assertFalse(v.puo(acc, "mai_sentito"))

    def test_ogni_strumento_vero_ha_la_sua_area(self):
        from app.platform import module_loader
        vecchi = module_loader.is_router_active, module_loader.is_module_active
        module_loader.is_router_active = lambda nome: True
        module_loader.is_module_active = lambda nome: True
        try:
            vero = self.server.costruisci("https://trgb.esempio.it", "Prova", "0", url_app="https://app.esempio.it")
        finally:
            module_loader.is_router_active, module_loader.is_module_active = vecchi
        tabella = vero.trgb_strumenti
        nomi = {t.name for t in asyncio.run(vero.list_tools())}
        self.assertEqual(set(tabella), nomi)
        fuori = {n: a for n, (a, _) in tabella.items() if a not in accessi.AREE and a not in accessi.RISERVATE}
        self.assertEqual(fuori, {})
        riservati = {n for n, (a, _) in tabella.items() if a in accessi.RISERVATE}
        self.assertEqual(riservati, {"accesso_browser", "accessi_esterni_elenco", "accesso_esterno_crea",
                                     "accesso_esterno_modifica", "accesso_esterno_revoca", "connettore_registro"})
        # a un esterno con TUTTE le aree: solo letture, e mai gli strumenti riservati
        tutto = nuovo(nome="Tutto", ritorni=("https://tutto.esempio.com/r",), aree=tuple(accessi.AREE))
        v = self.server.Vetrina(tabella)
        visibili = {n for n in tabella if v.puo(tutto, n)}
        self.assertTrue(visibili)
        self.assertFalse(visibili & riservati)
        self.assertTrue(all(tabella[n][1] for n in visibili))
        for n in ("posta_invia", "whatsapp_invia", "preventivo_invia", "preventivo_elimina", "prenotazione_crea",
                  "pratica_passo", "notifica_crea", "uscita_segna_pagata", "ingrediente_unisci"):
            self.assertNotIn(n, visibili)
        for n in ("prenotazioni_giorno", "pratiche_elenco", "posta_elenco", "scadenziario"):
            self.assertIn(n, visibili)


@unittest.skipUnless(CON_MCP, "mancano mcp o fastapi: si provano solo gli accessi")
class TestOAuth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.connettore import oauth
        cls.oauth = oauth
        cls._utente_attivo = oauth.utente_attivo
        oauth.utente_attivo = lambda u: {"username": u, "role": "admin"} if u == "marco" else None
        cls.f = oauth.Fornitore("https://trgb.esempio.it/mcp", "Prova")

    @classmethod
    def tearDownClass(cls):
        cls.oauth.utente_attivo = cls._utente_attivo

    def setUp(self):
        pulisci()

    def emetti(self, accesso_id=None):
        c = get_connettore_conn()
        tok = self.f._emetti(c, "cliente", "marco", "famiglia1", accesso_id)
        c.commit(); c.close()
        return tok

    def test_ritorni(self):
        o = self.oauth
        self.assertTrue(o.ritorno_ammesso("https://claude.ai/api/mcp/auth_callback"))
        self.assertTrue(o.ritorno_ammesso("http://localhost:6274/oauth/callback"))
        self.assertFalse(o.ritorno_ammesso(RITORNO))
        a = nuovo()
        self.assertTrue(o.ritorno_ammesso(RITORNO))
        self.assertEqual(o.accesso_del_ritorno(RITORNO)["id"], a["id"])
        self.assertIsNone(o.accesso_del_ritorno("https://claude.ai/api/mcp/auth_callback"))
        accessi.revoca(a["id"], da="marco")
        self.assertFalse(o.ritorno_ammesso(RITORNO))

    def test_registrazione_solo_con_un_accesso(self):
        from mcp.server.auth.provider import RegistrationError
        from mcp.shared.auth import OAuthClientInformationFull
        cliente = OAuthClientInformationFull(client_id="c1", client_name="Agente", redirect_uris=[RITORNO])
        with self.assertRaises(RegistrationError):
            asyncio.run(self.f.register_client(cliente))
        nuovo()
        asyncio.run(self.f.register_client(cliente))
        self.assertEqual(asyncio.run(self.f.get_client("c1")).client_name, "Agente")

    def test_token_di_claude_come_prima(self):
        tok = asyncio.run(self.f.load_access_token(self.emetti().access_token))
        self.assertEqual((tok.subject, tok.claims), ("marco", None))

    def test_token_di_un_accesso(self):
        a = nuovo()
        emesso = self.emetti(a["id"])
        tok = asyncio.run(self.f.load_access_token(emesso.access_token))
        self.assertEqual((tok.subject, tok.claims), ("marco", {self.oauth.CLAIM_ACCESSO: a["id"]}))
        cliente = types.SimpleNamespace(client_id="cliente")
        rinnovo = asyncio.run(self.f.load_refresh_token(cliente, emesso.refresh_token))
        nuovi = asyncio.run(self.f.exchange_refresh_token(cliente, rinnovo, []))
        tok2 = asyncio.run(self.f.load_access_token(nuovi.access_token))
        self.assertEqual(tok2.claims, {self.oauth.CLAIM_ACCESSO: a["id"]})    # il rinnovo resta dell'accesso
        self.assertIsNone(asyncio.run(self.f.load_access_token(emesso.access_token)))
        accessi.revoca(a["id"], da="marco")
        self.assertIsNone(asyncio.run(self.f.load_access_token(nuovi.access_token)))
        self.assertIsNone(asyncio.run(self.f.load_refresh_token(cliente, nuovi.refresh_token)))

    def test_accesso_scaduto_il_token_non_apre(self):
        a = nuovo()
        emesso = self.emetti(a["id"])
        c = get_connettore_conn()
        c.execute("UPDATE connettore_accessi SET scade_il = ? WHERE id = ?", (IERI, a["id"]))
        c.commit(); c.close()
        self.assertIsNone(asyncio.run(self.f.load_access_token(emesso.access_token)))
        cliente = types.SimpleNamespace(client_id="cliente")
        self.assertIsNone(asyncio.run(self.f.load_refresh_token(cliente, emesso.refresh_token)))


@unittest.skipUnless(CON_MCP, "mancano mcp o fastapi: si provano solo gli accessi")
class TestDaFuori(unittest.TestCase):
    """Il giro vero, su HTTP: il servizio esterno si registra, un amministratore lo autorizza
    sulla pagina, il token che ne esce vede e chiama solo quello che l'accesso consente."""

    @classmethod
    def setUpClass(cls):
        from app.connettore import oauth, server
        from app.platform import module_loader
        from app.services import auth_service
        from fastapi import HTTPException
        cls.vecchi = (oauth.utente_attivo, auth_service.authenticate_user,
                      module_loader.is_router_active, module_loader.is_module_active)
        cls.oauth, cls.auth_service, cls.module_loader = oauth, auth_service, module_loader
        oauth.utente_attivo = lambda u: {"username": u, "role": "superadmin"} if u == "marco" else None

        def entra(utente, pin):
            if (utente, pin) != ("marco", "1234"):
                raise HTTPException(status_code=401, detail="no")
            return {"username": utente}
        auth_service.authenticate_user = entra
        module_loader.is_router_active = lambda nome: True
        module_loader.is_module_active = lambda nome: True
        cls.url, cls.server = "https://trgb.esempio.it", server

    @classmethod
    def tearDownClass(cls):
        (cls.oauth.utente_attivo, cls.auth_service.authenticate_user,
         cls.module_loader.is_router_active, cls.module_loader.is_module_active) = cls.vecchi

    def setUp(self):
        pulisci()
        # un server per prova: il gestore delle sessioni di /mcp si avvia una volta sola
        self.mcp = self.server.costruisci(self.url, "Prova", "0", url_app="https://app.esempio.it")
        self.app = self.mcp.streamable_http_app(streamable_http_path="/mcp",
                                                transport_security=self.server.sicurezza(self.url))

    def token(self, accesso_id=None) -> str:
        c = get_connettore_conn()
        tok = self.mcp.fornitore._emetti(c, "cliente", "marco", f"fam{accesso_id}", accesso_id)
        c.commit(); c.close()
        return tok.access_token

    async def giro(self, tok: str, chiamate: dict) -> tuple[list, dict]:
        import httpx2
        from mcp.client.session import ClientSession
        from mcp.client.streamable_http import streamable_http_client
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app),
                                      headers={"Authorization": f"Bearer {tok}"}) as h:
            async with streamable_http_client(f"{self.url}/mcp", http_client=h) as flussi:
                async with ClientSession(flussi[0], flussi[1]) as s:
                    await s.initialize()
                    nomi = [t.name for t in (await s.list_tools()).tools]
                    esiti = {}
                    for nome, arg in chiamate.items():
                        res = await s.call_tool(nome, arg)
                        esiti[nome] = res.content[0].text
                    return nomi, esiti

    def test_elenco_filtrato_e_chiamate_negate(self):
        a = nuovo()
        chiamate = {"accessi_esterni_elenco": {}, "accesso_browser": {},
                    "prenotazione_crea": {"data": "2030-01-01", "ora": "20:00", "coperti": 2}}

        async def tutto():
            async with self.mcp.session_manager.run():
                return await self.giro(self.token(), chiamate), await self.giro(self.token(a["id"]), chiamate)
        (nomi_claude, esiti_claude), (nomi_est, esiti_est) = asyncio.run(tutto())

        self.assertEqual(set(nomi_claude), set(self.mcp.trgb_strumenti))        # Claude: tutto, come prima
        self.assertIn('"accessi"', esiti_claude["accessi_esterni_elenco"])
        self.assertEqual(set(nomi_est), {"pratiche_elenco", "pratiche_riepilogo", "pratica_leggi",
                                         "prenotazioni_giorno", "prenotazioni_periodo"})
        self.assertIn("non si apre agli accessi esterni", esiti_est["accessi_esterni_elenco"])
        self.assertIn("non si apre agli accessi esterni", esiti_est["accesso_browser"])
        self.assertIn("sola lettura. (403)", esiti_est["prenotazione_crea"])
        negate = accessi.registro(accesso_id=a["id"], esito="negato")
        self.assertEqual(negate["quante"], 3)
        self.assertEqual({r["chi"] for r in negate["chiamate"]}, {"marco"})
        self.assertEqual(accessi.registro(solo_esterni=True)["quante"], 3)

    def test_il_servizio_si_collega_e_marco_lo_autorizza(self):
        import base64
        import hashlib
        import httpx2
        from urllib.parse import parse_qs, urlparse
        reg = {"client_name": "Agente X", "redirect_uris": [RITORNO], "grant_types": ["authorization_code", "refresh_token"],
               "response_types": ["code"], "token_endpoint_auth_method": "none", "scope": "trgb"}
        segreto = "v" * 50
        sfida = base64.urlsafe_b64encode(hashlib.sha256(segreto.encode()).digest()).rstrip(b"=").decode()

        async def tutto():
            async with self.mcp.session_manager.run():
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.url) as h:
                    self.assertEqual((await h.post("/register", json=reg)).status_code, 400)   # nessun accesso: fuori
                    a = nuovo(nome="Agente X", aree=("prenotazioni",))
                    r = await h.post("/register", json=reg)
                    self.assertEqual(r.status_code, 201)
                    q = {"response_type": "code", "client_id": r.json()["client_id"], "redirect_uri": RITORNO,
                         "code_challenge": sfida, "code_challenge_method": "S256", "state": "s1", "scope": "trgb",
                         "resource": f"{self.url}/mcp"}
                    r = await h.get("/authorize", params=q)
                    pagina = r.headers["location"]
                    rid = parse_qs(urlparse(pagina).query)["richiesta"][0]
                    testo = (await h.get(pagina)).text
                    self.assertIn("accesso esterno <b>Agente X</b>", testo)
                    self.assertIn("<b>sola lettura</b>, aree prenotazioni", testo)
                    self.assertNotIn("leggere e scrivere", testo)
                    r = await h.post("/oauth/pin", data={"richiesta": rid, "utente": "marco", "pin": "0000"})
                    self.assertEqual(r.status_code, 401)
                    r = await h.post("/oauth/pin", data={"richiesta": rid, "utente": "marco", "pin": "1234"})
                    self.assertTrue(r.headers["location"].startswith(RITORNO + "?code="))
                    codice = parse_qs(urlparse(r.headers["location"]).query)["code"][0]
                    r = await h.post("/token", data={"grant_type": "authorization_code", "code": codice,
                                                     "redirect_uri": RITORNO, "client_id": q["client_id"],
                                                     "code_verifier": segreto, "resource": f"{self.url}/mcp"})
                    self.assertEqual(r.status_code, 200)
                    tok = await self.mcp.fornitore.load_access_token(r.json()["access_token"])
                    self.assertEqual((tok.subject, tok.claims), ("marco", {self.oauth.CLAIM_ACCESSO: a["id"]}))
                    accessi.revoca(a["id"], da="marco")
                    self.assertIsNone(await self.mcp.fornitore.load_access_token(tok.token))
                    r = await h.get("/authorize", params=q)                        # il client c'è ancora, l'accesso no
                    self.assertIn("error=access_denied", r.headers["location"])
        asyncio.run(tutto())

    def test_claude_si_autorizza_come_prima(self):
        import httpx2
        from urllib.parse import parse_qs, urlparse
        ritorno = "https://claude.ai/api/mcp/auth_callback"
        reg = {"client_name": "Claude", "redirect_uris": [ritorno], "grant_types": ["authorization_code", "refresh_token"],
               "response_types": ["code"], "token_endpoint_auth_method": "none", "scope": "trgb"}

        async def tutto():
            async with self.mcp.session_manager.run():
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.url) as h:
                    r = await h.post("/register", json=reg)
                    self.assertEqual(r.status_code, 201)
                    q = {"response_type": "code", "client_id": r.json()["client_id"], "redirect_uri": ritorno,
                         "code_challenge": "x" * 43, "code_challenge_method": "S256", "state": "s1", "scope": "trgb",
                         "resource": f"{self.url}/mcp"}
                    pagina = (await h.get("/authorize", params=q)).headers["location"]
                    testo = (await h.get(pagina)).text
                    self.assertIn("<b>Claude</b> chiede di leggere e scrivere nel gestionale a tuo nome.", testo)
                    rid = parse_qs(urlparse(pagina).query)["richiesta"][0]
                    r = await h.post("/oauth/pin", data={"richiesta": rid, "utente": "marco", "pin": "1234"})
                    self.assertTrue(r.headers["location"].startswith(ritorno + "?code="))
        asyncio.run(tutto())
        c = get_connettore_conn()
        self.assertIsNone(c.execute("SELECT accesso_id FROM connettore_oauth_codici").fetchone()["accesso_id"])
        c.close()


@unittest.skipUnless(CON_MCP, "mancano mcp o fastapi: si provano solo gli accessi")
class TestPannello(unittest.TestCase):
    """Le rotte del pannello «Connettore» (app/routers/connettore_router.py): solo superadmin."""

    @classmethod
    def setUpClass(cls):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from app.routers.connettore_router import router
        from app.services.auth_service import get_current_user
        cls.chi = {"username": "marco", "role": "superadmin"}
        cls.app = FastAPI()
        cls.app.include_router(router)
        cls.app.dependency_overrides[get_current_user] = lambda: cls.chi
        cls.http = TestClient(cls.app)

    def setUp(self):
        pulisci()
        type(self).chi = {"username": "marco", "role": "superadmin"}

    def test_solo_superadmin(self):
        type(self).chi = {"username": "paolo", "role": "admin"}
        for metodo, percorso in (("get", "/connettore/"), ("get", "/connettore/registro/"),
                                 ("post", "/connettore/accessi/"), ("post", "/connettore/accessi/1/revoca"),
                                 ("put", "/connettore/accessi/1"), ("post", "/connettore/autorizzazioni/x/revoca")):
            r = getattr(self.http, metodo)(percorso, **({} if metodo == "get" else {"json": {}}))
            self.assertEqual(r.status_code, 403, percorso)
        self.assertEqual(accessi.elenco(tutti=True), [])

    def test_giro_del_pannello(self):
        vuoto = self.http.get("/connettore/").json()
        self.assertEqual((vuoto["accessi"], vuoto["claude"]), ([], []))
        self.assertIn("prenotazioni", vuoto["aree"])
        self.assertIn("browser", vuoto["mai_agli_esterni"])
        r = self.http.post("/connettore/accessi/", json={"nome": "Agente X", "ritorni": ["http://x.it/r"], "aree": ["prenotazioni"]})
        self.assertEqual(r.status_code, 400)
        self.assertIn("https", r.json()["detail"])
        r = self.http.post("/connettore/accessi/", json={"nome": "Agente X", "ritorni": [RITORNO],
                                                         "aree": ["prenotazioni"], "scade_il": FRA_UN_MESE})
        self.assertEqual(r.status_code, 200)
        a = r.json()
        self.assertEqual((a["creato_da"], a["livello"], a["attivo"]), ("marco", "lettura", True))
        r = self.http.put(f"/connettore/accessi/{a['id']}", json={"aree": ["prenotazioni", "pratiche"], "togli_scadenza": True})
        self.assertEqual((r.json()["aree"], r.json()["scade_il"]), (["pratiche", "prenotazioni"], None))
        self.assertEqual(self.http.put("/connettore/accessi/999", json={"note": "x"}).status_code, 404)
        # due autorizzazioni: una di Claude, una dell'accesso
        c = get_connettore_conn()
        for i, acc in enumerate((None, a["id"])):
            c.execute("""INSERT INTO connettore_oauth_token (hash, tipo, client_id, username, famiglia, scade, creato_il, accesso_id)
                         VALUES (?,?,?,?,?,?,?,?)""", (f"p{i}", "rinnovo", "c", "marco", f"fam{i}", int(time.time()) + 999, f"2026-12-11T10:0{i}", acc))
        c.commit(); c.close()
        accessi.registra("prenotazioni_giorno", "prenotazioni", "marco", accessi.leggi(a["id"]), "ok", 5, {"data": "2026-12-11"})
        accessi.registra("pratica_passo", "pratiche", "Q", None, "ok", 9, {"id": 1}, scrive=True)
        q = self.http.get("/connettore/").json()
        self.assertEqual([x["famiglia"] for x in q["claude"]], ["fam0"])
        self.assertTrue(q["claude"][0]["scade"].startswith("20"))                 # quando si chiude da sola
        self.assertIsNotNone(q["registro_dal"])
        self.assertEqual(q["accessi"][0]["autorizzazioni_aperte"], 1)
        self.assertIsNotNone(q["q"]["ultimo_uso"])
        reg = self.http.get("/connettore/registro/", params={"accesso_id": a["id"]}).json()
        self.assertEqual((reg["quante"], reg["chiamate"][0]["strumento"]), (1, "prenotazioni_giorno"))
        self.assertEqual(self.http.get("/connettore/registro/", params={"solo_scritture": True}).json()["quante"], 1)
        self.assertEqual(self.http.get("/connettore/registro/", params={"esito": "boh"}).status_code, 422)
        self.assertEqual(self.http.post("/connettore/autorizzazioni/fam0/revoca").json(), {"token_chiusi": 1})
        self.assertEqual(self.http.post("/connettore/autorizzazioni/nessuna/revoca").status_code, 404)
        r = self.http.post(f"/connettore/accessi/{a['id']}/revoca", json={"motivo": "prova finita"})
        self.assertEqual((r.json()["attivo"], r.json()["token_chiusi"], r.json()["revocato_da"]), (False, 1, "marco"))
        dopo = self.http.get("/connettore/").json()
        self.assertEqual((dopo["claude"], dopo["accessi"][0]["attivo"]), ([], False))

    def test_il_lettore_generale_non_legge_il_pannello(self):
        from app.connettore import server
        percorsi = {r.path for r in server._rotte_get(self.app)}
        self.assertFalse([p for p in percorsi if p.startswith("/connettore")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
