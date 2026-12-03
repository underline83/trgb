# Modulo: platform (mattone M.D, posta in arrivo) — [core]
# @version: v1.2 (2026-12-03) — etichette nuove (Marco): Nuova / Da rispondere / Risposta / Gestita; valori invariati.
# v1.1 (2026-12-03) — Quadro.a_mano(mid): lo scambio ha uno stato messo a mano (serve all'elenco per le automatiche).
# v1.0 (2026-12-03) — stato degli SCAMBI di posta: da guardare / tocca a me / aspetto loro / chiusa,
#   con nota e «riguarda il». Lo stato vale per lo scambio (le mail legate da In-Reply-To/References), non per
#   la singola mail; quello che TRGB sa già lo mette da solo (risposta partita, cliente che riscrive).
# -*- coding: utf-8 -*-
"""
Stati degli scambi di posta — TRGB Gestionale

Modulo: platform (mattone M.D) — usato dal sotto-modulo Clienti › Posta
Classificazione: [core]
Tabelle DB: email_posta_stati (email.sqlite3)
Endpoint: POST /email/posta/{id}/stato, GET /email/posta?stato=…&da_riguardare=…&raggruppa=… (email_router)

PERCHÉ (Marco, 3/12/2026)
-------------------------
Il giro della posta teneva la sua memoria in un file sul Mac (STATO_APERTI.md): a Mac spento
non sapeva più cosa aveva già detto, e per metà ricopiava cose che TRGB sa già. Marco: «la cosa
migliore è tenerlo direttamente sul VPS, nella pagina Posta, con degli stati per le singole
email, così le riguarda, e se hanno degli stati che vanno riguardati li riguarda». E sullo
scambio: «se riusciamo a raggrupparle sarebbe una grande cosa».

GLI STATI (gli stessi delle pratiche, più quello di partenza)
-------------------------------------------------------------
  da_guardare   appena arrivata, nessuno l'ha valutata (non è scritto: è l'assenza di una riga)
  tocca_a_me    devo rispondere, pagare, firmare, archiviare — il giro la ripete sempre
  aspetto_loro  ho risposto o girato la cosa — il giro la riguarda alla data «riguarda_il»
  chiusa        finita — il giro non la guarda più

LO SCAMBIO
----------
Uno scambio è l'insieme delle mail legate dagli header: la radice è il primo Message-ID dei
References (o l'In-Reply-To, risalendo finché si conosce il genitore). Vale fra caselle diverse
e con la casella del gestionale: la proposta menù partita da trgb@, la risposta arrivata a
prenotazioni@ e la nostra replica sono UNA riga. Una mail senza header di risposta (il cliente
che scrive da capo) è uno scambio a sé: non si indovina dall'oggetto.

COSA FA DA SOLO (senza scrivere niente: si calcola a ogni lettura)
------------------------------------------------------------------
Dopo l'ultima volta che qualcuno ha messo lo stato:
  - arriva una mail loro   → lo scambio torna «tocca a me» («ha riscritto il …»)
  - parte una mail nostra  → diventa «aspetto loro» («risposta partita il …»)
Senza nessuno stato messo a mano: ultima mail nostra → «aspetto loro»; se no «da guardare».
La singola riga dell'elenco aggiunge ciò che vale per quella mail: messa da parte da Marco
(cestinata, archiviata), «✓ gestita», ricevuta PEC → «chiusa».
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.models.email_db import get_email_conn, init_email_db
from app.utils.locale_data import locale_timezone

STATI = ("da_guardare", "tocca_a_me", "aspetto_loro", "chiusa")
SALVABILI = ("tocca_a_me", "aspetto_loro", "chiusa")
# I nomi che vede Marco (3/12 sera): Nuova / Da rispondere / Risposta / Gestita. I valori salvati non cambiano.
ETICHETTE = {"da_guardare": "Nuova", "tocca_a_me": "Da rispondere",
             "aspetto_loro": "Risposta", "chiusa": "Gestita"}
NOTA_MAX = 300
_RE_MID = re.compile(r"<[^<>\s]+>")
_RE_GIORNO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ErroreStato(ValueError):
    pass


def adesso() -> str:
    return datetime.now(locale_timezone()).strftime("%Y-%m-%d %H:%M:%S")


def oggi() -> str:
    return datetime.now(locale_timezone()).strftime("%Y-%m-%d")


def _ids(testo: Optional[str]) -> List[str]:
    t = (testo or "").strip()
    trovati = _RE_MID.findall(t)
    return trovati or ([t] if t and " " not in t else [])


def genitore(in_reply_to: Optional[str], riferimenti: Optional[str]) -> Optional[str]:
    """Il Message-ID a cui la mail si aggancia: la radice dichiarata (primo dei References),
    se no la mail a cui risponde."""
    refs = _ids(riferimenti)
    if refs:
        return refs[0]
    irt = _ids(in_reply_to)
    return irt[0] if irt else None


def sigla(radice: str) -> str:
    """Nome corto e stabile dello scambio, da passare alla pagina."""
    return hashlib.sha1((radice or "").encode("utf-8", "replace")).hexdigest()[:12]


class Quadro:
    """La fotografia degli scambi: radice di ogni mail, eventi (loro / nostri) per scambio,
    stati messi a mano. Si costruisce una volta per richiesta, sulla connessione già aperta."""

    def __init__(self, conn, nostri: Optional[set] = None, indirizzi: Optional[Dict[str, str]] = None,
                 giorno: Optional[str] = None):
        nostri = {x.lower() for x in (nostri or set())}
        indirizzi = {k: (v or "").lower() for k, v in (indirizzi or {}).items()}
        self.giorno = giorno or oggi()
        self._genitore: Dict[str, Optional[str]] = {}
        self._radici: Dict[str, str] = {}
        self.mid_casella: Dict[int, str] = {}
        self.mid_trgb: Dict[int, str] = {}
        grezzi: Dict[str, dict] = {}                     # message_id → evento (una mail = un evento)
        for r in conn.execute(
                "SELECT id, casella, ruolo, message_id, in_reply_to, riferimenti, mittente, data, ricevuta_at, "
                "primo_import FROM email_posta WHERE massiva = 0 AND spam_marcato = 0"):
            mid = r["message_id"]
            self.mid_casella[r["id"]] = mid
            g = genitore(r["in_reply_to"], r["riferimenti"])
            if g and g != mid:
                self._genitore.setdefault(mid, g)
            mitt = (r["mittente"] or "").lower()
            # una mail «nostra» arrivata alla sua stessa casella senza rispondere a niente è posta
            # col mittente falsificato (phishing), non una nostra risposta
            falsa = r["ruolo"] != "inviata" and mitt == indirizzi.get(r["casella"]) and not g
            nostra = r["ruolo"] == "inviata" or (mitt in nostri and not falsa)
            t = r["data"] or ""
            if not nostra and r["primo_import"] != 1 and (r["ricevuta_at"] or "") > t:
                t = r["ricevuta_at"]                     # arrivata dopo con una data più vecchia
            e = grezzi.get(mid)
            if e is None:
                grezzi[mid] = {"t": t, "verso": "out" if nostra else "in", "mid": mid}
            else:
                if nostra:
                    e["verso"] = "out"
                e["t"] = min(e["t"], t) if e["t"] and t else (e["t"] or t)
        for r in conn.execute("SELECT id, message_id, in_reply_to, riferimenti, data FROM email_in"):
            mid = r["message_id"]
            self.mid_trgb[r["id"]] = mid
            g = genitore(r["in_reply_to"], r["riferimenti"])
            if g and g != mid:
                self._genitore.setdefault(mid, g)
            grezzi.setdefault(mid, {"t": r["data"] or "", "verso": "in", "mid": mid})
        self.eventi: Dict[str, List[dict]] = {}
        for mid, e in grezzi.items():
            self.eventi.setdefault(self.radice(mid), []).append(e)
        # le risposte mandate da TRGB (bozze inviate): valgono anche se la copia in Inviata manca
        try:
            for b in conn.execute("SELECT rif_fonte, rif_id, inviata_at FROM email_bozze "
                                  "WHERE stato = 'inviata' AND rif_id IS NOT NULL AND inviata_at IS NOT NULL"):
                mid = (self.mid_trgb if b["rif_fonte"] == "trgb" else self.mid_casella).get(b["rif_id"])
                if mid:
                    self.eventi.setdefault(self.radice(mid), []).append(
                        {"t": b["inviata_at"], "verso": "out", "mid": None})
        except Exception:                                # noqa: BLE001 — tabella bozze assente: si va avanti
            pass
        for ev in self.eventi.values():
            ev.sort(key=lambda e: e["t"] or "")
        self.righe: Dict[str, dict] = {r["scambio"]: dict(r) for r in conn.execute(
            "SELECT scambio, stato, nota, riguarda_il, da, at FROM email_posta_stati")}

    def radice(self, mid: str) -> str:
        if mid in self._radici:
            return self._radici[mid]
        visti, cur = {mid}, mid
        while True:
            g = self._genitore.get(cur)
            if not g or g in visti:
                break
            visti.add(g)
            cur = g
        for m in visti:
            self._radici.setdefault(m, cur) if m == mid else None
        self._radici[mid] = cur
        return cur

    def a_mano(self, mid: str) -> bool:
        """Qualcuno ha messo uno stato su questo scambio (anche se poi è cambiato da solo)."""
        return self.radice(mid) in self.righe

    def dello_scambio(self, radice: str) -> Dict[str, Any]:
        """Lo stato efficace dello scambio (senza guardare la singola riga)."""
        ev = self.eventi.get(radice) or []
        riga = self.righe.get(radice)
        n = len({e["mid"] for e in ev if e["mid"]})
        ultima_loro = next((e["mid"] for e in reversed(ev) if e["verso"] == "in"), None)
        out = {"scambio": sigla(radice), "n": n, "ultima_loro": ultima_loro}
        if riga:
            base = {"nota": riga["nota"], "riguarda_il": riga["riguarda_il"], "da": riga["da"], "at": riga["at"]}
            dopo = [e for e in ev if (e["t"] or "") > (riga["at"] or "")]
            if dopo:
                u = dopo[-1]
                if u["verso"] == "in":
                    return out | base | {"valore": "tocca_a_me", "auto": True, "riguarda_il": None,
                                         "perche": f"ha riscritto il {u['t'][:16]} (prima: {ETICHETTE[riga['stato']].lower()})"}
                return out | base | {"valore": "aspetto_loro", "auto": True,
                                     "perche": f"risposta partita il {u['t'][:16]}"}
            return out | base | {"valore": riga["stato"], "auto": False}
        if ev and ev[-1]["verso"] == "out":
            return out | {"valore": "aspetto_loro", "auto": True, "perche": f"ultima mail nostra del {ev[-1]['t'][:16]}"}
        return out | {"valore": "da_guardare", "auto": True}

    def di_riga(self, mid: str, scartata: Optional[str] = None, gestita: bool = False,
                pec_tipo: Optional[str] = None) -> Dict[str, Any]:
        """Lo stato da mostrare su una riga dell'elenco: quello dello scambio, più ciò che vale
        per QUESTA mail quando nessuno ha deciso altro (messa da parte, gestita, ricevuta PEC)."""
        st = self.dello_scambio(self.radice(mid))
        ultima = st.pop("ultima_loro", None)
        if st["auto"] and st["valore"] in ("da_guardare", "tocca_a_me"):
            if pec_tipo in ("ricevuta", "anomalia") and st["n"] <= 1:
                st |= {"valore": "chiusa", "perche": "ricevuta PEC"}
            elif (scartata or gestita) and ultima in (None, mid):
                st |= {"valore": "chiusa", "perche": "segnata gestita" if gestita else f"messa da parte: {scartata}"}
        st["da_riguardare"] = da_riguardare(st, self.giorno)
        return {k: v for k, v in st.items() if v not in (None, "")}


def da_riguardare(st: Dict[str, Any], giorno: Optional[str] = None) -> bool:
    """Va riguardata dal giro: da guardare, tocca a me, o aspetto loro arrivata alla sua data."""
    if st["valore"] in ("da_guardare", "tocca_a_me"):
        return True
    return st["valore"] == "aspetto_loro" and bool(st.get("riguarda_il")) and st["riguarda_il"] <= (giorno or oggi())


def imposta(email_id: int, stato: str, da: str, nota: Optional[str] = None, riguarda_il: Optional[str] = None,
            fonte: str = "casella", nostri: Optional[set] = None, indirizzi: Optional[Dict[str, str]] = None,
            ) -> Optional[Dict[str, Any]]:
    """Mette lo stato sullo scambio a cui appartiene la mail. «da_guardare» toglie lo stato messo
    a mano (torna quello calcolato). Non tocca il server di posta. None se la mail non c'è."""
    if stato not in STATI:
        raise ErroreStato(f"stato: «{stato}» non esiste (da_guardare, tocca_a_me, aspetto_loro, chiusa)")
    nota = (nota or "").strip() or None
    if nota and len(nota) > NOTA_MAX:
        raise ErroreStato(f"nota: al massimo {NOTA_MAX} caratteri")
    riguarda_il = (riguarda_il or "").strip() or None
    if riguarda_il:
        if not _RE_GIORNO.match(riguarda_il):
            raise ErroreStato("riguarda_il: data AAAA-MM-GG")
        try:
            datetime.strptime(riguarda_il, "%Y-%m-%d")
        except ValueError:
            raise ErroreStato("riguarda_il: data AAAA-MM-GG") from None
        if stato != "aspetto_loro":
            raise ErroreStato("riguarda_il vale solo con «aspetto_loro»: «tocca a me» si riguarda sempre")
    init_email_db()
    conn = get_email_conn()
    try:
        tabella = "email_in" if fonte == "trgb" else "email_posta"
        r = conn.execute(f"SELECT message_id FROM {tabella} WHERE id = ?", (int(email_id),)).fetchone()
        if not r:
            return None
        q = Quadro(conn, nostri, indirizzi)
        radice = q.radice(r["message_id"])
        if stato == "da_guardare":
            conn.execute("DELETE FROM email_posta_stati WHERE scambio = ?", (radice,))
        else:
            conn.execute(
                """INSERT INTO email_posta_stati (scambio, stato, nota, riguarda_il, da, at) VALUES (?,?,?,?,?,?)
                   ON CONFLICT(scambio) DO UPDATE SET stato = excluded.stato, nota = excluded.nota,
                       riguarda_il = excluded.riguarda_il, da = excluded.da, at = excluded.at""",
                (radice, stato, nota, riguarda_il, da, adesso()))
        conn.commit()
        st = Quadro(conn, nostri, indirizzi).di_riga(r["message_id"])
    finally:
        conn.close()
    return {"id": int(email_id), "fonte": fonte, "scambio": st["scambio"], "stato": st}
