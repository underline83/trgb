# @version: v1.0 — avviso quando arriva da fuori una prenotazione che il motore per tavoli non riesce a sedere (2026-12-05)
# Modulo: prenotazioni — [core]
# -*- coding: utf-8 -*-
"""
Prenotazione arrivata senza posto: avviso subito allo staff (2026-12-05).

Perché: sabato 5/12/2026 TheFork ha venduto quattro tavoli per il pranzo della domenica e due per la
cena quando in sala i tavoli erano già tutti presi. Sono arrivate in TRGB senza tavolo e nessuno lo ha
saputo fino a sera: fra la prima e l'ultima sono passate più di due ore e mezza. Marco: «avresti dovuto
chiudere TheFork». La chiusura la fa il motore dell'online automatico; questo è il secondo paracadute.

Cosa fa: quando la sincronizzazione con TheFork (sito compreso, che passa da lì) INSERISCE una
prenotazione, o ne cambia giorno, ora o persone, si chiede al motore per tavoli se quel turno sta ancora
in sala. Se quella prenotazione resta «senza posto», parte una notifica urgente (campanello + push) ai
ruoli di prenotazioni_config.avvisi_prenotazioni_ruoli, con chi è, quanti sono, il telefono, quante
altre sono senza posto nello stesso turno e quali orari sono ancora in vendita online.

Una volta sola per la stessa prenotazione con lo stesso giorno, ora e persone. Al cliente non parte
niente. Non cambia nessun dato delle prenotazioni: avvisa e basta. Non solleva mai.
"""

from __future__ import annotations

import logging
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from app.models.clienti_db import get_clienti_conn
from app.services import prenotazioni_stati as stati_srv

logger = logging.getLogger("trgb.prenotazioni.senza_posto")

TIPO = "prenotazione_senza_posto"


def _config(conn) -> Dict[str, str]:
    try:
        return {r[0]: r[1] for r in conn.execute("SELECT chiave, valore FROM prenotazioni_config")}
    except Exception:  # noqa: BLE001
        return {}


def _ruoli(cfg: Dict[str, str]) -> List[str]:
    return [x.strip() for x in (cfg.get("avvisi_prenotazioni_ruoli") or "admin,capo_sala").split(",") if x.strip()]


def _gg_mm(iso: Optional[str]) -> str:
    try:
        return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d/%m")
    except (TypeError, ValueError):
        return iso or "—"


def _gia_avvisata(titolo: str, pren_id: int) -> bool:
    from app.models.notifiche_db import get_notifiche_conn
    conn = get_notifiche_conn()
    try:
        return bool(conn.execute(
            "SELECT 1 FROM notifiche WHERE tipo = ? AND entity_id = ? AND titolo = ? LIMIT 1",
            (TIPO, pren_id, titolo)).fetchone())
    finally:
        conn.close()


def controlla(pren_id: int, oggi: Optional[date] = None) -> int:
    """Se la prenotazione non entra nei tavoli del suo turno, avvisa. Ritorna le notifiche create."""
    from app.services import prenotazioni_tavoli_service as tavoli_srv
    oggi = oggi or date.today()
    conn = get_clienti_conn()
    try:
        p = conn.execute(
            """SELECT p.id, p.data_pasto, p.ora_pasto, p.turno, p.pax, p.stato, p.canale, p.tavolo,
                      COALESCE(NULLIF(p.nome_ospite, ''), c.nome) AS nome,
                      COALESCE(NULLIF(p.cognome_ospite, ''), c.cognome) AS cognome,
                      c.telefono
               FROM clienti_prenotazioni p LEFT JOIN clienti c ON c.id = p.cliente_id
               WHERE p.id = ?""", (pren_id,)).fetchone()
        if not p or not p["data_pasto"] or p["data_pasto"][:10] < oggi.isoformat():
            return 0
        if not stati_srv.is_occupa(p["stato"]) or p["stato"] in ("LEFT", "BILL"):
            return 0
        data, turno = p["data_pasto"][:10], (p["turno"] or "cena")
        piano = tavoli_srv.piano_sicuro(conn, data, turno)
        if not piano:
            return 0
        fuori = [v for v in piano["prenotazioni"] if v["stato"] == "senza_posto"]
        if not any(v["id"] == pren_id for v in fuori):
            return 0
        cfg = _config(conn)
        in_vendita: List[str] = []
        modo = "spento"
        try:
            from app.services import prenotazioni_fasce_service as fasce_srv
            from app.services import prenotazioni_online_auto_service as auto_srv
            modo = auto_srv.modo(cfg)
            in_vendita = [f["ora"] for f in fasce_srv.fasce_giorno(conn, data, turno, cfg)["fasce"]
                          if f.get("aperta") and f.get("online_aperta")]
        except Exception as e:  # noqa: BLE001 — le fasce sono un di più: l'avviso parte lo stesso
            logger.warning("fasce per l'avviso senza posto #%s: %s", pren_id, e)
    finally:
        conn.close()

    nome = " ".join(x for x in [(p["nome"] or "").strip(), (p["cognome"] or "").strip()] if x) or "Senza nome"
    ora = (p["ora_pasto"] or "")[:5]
    titolo = f"🚨 Senza posto: {nome}, {p['pax'] or '?'} alle {ora} · {turno} {_gg_mm(data)}"[:120]
    if _gia_avvisata(titolo, pren_id):
        return 0
    righe = [f"È arrivata una prenotazione ({p['canale'] or 'online'}) che nei tavoli di quel turno non entra."
             + (f" Telefono: {p['telefono']}." if p["telefono"] else "")]
    altre = [v for v in fuori if v["id"] != pren_id]
    if altre:
        righe.append("Senza posto nello stesso turno anche: "
                     + "; ".join(f"{v['ora']} {v['nome'] or 'senza nome'} ({v['pax']})" for v in altre[:8]) + ".")
    if in_vendita:
        righe.append(f"Ancora in vendita online: {', '.join(in_vendita)}. "
                     + ("L'online automatico è attivo e li sta ricontrollando."
                        if modo == "attivo" else
                        f"L'online automatico è «{modo}»: NON chiude da solo, chiudi tu dall'ingranaggio di Servizio."))
    else:
        righe.append("Online già chiuso su tutti gli orari di questo turno.")
    righe.append("Decidi tu: spostare un tavolo, proporre un altro orario o avvisare il cliente.")

    from app.services.notifiche_service import crea_notifica
    n = 0
    for ruolo in _ruoli(cfg):
        try:
            crea_notifica(tipo=TIPO, titolo=titolo, messaggio="\n".join(righe),
                          link=f"/prenotazioni/planning/{data}", icona="🚨", urgenza="urgente",
                          modulo="prenotazioni", entity_id=pren_id, dest_ruolo=ruolo)
            n += 1
        except Exception:  # noqa: BLE001
            logger.exception("Campanello senza posto %s fallito", pren_id)
    return n


def controlla_sicuro(pren_id: Optional[int]) -> None:
    """Versione che non solleva mai: si chiama dalla sincronizzazione."""
    if not pren_id:
        return
    try:
        controlla(int(pren_id))
    except Exception as e:  # noqa: BLE001
        logger.warning("avviso senza posto #%s: %s", pren_id, e)
