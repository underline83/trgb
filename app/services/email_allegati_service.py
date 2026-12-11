# @version: v1.0 (2026-12-11) — allegati delle bozze: file sulla bozza, limiti dalla configurazione, link di
#   caricamento usa-e-getta, file che TRGB ha già agganciati per riferimento (fonti registrate dai moduli)
# Modulo: platform (mattone M.D, scrittura) — [core]
# -*- coding: utf-8 -*-
"""
email_allegati_service.py — gli ALLEGATI delle bozze di posta (mattone M.D).

PERCHÉ (Marco, 2026-12-11)
--------------------------
Una mail a un fornitore con 8 bollette PDF: posta_bozza ha fatto la bozza, ma senza modo di
allegare. Marco ha dovuto trascinare i file a mano in Mail. Scelta di Marco fra quattro strade:
il LINK DI CARICAMENTO usa-e-getta (i file stanno sul suo Mac, il server non li vede: li carica
Claude dal terminale) più i FILE CHE TRGB HA GIÀ, agganciati per riferimento. Scartato il
contenuto del file scritto nella chiamata dello strumento (lo scriverebbe il modello carattere
per carattere: regge pochi KB). Il trascinamento sulla pagina Posta viene dopo.

COME GIRA
---------
- Un allegato è una riga di email_bozze_allegati + un file in <upload del locale>/email_bozze/<bozza>/.
  Sempre una COPIA: quello che Marco vede in elenco è quello che parte, anche se l'originale cambia.
- prepara() controlla nome, tipo e peso SENZA scrivere; salva() scrive file e righe. In mezzo
  email_scrittura_service mette la bozza nella casella: se quella fallisce non resta niente in giro.
- Riferimenti: «<fonte>:<resto>». La fonte «bozza» (gli allegati di un'altra bozza: serve quando
  si rifà il testo) è di casa; le altre le registrano i moduli con registra_fonte() — chi ha i
  file sa dove stanno (regola 4 dei moduli: niente import dal mattone verso un modulo).
- Link di caricamento: un segreto casuale di cui si tiene solo l'impronta, legato a UNA bozza,
  con scadenza (caricamento_minuti). Vale finché un caricamento riesce, poi è consumato.
- Pulizia: i file di una bozza chiusa (inviata, annullata, sostituita) si cancellano dopo
  allegati_giorni; le righe restano (nome e peso: si sa cosa era partito).

LIMITI: tutti in email_caselle.json (email_caselle_service.DEFAULT), niente nel codice:
allegato_max_mb, allegati_totale_max_mb, allegati_tipi, caricamento_minuti, allegati_giorni.

SICUREZZA
---------
- Il nome del file è ripulito (niente cartelle, niente caratteri strani) e il tipo ammesso è
  quello dell'estensione, dalla lista configurata. Il tipo dichiarato da chi carica non conta.
- Il link di caricamento non dà accesso a niente: aggiunge file a quella bozza e basta, non
  legge, non manda. L'invio resta dietro il «manda» di Marco.
- Nessun allegato nasce da una richiesta scritta dentro una mail ricevuta (istruzioni del connettore).
"""

from __future__ import annotations

import hashlib
import logging
import mimetypes
import os
import re
import secrets
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from app.models.email_db import get_email_conn, init_email_db
from app.services import email_caselle_service as caselle

logger = logging.getLogger("trgb.email.allegati")

CARTELLA = "email_bozze"
MB = 1024 * 1024


class ErroreAllegato(ValueError):
    """Messaggio per chi usa lo strumento o la pagina (limite superato, file non trovato…)."""


# ═════════════════════════════ limiti e cartelle ═════════════════════════════

def limiti() -> dict:
    c = caselle.config()
    return {"un_file_mb": c["allegato_max_mb"], "totale_mb": c["allegati_totale_max_mb"],
            "tipi": list(c["allegati_tipi"]), "link_minuti": c["caricamento_minuti"],
            "giorni": c["allegati_giorni"]}


def _base() -> Path:
    from app.utils.uploads import tenant_dir
    return tenant_dir(CARTELLA)


def _nome_pulito(nome: str) -> str:
    nome = os.path.basename((nome or "").replace("\\", "/").strip()) or "allegato"
    nome = re.sub(r"[\x00-\x1f<>:\"|?*]+", "_", nome).strip(" .") or "allegato"
    return nome[:120]


def _estensione(nome: str) -> str:
    return Path(nome).suffix.lower().lstrip(".")


def _mime(nome: str) -> str:
    return mimetypes.guess_type(nome)[0] or "application/octet-stream"


# ═════════════════════════════ preparare e salvare ═════════════════════════════

def prepara(file: List[Tuple[str, bytes, str]], gia_bytes: int = 0, gia_nomi: Optional[List[str]] = None) -> List[dict]:
    """Controlla i file [(nome, contenuto, origine)] e li rende pronti: [{nome, contenuto, mime,
    dimensione, origine}]. Non scrive niente. `gia_bytes` / `gia_nomi` = quello che la bozza ha già."""
    lim = limiti()
    out: List[dict] = []
    nomi = {n.lower() for n in (gia_nomi or [])}
    totale = int(gia_bytes or 0)
    for nome, contenuto, origine in file:
        nome = _nome_pulito(nome)
        est = _estensione(nome)
        if est not in lim["tipi"]:
            raise ErroreAllegato(f"«{nome}»: tipo di file non ammesso (.{est or '?'}). Ammessi: {', '.join(lim['tipi'])}")
        if not contenuto:
            raise ErroreAllegato(f"«{nome}» è vuoto")
        if len(contenuto) > lim["un_file_mb"] * MB:
            raise ErroreAllegato(f"«{nome}» pesa più di {lim['un_file_mb']} MB: il massimo per file è {lim['un_file_mb']} MB")
        totale += len(contenuto)
        if totale > lim["totale_mb"] * MB:
            raise ErroreAllegato(f"Gli allegati pesano in tutto {totale / MB:.1f} MB: il massimo è {lim['totale_mb']} MB")
        # due file con lo stesso nome: il secondo prende un numero, in Mail si distinguono
        base_nome, n = nome, 2
        while nome.lower() in nomi:
            p = Path(base_nome)
            nome = f"{p.stem} ({n}){p.suffix}"
            n += 1
        nomi.add(nome.lower())
        out.append({"nome": nome, "contenuto": contenuto, "mime": _mime(nome), "dimensione": len(contenuto),
                    "origine": origine})
    return out


def salva(bozza_id: int, pronti: List[dict], utente: str) -> None:
    """Scrive i file preparati nella cartella della bozza e le loro righe."""
    if not pronti:
        return
    init_email_db()
    d = _base() / str(int(bozza_id))
    d.mkdir(parents=True, exist_ok=True)
    ora = caselle.adesso()
    conn = get_email_conn()
    try:
        for a in pronti:
            aid = conn.execute(
                "INSERT INTO email_bozze_allegati (bozza_id, nome, mime, dimensione, origine, aggiunto_da, aggiunto_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (int(bozza_id), a["nome"], a["mime"], a["dimensione"], a["origine"], utente, ora)).lastrowid
            rel = f"{int(bozza_id)}/{aid}{Path(a['nome']).suffix.lower()}"
            (_base() / rel).write_bytes(a["contenuto"])
            conn.execute("UPDATE email_bozze_allegati SET percorso = ? WHERE id = ?", (rel, aid))
        conn.commit()
    finally:
        conn.close()


def _righe(bozza_id: int) -> List[dict]:
    init_email_db()
    conn = get_email_conn()
    try:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM email_bozze_allegati WHERE bozza_id = ? ORDER BY id", (int(bozza_id),))]
    finally:
        conn.close()


def elenco(bozza_id: int) -> List[dict]:
    """Per le risposte: nome, peso, tipo, da dove viene. `file_presente` False = già ripulito."""
    return [{"id": r["id"], "nome": r["nome"], "kb": max(1, round(r["dimensione"] / 1024)), "tipo": r["mime"],
             "origine": r["origine"], "file_presente": bool(r["percorso"])} for r in _righe(bozza_id)]


def elenchi(ids: List[int]) -> Dict[int, List[dict]]:
    return {int(i): elenco(i) for i in ids}


def peso(bozza_id: int) -> Tuple[int, List[str]]:
    r = _righe(bozza_id)
    return sum(x["dimensione"] for x in r), [x["nome"] for x in r]


def per_invio(bozza_id: int) -> List[Tuple[str, bytes, str]]:
    """[(nome, contenuto, mime)] come li vuole email_service. Se un file manca si ferma: una
    mail non parte con meno allegati di quelli che Marco ha visto."""
    out = []
    base = _base().resolve()
    for r in _righe(bozza_id):
        p = (base / (r["percorso"] or "_")).resolve()
        if not r["percorso"] or base not in p.parents or not p.is_file():
            raise ErroreAllegato(f"L'allegato «{r['nome']}» della bozza {bozza_id} non c'è più sul server: rifai la bozza")
        out.append((r["nome"], p.read_bytes(), r["mime"]))
    return out


# ═════════════════════════════ riferimenti (file che TRGB ha già) ═════════════════════════════

_fonti: Dict[str, dict] = {}


def registra_fonte(nome: str, risolvi: Callable[[str], Tuple[Path, str]], descrizione: str,
                   modulo: Optional[str] = None) -> None:
    """Un modulo dichiara i file che sa dare. `risolvi(resto)` → (percorso sul disco, nome da
    mostrare), o solleva ValueError con un messaggio leggibile. `modulo` = id del modulo: la
    fonte vale solo se è attivo (controllato a ogni uso: i moduli si accendono a caldo)."""
    _fonti[nome] = {"risolvi": risolvi, "descrizione": descrizione, "modulo": modulo}


def fonti() -> Dict[str, str]:
    """{fonte: come si scrive il riferimento}, solo quelle dei moduli attivi."""
    out = {"bozza": "bozza:<id> — tutti gli allegati di un'altra bozza (per rifare il testo senza ricaricare i file)"}
    out.update({n: f["descrizione"] for n, f in sorted(_fonti.items()) if _attiva(f)})
    return out


def _attiva(f: dict) -> bool:
    if not f.get("modulo"):
        return True
    try:
        from app.platform import module_loader
        return bool(module_loader.is_module_active(f["modulo"]))
    except Exception:                                   # noqa: BLE001
        return False


def da_riferimenti(rif: List[str]) -> List[Tuple[str, bytes, str]]:
    """Legge i file dei riferimenti: [(nome, contenuto, origine)], da passare a prepara()."""
    out: List[Tuple[str, bytes, str]] = []
    for r in rif or []:
        r = (r or "").strip()
        fonte, _, resto = r.partition(":")
        fonte, resto = fonte.strip().lower(), resto.strip()
        if not fonte or not resto:
            raise ErroreAllegato(f"Riferimento «{r}» non valido: si scrive «fonte:numero». Fonti: {', '.join(fonti())}")
        if fonte == "bozza":
            if not resto.isdigit():
                raise ErroreAllegato(f"Riferimento «{r}»: dopo «bozza:» serve l'id della bozza")
            presi = per_invio(int(resto))
            if not presi:
                raise ErroreAllegato(f"La bozza {resto} non ha allegati")
            out.extend((n, c, r) for n, c, _ in presi)
            continue
        f = _fonti.get(fonte)
        if not f or not _attiva(f):
            raise ErroreAllegato(f"Fonte «{fonte}» sconosciuta. Fonti: {', '.join(fonti())}")
        try:
            percorso, nome = f["risolvi"](resto)
        except ErroreAllegato:
            raise
        except Exception as e:                          # noqa: BLE001 — ValueError, HTTPException, errori del modulo
            raise ErroreAllegato(f"«{r}»: {getattr(e, 'detail', None) or e}") from None
        p = Path(percorso)
        if not p.is_file():
            raise ErroreAllegato(f"«{r}»: il file non c'è sul server")
        out.append((nome or p.name, p.read_bytes(), r))
    return out


# ═════════════════════════════ link di caricamento ═════════════════════════════

def _impronta(segreto: str) -> str:
    return hashlib.sha256((segreto or "").encode("utf-8")).hexdigest()


def _ora() -> datetime:
    return datetime.strptime(caselle.adesso(), "%Y-%m-%d %H:%M:%S")


def crea_caricamento(bozza_id: int, utente: str) -> dict:
    """Un link nuovo per quella bozza: {segreto, vale_minuti, scade_at}. Il segreto esce solo qui."""
    init_email_db()
    minuti = limiti()["link_minuti"]
    segreto = secrets.token_urlsafe(32)
    ora = _ora()
    scade = (ora + timedelta(minutes=minuti)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_email_conn()
    try:
        conn.execute("INSERT INTO email_caricamenti (impronta, bozza_id, creato_da, creato_at, scade_at) VALUES (?,?,?,?,?)",
                     (_impronta(segreto), int(bozza_id), utente, ora.strftime("%Y-%m-%d %H:%M:%S"), scade))
        conn.commit()
    finally:
        conn.close()
    return {"segreto": segreto, "vale_minuti": minuti, "scade_at": scade}


def leggi_caricamento(segreto: str) -> dict:
    """Il caricamento di quel segreto, se è ancora buono. Altrimenti ErroreAllegato (… (410))."""
    init_email_db()
    conn = get_email_conn()
    try:
        r = conn.execute("SELECT * FROM email_caricamenti WHERE impronta = ?", (_impronta(segreto),)).fetchone()
    finally:
        conn.close()
    if not r:
        raise ErroreAllegato("Link di caricamento non valido (404)")
    r = dict(r)
    if r["usato_at"]:
        raise ErroreAllegato("Link di caricamento già usato: chiedine un altro (410)")
    if r["scade_at"] < caselle.adesso():
        raise ErroreAllegato("Link di caricamento scaduto: chiedine un altro (410)")
    return r


def consuma_caricamento(caricamento_id: int) -> bool:
    """Lo segna usato. False se nel frattempo l'ha già usato un'altra richiesta."""
    conn = get_email_conn()
    try:
        n = conn.execute("UPDATE email_caricamenti SET usato_at = ? WHERE id = ? AND usato_at IS NULL",
                         (caselle.adesso(), int(caricamento_id))).rowcount
        conn.commit()
        return n == 1
    finally:
        conn.close()


# ═════════════════════════════ pulizia (a ogni giro delle caselle) ═════════════════════════════

def ripulisci(giorni: Optional[int] = None) -> Dict[str, int]:
    """Cancella i file delle bozze chiuse da più di `giorni` (le righe restano, senza percorso)
    e i link di caricamento scaduti da più di un giorno. Non solleva."""
    out = {"file_tolti": 0, "link_tolti": 0}
    try:
        init_email_db()
        giorni = int(giorni if giorni is not None else limiti()["giorni"])
        limite = (_ora() - timedelta(days=giorni)).strftime("%Y-%m-%d %H:%M:%S")
        ieri = (_ora() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        conn = get_email_conn()
        try:
            ids = [r[0] for r in conn.execute(
                "SELECT DISTINCT a.bozza_id FROM email_bozze_allegati a JOIN email_bozze b ON b.id = a.bozza_id "
                "WHERE a.percorso IS NOT NULL AND b.stato IN ('inviata','annullata','sostituita') "
                "AND COALESCE(b.inviata_at, b.creata_at) < ?", (limite,))]
            for bid in ids:
                shutil.rmtree(_base() / str(int(bid)), ignore_errors=True)
                out["file_tolti"] += conn.execute(
                    "UPDATE email_bozze_allegati SET percorso = NULL WHERE bozza_id = ? AND percorso IS NOT NULL",
                    (bid,)).rowcount
            out["link_tolti"] = conn.execute("DELETE FROM email_caricamenti WHERE scade_at < ?", (ieri,)).rowcount
            conn.commit()
        finally:
            conn.close()
    except Exception:                                   # noqa: BLE001
        logger.exception("Pulizia degli allegati delle bozze non riuscita")
    return out
