#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test di bozze e invii (email_scrittura_service, mattone M.D scrittura).
File temporanei, caselle IMAP e SMTP finti: non tocca produzione, non va in rete.

    cd /Users/underline83/trgb && python3 tests/test_email_scrittura.py
"""

import base64
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from datetime import datetime
from email import message_from_bytes, policy
from email.message import EmailMessage
from email.utils import make_msgid
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
TMP = tempfile.mkdtemp(prefix="trgb_email_scrittura_")
TZ = ZoneInfo("Europe/Rome")
os.environ["TRGB_UPLOADS_DIR"] = os.path.join(TMP, "up")     # gli allegati delle bozze, fuori dai file «email*»

_ld = types.ModuleType("app.utils.locale_data")
_ld.locale_data_path = lambda n: __import__("pathlib").Path(TMP) / n
_ld.locale_data_dir = lambda: __import__("pathlib").Path(TMP)
_ld.locale_timezone = lambda: TZ
_ld.locale_info = lambda: {}
sys.modules["app.utils.locale_data"] = _ld


class _FernetFinto:
    def encrypt(self, b):
        return b"F:" + base64.b64encode(b[::-1])

    def decrypt(self, b):
        return base64.b64decode(b[2:])[::-1]


INVII = []
ESITO = {"ok": True}


class _Esito:
    def __init__(self, ok, errore=None, message_id=None, eml=None):
        self.ok, self.errore, self.message_id, self.eml = ok, errore, message_id, eml


def _costruisci(to, subject, body="", cc=None, intestazioni=None, account=None, allegati=None):
    m = EmailMessage()
    m["From"] = (account or {}).get("from_addr", "trgb@tregobbi.it")
    m["To"] = ", ".join(to)
    if cc:
        m["Cc"] = ", ".join(cc)
    m["Subject"] = subject
    m["Message-ID"] = make_msgid(domain="tregobbi.it")
    for k, v in (intestazioni or {}).items():
        if v:
            m[k] = v
    m.set_content(body)
    for nome, contenuto, mime in (allegati or []):
        mt, _, st = mime.partition("/")
        m.add_attachment(contenuto, maintype=mt, subtype=st, filename=nome)
    return m


def _invia(to, subject, body="", allegati=None, cc=None, reply_to=None, intestazioni=None, account=None):
    INVII.append({"to": to, "subject": subject, "body": body, "cc": cc, "intestazioni": intestazioni or {},
                  "account": account, "allegati": [(n, len(c)) for n, c, _ in (allegati or [])]})
    if not ESITO["ok"]:
        return _Esito(False, "SMTPAuthenticationError: rifiutato")
    m = _costruisci(to, subject, body, cc, intestazioni, account, allegati)
    return _Esito(True, message_id=m["Message-ID"], eml=m.as_bytes())


_es = types.ModuleType("app.services.email_service")
_es._cfg = lambda: {"host": "smtps.aruba.it", "port": "465", "user": "trgb@tregobbi.it", "password": "x",
                    "from_addr": "trgb@tregobbi.it", "from_name": "Osteria Tre Gobbi"}
_es.mancanti = lambda: []
_es._fernet = lambda: _FernetFinto()
_es.genera_chiave = lambda: "K"
_es.costruisci_messaggio = _costruisci
_es.invia_email = _invia
sys.modules["app.services.email_service"] = _es
_ns = types.ModuleType("app.services.notifiche_service")
_ns.crea_notifica = lambda **k: 1
sys.modules["app.services.notifiche_service"] = _ns

import app.services  # noqa: E402
app.services.email_service = _es
app.services.notifiche_service = _ns

from app.services import email_caselle_service as C     # noqa: E402
from app.services import email_scrittura_service as W   # noqa: E402
from app.services import email_allegati_service as A    # noqa: E402
from app.models.email_db import init_email_db, get_email_conn  # noqa: E402


class ScrittoreFinto:
    """Fa le veci di ScrittoreImap: cartelle in memoria."""
    def __init__(self, senza_bozze=False, originali=None):
        self.cartelle = {"INBOX": {}, "INBOX.Sent": {}, "INBOX.Trash": {}}
        if not senza_bozze:
            self.cartelle["INBOX.Drafts"] = {}
        self.login = None
        self.originali = originali or {}          # {message_id minuscolo: [ID come sul server]}
        self.risposte = []                        # (cartella, message_id) segnate \Answered

    def __call__(self, c, pw):
        self.login = (c["utente"], pw)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def elenco_cartelle(self):
        fl = {"INBOX.Sent": ["\\sent"], "INBOX.Drafts": ["\\drafts"], "INBOX.Trash": ["\\trash"]}
        return [{"nome": n, "leggibile": n, "flag": fl.get(n, []), "delim": "."} for n in self.cartelle]

    def aggiungi(self, cartella, raw, flag):
        uid = len(self.cartelle[cartella]) + 1
        self.cartelle[cartella][uid] = (raw, flag)
        return uid

    def ids_originali(self, cartella, mid):
        return self.originali.get(mid.lower(), [])

    def segna_risposta(self, cartella, mid):
        self.risposte.append((cartella, mid))
        return True

    def cestina(self, cartella, mid, cestino, uid=None, uidvalidity=None):
        self.cestinate = getattr(self, "cestinate", []) + [(cartella, mid, cestino, uid)]
        return True

    def togli_bozza(self, cartella, mid, cestino=None):
        for uid, (raw, _) in list(self.cartelle[cartella].items()):
            if message_from_bytes(raw, policy=policy.default)["Message-ID"] == mid:
                del self.cartelle[cartella][uid]
                return True
        return False


def msg(raw):
    return message_from_bytes(raw, policy=policy.default)


class Base(unittest.TestCase):
    def setUp(self):
        for f in os.listdir(TMP):
            if f.startswith("email"):
                os.remove(os.path.join(TMP, f))
        INVII.clear()
        ESITO["ok"] = True
        init_email_db()
        C.salva_casella({"indirizzo": "info@tregobbi.it", "imap_host": "imaps.aruba.it", "password": "pw-info"})
        C.salva_casella({"indirizzo": "tregobbi@pec.it", "imap_host": "imaps.pec.aruba.it", "password": "pw-pec"})
        C.salva_casella({"indirizzo": "prenotazioni@tregobbi.it", "imap_host": "imaps.aruba.it", "password": "pw-pren"})
        conn = get_email_conn()
        conn.execute(
            """INSERT INTO email_posta (id, casella, cartella, ruolo, uid, uidvalidity, message_id, riferimenti, mittente,
               mittente_nome, a, cc, oggetto, data, testo, presente) VALUES
               (10, 'info-tregobbi-it', 'INBOX', 'in_arrivo', 1, 1, '<laura@gmail.com>', '<prima@tregobbi.it>',
                'laura@gmail.com', 'Laura', 'info@tregobbi.it', 'marito@gmail.com, prenotazioni@tregobbi.it',
                'Prenotazione Cenone', ?, 'Confermo per 10 persone.', 1)""",
            (datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S"),))
        conn.execute(
            """INSERT INTO email_posta (id, casella, cartella, ruolo, uid, uidvalidity, message_id, mittente, a, oggetto,
               data, testo, presente) VALUES (11, 'tregobbi-pec-it', 'INBOX', 'in_arrivo', 1, 1, '<pec1@pec.it>',
               'protocollo@ader.gov.it', 'tregobbi@pec.it', 'Avviso', '2026-11-19 10:00:00', 'Atto', 1)""")
        conn.execute(
            """INSERT INTO email_in (id, message_id, mittente, a, cc, oggetto, data, testo, stato) VALUES
               (5, '<abb@abb.com>', 'marta@abb.com', 'trgb@tregobbi.it', 'prenotazioni@tregobbi.it',
                'RE: Proposta menù', '2026-11-19 11:57:00', 'Ci aggiorniamo il 1 dicembre', 'nuova')""")
        conn.commit()
        conn.close()


class TestBozze(Base):
    def test_bozza_risposta_in_bozze_della_casella(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Buongiorno Laura, confermato.\nMarco", "Q", rif_fonte="casella", rif_id=10, apri=s)
        self.assertEqual(b["stato"], "bozza")
        self.assertEqual(b["a"], "laura@gmail.com")
        self.assertEqual(b["cc"], "marito@gmail.com")              # la casella stessa e prenotazioni@ no
        self.assertEqual(b["oggetto"], "RE: Prenotazione Cenone")
        self.assertEqual(s.login, ("info@tregobbi.it", "pw-info"))
        raw, flag = s.cartelle["INBOX.Drafts"][1]
        self.assertIn("\\Draft", flag)
        m = msg(raw)
        self.assertEqual(m["From"], "info@tregobbi.it")
        self.assertEqual(m["In-Reply-To"], "<laura@gmail.com>")
        self.assertIn("<prima@tregobbi.it>", m["References"])
        self.assertIn("> Confermo per 10 persone.", m.get_content())
        self.assertEqual(INVII, [])                                 # niente partito
        el = C.elenco(anche_trgb=False)
        self.assertEqual(el["mail"][0]["bozza"]["id"], b["id"])
        self.assertEqual(C.leggi(10)["bozza"]["testo"], "Buongiorno Laura, confermato.\nMarco")

    def test_nuova_bozza_sostituisce_la_vecchia(self):
        s = ScrittoreFinto()
        b1 = W.crea_bozza("Prima versione", "Q", rif_fonte="casella", rif_id=10, apri=s)
        b2 = W.crea_bozza("Seconda versione", "Q", rif_fonte="casella", rif_id=10, apri=s)
        self.assertEqual(W.leggi_bozza(b1["id"])["stato"], "sostituita")
        self.assertEqual(len(s.cartelle["INBOX.Drafts"]), 1)
        self.assertIn("Seconda versione", msg(list(s.cartelle["INBOX.Drafts"].values())[0][0]).get_content())
        self.assertEqual([x["id"] for x in W.bozze()], [b2["id"]])

    def test_invio_dopo_manda(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Confermato.", "Q", rif_fonte="casella", rif_id=10, apri=s)
        r = W.invia_bozza(b["id"], "Q", apri=s)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["da"], "info@tregobbi.it")
        inv = INVII[0]
        self.assertEqual(inv["account"]["host"], "smtps.aruba.it")      # dedotto da imaps.aruba.it
        self.assertEqual(inv["account"]["from_addr"], "info@tregobbi.it")
        self.assertEqual(inv["account"]["password"], "pw-info")
        self.assertEqual(inv["intestazioni"]["In-Reply-To"], "<laura@gmail.com>")
        self.assertIn("> Confermo per 10 persone.", inv["body"])
        self.assertEqual(s.cartelle["INBOX.Drafts"], {})                 # bozza tolta
        self.assertEqual(len(s.cartelle["INBOX.Sent"]), 1)               # copia nell'Inviata
        self.assertEqual(W.leggi_bozza(b["id"])["stato"], "inviata")
        with self.assertRaises(W.ErroreScrittura):                       # mai due volte
            W.invia_bozza(b["id"], "Q", apri=s)

    def test_invio_fallito_resta_bozza(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Confermato.", "Q", rif_fonte="casella", rif_id=10, apri=s)
        ESITO["ok"] = False
        r = W.invia_bozza(b["id"], "Q", apri=s)
        self.assertFalse(r["ok"])
        self.assertEqual(W.leggi_bozza(b["id"])["stato"], "bozza")
        self.assertIn("SMTPAuthentication", W.leggi_bozza(b["id"])["errore"])
        self.assertEqual(len(s.cartelle["INBOX.Drafts"]), 1)

    def test_pec_solo_bozza(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Si trasmette…", "Q", rif_fonte="casella", rif_id=11, apri=s)
        self.assertFalse(b["puo_inviare"])
        with self.assertRaises(W.ErroreScrittura) as e:
            W.invia_bozza(b["id"], "Q", apri=s)
        self.assertIn("PEC", str(e.exception))
        self.assertEqual(INVII, [])

    def test_casella_del_gestionale(self):
        b = W.crea_bozza("Perfetto, a presto.", "Q", rif_fonte="trgb", rif_id=5)
        self.assertEqual(b["casella"], "trgb")
        self.assertIn("pagina Posta", b["dove"])
        self.assertEqual(W.bozze_per_mail("trgb", [5])[5]["id"], b["id"])
        r = W.invia_bozza(b["id"], "Q")
        self.assertTrue(r["ok"], r)
        self.assertEqual(INVII[0]["account"], None)                      # parte dal canale del gestionale
        self.assertEqual(INVII[0]["intestazioni"]["In-Reply-To"], "<abb@abb.com>")
        self.assertEqual(W.leggi_bozza(b["id"])["stato"], "inviata")

    def test_mail_nuova_e_validazioni(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Buongiorno, vi chiedo…", "Q", casella="info", a="fornitore@x.it", oggetto="Ordine", apri=s)
        self.assertEqual(b["a"], "fornitore@x.it")
        with self.assertRaises(W.ErroreScrittura):
            W.crea_bozza("x", "Q", casella="info", a="non-una-mail", oggetto="O", apri=s)
        with self.assertRaises(W.ErroreScrittura):
            W.crea_bozza("x", "Q", a="a@b.it", oggetto="O", apri=s)        # manca la casella
        with self.assertRaises(W.ErroreScrittura):
            W.crea_bozza("", "Q", rif_fonte="casella", rif_id=10, apri=s)
        with self.assertRaises(W.ErroreScrittura) as e:
            W.crea_bozza("x", "Q", rif_fonte="casella", rif_id=10, apri=ScrittoreFinto(senza_bozze=True))
        self.assertIn("Bozze", str(e.exception))

    def test_annulla(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("x", "Q", rif_fonte="casella", rif_id=10, apri=s)
        r = W.annulla_bozza(b["id"], "Q", apri=s)
        self.assertTrue(r["tolta_dalla_casella"])
        self.assertEqual(r["stato"], "annullata")
        self.assertEqual(s.cartelle["INBOX.Drafts"], {})


EXCH = "<BESPR01MB594171AA763DB8AD44ACDFEE3E8C782@BESPR01MB594171.eurprd01.prod.exchangelabs.com>"
EXCH_PRIMA = "<BESPR01MB594171D29D420581546DF341B68C702@BESPR01MB594171.eurprd01.prod.exchangelabs.com>"


class TestAccessoPersonali(Base):
    """Caselle personali (2026-12-02): bozze, invii e cestino solo dove chi chiede può vedere."""
    def test_verifica_accesso(self):
        C.salva_casella({"indirizzo": "marco@tregobbi.it", "imap_host": "imaps.aruba.it", "password": "m"}, di="marco")
        conn = get_email_conn()
        conn.execute(
            """INSERT INTO email_posta (id, casella, cartella, ruolo, uid, uidvalidity, message_id, mittente, a, oggetto,
               data, testo, presente) VALUES (30, 'marco-tregobbi-it', 'INBOX', 'in_arrivo', 1, 1, '<b1@banca.it>',
               'dir@banca.it', 'marco@tregobbi.it', 'Il tuo fido', '2026-12-01 10:00:00', 'Buongiorno', 1)""")
        conn.commit()
        conn.close()
        marco = C.consentite({"username": "marco", "role": "admin"})
        paolo = C.consentite({"username": "paolo", "role": "admin"})
        solo_sua = C.consentite({"username": "marco", "role": "sala"}, locali=False)
        s = ScrittoreFinto()
        W.verifica_accesso(marco, rif_fonte="casella", rif_id=30)
        b = W.crea_bozza("Grazie, ci sentiamo.", "marco", rif_fonte="casella", rif_id=30, apri=s)
        self.assertEqual(b["casella"], "marco-tregobbi-it")
        for chiamata in (dict(rif_fonte="casella", rif_id=30), dict(email_id=30), dict(bozza_id=b["id"]),
                         dict(casella="marco@tregobbi.it"), dict(casella="marco")):
            with self.assertRaises(W.ErroreScrittura, msg=str(chiamata)):
                W.verifica_accesso(paolo, **chiamata)
        W.verifica_accesso(paolo, rif_fonte="casella", rif_id=10)           # info@: è del locale
        W.verifica_accesso(paolo, rif_fonte="trgb", rif_id=5)
        with self.assertRaises(W.ErroreScrittura):                           # solo la sua: niente gestionale
            W.verifica_accesso(solo_sua, False, rif_fonte="trgb", rif_id=5)
        with self.assertRaises(W.ErroreScrittura):
            W.verifica_accesso(solo_sua, False, rif_fonte="casella", rif_id=10)
        W.verifica_accesso(solo_sua, False, bozza_id=b["id"])
        self.assertEqual([x["id"] for x in W.bozze(solo=marco)], [b["id"]])
        self.assertEqual(W.bozze(solo=paolo), [])


class TestRisposteExchange(Base):
    """Caso del 20/11 (Ritchie, info@): Message-ID lunghi di Exchange, in maiuscolo."""
    def setUp(self):
        super().setUp()
        conn = get_email_conn()
        conn.execute(
            """INSERT INTO email_posta (id, casella, cartella, ruolo, uid, uidvalidity, message_id, riferimenti, mittente,
               a, oggetto, data, testo, presente, risposta_flag) VALUES
               (20, 'info-tregobbi-it', 'INBOX', 'in_arrivo', 2, 1, ?, ?, 'stephen@barlibrary.com', 'info@tregobbi.it',
                'Re: Dinner December 31', ?, 'Change of plans', 1, 0)""",
            (EXCH.lower(), "<18c7279b@barlibrary.com> " + EXCH_PRIMA.lower(),
             datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        self.s = ScrittoreFinto(originali={EXCH.lower(): ["<18c7279b@barlibrary.com>", EXCH_PRIMA, EXCH]})

    def test_id_con_le_maiuscole_originali(self):
        b = W.crea_bozza("Dear Stephen", "Q", rif_fonte="casella", rif_id=20, apri=self.s)
        m = msg(self.s.cartelle["INBOX.Drafts"][1][0])
        self.assertEqual(m["In-Reply-To"], EXCH)
        self.assertEqual(m["References"].split(), ["<18c7279b@barlibrary.com>", EXCH_PRIMA, EXCH])
        r = W.invia_bozza(b["id"], "marco", apri=self.s)
        self.assertTrue(r["ok"], r)
        self.assertEqual(INVII[0]["intestazioni"]["In-Reply-To"], EXCH)

    def test_dopo_invio_bozza_via_e_risposta_segnata(self):
        b = W.crea_bozza("Dear Stephen", "Q", rif_fonte="casella", rif_id=20, apri=self.s)
        W.invia_bozza(b["id"], "marco", apri=self.s)
        self.assertEqual(self.s.cartelle["INBOX.Drafts"], {})
        self.assertEqual(self.s.risposte, [("INBOX", EXCH.lower())])
        m = C.leggi(20)
        self.assertTrue(m["risposto"])

    def test_risposto_dalla_bozza_inviata_anche_senza_copia(self):
        """Senza flag e senza copia nell'Inviata letta: basta la bozza TRGB inviata."""
        conn = get_email_conn()
        conn.execute("""INSERT INTO email_bozze (casella, rif_fonte, rif_id, a, oggetto, testo, stato, creata_da, creata_at,
                        inviata_da, inviata_at) VALUES ('info-tregobbi-it', 'casella', 20, 'stephen@barlibrary.com',
                        'Re: Dinner', 'x', 'inviata', 'Q', '2026-11-20 13:29:59', 'marco', '2026-11-20 13:31:12')""")
        conn.commit()
        conn.close()
        m = C.leggi(20)
        self.assertTrue(m["risposto"])
        self.assertIn("13:31", m["risposto_come"])
        self.assertNotIn(20, [x.get("id") for x in C.elenco(anche_trgb=False, solo_da_rispondere=True)["mail"]])

    def test_ripulisci_toglie_bozze_rimaste_e_segna(self):
        """Bozza inviata rimasta nelle Bozze (come la 3 del 20/11): la toglie il giro dopo."""
        b = W.crea_bozza("Dear Stephen", "Q", rif_fonte="casella", rif_id=20, apri=self.s)
        conn = get_email_conn()
        conn.execute("UPDATE email_bozze SET stato = 'inviata', inviata_da = 'marco', inviata_at = creata_at WHERE id = ?",
                     (b["id"],))
        conn.commit()
        conn.close()
        self.assertEqual(len(self.s.cartelle["INBOX.Drafts"]), 1)
        out = W.ripulisci(apri=self.s)
        self.assertEqual(out, {"tolte": 1, "segnate": 1, "errori": 0})
        self.assertEqual(self.s.cartelle["INBOX.Drafts"], {})
        self.assertEqual(W.ripulisci(apri=self.s), {"tolte": 0, "segnate": 0, "errori": 0})   # flag già messo

    def test_bozza_aperta_non_si_tocca(self):
        W.crea_bozza("Dear Stephen", "Q", rif_fonte="casella", rif_id=20, apri=self.s)
        self.assertEqual(W.ripulisci(apri=self.s)["tolte"], 0)
        self.assertEqual(len(self.s.cartelle["INBOX.Drafts"]), 1)


class TestScrittoreVero(unittest.TestCase):
    def test_togli_solo_la_sua_bozza(self):
        """ScrittoreImap con un imaplib finto: STORE \\Deleted e UID EXPUNGE solo sugli UID trovati."""
        chiamate = []

        class M:
            capabilities = ("IMAP4REV1", "AUTH=PLAIN")        # prima del login (come Aruba): niente UIDPLUS

            def login(self, u, p):
                pass

            def capability(self):
                return "OK", [b"IMAP4rev1 UIDPLUS MOVE IDLE"]

            def select(self, n, readonly=False):
                chiamate.append(("select", n, readonly))
                return "OK", [b"2"]

            def uid(self, cmd, *a):
                chiamate.append((cmd,) + a)
                if cmd == "SEARCH":
                    return "OK", [b"7"]
                return "OK", [b""]

            def append(self, cartella, flag, data, raw):
                chiamate.append(("APPEND", cartella, flag))
                return "OK", [b"[APPENDUID 1795131050 7] Append completed"]

            def logout(self):
                pass

        with W.ScrittoreImap("h", 993, "u", "p", fabbrica=lambda h, p: M()) as cas:
            self.assertEqual(cas.aggiungi("INBOX.Drafts", b"x", "(\\Draft \\Seen)"), 7)
            self.assertTrue(cas.togli_bozza("INBOX.Drafts", "<abc@tregobbi.it>"))
            self.assertFalse(cas.togli_bozza("INBOX.Drafts", "niente"))
        self.assertIn(("STORE", "7", "+FLAGS", "(\\Deleted)"), chiamate)
        self.assertIn(("EXPUNGE", "7"), chiamate)
        self.assertIn(("SEARCH", None, "HEADER", "Message-ID", "abc@tregobbi.it"), chiamate)

    def _m(self, dopo_login, chiamate):
        class M:
            capabilities = ("IMAP4REV1",)

            def login(self, u, p):
                pass

            def capability(self):
                return "OK", [dopo_login]

            def select(self, n, readonly=False):
                return "OK", [b"1"]

            def uid(self, cmd, *a):
                chiamate.append((cmd,) + a)
                return ("OK", [b"9"]) if cmd == "SEARCH" else ("OK", [b""])

            def logout(self):
                pass
        return M

    def test_senza_uidplus_sposta_nel_cestino(self):
        chiamate = []
        M = self._m(b"IMAP4rev1 MOVE", chiamate)
        with W.ScrittoreImap("h", 993, "u", "p", fabbrica=lambda h, p: M()) as cas:
            self.assertTrue(cas.togli_bozza("INBOX.Drafts", "<abc@tregobbi.it>", "INBOX.Trash"))
        self.assertIn(("MOVE", "9", "INBOX.Trash"), chiamate)
        self.assertNotIn("EXPUNGE", [c[0] for c in chiamate])

    def test_senza_uidplus_ne_move_resta_segnata(self):
        chiamate = []
        M = self._m(b"IMAP4rev1", chiamate)
        with W.ScrittoreImap("h", 993, "u", "p", fabbrica=lambda h, p: M()) as cas:
            self.assertFalse(cas.togli_bozza("INBOX.Drafts", "<abc@tregobbi.it>", "INBOX.Trash"))
        self.assertIn(("STORE", "9", "+FLAGS", "(\\Deleted)"), chiamate)
        self.assertNotIn("EXPUNGE", [c[0] for c in chiamate])

    def test_cestina_imap_move_per_uid(self):
        chiamate = []
        M = self._m(b"IMAP4rev1 MOVE UIDPLUS", chiamate)
        M.response = lambda self, k: ("OK", [b"77"])
        with W.ScrittoreImap("h", 993, "u", "p", fabbrica=lambda h, p: M()) as cas:
            self.assertTrue(cas.cestina("INBOX", "<laura@gmail.com>", "INBOX.Trash", uid=9, uidvalidity=77))
        self.assertIn(("SEARCH", None, "UID", "9"), chiamate)
        self.assertIn(("STORE", "9", "+FLAGS", "(\\Seen)"), chiamate)
        self.assertIn(("MOVE", "9", "INBOX.Trash"), chiamate)
        self.assertNotIn("EXPUNGE", [c[0] for c in chiamate])

    def test_cestina_imap_senza_move_copia_e_cancella_solo_lei(self):
        chiamate = []
        M = self._m(b"IMAP4rev1 UIDPLUS", chiamate)
        M.response = lambda self, k: ("OK", [b"1"])           # UIDVALIDITY cambiato: si cerca per Message-ID
        with W.ScrittoreImap("h", 993, "u", "p", fabbrica=lambda h, p: M()) as cas:
            self.assertTrue(cas.cestina("INBOX", "<laura@gmail.com>", "INBOX.Trash", uid=9, uidvalidity=77))
        self.assertIn(("SEARCH", None, "HEADER", "Message-ID", "laura@gmail.com"), chiamate)
        self.assertIn(("COPY", "9", "INBOX.Trash"), chiamate)
        self.assertIn(("STORE", "9", "+FLAGS", "(\\Deleted)"), chiamate)
        self.assertIn(("EXPUNGE", "9"), chiamate)

    def test_segna_risposta(self):
        chiamate = []
        M = self._m(b"IMAP4rev1 UIDPLUS", chiamate)
        with W.ScrittoreImap("h", 993, "u", "p", fabbrica=lambda h, p: M()) as cas:
            self.assertTrue(cas.segna_risposta("INBOX", EXCH.lower()))
        self.assertIn(("STORE", "9", "+FLAGS", "(\\Answered)"), chiamate)


class TestCestina(Base):
    def test_cestina_dalla_posta_in_arrivo(self):
        s = ScrittoreFinto()
        r = W.cestina(10, "marco", apri=s)
        self.assertTrue(r["ok"] and r["spostata"])
        self.assertEqual(r["cestino"], "INBOX.Trash")
        self.assertEqual(s.cestinate, [("INBOX", "<laura@gmail.com>", "INBOX.Trash", 1)])
        self.assertEqual(s.login, ("info@tregobbi.it", "pw-info"))
        conn = get_email_conn()
        riga = conn.execute("SELECT presente, letta, sparita_at FROM email_posta WHERE id = 10").fetchone()
        conn.close()
        self.assertEqual((riga["presente"], riga["letta"]), (0, 1))
        self.assertTrue(riga["sparita_at"])
        self.assertEqual(C.leggi(10)["scartata"], "archiviata o cancellata da te")
        with self.assertRaises(W.ErroreScrittura):                       # non c'è più: niente due volte
            W.cestina(10, "marco", apri=s)

    def test_pec_e_inviata_no(self):
        s = ScrittoreFinto()
        with self.assertRaises(W.ErroreScrittura) as e:
            W.cestina(11, "marco", apri=s)
        self.assertIn("PEC", str(e.exception))
        conn = get_email_conn()
        conn.execute("""INSERT INTO email_posta (id, casella, cartella, ruolo, uid, uidvalidity, message_id, presente)
                        VALUES (12, 'info-tregobbi-it', 'INBOX.Sent', 'inviata', 3, 1, '<inv@tregobbi.it>', 1),
                               (13, 'info-tregobbi-it', 'INBOX.Trash', 'cestino', 4, 1, '<tr@x.it>', 1)""")
        conn.commit()
        conn.close()
        for i in (12, 13):
            with self.assertRaises(W.ErroreScrittura):
                W.cestina(i, "marco", apri=s)
        with self.assertRaises(W.ErroreScrittura) as e:
            W.cestina(999, "marco", apri=s)
        self.assertIn("(404)", str(e.exception))
        self.assertFalse(getattr(s, "cestinate", []))

    def test_errore_server_resta_dov_era(self):
        class Rotto(ScrittoreFinto):
            def cestina(self, *a, **k):
                raise RuntimeError("NO [ALERT] utente info@tregobbi.it pw-info")
        with self.assertRaises(W.ErroreScrittura) as e:
            W.cestina(10, "marco", apri=Rotto())
        self.assertNotIn("pw-info", str(e.exception))
        conn = get_email_conn()
        self.assertEqual(conn.execute("SELECT presente FROM email_posta WHERE id = 10").fetchone()[0], 1)
        conn.close()


def nomi_allegati(raw):
    return [p.get_filename() for p in msg(raw).iter_attachments()]


def testo_di(raw):
    return msg(raw).get_body(preferencelist=("plain",)).get_content()


PDF = b"%PDF-1.4 bolletta " + b"x" * 2000


class TestAllegati(Base):
    def setUp(self):
        super().setUp()
        A._fonti.clear()

    def test_bozza_con_file_si_apre_in_mail_coi_file_dentro(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("In allegato le bollette.", "Q", casella="info@tregobbi.it", a="fornitore@a2a.it",
                         oggetto="Bollette", allegati_file=[("gen.pdf", PDF, "caricato"), ("feb.pdf", PDF, "caricato")],
                         apri=s)
        self.assertEqual([(a["nome"], a["kb"]) for a in b["allegati"]], [("gen.pdf", 2), ("feb.pdf", 2)])
        raw = s.cartelle["INBOX.Drafts"][1][0]
        self.assertEqual(nomi_allegati(raw), ["gen.pdf", "feb.pdf"])
        self.assertIn("In allegato le bollette.", testo_di(raw))
        self.assertEqual(W.bozze()[0]["allegati"][0]["nome"], "gen.pdf")

    def test_invio_manda_gli_allegati_e_la_copia_in_inviata_li_ha(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Ecco.", "Q", rif_fonte="casella", rif_id=10, allegati_file=[("a.pdf", PDF, "caricato")], apri=s)
        r = W.invia_bozza(b["id"], "Q", apri=s)
        self.assertTrue(r["ok"])
        self.assertEqual(INVII[0]["allegati"], [("a.pdf", len(PDF))])
        self.assertEqual(nomi_allegati(list(s.cartelle["INBOX.Sent"].values())[0][0]), ["a.pdf"])
        self.assertEqual(r["bozza"]["allegati"][0]["nome"], "a.pdf")

    def test_link_di_caricamento_riscrive_la_bozza_e_vale_una_volta(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Testo.", "Q", rif_fonte="casella", rif_id=10, apri=s)
        link = W.link_caricamento(b["id"], "Q")
        r = W.carica_da_link(link["segreto"], [("uno.pdf", PDF), ("due.pdf", PDF)], apri=s)
        self.assertEqual(r["aggiunti"], ["uno.pdf", "due.pdf"])
        self.assertEqual(len(s.cartelle["INBOX.Drafts"]), 1)                       # una sola: quella coi file
        raw = list(s.cartelle["INBOX.Drafts"].values())[0][0]
        self.assertEqual(nomi_allegati(raw), ["uno.pdf", "due.pdf"])
        self.assertEqual(msg(raw)["In-Reply-To"], "<laura@gmail.com>")             # resta agganciata
        self.assertIn("> Confermo per 10 persone.", testo_di(raw))
        with self.assertRaises(W.ErroreScrittura) as e:
            W.carica_da_link(link["segreto"], [("tre.pdf", PDF)], apri=s)
        self.assertIn("già usato", str(e.exception))
        with self.assertRaises(W.ErroreScrittura):
            W.carica_da_link("segreto-inventato", [("tre.pdf", PDF)], apri=s)
        # dopo, l'invio e l'annullo trovano la bozza riscritta
        self.assertTrue(W.annulla_bozza(b["id"], "Q", apri=s)["tolta_dalla_casella"])

    def test_link_scaduto(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Testo.", "Q", rif_fonte="casella", rif_id=10, apri=s)
        link = W.link_caricamento(b["id"], "Q")
        conn = get_email_conn()
        conn.execute("UPDATE email_caricamenti SET scade_at = '2020-01-01 00:00:00'")
        conn.commit()
        conn.close()
        with self.assertRaises(W.ErroreScrittura) as e:
            W.carica_da_link(link["segreto"], [("a.pdf", PDF)], apri=s)
        self.assertIn("scaduto", str(e.exception))

    def test_file_rifiutato_non_consuma_il_link_e_non_tocca_la_bozza(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("Testo.", "Q", rif_fonte="casella", rif_id=10, apri=s)
        link = W.link_caricamento(b["id"], "Q")
        with self.assertRaises(W.ErroreScrittura) as e:
            W.carica_da_link(link["segreto"], [("virus.exe", b"MZ")], apri=s)
        self.assertIn("non ammesso", str(e.exception))
        self.assertEqual(nomi_allegati(list(s.cartelle["INBOX.Drafts"].values())[0][0]), [])
        self.assertTrue(W.carica_da_link(link["segreto"], [("ok.pdf", PDF)], apri=s)["ok"])

    def test_limiti_dalla_configurazione(self):
        s = ScrittoreFinto()
        C.salva_impostazioni({"allegato_max_mb": 1, "allegati_totale_max_mb": 2, "allegati_tipi": "pdf, jpg"})
        mezzo = b"x" * (800 * 1024)
        with self.assertRaises(W.ErroreScrittura) as e:
            W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O",
                         allegati_file=[("grande.pdf", b"x" * (1024 * 1024 + 1), "caricato")], apri=s)
        self.assertIn("massimo per file è 1 MB", str(e.exception))
        with self.assertRaises(W.ErroreScrittura) as e:
            W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O",
                         allegati_file=[(f"{i}.pdf", mezzo, "caricato") for i in range(3)], apri=s)
        self.assertIn("il massimo è 2 MB", str(e.exception))
        with self.assertRaises(W.ErroreScrittura):
            W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O",
                         allegati_file=[("foglio.xlsx", b"x", "caricato")], apri=s)
        self.assertEqual(s.cartelle["INBOX.Drafts"], {})                           # niente a metà
        self.assertEqual(W.bozze(), [])
        # il totale conta anche quelli che la bozza ha già
        b = W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O",
                         allegati_file=[("1.pdf", mezzo, "caricato"), ("2.pdf", mezzo, "caricato")], apri=s)
        with self.assertRaises(W.ErroreScrittura):
            W.aggiungi_allegati(b["id"], "Q", allegati_file=[("3.pdf", mezzo, "caricato")], apri=s)

    def test_nuova_bozza_non_eredita_gli_allegati_ma_li_puo_riprendere(self):
        s = ScrittoreFinto()
        b1 = W.crea_bozza("Prima", "Q", rif_fonte="casella", rif_id=10, allegati_file=[("a.pdf", PDF, "caricato")], apri=s)
        b2 = W.crea_bozza("Seconda", "Q", rif_fonte="casella", rif_id=10, apri=s)
        self.assertEqual(b2["allegati"], [])
        self.assertEqual(nomi_allegati(list(s.cartelle["INBOX.Drafts"].values())[0][0]), [])
        b3 = W.crea_bozza("Terza", "Q", rif_fonte="casella", rif_id=10, allegati_rif=[f"bozza:{b1['id']}"], apri=s)
        self.assertEqual([a["nome"] for a in b3["allegati"]], ["a.pdf"])
        self.assertEqual(b3["allegati"][0]["origine"], f"bozza:{b1['id']}")
        self.assertEqual(len(s.cartelle["INBOX.Drafts"]), 1)
        self.assertEqual(nomi_allegati(list(s.cartelle["INBOX.Drafts"].values())[0][0]), ["a.pdf"])

    def test_riferimento_a_un_file_di_un_modulo(self):
        s = ScrittoreFinto()
        f = os.path.join(TMP, "bolletta_archiviata.pdf")
        with open(f, "wb") as h:
            h.write(PDF)

        def risolvi(resto):
            if resto != "12":
                raise ValueError("bolletta non trovata")
            return f, "A2A gennaio.pdf"
        A.registra_fonte("utenza", risolvi, "utenza:<id>")
        b = W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O", allegati_rif=["utenza:12"], apri=s)
        self.assertEqual([(a["nome"], a["origine"]) for a in b["allegati"]], [("A2A gennaio.pdf", "utenza:12")])
        os.remove(f)                                                              # la bozza ha la SUA copia
        self.assertEqual(A.per_invio(b["id"])[0][1], PDF)
        for rif, pezzo in (("utenza:99", "bolletta non trovata"), ("fattura:1", "sconosciuta"), ("boh", "non valido")):
            with self.assertRaises(W.ErroreScrittura) as e:
                W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O", allegati_rif=[rif], apri=s)
            self.assertIn(pezzo, str(e.exception))

    def test_trgb_allegati_partono_con_la_risposta(self):
        visti = {}
        orig = W.base.rispondi

        def finta(email_id, testo, utente, **k):
            visti.update(k)
            return {"ok": True, "errore": None, "risposta": {"message_id": "<r@tregobbi.it>"}, "mail": {}}
        W.base.rispondi = finta
        try:
            b = W.crea_bozza("Ecco il menù.", "Q", rif_fonte="trgb", rif_id=5, allegati_file=[("menu.pdf", PDF, "caricato")])
            self.assertEqual(b["allegati"][0]["nome"], "menu.pdf")
            W.carica_da_link(W.link_caricamento(b["id"], "Q")["segreto"], [("foto.jpg", b"jpg")])
            self.assertTrue(W.invia_bozza(b["id"], "Q")["ok"])
        finally:
            W.base.rispondi = orig
        self.assertEqual([n for n, _, _ in visti["allegati"]], ["menu.pdf", "foto.jpg"])

    def test_non_si_allega_a_una_bozza_chiusa_e_un_file_sparito_ferma_l_invio(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("T", "Q", rif_fonte="casella", rif_id=10, allegati_file=[("a.pdf", PDF, "caricato")], apri=s)
        import shutil
        shutil.rmtree(os.path.join(TMP, "up", "email_bozze", str(b["id"])))
        with self.assertRaises(W.ErroreScrittura) as e:
            W.invia_bozza(b["id"], "Q", apri=s)
        self.assertIn("non c'è più", str(e.exception))
        self.assertEqual(INVII, [])
        W.annulla_bozza(b["id"], "Q", apri=s)
        with self.assertRaises(W.ErroreScrittura):
            W.aggiungi_allegati(b["id"], "Q", allegati_file=[("b.pdf", PDF, "caricato")], apri=s)
        with self.assertRaises(W.ErroreScrittura):
            W.link_caricamento(b["id"], "Q")

    def test_pulizia_toglie_i_file_delle_bozze_chiuse_da_tempo(self):
        s = ScrittoreFinto()
        b = W.crea_bozza("T", "Q", rif_fonte="casella", rif_id=10, allegati_file=[("a.pdf", PDF, "caricato")], apri=s)
        aperta = W.crea_bozza("T", "Q", casella="info@tregobbi.it", a="x@y.it", oggetto="O",
                              allegati_file=[("b.pdf", PDF, "caricato")], apri=s)
        W.annulla_bozza(b["id"], "Q", apri=s)
        conn = get_email_conn()
        conn.execute("UPDATE email_bozze SET creata_at = '2020-01-01 00:00:00'")
        conn.commit()
        conn.close()
        self.assertEqual(A.ripulisci()["file_tolti"], 1)
        self.assertFalse(A.elenco(b["id"])[0]["file_presente"])                   # il nome resta, il file no
        self.assertEqual(A.per_invio(aperta["id"])[0][0], "b.pdf")                # una bozza aperta non si tocca

    def test_nomi_ripuliti_e_doppioni(self):
        p = A.prepara([("../../etc/passwd.pdf", PDF, "caricato"), ("C:\\cartella\\x.pdf", PDF, "caricato"),
                       ("x.pdf", PDF, "caricato")])
        self.assertEqual([a["nome"] for a in p], ["passwd.pdf", "x.pdf", "x (2).pdf"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
