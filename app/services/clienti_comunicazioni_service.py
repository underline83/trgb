# @version: v1.0 (2026-12-11) — registro delle comunicazioni col cliente: allineamento dalle fonti, recapiti collegati, tre letture
# Modulo: clienti — [core]
# -*- coding: utf-8 -*-
"""
clienti_comunicazioni_service.py — lo storico di tutto quello che c'è stato fra il locale e
un cliente, in ordine di data (mig 266). Doc: docs/modulo_clienti_crm.md § Comunicazioni.

Le cinque decisioni di Marco (8-10/12/2026, Q #496):
  1. ABBINAMENTO — email, telefono e telefono 2 della scheda PIÙ i «recapiti collegati»
     (clienti_recapiti), messi a mano. TRGB non collega e non crea schede da solo. Chi non ha
     scheda resta «senza scheda»: il suo storico si legge per indirizzo o numero.
  2. COSA ENTRA — tutto, anche l'automatico, con quattro tag a valori fissi:
       canale     mail | whatsapp | pec | thefork | trgb
       verso      da_lui | da_noi          (vuoto per un fatto interno: cambio di stato…)
       natura     a_mano | automatica
       argomento  prenotazione | preventivo | recensione | newsletter | altro
     L'argomento e la frase di una mail o di una chat li può riscrivere chi legge
     (argomento_da / frase_da ≠ 'auto'): l'allineamento non li tocca più.
  3. UN REGISTRO — clienti_comunicazioni: una riga per comunicazione. Le fonti (posta,
     WhatsApp, prenotazioni, preventivi, recensioni) restano l'originale: il registro si
     ALLINEA a loro (allinea) e si rifà da capo (ricostruisci). Non si scrive dai punti in cui
     le fonti cambiano: così nessun modulo deve sapere che il registro esiste. Una riga non si
     cancella quando la fonte sparisce (i messaggi WhatsApp durano wa_conservazione_giorni):
     resta con fonte_sparita = 1.
  4. DOVE SI VEDE — linguetta «Comunicazioni» della scheda cliente (ComunicazioniCliente.jsx).
  5. TRE LETTURE — per scheda, per recapito, su tutti i clienti (router clienti_comunicazioni).

Da dove nasce una riga (chiave unica):
  mail:<message-id>            una mail di una casella o del gestionale, una volta sola anche
                               se sta in più caselle o cartelle; anche l'invio di un preventivo
  wa:<numero>:<giorno>         i messaggi WhatsApp di un numero in un giorno (una riga)
  pren:<id>:creata             la prenotazione quando nasce (non i walk-in)
  pren:<id>:mod:<impronta>     giorno, ora o coperti cambiati rispetto all'ultima volta vista
  pren:<id>:esito              venuto / cancellata / no-show / rifiutata (segue lo stato)
  pren:<id>:riconferma, pren:<id>:promemoria, prenmail:<id>
  prev:st:<id>                 cambio di stato di un preventivo
  rec:<uuid>, rec:<uuid>:risposta

«Aspetta noi / aspetta lui» NON si salva: cambia da solo, quindi si chiede alla lettura a chi
lo sa (gli stati degli scambi di Posta, lo stato delle chat WhatsApp).

Solo sqlite3 e servizi del proprio modulo o di platform (posta = M.D), importati al bisogno.
"""

from __future__ import annotations

import logging
import re
import sqlite3
import threading
import time
from datetime import date, datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional, Tuple

from app.models.clienti_db import crea_tabelle_comunicazioni, get_clienti_conn
from app.utils.locale_data import locale_timezone
from app.utils.whatsapp import normalize_phone

logger = logging.getLogger("trgb.clienti.comunicazioni")

CANALI = ("mail", "whatsapp", "pec", "thefork", "trgb")
VERSI = ("da_lui", "da_noi")
NATURE = ("a_mano", "automatica")
ARGOMENTI = ("prenotazione", "preventivo", "recensione", "newsletter", "altro")
TAG = {"canale": CANALI, "verso": VERSI, "natura": NATURE, "argomento": ARGOMENTI}
ASPETTA = ("noi", "lui")

# Ripieghi se clienti_impostazioni non ha ancora le chiavi (DEFAULT_FALLBACK: i valori veri
# stanno in clienti_impostazioni, mig 266).
_RIPIEGO = {"com_allinea_minuti": 10, "com_righe_lettura": 40, "com_frase_caratteri": 110}
# Tempi tecnici dell'allineamento (non regole del locale)
_FRESCO_SECONDI = 30          # una lettura riallinea solo se l'ultimo giro è più vecchio di così
_FINESTRA_GIORNI = 3          # prenotazioni riguardate a ogni giro: da tre giorni fa in avanti
_ORA_COMPLETO = 4             # il giro completo delle prenotazioni: una volta al giorno, di notte

_RE_EMAIL = re.compile(r"[A-Za-z0-9._%+\-']+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_RE_PREFISSO = re.compile(r"^\s*((re|r|fwd|fw|i|rif|aw|tr)\s*:\s*)+", re.IGNORECASE)
_TIPI_WA = {"image": "foto", "document": "documento", "audio": "audio", "video": "video",
            "sticker": "adesivo", "location": "posizione", "contacts": "contatto"}
_WA_MINORI = ("reaction", "revoke", "edit", "unsupported", "system", "errors")

_lock = threading.Lock()
_avviato = {"ok": False}


class ErroreComunicazioni(ValueError):
    pass


# ─────────────────────────── piccoli attrezzi ───────────────────────────

def adesso() -> str:
    return datetime.now(locale_timezone()).strftime("%Y-%m-%d %H:%M:%S")


def oggi() -> str:
    return datetime.now(locale_timezone()).strftime("%Y-%m-%d")


def _emails(testo: Optional[str]) -> List[str]:
    visti, out = set(), []
    for m in _RE_EMAIL.findall(testo or ""):
        e = m.strip("'").lower()
        if e not in visti:
            visti.add(e)
            out.append(e)
    return out


def _email(testo: Optional[str]) -> Optional[str]:
    e = _emails(testo)
    return e[0] if e else None


def _tel(testo: Optional[str]) -> Optional[str]:
    try:
        return normalize_phone(testo) if testo else None
    except Exception:  # noqa: BLE001
        return None


def recapito_pulito(tipo: str, valore: Optional[str]) -> Optional[str]:
    """Il recapito come sta nel registro: email minuscola, telefono con sole cifre e prefisso."""
    if tipo == "email":
        return _email(valore)
    if tipo == "telefono":
        return _tel(valore)
    return None


def _imp(conn, chiave: str) -> int:
    try:
        r = conn.execute("SELECT valore FROM clienti_impostazioni WHERE chiave = ?", (chiave,)).fetchone()
        return max(1, int(r[0])) if r else _RIPIEGO[chiave]
    except (sqlite3.Error, ValueError, TypeError):
        return _RIPIEGO[chiave]


def _nota(conn, chiave: str) -> Optional[str]:
    try:
        r = conn.execute("SELECT valore FROM clienti_impostazioni WHERE chiave = ?", (chiave,)).fetchone()
        return r[0] if r else None
    except sqlite3.Error:
        return None


def _annota(conn, chiave: str, valore: Any, descrizione: str) -> None:
    conn.execute(
        """INSERT INTO clienti_impostazioni (chiave, valore, descrizione) VALUES (?, ?, ?)
           ON CONFLICT(chiave) DO UPDATE SET valore = excluded.valore""",
        (chiave, str(valore), descrizione))


def _gm(giorno: Optional[str]) -> str:
    """2026-12-14 → 14/12"""
    try:
        return f"{int(giorno[8:10])}/{int(giorno[5:7])}"
    except (TypeError, ValueError, IndexError):
        return giorno or "?"


def _persone(n: Any) -> str:
    try:
        n = int(n)
    except (TypeError, ValueError):
        return ""
    return "1 persona" if n == 1 else f"{n} persone"


def _taglia(testo: Optional[str], massimo: int) -> Optional[str]:
    t = " ".join((testo or "").split())
    if not t:
        return None
    return t if len(t) <= massimo else t[: massimo - 1].rstrip() + "…"


def _oggetto(oggetto: Optional[str], testo: Optional[str]) -> Optional[str]:
    """La frase corta di una mail: l'oggetto (senza «Re:») e l'inizio di quello che dice di nuovo,
    così le mail di uno stesso scambio non hanno tutte la stessa riga."""
    o = _RE_PREFISSO.sub("", oggetto or "").strip()
    inizio = " ".join((testo or "").split())
    if o and inizio and not inizio.lower().startswith(o.lower()):
        return f"{o} — {inizio}"
    return o or inizio or None


def _da_utc(ts: Optional[str]) -> Optional[str]:
    """2026-12-10T21:37:49.814Z → ora del locale."""
    if not ts:
        return None
    try:
        d = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        if d.tzinfo is None:
            return d.strftime("%Y-%m-%d %H:%M:%S")
        return d.astimezone(locale_timezone()).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return str(ts)[:19].replace("T", " ")


def _tabella(conn, nome: str) -> bool:
    return bool(conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (nome,)).fetchone())


# ─────────────────────────── la posta (M.D), al bisogno ───────────────────────────

def _posta():
    """(connessione alla posta, servizio delle caselle) oppure (None, None) se la posta non c'è."""
    try:
        from app.models.email_db import get_email_conn, init_email_db
        from app.services import email_caselle_service as caselle
        init_email_db()
        return get_email_conn(), caselle
    except Exception as e:  # noqa: BLE001 — senza posta il registro tiene il resto
        logger.debug("posta non disponibile: %s", e)
        return None, None


def _ripara(testo: Optional[str]) -> str:
    try:
        from app.services import email_in_service as base
        return base.ripara_codifica(testo or "")
    except Exception:  # noqa: BLE001
        return testo or ""


def _nuovo(testo: Optional[str]) -> str:
    """La parte nuova di una mail (senza le citazioni di quelle prima), come la mostra Posta."""
    t = _ripara(testo)
    try:
        from app.services import email_in_service as base
        return base.parte_nuova(t)[:300]
    except Exception:  # noqa: BLE001
        return t[:300]


# ─────────────────────────── recapiti ───────────────────────────

_indice_cache: Dict[str, Any] = {"t": 0.0, "v": None}


def _indice(conn, fresco: bool = False) -> Dict[str, List[int]]:
    """recapito → schede che ce l'hanno (anagrafica + collegati). Tenuto in memoria 30 secondi."""
    ora = time.time()
    if not fresco and _indice_cache["v"] is not None and ora - _indice_cache["t"] < 30:
        return _indice_cache["v"]
    out: Dict[str, List[int]] = {}

    def metti(v: Optional[str], cid: int):
        if v:
            ids = out.setdefault(v, [])
            if cid not in ids:
                ids.append(cid)

    for r in conn.execute("SELECT id, email, telefono, telefono2 FROM clienti WHERE COALESCE(attivo,1) = 1"):
        metti(_email(r["email"]), r["id"])
        metti(_tel(r["telefono"]), r["id"])
        metti(_tel(r["telefono2"]), r["id"])
    for r in conn.execute("SELECT cliente_id, valore FROM clienti_recapiti"):
        metti(r["valore"], r["cliente_id"])
    _indice_cache.update(t=ora, v=out)
    return out


def recapiti_di(conn, cliente_id: int) -> List[Dict[str, Any]]:
    """I recapiti di una scheda: quelli dell'anagrafica e quelli collegati a mano."""
    c = conn.execute("SELECT email, telefono, telefono2 FROM clienti WHERE id = ?", (cliente_id,)).fetchone()
    if not c:
        return []
    ind = _indice(conn)
    out, visti = [], set()

    def voce(tipo, valore, origine, **altro):
        v = recapito_pulito(tipo, valore)
        if not v or v in visti:
            return
        visti.add(v)
        altre = [x for x in ind.get(v, []) if x != cliente_id]
        out.append({"tipo": tipo, "valore": v, "origine": origine,
                    **({"condiviso_con": altre} if altre else {}), **altro})

    voce("email", c["email"], "scheda")
    voce("telefono", c["telefono"], "scheda")
    voce("telefono", c["telefono2"], "scheda")
    for r in conn.execute("SELECT id, tipo, valore, nota, creato_da, creato_at FROM clienti_recapiti "
                          "WHERE cliente_id = ? ORDER BY id", (cliente_id,)):
        voce(r["tipo"], r["valore"], "collegato", id=r["id"], nota=r["nota"], da=r["creato_da"],
             il=(r["creato_at"] or "")[:10])
    return out


def collega_recapito(cliente_id: int, tipo: str, valore: str, da: str, nota: Optional[str] = None) -> Dict[str, Any]:
    """Collega a mano un'altra email o un altro numero alla scheda (decisione 1)."""
    if tipo not in ("email", "telefono"):
        raise ErroreComunicazioni("tipo: email o telefono")
    v = recapito_pulito(tipo, valore)
    if not v:
        raise ErroreComunicazioni("email non valida" if tipo == "email" else "numero di telefono non valido")
    conn = get_clienti_conn()
    try:
        crea_tabelle_comunicazioni(conn)
        if not conn.execute("SELECT 1 FROM clienti WHERE id = ?", (cliente_id,)).fetchone():
            raise ErroreComunicazioni("(404) cliente non trovato")
        if any(r["valore"] == v for r in recapiti_di(conn, cliente_id)):
            raise ErroreComunicazioni("questo recapito è già della scheda")
        conn.execute("INSERT INTO clienti_recapiti (cliente_id, tipo, valore, nota, creato_da) VALUES (?,?,?,?,?)",
                     (cliente_id, tipo, v, (nota or "").strip() or None, da))
        conn.commit()
        _indice_cache["v"] = None
        return {"recapiti": recapiti_di(conn, cliente_id)}
    finally:
        conn.close()


def scollega_recapito(cliente_id: int, recapito_id: int) -> Dict[str, Any]:
    conn = get_clienti_conn()
    try:
        n = conn.execute("DELETE FROM clienti_recapiti WHERE id = ? AND cliente_id = ?",
                         (recapito_id, cliente_id)).rowcount
        conn.commit()
        if not n:
            raise ErroreComunicazioni("(404) recapito non trovato")
        _indice_cache["v"] = None
        return {"recapiti": recapiti_di(conn, cliente_id)}
    finally:
        conn.close()


# ─────────────────────────── allineamento alle fonti ───────────────────────────

# La stessa mail può arrivare da più fonti (la copia in una casella, la casella del gestionale,
# l'invio di un preventivo): vale la fonte che ne sa di più, le altre aggiungono solo casella e recapiti.
_PESO_FONTE = {"posta": 1, "posta_trgb": 2, "preventivo_invio": 3}

_CAMPI = ("quando", "cliente_id", "recapito", "canale", "verso", "natura", "argomento", "frase", "fonte",
          "fonte_id", "rif", "presso", "prenotazione_id", "preventivo_id", "n", "impronta")


class _Giro:
    """Un giro di allineamento: scrive le righe e conta cosa è cambiato."""

    def __init__(self, conn):
        self.conn = conn
        self.fmax = _imp(conn, "com_frase_caratteri")
        self.nuove = 0
        self.cambiate = 0

    def metti(self, chiave: str, chi: Optional[Iterable[Tuple[str, str]]] = None,
              casella: Optional[str] = None, **v) -> int:
        if "frase" in v:
            v["frase"] = _taglia(v["frase"], self.fmax)
        r = self.conn.execute("SELECT * FROM clienti_comunicazioni WHERE chiave = ?", (chiave,)).fetchone()
        if r is None:
            campi = [k for k in _CAMPI if k in v]
            cols = ["chiave"] + campi + (["caselle"] if casella else [])
            vals = [chiave] + [v[k] for k in campi] + ([f",{casella},"] if casella else [])
            cid = self.conn.execute(
                f"INSERT INTO clienti_comunicazioni ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                vals).lastrowid
            self.nuove += 1
        else:
            cid, cambi = r["id"], {}
            debole = _PESO_FONTE.get(v.get("fonte"), 9) < _PESO_FONTE.get(r["fonte"], 9)
            if casella and r["fonte"] == v.get("fonte") and r["fonte_id"] != v.get("fonte_id"):
                debole = True                     # un'altra copia della stessa mail (cartella, casella): vale la prima
            for k in _CAMPI:
                if k not in v or debole:
                    continue
                if (k == "argomento" and r["argomento_da"] != "auto") or (k == "frase" and r["frase_da"] != "auto"):
                    continue                      # riscritti da chi ha letto: non si toccano
                if r[k] != v[k]:
                    cambi[k] = v[k]
            if casella and f",{casella}," not in (r["caselle"] or ""):
                cambi["caselle"] = (r["caselle"] or ",") + casella + ","
            if r["fonte_sparita"]:
                cambi["fonte_sparita"] = 0
            if cambi:
                self.conn.execute(
                    f"UPDATE clienti_comunicazioni SET {', '.join(k + ' = ?' for k in cambi)}, aggiornata_at = ? "
                    "WHERE id = ?", (*cambi.values(), adesso(), cid))
                self.cambiate += 1
        for tipo, valore in (chi or ()):
            if valore:
                self.conn.execute("INSERT OR IGNORE INTO clienti_comunicazioni_chi (com_id, tipo, valore) "
                                  "VALUES (?,?,?)", (cid, tipo, valore))
        return cid

    def togli(self, chiave: str) -> None:
        self.conn.execute("DELETE FROM clienti_comunicazioni WHERE chiave = ? AND argomento_da = 'auto' "
                          "AND frase_da = 'auto'", (chiave,))


def _allinea_posta(g: _Giro, ec, caselle, completo: bool) -> None:
    cfg = caselle.config()
    nostri = set(caselle.indirizzi_nostri(cfg))
    per_id = {c["id"]: c for c in cfg["caselle"]}
    cur = 0 if completo else int(_nota(g.conn, "com_cursore_posta") or 0)
    righe = ec.execute(
        """SELECT id, casella, ruolo, message_id, mittente, a, cc, oggetto, data, ricevuta_at, massiva,
                  pec_tipo, substr(testo, 1, 4000) AS inizio
           FROM email_posta WHERE id > ? AND ruolo != 'spam' AND spam_marcato = 0 ORDER BY id""", (cur,)).fetchall()
    if not righe:
        return
    noti = _indice(g.conn)
    for r in righe:
        mid = r["message_id"]
        if not mid:
            continue
        mitt = _email(r["mittente"])
        nostra = r["ruolo"] == "inviata" or (mitt in nostri)
        chi = [x for x in _emails(r["a"]) + _emails(r["cc"]) if x not in nostri] if nostra else ([mitt] if mitt else [])
        chi = list(dict.fromkeys(chi))
        if not chi:
            continue                              # posta fra le nostre caselle: non riguarda un cliente
        c = per_id.get(r["casella"]) or {}
        automatica = bool(r["massiva"]) or r["pec_tipo"] in ("ricevuta", "anomalia")
        if automatica and not nostra and mitt in noti:
            automatica = False                    # arriva da un recapito di una scheda: è una mail vera
        g.metti("mail:" + mid, chi=[("email", x) for x in chi], casella=r["casella"],
                quando=r["data"] or r["ricevuta_at"] or adesso(), recapito=chi[0],
                canale="pec" if c.get("pec") else "mail", verso="da_noi" if nostra else "da_lui",
                natura="automatica" if automatica else "a_mano", argomento="altro",
                frase=_oggetto(_ripara(r["oggetto"]), None if automatica else _nuovo(r["inizio"])),
                fonte="posta", fonte_id=str(r["id"]), rif=mid, presso=c.get("indirizzo"))
    _annota(g.conn, "com_cursore_posta", righe[-1]["id"], "Tecnico: comunicazioni, ultima mail delle caselle già nel registro")


def _allinea_posta_trgb(g: _Giro, ec, caselle) -> None:
    """La casella del gestionale (email_in): poche mail, già abbinate a cliente e preventivo."""
    nostri = set(caselle.indirizzi_nostri())
    for r in ec.execute("SELECT id, message_id, mittente, a, oggetto, data, ricevuta_at, preventivo_id, cliente_id, "
                        "substr(testo, 1, 4000) AS inizio FROM email_in"):
        mitt = _email(r["mittente"])
        if not r["message_id"] or not mitt or mitt in nostri:
            continue
        presso = next((x for x in _emails(r["a"]) if x in nostri), None)
        g.metti("mail:" + r["message_id"], chi=[("email", mitt)],
                quando=r["data"] or r["ricevuta_at"] or adesso(), cliente_id=r["cliente_id"], recapito=mitt,
                canale="mail", verso="da_lui", natura="a_mano",
                argomento="preventivo" if r["preventivo_id"] else "altro",
                frase=_oggetto(_ripara(r["oggetto"]), _nuovo(r["inizio"])),
                fonte="posta_trgb", fonte_id=str(r["id"]), rif=r["message_id"], presso=presso,
                preventivo_id=r["preventivo_id"])


def _allinea_preventivi(g: _Giro, nostri: set) -> None:
    conn = g.conn
    if _tabella(conn, "clienti_preventivi_invii"):
        for r in conn.execute(
                """SELECT i.id, i.preventivo_id, i.canale, i.destinatario, i.oggetto, i.message_id, i.created_at,
                          i.cc, p.cliente_id, p.numero
                   FROM clienti_preventivi_invii i JOIN clienti_preventivi p ON p.id = i.preventivo_id
                   WHERE i.esito = 'ok'"""):
            via_wa = (r["canale"] or "").lower().startswith("w")
            if via_wa:
                chi = [("telefono", _tel(r["destinatario"]))]
            else:
                chi = [("email", x) for x in _emails(r["destinatario"]) + _emails(r["cc"]) if x not in nostri]
            chi = [c for c in chi if c[1]]
            chiave = "mail:" + r["message_id"] if r["message_id"] else f"prev:inv:{r['id']}"
            g.metti(chiave, chi=chi, quando=r["created_at"], cliente_id=r["cliente_id"],
                    recapito=chi[0][1] if chi else None, canale="whatsapp" if via_wa else "mail",
                    verso="da_noi", natura="a_mano", argomento="preventivo",
                    frase=_oggetto(r["oggetto"], None) or f"Preventivo {r['numero']} mandato",
                    fonte="preventivo_invio", fonte_id=str(r["preventivo_id"]), rif=r["message_id"],
                    preventivo_id=r["preventivo_id"])
    if _tabella(conn, "clienti_preventivi_storico"):
        for r in conn.execute(
                """SELECT s.id, s.preventivo_id, s.testo, s.created_at, p.cliente_id, p.numero
                   FROM clienti_preventivi_storico s JOIN clienti_preventivi p ON p.id = s.preventivo_id
                   WHERE s.tipo = 'stato' AND p.cliente_id IS NOT NULL"""):
            g.metti(f"prev:st:{r['id']}", quando=r["created_at"], cliente_id=r["cliente_id"], canale="trgb",
                    verso=None, natura="a_mano", argomento="preventivo",
                    frase=f"Preventivo {r['numero']}: {r['testo'] or 'cambio di stato'}",
                    fonte="preventivo", fonte_id=str(r["preventivo_id"]), preventivo_id=r["preventivo_id"])


def _allinea_whatsapp(g: _Giro, completo: bool) -> None:
    conn = g.conn
    if not _tabella(conn, "clienti_wa_messaggi"):
        return
    cur = 0 if completo else int(_nota(conn, "com_cursore_wa") or 0)
    ultimo = conn.execute("SELECT MAX(id) FROM clienti_wa_messaggi").fetchone()[0] or 0
    if ultimo > cur:
        giorni = conn.execute(
            "SELECT DISTINCT numero, date(ts, 'unixepoch', 'localtime') AS g FROM clienti_wa_messaggi WHERE id > ?",
            (cur,)).fetchall()
        segnaposto = ",".join("?" * len(_WA_MINORI))
        for d in giorni:
            msgs = conn.execute(
                "SELECT direzione, tipo, testo, ts FROM clienti_wa_messaggi "
                "WHERE numero = ? AND date(ts, 'unixepoch', 'localtime') = ? ORDER BY ts, id",
                (d["numero"], d["g"])).fetchall()
            if not msgs:
                continue
            veri = [m for m in msgs if (m["tipo"] or "text") not in _WA_MINORI]
            primo = (veri or msgs)[0]
            suo = next((m for m in veri if m["direzione"] == "in"), None) or primo
            if veri:
                frase = (suo["testo"] or "").strip() or f"[{_TIPI_WA.get(suo['tipo'], suo['tipo'] or 'messaggio')}]"
            else:
                frase = "Solo reazioni o correzioni"
            n = len(veri) or len(msgs)
            if n > 1:
                frase = f"{n} messaggi: {frase}"
            g.metti(f"wa:{d['numero']}:{d['g']}", chi=[("telefono", d["numero"])],
                    quando=datetime.fromtimestamp(primo["ts"]).strftime("%Y-%m-%d %H:%M:%S"),
                    recapito=d["numero"], canale="whatsapp",
                    verso="da_lui" if primo["direzione"] == "in" else "da_noi", natura="a_mano",
                    argomento="altro", frase=frase, fonte="whatsapp", fonte_id=d["numero"], rif=d["numero"], n=n)
        _annota(conn, "com_cursore_wa", ultimo, "Tecnico: comunicazioni, ultimo messaggio WhatsApp già nel registro")
    # i messaggi più vecchi della conservazione si cancellano: la riga resta, senza la chat da aprire
    conn.execute(
        """UPDATE clienti_comunicazioni SET fonte_sparita = 1
           WHERE fonte = 'whatsapp' AND fonte_sparita = 0 AND NOT EXISTS (
               SELECT 1 FROM clienti_wa_messaggi m WHERE m.numero = clienti_comunicazioni.fonte_id
               AND date(m.ts, 'unixepoch', 'localtime') = substr(clienti_comunicazioni.quando, 1, 10))""")


def _descrivi(impronta: str) -> str:
    try:
        giorno, ora, pax = impronta.split("|")
    except ValueError:
        return impronta
    return f"{_gm(giorno)}{' alle ' + ora if ora else ''}, {_persone(pax)}".rstrip(", ")


def _allinea_prenotazioni(g: _Giro, completo: bool) -> None:
    conn = g.conn
    if not _tabella(conn, "clienti_prenotazioni"):
        return
    stati: Dict[str, Dict[str, Any]] = {}
    if _tabella(conn, "prenotazioni_stati"):
        stati = {r["codice"]: dict(r) for r in conn.execute("SELECT codice, etichetta, venuto, fuori FROM prenotazioni_stati")}
    cols = {r[1] for r in conn.execute("PRAGMA table_info(clienti_prenotazioni)")}
    campi = ["id", "cliente_id", "data_pasto", "ora_pasto", "stato", "pax", "canale", "data_prenotazione", "created_at"]
    campi += [c for c in ("turno", "fonte", "updated_at", "riconfermata_at", "reminder_at", "preventivo_id") if c in cols]
    where, par = "cliente_id IS NOT NULL", []
    cur = int(_nota(conn, "com_cursore_pren") or 0)
    if not completo:
        where += " AND (data_pasto >= ? OR id > ?)"
        par = [(date.today() - timedelta(days=_FINESTRA_GIORNI)).isoformat(), cur]
    ora_adesso, giorno_oggi = adesso(), oggi()
    massimo = cur
    righe = conn.execute(f"SELECT {', '.join(campi)} FROM clienti_prenotazioni WHERE {where} ORDER BY id", par).fetchall()
    for i, p in enumerate(righe):
        if i and i % 2000 == 0:
            conn.commit()                         # il primo giro è lungo: transazioni corte lo stesso
        p = dict(p)
        pid, giorno = p["id"], p["data_pasto"]
        massimo = max(massimo, pid)
        ora = (p["ora_pasto"] or "")[:5]
        quando_pasto = f"{giorno} {ora or '12:00'}:00"
        impronta = f"{giorno}|{ora}|{p['pax']}"
        st = stati.get(p["stato"]) or {}
        # nata su TheFork (app, portale o il suo modulo di prenotazione sul sito: fonte «widget») o nel gestionale
        canale = "thefork" if p.get("fonte") in ("thefork", "widget") else "trgb"
        base = dict(cliente_id=p["cliente_id"], canale=canale, natura="a_mano", argomento="prenotazione",
                    fonte="prenotazione", fonte_id=str(pid), rif=giorno, prenotazione_id=pid)
        if p.get("preventivo_id"):
            base["preventivo_id"] = p["preventivo_id"]
        if not (p["canale"] or "").lower().startswith("walk"):
            chiave = f"pren:{pid}:creata"
            es = conn.execute("SELECT id, quando, impronta, cliente_id FROM clienti_comunicazioni WHERE chiave = ?",
                              (chiave,)).fetchone()
            if es is None:
                via = f" ({p['canale']})" if p["canale"] else ""
                g.metti(chiave, quando=p["data_prenotazione"] or p["created_at"] or quando_pasto, verso="da_lui",
                        frase=f"Prenota per il {_descrivi(impronta)}{via}", impronta=impronta, **base)
            else:
                if es["cliente_id"] != p["cliente_id"]:      # schede unite: le righe seguono la prenotazione
                    conn.execute("UPDATE clienti_comunicazioni SET cliente_id = ? WHERE prenotazione_id = ?",
                                 (p["cliente_id"], pid))
                if es["impronta"] and es["impronta"] != impronta and not st.get("fuori"):
                    u = p.get("updated_at")
                    g.metti(f"pren:{pid}:mod:{impronta}", verso=None,
                            quando=u if u and u > es["quando"] else ora_adesso,
                            frase=f"Prenotazione cambiata: da {_descrivi(es['impronta'])} a {_descrivi(impronta)}",
                            **base)
                    conn.execute("UPDATE clienti_comunicazioni SET impronta = ? WHERE id = ?", (impronta, es["id"]))
                    # il tocco sulle righe di prima deve aprire la prenotazione nel giorno dov'è adesso
                    conn.execute("UPDATE clienti_comunicazioni SET rif = ? WHERE prenotazione_id = ? "
                                 "AND fonte IN ('prenotazione', 'prenotazione_mail') AND rif != ?", (giorno, pid, giorno))
        chiave = f"pren:{pid}:esito"
        if st.get("venuto"):
            g.metti(chiave, quando=quando_pasto, verso="da_lui",
                    frase=f"Visita: {p.get('turno') or 'tavolo'}, {_persone(p['pax'])}", **base)
        elif st.get("fuori"):
            u = p.get("updated_at")
            gia = conn.execute("SELECT quando FROM clienti_comunicazioni WHERE chiave = ?", (chiave,)).fetchone()
            if u and (p["data_prenotazione"] or "") <= u <= f"{giorno} 23:59:59":
                quando = u                        # il momento in cui è stata tolta, se la fonte lo sa
            elif gia:
                quando = gia["quando"]            # già vista: resta dov'era
            else:
                quando = ora_adesso if giorno > giorno_oggi else quando_pasto
            g.metti(chiave, quando=quando, verso=None,
                    frase=f"{st.get('etichetta') or p['stato']}: prenotazione del {_descrivi(impronta)}", **base)
        else:
            g.togli(chiave)
        if p.get("riconfermata_at"):
            g.metti(f"pren:{pid}:riconferma", quando=p["riconfermata_at"], verso="da_lui",
                    frase=f"Riconferma la prenotazione del {_gm(giorno)}", **base)
        if p.get("reminder_at"):
            g.metti(f"pren:{pid}:promemoria", quando=p["reminder_at"], verso="da_noi",
                    frase=f"Promemoria mandato per il {_gm(giorno)}", **base)
    _annota(conn, "com_cursore_pren", massimo, "Tecnico: comunicazioni, ultima prenotazione già nel registro")
    if _tabella(conn, "prenotazioni_email_log"):
        testi = {"conferma": "Conferma di prenotazione mandata", "annullata": "Avviso di annullamento mandato"}
        for r in conn.execute(
                """SELECT l.id, l.prenotazione_id, l.tipo, l.destinatario, l.inviata_at, p.cliente_id, p.data_pasto
                   FROM prenotazioni_email_log l JOIN clienti_prenotazioni p ON p.id = l.prenotazione_id
                   WHERE l.inviata_at IS NOT NULL AND l.errore IS NULL AND p.cliente_id IS NOT NULL"""):
            dest = _email(r["destinatario"])
            g.metti(f"prenmail:{r['id']}", chi=[("email", dest)] if dest else None, quando=r["inviata_at"],
                    cliente_id=r["cliente_id"], recapito=dest, canale="mail", verso="da_noi", natura="automatica",
                    argomento="prenotazione", frase=testi.get(r["tipo"], f"Mail automatica: {r['tipo']}"),
                    fonte="prenotazione_mail", fonte_id=str(r["prenotazione_id"]), rif=r["data_pasto"],
                    prenotazione_id=r["prenotazione_id"])


def _allinea_recensioni(g: _Giro, completo: bool) -> None:
    conn = g.conn
    if not _tabella(conn, "thefork_recensioni"):
        return
    dal = "" if completo else (_nota(conn, "com_cursore_recensioni") or "")
    inizio = adesso()
    for r in conn.execute(
            """SELECT review_uuid, cliente_id, prenotazione_id, voto, commento, risposta, risposta_at, creata_ts,
                      data_pasto FROM thefork_recensioni
               WHERE valida = 1 AND cliente_id IS NOT NULL AND COALESCE(sincronizzata_at, '9') >= ?""", (dal,)):
        voto = f" {r['voto']:g}/10" if r["voto"] is not None else ""
        commento = f": «{' '.join((r['commento'] or '').split())}»" if (r["commento"] or "").strip() else ""
        comuni = dict(cliente_id=r["cliente_id"], canale="thefork", natura="a_mano", argomento="recensione",
                      fonte="recensione", fonte_id=r["review_uuid"], prenotazione_id=r["prenotazione_id"])
        g.metti(f"rec:{r['review_uuid']}", quando=_da_utc(r["creata_ts"]) or f"{r['data_pasto']} 23:00:00",
                verso="da_lui", frase=f"Recensione TheFork{voto}{commento}", **comuni)
        if (r["risposta"] or "").strip() and r["risposta_at"]:
            g.metti(f"rec:{r['review_uuid']}:risposta", quando=r["risposta_at"], verso="da_noi",
                    frase=f"Risposta alla recensione: «{' '.join(r['risposta'].split())}»", **comuni)
    _annota(conn, "com_cursore_recensioni", inizio, "Tecnico: comunicazioni, recensioni già nel registro fino a")


def allinea(completo: bool = False, forza: bool = True) -> Dict[str, Any]:
    """Porta nel registro quello che le fonti hanno di nuovo. completo=True riguarda tutto da capo
    (non cancella niente: argomenti e frasi riscritti a mano restano). forza=False salta il giro se
    l'ultimo è appena passato (lo usano le letture). Un pezzo che fallisce non ferma gli altri."""
    if not _lock.acquire(blocking=forza):
        return {"saltato": "un altro giro è in corso"}
    try:
        conn = get_clienti_conn()
        try:
            crea_tabelle_comunicazioni(conn)
            if not forza:
                ultimo = _nota(conn, "com_ultimo_allineamento")
                try:
                    if ultimo and (datetime.strptime(adesso(), "%Y-%m-%d %H:%M:%S")
                                   - datetime.strptime(ultimo, "%Y-%m-%d %H:%M:%S")).total_seconds() < _FRESCO_SECONDI:
                        return {"saltato": "appena fatto"}
                except ValueError:
                    pass
            t0 = time.time()
            g = _Giro(conn)
            errori: List[str] = []
            ec, caselle = _posta()
            nostri: set = set()

            def passo(nome, fn):
                try:
                    fn()
                    conn.commit()                 # transazioni corte: un passo alla volta
                except Exception as e:  # noqa: BLE001
                    conn.rollback()
                    errori.append(f"{nome}: {e}")
                    logger.exception("comunicazioni: allineamento %s", nome)

            try:
                if ec is not None:
                    try:
                        nostri = set(caselle.indirizzi_nostri())
                    except Exception:  # noqa: BLE001
                        nostri = set()
                    passo("posta", lambda: _allinea_posta(g, ec, caselle, completo))
                    passo("posta del gestionale", lambda: _allinea_posta_trgb(g, ec, caselle))
            finally:
                if ec is not None:
                    ec.close()
            passo("preventivi", lambda: _allinea_preventivi(g, nostri))
            passo("whatsapp", lambda: _allinea_whatsapp(g, completo))
            passo("prenotazioni", lambda: _allinea_prenotazioni(g, completo))
            passo("recensioni", lambda: _allinea_recensioni(g, completo))
            ora = adesso()
            _annota(conn, "com_ultimo_allineamento", ora, "Tecnico: comunicazioni, ultimo allineamento del registro")
            if completo:
                _annota(conn, "com_ultimo_completo", ora, "Tecnico: comunicazioni, ultimo allineamento completo del registro")
            conn.commit()
            return {"nuove": g.nuove, "cambiate": g.cambiate, "completo": completo,
                    "secondi": round(time.time() - t0, 2), **({"errori": errori} if errori else {})}
        finally:
            conn.close()
    finally:
        _lock.release()


def ricostruisci() -> Dict[str, Any]:
    """Rifà il registro dalle fonti. Le righe restano (anche quelle la cui fonte non c'è più) e
    restano gli argomenti e le frasi riscritti a mano: si aggiunge e si corregge, non si svuota."""
    return allinea(completo=True) | {"stato": stato()}


def stato() -> Dict[str, Any]:
    conn = get_clienti_conn()
    try:
        crea_tabelle_comunicazioni(conn)
        per_canale = {r[0]: r[1] for r in conn.execute("SELECT canale, COUNT(*) FROM clienti_comunicazioni GROUP BY 1")}
        return {"righe": sum(per_canale.values()), "per_canale": per_canale,
                "recapiti_collegati": conn.execute("SELECT COUNT(*) FROM clienti_recapiti").fetchone()[0],
                "ultimo_allineamento": _nota(conn, "com_ultimo_allineamento"),
                "ultimo_completo": _nota(conn, "com_ultimo_completo"),
                "allinea_minuti": _imp(conn, "com_allinea_minuti"), "tag": {k: list(v) for k, v in TAG.items()}}
    finally:
        conn.close()


# ─────────────────────────── letture ───────────────────────────

def vista_tutto() -> Dict[str, Any]:
    """Chi vede ogni cosa (test, strumenti interni). Il router costruisce la vista dall'utente."""
    return {"caselle": None, "posta_trgb": True, "whatsapp": True}


def _vista_sql(vista: Dict[str, Any]) -> Tuple[str, list]:
    """Le righe che chi legge può vedere: la posta segue le caselle che può aprire (la PEC ha la
    sua casella), la casella del gestionale segue Clienti › Posta, WhatsApp la sua pagina."""
    cond, par = [], []
    if not vista.get("whatsapp"):
        cond.append("c.fonte != 'whatsapp'")
    caselle = vista.get("caselle")
    if caselle is not None:
        if caselle:
            cond.append("(c.fonte != 'posta' OR " + " OR ".join("c.caselle LIKE ?" for _ in caselle) + ")")
            par += [f"%,{x},%" for x in sorted(caselle)]
        else:
            cond.append("c.fonte != 'posta'")
    if not vista.get("posta_trgb"):
        cond.append("c.fonte != 'posta_trgb'")
    return "".join(f" AND {c}" for c in cond), par


def _lista(valore: Optional[str], ammessi: Iterable[str], nome: str) -> List[str]:
    out = [x.strip() for x in (valore or "").split(",") if x.strip()]
    for x in out:
        if x not in ammessi:
            raise ErroreComunicazioni(f"{nome}: «{x}» non esiste ({', '.join(ammessi)})")
    return out


def _filtri_sql(f: Dict[str, Any]) -> Tuple[str, list]:
    cond, par = [], []
    for nome, ammessi in TAG.items():
        scelti = _lista(f.get(nome), ammessi, nome)
        if scelti:
            cond.append(f"c.{nome} IN ({','.join('?' * len(scelti))})")
            par += scelti
    for nome, op, coda in (("dal", ">=", ""), ("al", "<=", " 23:59:59")):
        v = (f.get(nome) or "").strip()
        if v:
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", v):
                raise ErroreComunicazioni(f"{nome}: data AAAA-MM-GG")
            cond.append(f"c.quando {op} ?")
            par.append(v + coda)
    q = (f.get("q") or "").strip()
    if q:
        cond.append("c.frase LIKE ?")
        par.append(f"%{q}%")
    return "".join(f" AND {c}" for c in cond), par


class _Aperti:
    """Chi aspetta chi, chiesto a chi lo sa: gli stati degli scambi di Posta (stessa regola della
    pagina Posta) e lo stato delle chat WhatsApp. Si costruisce una volta per lettura."""

    def __init__(self, conn, vista: Dict[str, Any]):
        self.conn = conn
        self.posta: Dict[str, Dict[str, Any]] = {}       # message-id → stato dello scambio, come in Posta
        self.etichette: Dict[str, str] = {}
        self._wa: Dict[str, Optional[str]] = {}
        self._wa_attrezzi = None
        self._sigle: Dict[str, str] = {}
        self._quadro = None
        self._sigla_di = None
        self.vede_wa = bool(vista.get("whatsapp"))
        caselle_viste = vista.get("caselle")
        if caselle_viste is None or caselle_viste or vista.get("posta_trgb"):
            try:
                from app.services import email_caselle_service as caselle
                from app.services import email_stati_service as stati_srv
                self.etichette = dict(stati_srv.ETICHETTE)
                ec, _ = _posta()
                if ec is not None:
                    try:                          # la sigla dello scambio anche per le mail mandate da noi
                        self._quadro = stati_srv.Quadro(ec, set(caselle.indirizzi_nostri()))
                        self._sigla_di = stati_srv.sigla
                    finally:
                        ec.close()
                el = caselle.elenco(anche_massive=False, limite=10 ** 6, solo=caselle_viste,
                                    vede_trgb=bool(vista.get("posta_trgb")))
                for m in el.get("mail") or []:    # una mail ha più copie (cartelle, caselle): si ritrova dal message-id
                    da_trgb = m.get("fonte") == "trgb"
                    mid = ((self._quadro.mid_trgb if da_trgb else self._quadro.mid_casella).get(m.get("id"))
                           if self._quadro else None)
                    st = m.get("stato") or {}
                    if mid and mid not in self.posta:
                        self.posta[mid] = {"valore": st.get("valore"), "scambio": m.get("scambio"),
                                           "risposto": bool(m.get("risposto")),
                                           "pagina": f"/clienti/posta?{'id' if da_trgb else 'pid'}={m.get('id')}"}
            except Exception as e:  # noqa: BLE001 — senza posta le righe restano, senza «aspetta»
                logger.debug("stati della posta non disponibili: %s", e)

    def scambio(self, message_id: Optional[str]) -> Optional[str]:
        if not message_id or self._quadro is None:
            return None
        if message_id not in self._sigle:
            self._sigle[message_id] = self._sigla_di(self._quadro.radice(message_id))
        return self._sigle[message_id]

    def di_mail(self, message_id: Optional[str]) -> Dict[str, Any]:
        st = self.posta.get(message_id or "")
        if not st:
            return {}
        v = st["valore"]
        out = {"scambio": st["scambio"], "stato_posta": self.etichette.get(v, v), "pagina": st["pagina"]}
        if v in ("da_guardare", "tocca_a_me") and not st["risposto"]:
            out["aspetta"] = "noi"            # come «da rispondere» della pagina Posta
        elif v == "aspetto_loro":
            out["aspetta"] = "lui"
        return {k: x for k, x in out.items() if x}

    def di_numero(self, numero: Optional[str]) -> Optional[str]:
        if not numero or not self.vede_wa:
            return None
        if numero not in self._wa:
            try:
                from app.services import clienti_whatsapp_service as wa
                if self._wa_attrezzi is None:
                    self._wa_attrezzi = (wa.regola_chiusura(self.conn), wa._gestite(self.conn), int(time.time()))
                st = wa._stato_numero(self.conn, numero, *self._wa_attrezzi)
                stato_chat = (st or {}).get("stato")
                self._wa[numero] = ("noi" if stato_chat == "da_rispondere"
                                    else "lui" if stato_chat in ("risposto", "scritto_solo_io") else None)
            except Exception as e:  # noqa: BLE001
                logger.debug("stato della chat non disponibile: %s", e)
                self._wa[numero] = None
        return self._wa[numero]


def _apri(r) -> Optional[Dict[str, str]]:
    """Dove porta il tocco sulla riga: la mail, la chat, la prenotazione, il preventivo."""
    f = r["fonte"]
    if r["fonte_sparita"]:
        return None
    if f == "posta":
        return {"cosa": "mail", "pagina": f"/clienti/posta?pid={r['fonte_id']}"}
    if f == "posta_trgb":
        return {"cosa": "mail", "pagina": f"/clienti/posta?id={r['fonte_id']}"}
    if f == "whatsapp":
        return {"cosa": "chat", "pagina": f"/clienti/whatsapp?n=%2B{r['fonte_id']}"}
    if f in ("prenotazione", "prenotazione_mail") and r["prenotazione_id"]:
        return {"cosa": "prenotazione", "pagina": f"/prenotazioni/planning/{r['rif']}?apri={r['prenotazione_id']}"}
    if f in ("preventivo", "preventivo_invio") and r["preventivo_id"]:
        return {"cosa": "preventivo", "pagina": f"/clienti/preventivi/{r['preventivo_id']}"}
    if f == "recensione":
        return {"cosa": "recensione", "pagina": "/prenotazioni/recensioni"}
    return None


def _righe_out(righe, aperti: _Aperti) -> List[Dict[str, Any]]:
    """Le righe come le legge la pagina e come le legge l'AI: tag a codice fisso, il collegamento,
    dove si apre. «aspetta» sta solo sulla riga più recente di ogni scambio o chat."""
    out, visti, stato_di, prima = [], set(), {}, {}
    for r in righe:
        d: Dict[str, Any] = {"id": r["id"], "quando": (r["quando"] or "")[:16], "canale": r["canale"],
                             "verso": r["verso"], "natura": r["natura"], "argomento": r["argomento"],
                             "frase": r["frase"]}
        if r["argomento_da"] != "auto":
            d["argomento_da"] = r["argomento_da"]
        if r["frase_da"] != "auto":
            d["frase_da"] = r["frase_da"]
        if r["presso"]:
            d["presso"] = r["presso"]
        if r["recapito"]:
            d["recapito"] = r["recapito"]
        if (r["n"] or 1) > 1:
            d["messaggi"] = r["n"]
        coll = {k: r[k] for k in ("prenotazione_id", "preventivo_id") if r[k]}
        aspetta, porta_stato, st = None, False, {}
        if r["fonte"] in ("posta", "posta_trgb", "preventivo_invio") and r["canale"] != "whatsapp":
            st = aperti.di_mail(r["rif"]) if r["fonte"] != "preventivo_invio" else {}
            sigla = st.get("scambio") or aperti.scambio(r["rif"])
            if sigla:
                coll["scambio"] = sigla
            if st.get("stato_posta"):
                d["stato_posta"] = st["stato_posta"]
            chiave = ("scambio", sigla or r["id"])
            aspetta, porta_stato = st.get("aspetta"), bool(st)
        elif r["fonte"] == "whatsapp":
            coll["chat"] = r["fonte_id"]
            chiave = ("chat", r["fonte_id"])
            aspetta, porta_stato = (None if r["fonte_sparita"] else aperti.di_numero(r["fonte_id"])), True
        else:
            chiave, porta_stato = None, False
        if chiave and r["natura"] == "a_mano":
            prima.setdefault(chiave, d)           # la riga più recente dello scambio o della chat
            if chiave not in visti and porta_stato:
                visti.add(chiave)                 # lo stato lo dice la riga più recente che lo conosce
                if aspetta:
                    stato_di[chiave] = aspetta
        if coll:
            d["collegamento"] = coll
        apri = _apri(r)
        if apri and r["fonte"] in ("posta", "posta_trgb") and st.get("pagina"):
            apri["pagina"] = st["pagina"]         # la copia che la pagina Posta mostra a chi legge
        if apri:
            d["apri"] = apri
        elif r["fonte_sparita"]:
            d["fonte_sparita"] = True
        out.append(d)
    for chiave, aspetta in stato_di.items():
        prima[chiave]["aspetta"] = aspetta
    return out


_SELECT = "SELECT c.* FROM clienti_comunicazioni c WHERE "
_ORDINE = " ORDER BY c.quando DESC, c.id DESC"


def _pagina(conn, dove: str, dove_par: list, filtri: Dict[str, Any], vista: Dict[str, Any],
            limite: Optional[int], offset: int) -> Dict[str, Any]:
    fs, fp = _filtri_sql(filtri)
    vs, vp = _vista_sql(vista)
    limite = min(max(1, int(limite or _imp(conn, "com_righe_lettura"))), 500)
    offset = max(0, int(offset or 0))
    conta = "SELECT COUNT(*) FROM clienti_comunicazioni c WHERE "
    tutte = conn.execute(conta + f"({dove})" + fs, dove_par + fp).fetchone()[0]
    visibili = conn.execute(conta + f"({dove})" + fs + vs, dove_par + fp + vp).fetchone()[0]
    righe = conn.execute(_SELECT + f"({dove})" + fs + vs + _ORDINE + " LIMIT ? OFFSET ?",
                         dove_par + fp + vp + [limite, offset]).fetchall()
    return {"totale": visibili, "righe": righe, "altre": max(0, visibili - offset - len(righe)),
            "nascoste": tutte - visibili}


def _dove_cliente(conn, cliente_id: int, recapiti: List[Dict[str, Any]]) -> Tuple[str, list]:
    valori = [r["valore"] for r in recapiti]
    if not valori:
        return "c.cliente_id = ?", [cliente_id]
    return ("c.cliente_id = ? OR c.id IN (SELECT com_id FROM clienti_comunicazioni_chi "
            f"WHERE valore IN ({','.join('?' * len(valori))}))", [cliente_id] + valori)


def _nome(c) -> str:
    return " ".join(x for x in (c["nome"], c["cognome"]) if x and x.strip(" .?")).strip() or f"cliente {c['id']}"


def _riassunto(conn, dove: str, dove_par: list, vista: Dict[str, Any], aperti: _Aperti,
               cliente_id: Optional[int]) -> Dict[str, Any]:
    """Le tre righe in testa: ultimo contatto, cosa è aperto, visite. Spesso basta questo."""
    vs, vp = _vista_sql(vista)
    scritte = conn.execute(
        _SELECT + f"({dove}) AND c.natura = 'a_mano' AND c.canale IN ('mail','pec','whatsapp')" + vs + _ORDINE
        + " LIMIT 300", dove_par + vp).fetchall()
    out: Dict[str, Any] = {}
    righe = _righe_out(scritte, aperti)
    if righe:
        u = righe[0]
        out["ultimo_contatto"] = {k: u[k] for k in ("quando", "canale", "verso", "frase") if u.get(k)}
    for chi in ASPETTA:
        voci = [{k: r[k] for k in ("quando", "canale", "frase", "apri") if r.get(k)} for r in righe if r.get("aspetta") == chi]
        if voci:
            out[f"aspetta_{chi}"] = voci
    if cliente_id:
        if _tabella(conn, "clienti_profilo"):
            p = conn.execute("SELECT visite, ultima_visita, no_show FROM clienti_profilo WHERE cliente_id = ?",
                             (cliente_id,)).fetchone()
            if p:
                out["visite"] = p["visite"]
                if p["ultima_visita"]:
                    out["ultima_visita"] = p["ultima_visita"]
                if p["no_show"]:
                    out["no_show"] = p["no_show"]
        if _tabella(conn, "prenotazioni_stati"):
            pr = conn.execute(
                """SELECT p.id, p.data_pasto, p.ora_pasto, p.pax FROM clienti_prenotazioni p
                   JOIN prenotazioni_stati s ON s.codice = p.stato
                   WHERE p.cliente_id = ? AND p.data_pasto >= ? AND s.occupa = 1 AND s.venuto = 0
                   ORDER BY p.data_pasto, p.ora_pasto LIMIT 1""", (cliente_id, oggi())).fetchone()
            if pr:
                out["prossima_prenotazione"] = {"id": pr["id"], "giorno": pr["data_pasto"],
                                                "ora": (pr["ora_pasto"] or "")[:5], "persone": pr["pax"]}
    return out


def _risposta(conn, pag: Dict[str, Any], aperti: _Aperti, filtri: Dict[str, Any]) -> Dict[str, Any]:
    out = {"totale": pag["totale"], "righe": _righe_out(pag["righe"], aperti), "altre": pag["altre"],
           "aggiornato": _nota(conn, "com_ultimo_allineamento")}
    if pag["nascoste"]:
        out["nascoste"] = pag["nascoste"]
        out["nascoste_perche"] = "righe di posta o WhatsApp che il tuo ruolo non apre"
    usati = {k: v for k, v in filtri.items() if v}
    if usati:
        out["filtri"] = usati
    return out


def leggi_cliente(cliente_id: int, filtri: Optional[Dict[str, Any]] = None, vista: Optional[Dict[str, Any]] = None,
                  limite: Optional[int] = None, offset: int = 0, allineato: bool = True) -> Optional[Dict[str, Any]]:
    """Lo storico di una scheda: riassunto, recapiti, righe dalla più recente. None se non c'è."""
    filtri, vista = dict(filtri or {}), vista or vista_tutto()
    if allineato:
        allinea(forza=False)
    conn = get_clienti_conn()
    try:
        crea_tabelle_comunicazioni(conn)
        c = conn.execute("SELECT id, nome, cognome FROM clienti WHERE id = ?", (cliente_id,)).fetchone()
        if not c:
            return None
        recapiti = recapiti_di(conn, cliente_id)
        dove, par = _dove_cliente(conn, cliente_id, recapiti)
        aperti = _Aperti(conn, vista)
        pag = _pagina(conn, dove, par, filtri, vista, limite, offset)
        return {"cliente": {"id": c["id"], "nome": _nome(c)},
                "riassunto": _riassunto(conn, dove, par, vista, aperti, cliente_id),
                "recapiti": recapiti, **_risposta(conn, pag, aperti, filtri),
                "tag": {k: list(v) for k, v in TAG.items()}}
    finally:
        conn.close()


def leggi_recapito(email: Optional[str] = None, telefono: Optional[str] = None,
                   filtri: Optional[Dict[str, Any]] = None, vista: Optional[Dict[str, Any]] = None,
                   limite: Optional[int] = None, offset: int = 0) -> Dict[str, Any]:
    """Lo storico di un indirizzo o di un numero. Se è di UNA scheda risponde con lo storico della
    scheda (tutti i suoi recapiti); se è di nessuno, o di più schede, con le sole righe di quel
    recapito e l'elenco delle schede che ce l'hanno."""
    tipo = "email" if email else "telefono"
    v = recapito_pulito(tipo, email or telefono)
    if not v:
        raise ErroreComunicazioni("serve un'email o un numero di telefono validi")
    filtri, vista = dict(filtri or {}), vista or vista_tutto()
    allinea(forza=False)
    conn = get_clienti_conn()
    try:
        crea_tabelle_comunicazioni(conn)
        ids = _indice(conn).get(v, [])
    finally:
        conn.close()
    if len(ids) == 1:
        out = leggi_cliente(ids[0], filtri, vista, limite, offset, allineato=False)
        if out:
            return {"recapito": {"tipo": tipo, "valore": v}, "scheda": True, **out}
    conn = get_clienti_conn()
    try:
        dove, par = "c.id IN (SELECT com_id FROM clienti_comunicazioni_chi WHERE valore = ?)", [v]
        aperti = _Aperti(conn, vista)
        pag = _pagina(conn, dove, par, filtri, vista, limite, offset)
        out = {"recapito": {"tipo": tipo, "valore": v}, "scheda": False,
               "riassunto": _riassunto(conn, dove, par, vista, aperti, None), **_risposta(conn, pag, aperti, filtri)}
        if ids:
            schede = conn.execute(f"SELECT id, nome, cognome FROM clienti WHERE id IN ({','.join('?' * len(ids))})",
                                  ids).fetchall()
            out["schede"] = [{"id": c["id"], "nome": _nome(c)} for c in schede]
            out["nota"] = "recapito condiviso da più schede: qui solo le righe di questo recapito"
        else:
            out["nota"] = "nessuna scheda ha questo recapito: si può collegare a una scheda o crearne una"
            if tipo == "telefono" and _tabella(conn, "clienti_wa_contatti"):
                k = conn.execute("SELECT nome_rubrica, nome_profilo FROM clienti_wa_contatti WHERE numero = ?", (v,)).fetchone()
                if k and (k["nome_rubrica"] or k["nome_profilo"]):
                    out["nome_visto"] = k["nome_rubrica"] or k["nome_profilo"]
        return out
    finally:
        conn.close()


def cerca(filtri: Optional[Dict[str, Any]] = None, vista: Optional[Dict[str, Any]] = None,
          aspetta: Optional[str] = None, con_scheda: Optional[bool] = None,
          limite: Optional[int] = None, offset: int = 0) -> Dict[str, Any]:
    """Il registro su tutti i clienti, per tag e date. aspetta = noi | lui: solo l'ultima riga degli
    scambi e delle chat ancora aperti. con_scheda: solo chi ha (o non ha) una scheda. Ogni riga
    porta il cliente, quando il recapito è di una scheda sola."""
    filtri, vista = dict(filtri or {}), vista or vista_tutto()
    if aspetta and aspetta not in ASPETTA:
        raise ErroreComunicazioni("aspetta: noi oppure lui")
    allinea(forza=False)
    conn = get_clienti_conn()
    try:
        crea_tabelle_comunicazioni(conn)
        aperti = _Aperti(conn, vista)
        ind = _indice(conn)
        if not aspetta and con_scheda is None:
            pag = _pagina(conn, "1", [], filtri, vista, limite, offset)
            out = _risposta(conn, pag, aperti, filtri)
            grezze = pag["righe"]
        else:                                     # filtri che il registro non salva: si passa dalle righe scritte a mano
            fs, fp = _filtri_sql(filtri)
            vs, vp = _vista_sql(vista)
            extra = " AND c.natura = 'a_mano' AND c.fonte IN ('posta','posta_trgb','whatsapp')" if aspetta else ""
            tutte = conn.execute(_SELECT + "1" + extra + fs + vs + _ORDINE + " LIMIT 20000", fp + vp).fetchall()
            righe = _righe_out(tutte, aperti)
            tenute = []
            for r, d in zip(tutte, righe):
                if aspetta and d.get("aspetta") != aspetta:
                    continue
                if con_scheda is not None:
                    ha = bool(r["cliente_id"]) or bool(ind.get(r["recapito"] or ""))
                    if ha != con_scheda:
                        continue
                tenute.append((r, d))
            limite = min(max(1, int(limite or _imp(conn, "com_righe_lettura"))), 500)
            offset = max(0, int(offset or 0))
            fetta = tenute[offset: offset + limite]
            grezze = [r for r, _ in fetta]
            out = {"totale": len(tenute), "righe": [d for _, d in fetta],
                   "altre": max(0, len(tenute) - offset - len(fetta)),
                   "aggiornato": _nota(conn, "com_ultimo_allineamento")}
            usati = {k: v for k, v in {**filtri, "aspetta": aspetta, "con_scheda": con_scheda}.items()
                     if v not in (None, "")}
            if usati:
                out["filtri"] = usati
        ids = set()
        per_riga = []
        for r in grezze:
            schede = [r["cliente_id"]] if r["cliente_id"] else ind.get(r["recapito"] or "", [])
            per_riga.append(schede)
            ids.update(schede[:1] if len(schede) == 1 else [])
        nomi = {}
        if ids:
            lista = sorted(ids)
            for i in range(0, len(lista), 400):
                pezzo = lista[i:i + 400]
                for c in conn.execute(f"SELECT id, nome, cognome FROM clienti WHERE id IN ({','.join('?' * len(pezzo))})", pezzo):
                    nomi[c["id"]] = _nome(c)
        for d, schede in zip(out["righe"], per_riga):
            if len(schede) == 1:
                d["cliente"] = {"id": schede[0], "nome": nomi.get(schede[0])}
            elif len(schede) > 1:
                d["schede"] = schede
            else:
                d["senza_scheda"] = True
        out["tag"] = {k: list(v) for k, v in TAG.items()}
        return out
    finally:
        conn.close()


def annota(com_id: int, da: str, argomento: Optional[str] = None, frase: Optional[str] = None) -> Dict[str, Any]:
    """Chi ha letto riscrive l'argomento o la frase corta di una riga (decisione 2: lo fa Claude
    quando legge, altrimenti Marco). `da` resta sulla riga e l'allineamento non la tocca più.
    Stringa vuota = torna quella automatica al prossimo allineamento completo."""
    conn = get_clienti_conn()
    try:
        r = conn.execute("SELECT id FROM clienti_comunicazioni WHERE id = ?", (com_id,)).fetchone()
        if not r:
            raise ErroreComunicazioni("(404) riga non trovata")
        cambi: Dict[str, Any] = {}
        if argomento is not None:
            if argomento == "":
                cambi.update(argomento_da="auto")
            elif argomento not in ARGOMENTI:
                raise ErroreComunicazioni(f"argomento: «{argomento}» non esiste ({', '.join(ARGOMENTI)})")
            else:
                cambi.update(argomento=argomento, argomento_da=da)
        if frase is not None:
            t = _taglia(frase, _imp(conn, "com_frase_caratteri"))
            cambi.update(frase_da="auto") if not t else cambi.update(frase=t, frase_da=da)
        if not cambi:
            raise ErroreComunicazioni("niente da cambiare: argomento o frase")
        conn.execute(f"UPDATE clienti_comunicazioni SET {', '.join(k + ' = ?' for k in cambi)}, aggiornata_at = ? "
                     "WHERE id = ?", (*cambi.values(), adesso(), com_id))
        conn.commit()
        riga = conn.execute("SELECT * FROM clienti_comunicazioni WHERE id = ?", (com_id,)).fetchone()
        return _righe_out([riga], _Aperti(conn, {"caselle": set(), "posta_trgb": False, "whatsapp": False}))[0]
    finally:
        conn.close()


def avvia_periodico() -> None:
    """Un thread che tiene il registro allineato: ogni com_allinea_minuti il giro corto, una volta
    al giorno (di notte) quello completo. Il primo giro di un'installazione è completo."""
    if _avviato["ok"]:
        return
    _avviato["ok"] = True

    def _ciclo():
        time.sleep(120)
        while True:
            minuti = _RIPIEGO["com_allinea_minuti"]
            try:
                # Moduli a caldo (2026-12-11): a modulo spento il giro aspetta e non fa niente.
                from app.platform.module_loader import lavoro_fermo
                if lavoro_fermo("clienti_comunicazioni_router"):
                    continue
                conn = get_clienti_conn()
                try:
                    crea_tabelle_comunicazioni(conn)
                    conn.commit()
                    minuti = _imp(conn, "com_allinea_minuti")
                    ultimo = _nota(conn, "com_ultimo_completo")
                finally:
                    conn.close()
                completo = not ultimo or (ultimo[:10] < oggi() and datetime.now(locale_timezone()).hour >= _ORA_COMPLETO)
                r = allinea(completo=completo)
                if r.get("nuove") or r.get("errori") or completo:
                    logger.info("Comunicazioni allineate: %s", r)
            except Exception as e:  # noqa: BLE001
                logger.warning("Comunicazioni: %s", e)
            time.sleep(minuti * 60)

    threading.Thread(target=_ciclo, name="clienti-comunicazioni", daemon=True).start()
