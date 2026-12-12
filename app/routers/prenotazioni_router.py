# ============================================================
# FILE: app/routers/prenotazioni_router.py
# Router Prenotazioni — TRGB Gestionale (Fase 1: Agenda)
# ============================================================

# @version: v1.0-prenotazioni-router
# -*- coding: utf-8 -*-
"""
Router Prenotazioni — TRGB Gestionale

Fase 1 — Agenda:
- Planning giornaliero (pranzo + cena)
- CRUD prenotazioni manuali
- Cambio stato rapido
- Riepilogo settimanale
- Mini-calendario con conteggi
- Configurazione (slot, capienza, template)
- Autocomplete clienti per form

Autenticazione:
- Tutti gli endpoint richiedono utente loggato (JWT).
"""

from __future__ import annotations

import json
import logging
import secrets
import sqlite3
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.models.clienti_db import get_clienti_conn, init_clienti_db
from app.services.auth_service import get_current_user
from app.utils.whatsapp import build_wa_link, fill_template
from app.services.prenotazioni_doppioni_service import doppioni_del_giorno
from app.services import prenotazioni_fasce_service as fasce_srv
from app.services import prenotazioni_sale_service as sale_srv
from app.services import prenotazioni_tavoli_service as tavoli_srv
from app.services import prenotazioni_stati as stati_srv
# Iscrive l'ascoltatore del calendario chiusure: chiudi un turno in Vendite › Chiusure
# → fasce chiuse in TRGB e online chiuso su TheFork (2026-11-19)
from app.services import prenotazioni_chiusure_service  # noqa: F401

logger = logging.getLogger("trgb.prenotazioni")

from app.services.permessi import richiede_ruoli, solo_admin, verifica_ruoli

# PERMESSI (2026-09-01, M.G) — prenotazioni
# Erano aperti nome e telefono dei prenotati e la DELETE della prenotazione.
# Ruoli da modules.json (`prenotazioni`): admin, sala, sommelier (+superadmin implicito),
# PIU' `contabile`: la scheda preventivo (`/clienti/preventivi/:id`, modulo clienti,
# che include il contabile) chiama `GET /prenotazioni/clienti/search` per la ricerca
# cliente. Non e' un allargamento reale: il contabile vede gia' gli stessi nominativi
# e telefoni dal modulo Clienti. Togliendolo si rompe la ricerca dentro il preventivo.
# Contesto: docs/audit_permessi_2026-09-01.md
async def _dopo_modifica(request: Request):
    """Dopo ogni scrittura (prenotazioni, tavoli, sale, fasce): il motore ricontrolla la vendita online."""
    yield
    if request.method != "GET":
        try:
            from app.services import prenotazioni_online_auto_service as online_auto
            online_auto.ricalcola_presto()
        except Exception:  # noqa: BLE001 — mai bloccare la risposta
            logging.getLogger(__name__).exception("online automatico")


from app.services import clienti_riconosci_service as riconosci_srv   # riconoscimento cliente e persone della scheda
from app.services import thefork_invio_service as invio_tf            # TRGB fonte: invio a TheFork
from app.utils import telefono as tel_util

router = APIRouter(prefix="/prenotazioni", tags=["Prenotazioni"],
    dependencies=[
        Depends(richiede_ruoli("admin", "sala", "sommelier", "capo_sala", "contabile", cosa="prenotazioni")),
        Depends(_dopo_modifica),
    ],
)

# Inizializza DB (crea tabelle se mancanti)
init_clienti_db()


# ============================================================
# HELPERS
# ============================================================

# Stati e passaggi permessi: tabella prenotazioni_stati (mig 232, 2026-11-13),
# letta dal servizio. STATI_VALIDI resta come elenco di riferimento (descrizione
# dello strumento del connettore); la validazione vera usa stati_srv.codici().
STATI_VALIDI = {s[0] for s in stati_srv.DEFAULT_STATI}


def _sql_non_occupano() -> str:
    """('CANCELED','NO_SHOW','REFUSED','WAITLIST'): stati che non tengono il tavolo."""
    return stati_srv.sql_in(stati_srv.non_occupano())


def _get_config(conn) -> Dict[str, str]:
    """Legge tutta la configurazione prenotazioni come dict."""
    rows = conn.execute("SELECT chiave, valore FROM prenotazioni_config").fetchall()
    return {r["chiave"]: r["valore"] for r in rows}


def _calcola_turno(ora: str, soglia: str = "15:00") -> str:
    """Determina se e' pranzo o cena dall'orario."""
    if not ora:
        return "cena"
    ora_clean = ora[:5]  # "20:00:00" → "20:00"
    return "pranzo" if ora_clean < soglia else "cena"


def _turni_chiusi(config: Dict[str, str], data: str) -> Dict[str, str]:
    """{turno: motivo} chiusi quel giorno: calendario chiusure (Vendite › Chiusure)
    + giorno di chiusura delle prenotazioni. Stessa regola del sito. — 2026-11-19"""
    from app.services.prenotazioni_sito_service import turni_chiusi_motivi
    try:
        return turni_chiusi_motivi(config, date.fromisoformat(str(data)[:10]))
    except ValueError:
        return {}


def _blocca_se_chiuso(config: Dict[str, str], data: str, turno: str) -> None:
    """Turno chiuso = niente prenotazioni inserite a mano (scelta di Marco, 2026-11-19).
    Le prenotazioni che arrivano da TheFork entrano lo stesso: le decide TheFork."""
    motivo = _turni_chiusi(config, data).get(turno)
    if motivo is not None:
        from app.services import calendario_chiusure
        raise HTTPException(
            status_code=409,
            detail=calendario_chiusure.descrivi(data, turno, motivo)
            + ": non si inseriscono prenotazioni. Per riaprirlo: Vendite › Chiusure.",
        )


def _backfill_turno_fonte(conn, soglia: str = "15:00"):
    """Backfill turno e fonte per prenotazioni esistenti (una tantum)."""
    # Backfill turno
    cur = conn.execute(
        "SELECT id, ora_pasto FROM clienti_prenotazioni WHERE turno IS NULL LIMIT 5000"
    )
    rows = cur.fetchall()
    if rows:
        for r in rows:
            turno = _calcola_turno(r["ora_pasto"], soglia)
            conn.execute(
                "UPDATE clienti_prenotazioni SET turno = ? WHERE id = ?",
                (turno, r["id"]),
            )
        logger.info(f"Backfill turno: {len(rows)} prenotazioni aggiornate")

    # Backfill fonte
    cur = conn.execute(
        "SELECT id, canale, prenotato_da FROM clienti_prenotazioni WHERE fonte IS NULL LIMIT 5000"
    )
    rows = cur.fetchall()
    if rows:
        for r in rows:
            if r["prenotato_da"] and "TheFork" in (r["prenotato_da"] or ""):
                fonte = "thefork"
            elif r["canale"] and "Booking" in (r["canale"] or ""):
                fonte = "widget"
            else:
                fonte = "thefork"  # storico importato = thefork
            conn.execute(
                "UPDATE clienti_prenotazioni SET fonte = ? WHERE id = ?",
                (fonte, r["id"]),
            )
        logger.info(f"Backfill fonte: {len(rows)} prenotazioni aggiornate")

    conn.commit()


def _bollino_cliente(item: Dict[str, Any], soglia_frequente: int) -> Optional[str]:
    """Come TheFork Manager: prima visita / occasionale / frequente (visite PRIMA di quel giorno)."""
    if not item.get("cliente_id"):
        return None
    v = item.get("visite_precedenti") or 0
    if v == 0:
        return "prima"
    return "frequente" if v >= soglia_frequente else "occasionale"


def _minuti(hhmm: Optional[str]) -> Optional[int]:
    try:
        h, m = str(hhmm)[:5].split(":")
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def durata_tavolo(config: Dict[str, str], turno: str, data: str) -> int:
    """Minuti di occupazione di un tavolo: cena; pranzo, o pranzo «lungo» nei giorni scelti (sab/dom)."""
    def _n(k, d):
        try:
            return int(config.get(k) or d)
        except ValueError:
            return d
    if turno == "pranzo" and data:
        try:
            giorni = json.loads(config.get("giorni_pranzo_lungo") or "[5,6]")
            if date.fromisoformat(data[:10]).weekday() in giorni:
                return _n("durata_pranzo_lungo", 120)
        except (ValueError, TypeError):
            pass
    return _n(f"durata_{turno}", _n("durata_media_tavolo_min", 90))


def _timeline_turno(prenotazioni: List[Dict[str, Any]], config: Dict[str, str], turno: str) -> List[Dict[str, Any]]:
    """
    Occupazione della sala per orario (come la barra in alto di TheFork Manager):
    per ogni slot, coperti e tavoli delle prenotazioni attive in sala in quel
    momento (dall'ora di arrivo per la durata media del turno, da config).
    Slot = quelli in config + gli orari di arrivo reali.
    """
    non_occ = stati_srv.non_occupano()  # anche «In opzione» tiene il tavolo; la lista d'attesa no
    attive = [p for p in prenotazioni if p.get("stato") not in non_occ
              and _minuti(p.get("ora_pasto")) is not None]
    data = (attive[0].get("data_pasto") if attive else None) or ""
    slot_cfg = fasce_srv.slot_del_giorno(config, turno, data or None)   # anche gli orari in più del giorno
    durata_base = durata_tavolo(config, turno, data)
    try:
        soglia_gruppo = int(config.get("gruppo_turno_intero") or 10)
    except ValueError:
        soglia_gruppo = 10

    def _durata(p):  # durata propria della prenotazione (mig 249); i gruppi grandi non girano: tutto il turno
        if p.get("durata_min"):
            return int(p["durata_min"])
        return 24 * 60 if (p.get("pax") or 0) >= soglia_gruppo else durata_base

    orari = {m for m in (_minuti(x) for x in slot_cfg) if m is not None}
    orari |= {_minuti(p["ora_pasto"]) // 15 * 15 for p in attive}  # arrivi sul quarto d'ora
    out = []
    for m in sorted(orari):
        in_sala = [p for p in attive if _minuti(p["ora_pasto"]) <= m < _minuti(p["ora_pasto"]) + _durata(p)]
        tavoli = set()
        for p in in_sala:
            for t in str(p.get("tavolo") or "").replace(",", "+").split("+"):
                if t.strip():
                    tavoli.add(t.strip())
        out.append({
            "ora": f"{m // 60:02d}:{m % 60:02d}",
            "coperti": sum(p.get("pax") or 0 for p in in_sala),
            "prenotazioni": len(in_sala),
            "tavoli": len(tavoli),
            "arrivi": sum(p.get("pax") or 0 for p in attive if _minuti(p["ora_pasto"]) == m),
        })
    return out


# ============================================================
# PYDANTIC MODELS
# ============================================================

class MenuPrenotazione(BaseModel):
    """Il menù messo a mano sulla prenotazione (2026-12-12): da un menù della libreria (template_id) o scritto nuovo.
    Nome vuoto = togli il menù."""
    template_id: Optional[int] = None
    nome: Optional[str] = Field(default=None, max_length=120)
    prezzo: Optional[str] = Field(default=None, max_length=60)
    testo: Optional[str] = Field(default=None, max_length=4000)
    salva_libreria: bool = False   # menù nuovo: entra anche nella libreria dei preventivi (solo admin, come la libreria)


def _menu_in_libreria(menu: Optional[dict], user: dict) -> None:
    """Se chiesto, il menù scritto nuovo diventa un menù della libreria e la prenotazione ci si lega.
    Va chiamata prima di scrivere sulla prenotazione (la libreria apre la sua connessione)."""
    if not menu or not menu.get("salva_libreria") or menu.get("template_id") or not (menu.get("nome") or "").strip():
        return
    verifica_ruoli(user, "admin", cosa="salvare un menù nella libreria")
    from app.services import prenotazioni_menu_service as menu_srv
    menu["template_id"] = menu_srv.salva_in_libreria(menu)


class PrenotazioneCreate(BaseModel):
    cliente_id: Optional[int] = None
    data_pasto: str
    ora_pasto: str
    pax: int = Field(default=2, ge=1, le=50)
    tavolo: Optional[str] = None
    canale: str = "Telefono"
    nota_ristorante: Optional[str] = None
    nota_cliente: Optional[str] = None
    occasione: Optional[str] = None
    allergie_segnalate: Optional[str] = None
    tavolo_esterno: int = 0
    seggioloni: Optional[str] = None
    # Stato di partenza (2026-11-13): Confermata, In opzione o Lista d'attesa
    stato: str = "RECORDED"
    tenuto_fino_al: Optional[str] = None
    # Per creazione cliente al volo
    nuovo_nome: Optional[str] = None
    nuovo_cognome: Optional[str] = None
    nuovo_telefono: Optional[str] = None
    nuovo_email: Optional[str] = None
    # 2026-11-26: prefisso scelto nel form, chi prenota se non è il titolare della scheda
    nuovo_prefisso: Optional[str] = None
    nuovo_lingua: Optional[str] = None
    nuovo_titolo: Optional[str] = None
    # Durata propria di questa prenotazione, in minuti (vuoto = la regola del turno)
    durata_min: Optional[int] = Field(default=None, ge=0, le=1440)
    persona_nome: Optional[str] = None
    persona_relazione: Optional[str] = None
    # Menù particolare del giorno (2026-11-29): 'menu' | 'carta' (vuoto = come vuole la regola del giorno)
    menu_scelta: Optional[str] = None
    # 2026-11-30: se c'è, la prenotazione resta solo in TRGB e questo è il perché (lo si legge sul segno
    # «solo TRGB» del Planning). Lo usa la Comanda per i tavoli aperti senza prenotazione.
    solo_trgb: Optional[str] = Field(default=None, max_length=200)
    # 2026-12-12: menù messo a mano (libreria o nuovo). Se il giorno ha il suo menù particolare e lo si è scelto, vale quello.
    menu: Optional[MenuPrenotazione] = None


class PersonaReq(BaseModel):
    nome: str
    relazione: Optional[str] = None


class PrenotazioneUpdate(BaseModel):
    data_pasto: Optional[str] = None
    ora_pasto: Optional[str] = None
    pax: Optional[int] = None
    tavolo: Optional[str] = None
    canale: Optional[str] = None
    nota_ristorante: Optional[str] = None
    nota_cliente: Optional[str] = None
    occasione: Optional[str] = None
    allergie_segnalate: Optional[str] = None
    tavolo_esterno: Optional[int] = None
    seggioloni: Optional[str] = None
    stato: Optional[str] = None
    cliente_id: Optional[int] = None
    tenuto_fino_al: Optional[str] = None   # "" = togli la data
    durata_min: Optional[int] = None       # 0 = torna alla regola del turno
    menu: Optional[MenuPrenotazione] = None   # assente = non si tocca; nome vuoto = si toglie (2026-12-12)


class StatoUpdate(BaseModel):
    stato: str
    tenuto_fino_al: Optional[str] = None   # per «In opzione»: se manca, la proposta di config


# Stati con cui può nascere una prenotazione dal form (2026-11-13)
STATI_INIZIALI = ("RECORDED", "OPTION", "WAITLIST")


def _data_ok(v: Optional[str]) -> Optional[str]:
    """AAAA-MM-GG o None; altro → 400."""
    if v is None or str(v).strip() == "":
        return None
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Data non valida: {v} (AAAA-MM-GG)")


# «In opzione» / «Lista d'attesa» valgono anche sulle prenotazioni TheFork (2026-11-13):
# la sincronizzazione non li riscrive quando TheFork dice solo «prenotata»
# (thefork_service._priorita_trgb — sul descrittivo vince TRGB).


# ============================================================
# ENDPOINT: PLANNING GIORNALIERO
# ============================================================

@router.get("/planning/{data}")
def get_planning(
    data: str,
    user: dict = Depends(get_current_user),
):
    """
    Planning completo di una giornata.
    Ritorna prenotazioni divise per turno (pranzo/cena) con dati cliente.
    """
    conn = get_clienti_conn()
    try:
        config = _get_config(conn)
        soglia = config.get("soglia_pranzo_cena", "15:00")

        # Backfill turno/fonte se servono (lazy, max 5000 per chiamata)
        _backfill_turno_fonte(conn, soglia)

        # nome / cognome usano COALESCE: preferiamo il dato CRM (aggiornabile),
        # fallback allo snapshot TheFork salvato in p.nome_ospite / p.cognome_ospite
        # (utile quando cliente_id e' NULL — vedi migrazione 068)
        rows = conn.execute("""
            SELECT
                p.id, p.cliente_id, p.data_pasto, p.ora_pasto, p.stato, p.pax,
                p.tavolo, p.canale, p.occasione, p.nota_ristorante, p.nota_cliente,
                p.data_prenotazione, p.prenotato_da, p.turno, p.fonte,
                p.allergie_segnalate, p.tavolo_esterno, p.seggioloni,
                p.menu_preset, p.degustazione, p.offerta_speciale, p.yums,
                p.menu_evento, p.preventivo_id, p.motivo_cancellazione, p.menu_nome,
                p.menu_template_id, p.menu_testo, p.menu_prezzo,
                p.thefork_booking_id, p.creato_da, p.tenuto_fino_al,
                p.persona_nome, p.thefork_invio, p.thefork_invio_nota, p.durata_min, p.riconfermata_at,
                p.nome_ospite, p.cognome_ospite,
                COALESCE(NULLIF(c.nome, ''), p.nome_ospite) AS nome,
                COALESCE(NULLIF(c.cognome, ''), p.cognome_ospite) AS cognome,
                c.nome2, c.cognome2,
                c.telefono, c.email, c.vip, c.allergie,
                c.pref_cibo, c.restrizioni_dietetiche, c.protetto,
                (SELECT COUNT(*) FROM clienti_prenotazioni
                 WHERE cliente_id = c.id AND stato IN ('SEATED','LEFT','ARRIVED','BILL'))
                    as visite_totali,
                (SELECT COUNT(*) FROM clienti_prenotazioni p2
                 WHERE p2.cliente_id = c.id AND p2.data_pasto < p.data_pasto
                   AND p2.stato IN ('SEATED','LEFT','ARRIVED','BILL'))
                    as visite_precedenti,
                -- Affidabilita' (come TheFork Manager): storico no-show e cancellazioni del cliente
                (SELECT COUNT(*) FROM clienti_prenotazioni p3
                 WHERE p3.cliente_id = c.id AND p3.id != p.id AND p3.stato = 'NO_SHOW')
                    as no_show_totali,
                (SELECT COUNT(*) FROM clienti_prenotazioni p4
                 WHERE p4.cliente_id = c.id AND p4.id != p.id AND p4.stato = 'CANCELED')
                    as cancellate_totali,
                p.reminder_inviato, p.conferma_inviata, p.reminder_at
            FROM clienti_prenotazioni p
            LEFT JOIN clienti c ON p.cliente_id = c.id
            WHERE p.data_pasto = ?
            ORDER BY p.ora_pasto, p.id
        """, (data,)).fetchall()

        pranzo = []
        cena = []
        pax_pranzo = 0
        pax_cena = 0
        senza_tavolo = 0
        # Stati dalla tabella (mig 232): «In opzione» tiene il tavolo ma i suoi coperti
        # si contano a parte (decisione di Marco 2026-11-13); la lista d'attesa non conta.
        non_occ = stati_srv.non_occupano()
        incerte = stati_srv.gruppo("incerta")
        opz = {"pranzo": [0, 0], "cena": [0, 0]}      # [prenotazioni, coperti] in opzione
        attesa = {"pranzo": [0, 0], "cena": [0, 0]}   # [prenotazioni, coperti] in lista d'attesa
        # Stessa prenotazione segnata a mano e in TheFork (nome / telefono / email)
        doppioni = doppioni_del_giorno(conn, data)
        try:
            soglia_frequente = int(config.get("cliente_frequente_visite") or 5)
        except ValueError:
            soglia_frequente = 5

        # Preventivi collegati che aspettano la conferma del cliente (2026-11-03):
        # lettura dal servizio platform, niente join col modulo preventivi
        try:
            from app.services.evento_confermato_service import preventivi_in_attesa
            attese = preventivi_in_attesa([r["id"] for r in rows])
        except Exception:  # noqa: BLE001 — il Planning non deve mai rompersi per questo
            attese = {}

        # Stelle e segmento del cliente (rank TRGB, 2026-11-16): servizio platform del modulo clienti
        try:
            from app.services.clienti_profilo_service import profili
            profilo_clienti = profili(r["cliente_id"] for r in rows if r["cliente_id"])
        except Exception:  # noqa: BLE001 — il Planning non deve mai rompersi per questo
            profilo_clienti = {}

        # Riconferma WhatsApp: «mandata» solo se l'archivio WhatsApp ha visto uscire un messaggio verso quel
        # numero dopo il tocco (Marco 2026-11-26: toccare apre WhatsApp, ma non vuol dire averla mandata).
        # Lettura dal servizio del modulo clienti; se l'archivio non c'è non si può verificare: vale il tocco.
        try:
            from app.services.clienti_whatsapp_service import ultime_uscite
            uscite_wa = ultime_uscite(conn, [r["telefono"] for r in rows if r["reminder_inviato"] and r["telefono"]])
        except Exception:  # noqa: BLE001 — il Planning non deve mai rompersi per questo
            uscite_wa = None

        for r in rows:
            item = dict(r)
            item["reminder_stato"] = _stato_riconferma(item, uscite_wa)
            item["preventivo_attesa"] = attese.get(item["id"])
            pc = profilo_clienti.get(item["cliente_id"]) if item["cliente_id"] else None
            item["profilo"] = ({k: pc[k] for k in ("segmento", "stelle_nere", "stelle_argento", "stella_oro", "attenzione")}
                               if pc else None)
            item["possibili_doppioni"] = doppioni.get(item["id"], [])
            item["bollino"] = _bollino_cliente(item, soglia_frequente)
            turno = item.get("turno") or _calcola_turno(item.get("ora_pasto"), soglia)
            item["turno"] = turno

            # Tag CRM del cliente
            if item["cliente_id"]:
                tags = conn.execute("""
                    SELECT t.nome, t.colore FROM clienti_tag t
                    JOIN clienti_tag_assoc a ON t.id = a.tag_id
                    WHERE a.cliente_id = ?
                """, (item["cliente_id"],)).fetchall()
                item["tags"] = [{"nome": t["nome"], "colore": t["colore"]} for t in tags]
            else:
                item["tags"] = []

            # Contatori
            occupa = item["stato"] not in non_occ
            if occupa and not item.get("tavolo"):
                senza_tavolo += 1
            if item["stato"] == "WAITLIST":
                attesa[turno][0] += 1
                attesa[turno][1] += item.get("pax") or 0
            elif occupa and item["stato"] in incerte:
                opz[turno][0] += 1
                opz[turno][1] += item.get("pax") or 0

            sicura = occupa and item["stato"] not in incerte
            if turno == "pranzo":
                pranzo.append(item)
                if sicura:
                    pax_pranzo += item.get("pax") or 0
            else:
                cena.append(item)
                if sicura:
                    pax_cena += item.get("pax") or 0

        chiusi = _turni_chiusi(config, data)
        return {
            "data": data,
            "pranzo": pranzo,
            "cena": cena,
            # Turni chiusi dal calendario (Vendite › Chiusure): {"cena": {"chiuso": true, "motivo": "Natale"}}
            "chiusure": {t: {"chiuso": t in chiusi, "motivo": chiusi.get(t)} for t in ("pranzo", "cena")},
            "timeline": {
                "pranzo": _timeline_turno(pranzo, config, "pranzo"),
                "cena": _timeline_turno(cena, config, "cena"),
            },
            "fasce": {
                "pranzo": fasce_srv.fasce_giorno(conn, data, "pranzo", config)["fasce"],
                "cena": fasce_srv.fasce_giorno(conn, data, "cena", config)["fasce"],
            },
            "contatori": {
                "pranzo_count": len([p for p in pranzo if p["stato"] not in non_occ and p["stato"] not in incerte]),
                "cena_count": len([c for c in cena if c["stato"] not in non_occ and c["stato"] not in incerte]),
                "pranzo_pax": pax_pranzo,
                "cena_pax": pax_cena,
                # «+ N in opzione» e lista d'attesa, a parte (2026-11-13)
                "pranzo_opzione_count": opz["pranzo"][0], "pranzo_opzione_pax": opz["pranzo"][1],
                "cena_opzione_count": opz["cena"][0], "cena_opzione_pax": opz["cena"][1],
                "pranzo_attesa_count": attesa["pranzo"][0], "pranzo_attesa_pax": attesa["pranzo"][1],
                "cena_attesa_count": attesa["cena"][0], "cena_attesa_pax": attesa["cena"][1],
                "senza_tavolo": senza_tavolo,
                # Capienza = posti dei tavoli delle sale aperte (mig 214); senza tavoli, il numero fisso
                "capienza_pranzo": _capienza_turno(conn, data, "pranzo", config),
                "capienza_cena": _capienza_turno(conn, data, "cena", config),
            },
            "sale": {
                "pranzo": sale_srv.elenco(conn, data, "pranzo"),
                "cena": sale_srv.elenco(conn, data, "cena"),
            },
            # Motore per tavoli: tavolo suggerito, chi non entra, tavoli doppi (sola lettura)
            "motore": {
                "pranzo": tavoli_srv.piano_sicuro(conn, data, "pranzo"),
                "cena": tavoli_srv.piano_sicuro(conn, data, "cena"),
            },
        }
    finally:
        conn.close()


# ============================================================
# ENDPOINT: RIEPILOGO SETTIMANALE
# ============================================================

@router.get("/settimana/{data}")
def get_settimana(
    data: str,
    user: dict = Depends(get_current_user),
):
    """Conteggi per 7 giorni a partire dalla data (lunedi' della settimana)."""
    conn = get_clienti_conn()
    try:
        config = _get_config(conn)
        soglia = config.get("soglia_pranzo_cena", "15:00")
        # Chiusure: calendario del locale + giorno_chiusura delle prenotazioni (_turni_chiusi)

        # Calcola il lunedi' della settimana
        d = date.fromisoformat(data)
        lunedi = d - timedelta(days=d.weekday())

        giorni = []
        for i in range(7):
            giorno = lunedi + timedelta(days=i)
            giorno_str = giorno.isoformat()

            rows = conn.execute(f"""
                SELECT ora_pasto, pax, stato, turno
                FROM clienti_prenotazioni
                WHERE data_pasto = ?
                  AND stato NOT IN {_sql_non_occupano()}
            """, (giorno_str,)).fetchall()

            pax_pranzo = 0
            pax_cena = 0
            count_pranzo = 0
            count_cena = 0
            pax_opzione = 0
            incerte = stati_srv.gruppo("incerta")
            for r in rows:
                turno = r["turno"] or _calcola_turno(r["ora_pasto"], soglia)
                if r["stato"] in incerte:      # in opzione: coperti a parte
                    pax_opzione += r["pax"] or 0
                    continue
                if turno == "pranzo":
                    count_pranzo += 1
                    pax_pranzo += r["pax"] or 0
                else:
                    count_cena += 1
                    pax_cena += r["pax"] or 0

            chiusi = _turni_chiusi(config, giorno_str)
            giorni.append({
                "data": giorno_str,
                "giorno_settimana": giorno.weekday(),  # 0=lun
                "chiuso": len(chiusi) == 2,
                "pranzo_chiuso": "pranzo" in chiusi,
                "cena_chiuso": "cena" in chiusi,
                "motivo_chiusura": next((m for m in chiusi.values() if m), None),
                "pranzo_count": count_pranzo,
                "pranzo_pax": pax_pranzo,
                "cena_count": count_cena,
                "cena_pax": pax_cena,
                "opzione_pax": pax_opzione,
            })

        return {"lunedi": lunedi.isoformat(), "giorni": giorni}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: MESE (al posto della vista settimanale, 2026-11-26)
# ============================================================

@router.get("/mese/{anno}/{mese}")
def get_mese(anno: int, mese: int, user: dict = Depends(get_current_user)):
    """
    Il mese a colpo d'occhio: per ogni giorno (dal lunedì della prima settimana alla
    domenica dell'ultima) prenotazioni e coperti di pranzo e cena, capienza del turno,
    coperti in opzione e chiusure. Stessi conti della vecchia vista settimanale.
    """
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="il mese delle prenotazioni")
    if not (1 <= mese <= 12) or not (2000 <= anno <= 2100):
        raise HTTPException(status_code=400, detail="Mese non valido")
    conn = get_clienti_conn()
    try:
        config = _get_config(conn)
        soglia = config.get("soglia_pranzo_cena", "15:00")
        primo = date(anno, mese, 1)
        ultimo = (date(anno + (mese == 12), mese % 12 + 1, 1) - timedelta(days=1))
        inizio = primo - timedelta(days=primo.weekday())
        fine = ultimo + timedelta(days=6 - ultimo.weekday())
        incerte = stati_srv.gruppo("incerta")
        per_giorno: Dict[str, Dict[str, int]] = {}
        for r in conn.execute(f"""
            SELECT data_pasto, ora_pasto, pax, stato, turno FROM clienti_prenotazioni
            WHERE data_pasto BETWEEN ? AND ? AND stato NOT IN {_sql_non_occupano()}
        """, (inizio.isoformat(), fine.isoformat())):
            g = per_giorno.setdefault(r["data_pasto"], {"pranzo_count": 0, "pranzo_pax": 0, "cena_count": 0,
                                                        "cena_pax": 0, "opzione_pax": 0})
            if r["stato"] in incerte:      # in opzione: coperti a parte
                g["opzione_pax"] += r["pax"] or 0
                continue
            turno = r["turno"] or _calcola_turno(r["ora_pasto"], soglia)
            turno = "pranzo" if turno == "pranzo" else "cena"
            g[f"{turno}_count"] += 1
            g[f"{turno}_pax"] += r["pax"] or 0
        giorni = []
        d = inizio
        while d <= fine:
            ds = d.isoformat()
            chiusi = _turni_chiusi(config, ds)
            conti = per_giorno.get(ds, {})
            giorni.append({
                "data": ds, "nel_mese": d.month == mese,
                "chiuso": len(chiusi) == 2,
                "pranzo_chiuso": "pranzo" in chiusi, "cena_chiuso": "cena" in chiusi,
                "motivo_chiusura": next((m for m in chiusi.values() if m), None),
                "pranzo_count": conti.get("pranzo_count", 0), "pranzo_pax": conti.get("pranzo_pax", 0),
                "cena_count": conti.get("cena_count", 0), "cena_pax": conti.get("cena_pax", 0),
                "opzione_pax": conti.get("opzione_pax", 0),
                "capienza_pranzo": _capienza_turno(conn, ds, "pranzo", config),
                "capienza_cena": _capienza_turno(conn, ds, "cena", config),
            })
            d += timedelta(days=1)
        nel_mese = [g for g in giorni if g["nel_mese"]]
        return {"anno": anno, "mese": mese, "giorni": giorni,
                "totale_prenotazioni": sum(g["pranzo_count"] + g["cena_count"] for g in nel_mese),
                "totale_coperti": sum(g["pranzo_pax"] + g["cena_pax"] for g in nel_mese)}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: MINI-CALENDARIO
# ============================================================

@router.get("/calendario/{anno}/{mese}")
def get_calendario(
    anno: int,
    mese: int,
    user: dict = Depends(get_current_user),
):
    """Conteggi giornalieri per un mese intero (per mini-calendario)."""
    conn = get_clienti_conn()
    try:
        config = _get_config(conn)
        capienza_pranzo = int(config.get("capienza_pranzo", 35))
        capienza_cena = int(config.get("capienza_cena", 50))

        prefix = f"{anno:04d}-{mese:02d}"
        rows = conn.execute(f"""
            SELECT data_pasto, COUNT(*) as n, SUM(pax) as pax_tot
            FROM clienti_prenotazioni
            WHERE data_pasto LIKE ? || '%'
              AND stato NOT IN {_sql_non_occupano()}
            GROUP BY data_pasto
        """, (prefix,)).fetchall()

        giorni = {}
        for r in rows:
            pax = r["pax_tot"] or 0
            capienza = capienza_pranzo + capienza_cena
            saturazione = min(pax / capienza, 1.0) if capienza > 0 else 0
            giorni[r["data_pasto"]] = {
                "count": r["n"],
                "pax": pax,
                "saturazione": round(saturazione, 2),
            }

        # Turni chiusi del mese: {"2026-12-25": ["cena"]} (giorno intero = tutti e due)
        chiusi = {}
        g = date(anno, mese, 1)
        while g.month == mese:
            tc = _turni_chiusi(config, g.isoformat())
            if tc:
                chiusi[g.isoformat()] = sorted(tc)
            g += timedelta(days=1)

        return {"anno": anno, "mese": mese, "giorni": giorni, "chiusi": chiusi}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: CREA PRENOTAZIONE
# ============================================================

@router.post("/")
def crea_prenotazione(
    req: PrenotazioneCreate,
    user: dict = Depends(get_current_user),
):
    """Inserisce una nuova prenotazione dal form (e da walk-in e connettore, che passano di qui).
    I passi sono quelli del percorso unico, gli stessi del sito (2026-11-27):
    app/services/prenotazioni_inserimento_service.py."""
    from app.services import prenotazioni_inserimento_service as ins
    dati = req.model_dump() if hasattr(req, "model_dump") else req.dict()
    menu_mano = dati.pop("menu", None)
    dati["tenuto_fino_al"] = _data_ok(req.tenuto_fino_al)
    try:
        r = ins.inserisci(dati, ins.OPERATORE, autore=user.get("username", "staff"))
    except ins.Rifiutata as e:
        raise HTTPException(status_code=e.http, detail=e.messaggio)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Errore creazione prenotazione")
        raise HTTPException(status_code=500, detail=str(e))
    # Menù messo a mano (2026-12-12): dopo l'inserimento, e solo se non c'è già il menù particolare del giorno
    if menu_mano and (menu_mano.get("nome") or "").strip() and not r.get("menu"):
        from app.services import prenotazioni_menu_service as menu_srv
        try:
            _menu_in_libreria(menu_mano, user)
        except Exception as e:  # noqa: BLE001 — la prenotazione c'è già: il menù resta solo su di lei
            logger.warning("Menù non salvato in libreria: %s", e)
        conn = get_clienti_conn()
        try:
            menu_srv.metti_su_prenotazione(conn, r["id"], menu_mano)
            conn.commit()
        except Exception as e:  # noqa: BLE001 — la prenotazione c'è: il menù si rimette da «Modifica»
            logger.warning("Menù non scritto sulla prenotazione %s: %s", r["id"], e)
            r["avvisi"] = [*(r.get("avvisi") or []), {"codice": "menu_non_scritto", "testo": "Il menù non è stato scritto: rimettilo da «Modifica»."}]
        finally:
            conn.close()
    return {
        "id": r["id"],
        "cliente_id": r["cliente_id"],
        "message": "Prenotazione creata",
        "thefork": r["thefork"],
        "avvisi": r["avvisi"],
    }


# ============================================================
# ENDPOINT: MENÙ PARTICOLARI (2026-11-29, mig 259)
# ============================================================

class MenuGiornoReq(BaseModel):
    data: str
    turno: str
    menu_id: int
    modo: str = "solo"
    note: Optional[str] = None


@router.get("/menu-giorni/")
def menu_giorni_elenco(da: Optional[str] = None, user: dict = Depends(get_current_user)):
    """Le date con un menù particolare (da oggi, se non si dice altro) e la libreria per sceglierli."""
    from app.services import prenotazioni_menu_service as menu_srv
    conn = get_clienti_conn()
    try:
        return {"giorni": menu_srv.elenco(conn, da or date.today().isoformat()), "libreria": menu_srv.libreria()}
    finally:
        conn.close()


@router.get("/menu-libreria/")
def menu_libreria_per_form(user: dict = Depends(get_current_user)):
    """I menù della libreria dei preventivi coi piatti in testo: il form li copia sulla prenotazione (2026-12-12)."""
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="i menù per le prenotazioni")
    from app.services import prenotazioni_menu_service as menu_srv
    return {"menu": menu_srv.libreria_per_form()}


@router.get("/menu-giorni/{data}/{turno}")
def menu_giorno(data: str, turno: str, user: dict = Depends(get_current_user)):
    """Il menù particolare di quel giorno e turno (per il form), o null."""
    from app.services import prenotazioni_menu_service as menu_srv
    conn = get_clienti_conn()
    try:
        return {"menu": menu_srv.del_turno(conn, data, turno)}
    finally:
        conn.close()


@router.put("/menu-giorni/", dependencies=[Depends(solo_admin(cosa="i menù particolari"))])
def menu_giorno_salva(req: MenuGiornoReq, user: dict = Depends(get_current_user)):
    from app.services import prenotazioni_menu_service as menu_srv
    conn = get_clienti_conn()
    try:
        return menu_srv.salva(conn, req.data, req.turno, req.menu_id, req.modo, req.note, user.get("username"))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Valore non valido: {e}")
    finally:
        conn.close()


@router.delete("/menu-giorni/{riga_id}", dependencies=[Depends(solo_admin(cosa="i menù particolari"))])
def menu_giorno_togli(riga_id: int, user: dict = Depends(get_current_user)):
    from app.services import prenotazioni_menu_service as menu_srv
    conn = get_clienti_conn()
    try:
        if not menu_srv.togli(conn, riga_id):
            raise HTTPException(status_code=404, detail="Menù particolare non trovato")
        return {"ok": True}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: CONFIGURAZIONE
# (PRIMA delle route con {pren_id} per evitare conflitti!)
# ============================================================

@router.get("/stati/")
def get_stati(user: dict = Depends(get_current_user)):
    """Stati delle prenotazioni con etichetta, emoji, tono, gruppi e passaggi permessi
    (tabella prenotazioni_stati, 2026-11-13). Lettura per badge, pulsanti e filtri."""
    return {"stati": stati_srv.elenco()}


@router.get("/opzioni-scadute/")
def get_opzioni_scadute(user: dict = Depends(get_current_user)):
    """Prenotazioni «In opzione» senza preventivo in attesa, col «tenuto fino al» passato o di oggi."""
    from app.services.prenotazioni_attese_service import opzioni_scadute
    items = opzioni_scadute()
    return {"totale": len(items), "items": items}


@router.get("/config")
def get_config(user: dict = Depends(get_current_user)):
    """Legge tutta la configurazione prenotazioni."""
    conn = get_clienti_conn()
    try:
        rows = conn.execute(
            "SELECT chiave, valore, descrizione FROM prenotazioni_config ORDER BY chiave"
        ).fetchall()
        return {"config": [dict(r) for r in rows]}
    finally:
        conn.close()


@router.put("/config", dependencies=[Depends(solo_admin(cosa="la configurazione delle prenotazioni"))])
async def update_config(
    request: Request,
    user: dict = Depends(get_current_user),
):
    """Aggiorna valori di configurazione. Legge il body raw per evitare problemi di validazione."""
    data = await request.json()
    conn = get_clienti_conn()
    try:
        for chiave, valore in data.items():
            conn.execute(
                "UPDATE prenotazioni_config SET valore = ? WHERE chiave = ?",
                (str(valore), chiave),
            )
        conn.commit()
        return {"message": f"{len(data)} configurazioni aggiornate"}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: AUTOCOMPLETE CLIENTI (per form prenotazione)
# ============================================================

@router.get("/clienti/search")
def search_clienti(
    q: str = Query(min_length=2),
    user: dict = Depends(get_current_user),
):
    """Cerca clienti per autocomplete (nome, cognome, telefono, email)."""
    conn = get_clienti_conn()
    try:
        like = f"%{q}%"
        rows = conn.execute("""
            SELECT
                c.id, c.nome, c.cognome, c.nome2, c.cognome2,
                c.telefono, c.email, c.vip, c.allergie,
                c.pref_cibo, c.restrizioni_dietetiche,
                (SELECT COUNT(*) FROM clienti_prenotazioni
                 WHERE cliente_id = c.id AND stato IN ('SEATED','LEFT','ARRIVED','BILL'))
                    as visite_totali
            FROM clienti c
            WHERE c.attivo = 1
              AND (
                c.nome LIKE ? OR c.cognome LIKE ?
                OR c.telefono LIKE ? OR c.email LIKE ?
                OR (c.cognome || ' ' || c.nome) LIKE ?
                OR (c.nome || ' ' || c.cognome) LIKE ?
              )
            ORDER BY visite_totali DESC, c.cognome, c.nome
            LIMIT 15
        """, (like, like, like, like, like, like)).fetchall()

        return {"clienti": [dict(r) for r in rows]}
    finally:
        conn.close()


@router.get("/carico/{data}/{turno}")
def get_carico(data: str, turno: str, user: dict = Depends(get_current_user)):
    """
    Per il form (2026-11-26, come gli orari di TheFork Manager): per ogni orario del turno
    quanti coperti arrivano a quell'ora e quanti sono in sala in quel momento, più la capienza
    e la durata di regola del turno (per proporla nel campo «Durata»).
    """
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="il carico del turno")
    if turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    conn = get_clienti_conn()
    try:
        config = _get_config(conn)
        righe = [dict(r) for r in conn.execute(
            "SELECT id, data_pasto, ora_pasto, pax, stato, tavolo, durata_min FROM clienti_prenotazioni "
            "WHERE data_pasto = ? AND turno = ?", (data, turno))]
        # Per la vista «Servizio»: da che minuto a che minuto ogni prenotazione tiene il tavolo
        # (stessa regola del motore tavoli: durata propria, gruppo = tutto il turno, altrimenti la regola)
        dur = durata_tavolo(config, turno, data)
        try:
            soglia_gruppo = int(config.get("gruppo_turno_intero") or 10)
        except ValueError:
            soglia_gruppo = 10
        non_occ = stati_srv.non_occupano()
        intervalli = {str(p["id"]): list(tavoli_srv._intervallo(p, dur, soglia_gruppo))
                      for p in righe if p.get("stato") not in non_occ and p.get("ora_pasto")}
        return {"data": data, "turno": turno, "capienza": _capienza_turno(conn, data, turno, config),
                "durata_regola": dur,
                "orari": _timeline_turno(righe, config, turno),
                "intervalli": intervalli}
    finally:
        conn.close()


@router.get("/prefissi/")
def get_prefissi(user: dict = Depends(get_current_user)):
    """Prefissi per paese per il campo telefono: i più usati fra i clienti in cima (2026-11-26)."""
    conn = get_clienti_conn()
    try:
        return tel_util.elenco_prefissi(riconosci_srv.prefissi_frequenti(conn))
    finally:
        conn.close()


@router.get("/clienti/riconosci")
def riconosci_cliente(
    telefono: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    prefisso: Optional[str] = Query(None),
    user: dict = Depends(get_current_user),
):
    """Le schede che hanno già quel numero o quell'email, con le persone della scheda."""
    conn = get_clienti_conn()
    try:
        return riconosci_srv.riconosci(conn, telefono, email, prefisso)
    finally:
        conn.close()


@router.get("/clienti/thefork")
def cliente_su_thefork(
    telefono: Optional[str] = Query(None),
    prefisso: Optional[str] = Query(None),
    user: dict = Depends(get_current_user),
):
    """Il cliente che TheFork conosce con quel numero, con le sue prossime prenotazioni (Régis, 2026-11-28).
    Per il form: chi non è nelle nostre schede ma è su TheFork arriva con nome ed email già pronti.
    Non solleva: se TheFork non risponde torna «trovato: false» con l'errore."""
    from app.services import thefork_service as tf
    numero = tel_util.normalizza(telefono, prefisso)
    out: Dict[str, Any] = {"numero": numero, "trovato": False}
    if not numero or not tf.credenziali_presenti():
        return out
    try:
        r = tf.cerca_cliente_per_telefono(numero)
    except (tf.TheForkErroreAPI, tf.TheForkNonConfigurato) as e:
        logging.getLogger(__name__).warning("cliente TheFork per telefono: %s", e)
        return {**out, "errore": str(e)[:160]}
    if not r:
        return out
    conn = get_clienti_conn()
    try:
        scheda = conn.execute(
            "SELECT id, nome, cognome, telefono, email FROM clienti WHERE thefork_id = ? AND attivo = 1",
            (r.get("customerUuid"),)).fetchone()
        prossime = []
        for p in (r.get("nextReservationsList") or [])[:10]:
            dt = tf._ora_locale(p.get("mealDate"))
            riga = conn.execute(
                "SELECT id, stato FROM clienti_prenotazioni WHERE thefork_booking_id = ?",
                (p.get("reservationUuid"),)).fetchone()
            prossime.append({
                "data": dt.strftime("%Y-%m-%d") if dt else None, "ora": dt.strftime("%H:%M") if dt else None,
                "stato": p.get("status"), "prenotazione_id": riga["id"] if riga else None,
            })
    finally:
        conn.close()
    return {
        **out, "trovato": True,
        "cliente": {
            "uuid": r.get("customerUuid"), "nome": (r.get("firstName") or "").strip(),
            "cognome": (r.get("lastName") or "").strip(), "telefono": r.get("phone"),
            # l'email di servizio (nostra) per il form è come se non ci fosse
            "email": invio_tf.email_vera((r.get("email") or "").strip() or None),
        },
        "scheda": dict(scheda) if scheda else None,
        "prossime": prossime,
    }


@router.get("/clienti/{cliente_id}/persone")
def get_persone(cliente_id: int, user: dict = Depends(get_current_user)):
    conn = get_clienti_conn()
    try:
        return {"persone": riconosci_srv.persone(conn, cliente_id)}
    finally:
        conn.close()


@router.post("/clienti/{cliente_id}/persone")
def aggiungi_persona(cliente_id: int, req: PersonaReq, user: dict = Depends(get_current_user)):
    """Aggiunge alla scheda una persona che prenota con lo stesso numero (moglie, figlio, segreteria…)."""
    if not req.nome.strip():
        raise HTTPException(status_code=400, detail="Serve il nome")
    conn = get_clienti_conn()
    try:
        if not conn.execute("SELECT 1 FROM clienti WHERE id = ?", (cliente_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Cliente non trovato")
        pid = riconosci_srv.aggiungi_persona(conn, cliente_id, req.nome, req.relazione, user.get("username"))
        conn.commit()
        return {"id": pid, "persone": riconosci_srv.persone(conn, cliente_id)}
    finally:
        conn.close()


@router.delete("/clienti/{cliente_id}/persone/{persona_id}")
def togli_persona(cliente_id: int, persona_id: int, user: dict = Depends(get_current_user)):
    conn = get_clienti_conn()
    try:
        riconosci_srv.togli_persona(conn, cliente_id, persona_id)
        conn.commit()
        return {"persone": riconosci_srv.persone(conn, cliente_id)}
    finally:
        conn.close()


@router.post("/{pren_id}/thefork/riprova")
def riprova_thefork(pren_id: int, user: dict = Depends(get_current_user)):
    """Riprova subito a mandare a TheFork una prenotazione «da mandare» o rifiutata."""
    conn = get_clienti_conn()
    try:
        if not invio_tf.attivo(conn):
            raise HTTPException(status_code=409, detail="L'invio a TheFork è spento (Impostazioni › TheFork)")
        return invio_tf.invia(conn, pren_id)
    finally:
        conn.close()


# ============================================================
# ENDPOINT: TAVOLI (lista per dropdown — Fase 1 base)
# ============================================================

@router.get("/tavoli")
def get_tavoli(user: dict = Depends(get_current_user)):
    """Lista tavoli attivi per dropdown assegnazione."""
    conn = get_clienti_conn()
    try:
        rows = conn.execute("""
            SELECT *
            FROM tavoli
            WHERE attivo = 1
            ORDER BY ordine, zona, nome
        """).fetchall()

        combinazioni = conn.execute("""
            SELECT *
            FROM tavoli_combinazioni
            ORDER BY uso_frequente DESC, nome
        """).fetchall()

        return {
            "tavoli": [dict(r) for r in rows],
            "combinazioni": [dict(r) for r in combinazioni],
            "elementi": _elementi_piantina(conn),
            "sale": _sale(conn),
        }
    finally:
        conn.close()


# ============================================================
# ENDPOINT: TAVOLI DISPONIBILI per data/turno
# ============================================================

@router.get("/tavoli/disponibili/{data}/{turno}")
def get_tavoli_disponibili(
    data: str,
    turno: str,
    user: dict = Depends(get_current_user),
):
    """
    Ritorna i tavoli con stato di occupazione per una data/turno.
    Utile per il dropdown tavoli nel form prenotazione.
    """
    conn = get_clienti_conn()
    try:
        # Tavoli attivi
        tavoli = _tavoli_del_turno(conn, data, turno, conn.execute("""
            SELECT * FROM tavoli WHERE attivo = 1
            ORDER BY ordine, zona, nome
        """).fetchall())

        # Prenotazioni con tavolo assegnato per questa data/turno
        occupati = conn.execute(f"""
            SELECT tavolo FROM clienti_prenotazioni
            WHERE data_pasto = ? AND turno = ?
              AND stato NOT IN {_sql_non_occupano()}
              AND tavolo IS NOT NULL AND tavolo != ''
        """, (data, turno)).fetchall()

        tavoli_occupati = set()
        for r in occupati:
            # Gestisci combinazioni "4+5" o "4,5"
            for sep in ["+", ","]:
                if sep in r["tavolo"]:
                    for t in r["tavolo"].split(sep):
                        tavoli_occupati.add(t.strip())
                    break
            else:
                tavoli_occupati.add(r["tavolo"].strip())

        blocchi = _blocchi_turno(conn, data, turno)
        result = []
        for t in tavoli:
            result.append({
                **{k: t.get(k) for k in ("id", "nome", "zona", "posti_min", "posti_max", "diviso_da")},
                "occupato": t["nome"] in tavoli_occupati,
                "bloccato": t["id"] in blocchi,
            })

        return {"tavoli": result, "data": data, "turno": turno}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: CRUD TAVOLI (Fase 2)
# ============================================================

class TavoloCreate(BaseModel):
    nome: str
    zona: str = "sala"
    posti_min: int = 2
    posti_max: int = 4
    combinabile: int = 1
    posizione_x: float = 0
    posizione_y: float = 0
    larghezza: float = 60
    altezza: float = 60
    forma: str = "rect"
    note: Optional[str] = None
    ordine: int = 0


class TavoloUpdate(BaseModel):
    nome: Optional[str] = None
    zona: Optional[str] = None
    posti_min: Optional[int] = None
    posti_max: Optional[int] = None
    combinabile: Optional[int] = None
    posizione_x: Optional[float] = None
    posizione_y: Optional[float] = None
    larghezza: Optional[float] = None
    altezza: Optional[float] = None
    forma: Optional[str] = None
    attivo: Optional[int] = None
    note: Optional[str] = None
    ordine: Optional[int] = None
    dividibile: Optional[int] = None
    nomi_meta: Optional[str] = None   # mig 216: «4, 4C» (vuoto = 4A, 4B)


class CombinazioneCreate(BaseModel):
    nome: str
    tavoli_ids: str          # JSON array di id, es. "[4,5]"
    posti: int               # posti massimi
    posti_min: Optional[int] = None
    zona: Optional[str] = None
    prolunghe: int = 0       # mig 215: quante prolunghe usa (anche con un tavolo solo)
    uso_frequente: int = 0
    note: Optional[str] = None


class LayoutSave(BaseModel):
    nome: str
    descrizione: Optional[str] = None
    tavoli_attivi: str       # JSON array di id tavoli attivi
    posizioni: Optional[str] = None  # JSON dict {id: {x,y,w,h}}


@router.post("/tavoli", dependencies=[Depends(solo_admin(cosa="l'editor tavoli"))])
def crea_tavolo(
    req: TavoloCreate,
    user: dict = Depends(get_current_user),
):
    """Crea un nuovo tavolo."""
    conn = get_clienti_conn()
    try:
        cur = conn.execute("""
            INSERT INTO tavoli (nome, zona, posti_min, posti_max, combinabile,
                                posizione_x, posizione_y, larghezza, altezza,
                                forma, note, ordine)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            req.nome, req.zona, req.posti_min, req.posti_max, req.combinabile,
            req.posizione_x, req.posizione_y, req.larghezza, req.altezza,
            req.forma, req.note, req.ordine,
        ))
        conn.commit()
        return {"id": cur.lastrowid, "message": f"Tavolo '{req.nome}' creato"}
    except Exception as e:
        if "UNIQUE" in str(e):
            raise HTTPException(status_code=400, detail=f"Tavolo '{req.nome}' esiste gia'")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.put("/tavoli/{tavolo_id}", dependencies=[Depends(solo_admin(cosa="l'editor tavoli"))])
def modifica_tavolo(
    tavolo_id: int,
    req: TavoloUpdate,
    user: dict = Depends(get_current_user),
):
    """Modifica un tavolo esistente."""
    conn = get_clienti_conn()
    try:
        existing = conn.execute("SELECT id FROM tavoli WHERE id = ?", (tavolo_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Tavolo non trovato")

        updates = []
        values = []
        campi = req.dict(exclude_none=True)
        if "nomi_meta" in campi:
            parti = [x.strip() for x in campi["nomi_meta"].split(",") if x.strip()]
            if campi["nomi_meta"].strip() and len(parti) != 2:
                raise HTTPException(status_code=400, detail="Nomi delle metà: due nomi separati da virgola, es. «4, 4C»")
            campi["nomi_meta"] = ", ".join(parti) or None
        for field, value in campi.items():
            updates.append(f"{field} = ?")
            values.append(value)

        if not updates:
            return {"message": "Nessuna modifica"}

        values.append(tavolo_id)
        conn.execute(f"UPDATE tavoli SET {', '.join(updates)} WHERE id = ?", values)
        conn.commit()
        return {"message": "Tavolo aggiornato", "id": tavolo_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.put("/tavoli/batch/posizioni", dependencies=[Depends(solo_admin(cosa="l'editor tavoli"))])
async def aggiorna_posizioni_batch(
    request: Request,
    user: dict = Depends(get_current_user),
):
    """Aggiorna posizioni di piu' tavoli in un colpo (drag & drop editor)."""
    data = await request.json()
    # data = { "tavoli": [ {"id": 1, "posizione_x": 100, "posizione_y": 200, ...}, ... ] }
    conn = get_clienti_conn()
    try:
        count = 0
        for t in data.get("tavoli", []):
            tid = t.get("id")
            if not tid:
                continue
            conn.execute("""
                UPDATE tavoli SET posizione_x = ?, posizione_y = ?,
                    larghezza = ?, altezza = ?
                WHERE id = ?
            """, (
                t.get("posizione_x", 0), t.get("posizione_y", 0),
                t.get("larghezza", 60), t.get("altezza", 60),
                tid,
            ))
            count += 1
        for e in data.get("elementi", []):
            if not e.get("id"):
                continue
            conn.execute("""
                UPDATE tavoli_elementi SET posizione_x = ?, posizione_y = ?, larghezza = ?, altezza = ?
                WHERE id = ?
            """, (e.get("posizione_x", 0), e.get("posizione_y", 0),
                  e.get("larghezza", 60), e.get("altezza", 60), e["id"]))
        conn.commit()
        return {"message": f"{count} tavoli aggiornati"}
    finally:
        conn.close()


@router.delete("/tavoli/{tavolo_id}", dependencies=[Depends(solo_admin(cosa="l'editor tavoli"))])
def disattiva_tavolo(
    tavolo_id: int,
    user: dict = Depends(get_current_user),
):
    """Disattiva un tavolo (non lo cancella, lo rende inattivo)."""
    conn = get_clienti_conn()
    try:
        conn.execute("UPDATE tavoli SET attivo = 0 WHERE id = ?", (tavolo_id,))
        conn.commit()
        return {"message": "Tavolo disattivato", "id": tavolo_id}
    finally:
        conn.close()


# ============================================================
# FASCE ORARIE DEL SERVIZIO (2026-10-16, mig 195)
# ============================================================
# «Modifica servizio › Andamento per fascia oraria» di TheFork Manager, deciso
# in TRGB: apertura e limiti per fascia; la vendita online va anche su TheFork.

RUOLI_FASCE = ("admin", "sala", "capo_sala")  # capo_sala dal 2026-11-09


def _turno_valido(turno: str) -> str:
    if turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    return turno


@router.get("/fasce/{data}/{turno}")
def get_fasce(data: str, turno: str, user: dict = Depends(get_current_user)):
    conn = get_clienti_conn()
    try:
        from app.services import prenotazioni_online_auto_service as online_auto
        cfg = fasce_srv._config(conn)
        modo = online_auto.modo(cfg)
        if modo == "prova":  # in prova il calcolo è innocuo: lo rifacciamo per mostrarlo fresco
            try:
                online_auto.applica(conn, data, _turno_valido(turno), cfg)
            except Exception:  # noqa: BLE001
                logging.getLogger(__name__).exception("online automatico")
        out = fasce_srv.fasce_giorno(conn, data, _turno_valido(turno))
        out["registro"] = fasce_srv.registro(conn, data)
        out["online_automatico"] = modo
        return out
    finally:
        conn.close()


@router.put("/fasce/{data}/{turno}")
async def put_fasce(data: str, turno: str, request: Request, user: dict = Depends(get_current_user)):
    """
    Body: {"ore": ["20:00", ...], e uno o più fra "aperta", "online_aperta" (bool),
    "max_coperti", "max_online" (intero, null = default del turno)}.
    """
    verifica_ruoli(user, *RUOLI_FASCE, cosa="la gestione delle fasce orarie")
    corpo = await request.json()
    ore = corpo.pop("ore", None) or []
    # «solo_trgb»: allineamento a fasce già fermate su TheFork Manager — niente comando a TheFork (2026-11-27)
    solo_trgb = bool(corpo.pop("solo_trgb", False))
    motivo = (corpo.pop("motivo", None) or None) if solo_trgb else None
    conn = get_clienti_conn()
    try:
        out = fasce_srv.imposta_fasce(conn, data, _turno_valido(turno), ore, corpo, user.get("username"),
                                      motivo=motivo, solo_trgb=solo_trgb)
        out["registro"] = fasce_srv.registro(conn, data)
        return out
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.get("/fasce/{data}/{turno}/confronto-thefork")
def get_confronto_thefork(data: str, turno: str, user: dict = Depends(get_current_user)):
    """Avviso, non blocco (Marco 2026-11-27): le fasce che in TRGB risultano aperte online ma su TheFork
    non sono prenotabili (fermate da TheFork Manager, o al completo), e quelle chiuse in TRGB ma prenotabili lì."""
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="il confronto con TheFork")
    conn = get_clienti_conn()
    try:
        return fasce_srv.confronto_thefork(conn, data, _turno_valido(turno))
    finally:
        conn.close()


@router.get("/fasce/{data}/{turno}/thefork")
def get_fasce_thefork(data: str, turno: str, coperti: int = Query(default=2, ge=1, le=50),
                      user: dict = Depends(get_current_user)):
    """Cosa vede oggi un cliente su TheFork: gli orari prenotabili online per N persone."""
    verifica_ruoli(user, *RUOLI_FASCE, cosa="la gestione delle fasce orarie")
    _turno_valido(turno)
    from app.services import thefork_service as tf
    try:
        return {"data": data, "coperti": coperti, "prenotabili": tf.fasce_prenotabili_online(data, coperti)}
    except tf.TheForkNonConfigurato as e:
        raise HTTPException(status_code=503, detail=str(e))
    except tf.TheForkErroreAPI as e:
        raise HTTPException(status_code=502, detail=f"TheFork: {e}")


# ============================================================
# SALE APERTE per giorno e turno (2026-10-28, mig 214)
# ============================================================

def _capienza_turno(conn, data: str, turno: str, config: Dict[str, str]) -> int:
    c = sale_srv.capienza(conn, data, turno)
    if c is None:
        try:
            return int(config.get(f"capienza_{turno}") or 0)
        except ValueError:
            return 0
    return c


class SalaDefault(BaseModel):
    aperta: bool


class SalaGiorno(BaseModel):
    data: str
    turno: str
    aperta: Optional[bool] = None   # None = torna al default


@router.get("/sale")
def get_sale(data: Optional[str] = Query(None), turno: Optional[str] = Query(None),
             user: dict = Depends(get_current_user)):
    conn = get_clienti_conn()
    try:
        return {"sale": sale_srv.elenco(conn, data, turno)}
    finally:
        conn.close()


# Motore per tavoli (2026-10-29): tavolo suggerito e «entra o no» — sola lettura, solo TRGB
@router.get("/motore/piano")
def get_motore_piano(data: str = Query(...), turno: str = Query(...), user: dict = Depends(get_current_user)):
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="i tavoli suggeriti")
    conn = get_clienti_conn()
    try:
        return tavoli_srv.piano(conn, data, turno)
    finally:
        conn.close()


@router.get("/motore/verifica")
def get_motore_verifica(data: str = Query(...), turno: str = Query(...), pax: int = Query(..., ge=1),
                        ora: str = Query(...), escludi_id: Optional[int] = Query(None),
                        durata: Optional[int] = Query(None, ge=15, le=1440),
                        user: dict = Depends(get_current_user)):
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="la disponibilità dei tavoli")
    conn = get_clienti_conn()
    try:
        return tavoli_srv.verifica(conn, data, turno, pax, ora, escludi_id, durata)
    finally:
        conn.close()


@router.put("/sale/{zona}/default", dependencies=[Depends(solo_admin(cosa="le sale"))])
def put_sala_default(zona: str, req: SalaDefault):
    conn = get_clienti_conn()
    try:
        sale_srv.imposta_default(conn, zona, req.aperta)
        return {"sale": sale_srv.elenco(conn)}
    finally:
        conn.close()


@router.put("/sale/{zona}/giorno")
def put_sala_giorno(zona: str, req: SalaGiorno, user: dict = Depends(get_current_user)):
    """Apre o chiude una sala per un giorno e turno (Planning). aperta=null → default."""
    verifica_ruoli(user, "admin", "sala", cosa="l'apertura delle sale")
    if req.turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    conn = get_clienti_conn()
    try:
        sale_srv.imposta_giorno(conn, req.data, req.turno, zona, req.aperta, user.get("username"))
        return {"sale": sale_srv.elenco(conn, req.data, req.turno),
                "capienza": _capienza_turno(conn, req.data, req.turno, _get_config(conn))}
    finally:
        conn.close()


# ============================================================
# TAVOLI BLOCCATI per giorno e turno (2026-10-16, mig 194)
# ============================================================
# «Blocca questo tavolo» come in TheFork Manager: il tavolo resta sulla mappa
# ma non si assegna per quel turno. Solo in TRGB (l'API TheFork non lo prevede).

RUOLI_BLOCCO_TAVOLI = ("admin", "sala", "sommelier", "capo_sala")


def _blocchi_turno(conn, data: str, turno: str) -> Dict[int, Dict[str, Any]]:
    try:
        rows = conn.execute(
            "SELECT * FROM tavoli_blocchi WHERE data_pasto = ? AND turno = ?", (data, turno)
        ).fetchall()
    except Exception:  # mig 194 non ancora passata
        return {}
    return {r["tavolo_id"]: dict(r) for r in rows}


class BloccoTavolo(BaseModel):
    data: str
    turno: str
    tavolo_id: int
    motivo: Optional[str] = None


# ============================================================
# UNIONI di tavoli per giorno e turno (2026-10-29, mig 218) — solo TRGB
# ============================================================
# Dalla mappa: «🔗 Unisci» + i tavoli → un tavolo solo per quel turno (rettangolo
# unico in mappa; il motore lo usa intero). «Stacca» lo toglie.

class UnioneCrea(BaseModel):
    data: str
    turno: str
    tavoli_ids: List[Any]          # id dei tavoli, o metà «11A»/«11B»
    prolunghe: int = 0


class UnioneModifica(BaseModel):
    posti_min: Optional[int] = None
    posti_max: Optional[int] = None
    prolunghe: Optional[int] = None


@router.post("/tavoli/unioni")
def crea_unione(req: UnioneCrea, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="l'unione dei tavoli")
    if req.turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    conn = get_clienti_conn()
    try:
        u = tavoli_srv.crea_unione(conn, req.data, req.turno, [_id_combinazione(x) for x in req.tavoli_ids],
                                   max(0, req.prolunghe or 0), user.get("username"))
        return {"unione": u, "message": f"Tavoli uniti: {u['nome']} ({u['posti_min']}–{u['posti_max']} posti)"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.put("/tavoli/unioni/{unione_id}")
def modifica_unione(unione_id: int, req: UnioneModifica, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="l'unione dei tavoli")
    conn = get_clienti_conn()
    try:
        campi = {k: v for k, v in req.dict().items() if v is not None}
        if campi:
            conn.execute(f"UPDATE tavoli_unioni SET {', '.join(f'{k} = ?' for k in campi)} WHERE id = ?",
                         [*campi.values(), unione_id])
            conn.commit()
        return {"message": "Unione aggiornata"}
    finally:
        conn.close()


@router.delete("/tavoli/unioni/{unione_id}")
def stacca_unione(unione_id: int, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="l'unione dei tavoli")
    conn = get_clienti_conn()
    try:
        r = conn.execute("SELECT nome, creato_da FROM tavoli_unioni WHERE id = ?", (unione_id,)).fetchone()
        if not r:
            raise HTTPException(status_code=404, detail="Unione non trovata")
        if str(r["creato_da"] or "").startswith("thefork:"):   # arrivata da TheFork: resta segnata, non torna
            conn.execute("UPDATE tavoli_unioni SET staccata = 1 WHERE id = ?", (unione_id,))
        else:
            conn.execute("DELETE FROM tavoli_unioni WHERE id = ?", (unione_id,))
        conn.commit()
        return {"message": f"{r['nome']} staccati"}
    finally:
        conn.close()


class PosizioneTurno(BaseModel):
    data: str
    turno: str
    chiave: str          # id del tavolo, «11A», «Lu<id>», «Lp<id>»
    x: float
    y: float


def _posizioni_turno(conn, data: str, turno: str) -> Dict[str, Tuple[float, float]]:
    try:
        return {r["chiave"]: (r["x"], r["y"]) for r in conn.execute(
            "SELECT chiave, x, y FROM tavoli_posizioni_turno WHERE data_pasto = ? AND turno = ?", (data, turno))}
    except Exception:  # mig 219 non ancora passata
        return {}


@router.put("/tavoli/posizioni-turno/sposta")   # 3 segmenti: non si scontra con PUT /tavoli/{tavolo_id}
def sposta_tavolo_turno(req: PosizioneTurno, user: dict = Depends(get_current_user)):
    """Un tavolo (o una tavolata) trascinato nella mappa: la posizione vale solo per quel turno."""
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="lo spostamento dei tavoli")
    if req.turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    conn = get_clienti_conn()
    try:
        conn.execute("""
            INSERT INTO tavoli_posizioni_turno (data_pasto, turno, chiave, x, y, aggiornato_da) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(data_pasto, turno, chiave) DO UPDATE SET x = excluded.x, y = excluded.y,
                aggiornato_da = excluded.aggiornato_da, updated_at = datetime('now','localtime')
        """, (req.data, req.turno, req.chiave, max(0.0, req.x), max(0.0, req.y), user.get("username")))
        conn.commit()
        return {"message": "Spostato per questo turno"}
    finally:
        conn.close()


@router.delete("/tavoli/posizioni-turno/{data}/{turno}")
def rimetti_sala(data: str, turno: str, user: dict = Depends(get_current_user)):
    """«Rimetti la sala com'era»: via gli spostamenti del turno (le unioni restano)."""
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="lo spostamento dei tavoli")
    conn = get_clienti_conn()
    try:
        n = conn.execute("DELETE FROM tavoli_posizioni_turno WHERE data_pasto = ? AND turno = ?", (data, turno)).rowcount
        conn.commit()
        return {"message": f"Sala rimessa com'era ({n} spostamenti tolti)"}
    finally:
        conn.close()


def _unisci_in_mappa(tavoli: List[Dict[str, Any]], gruppi: List[Dict[str, Any]],
                     verso: str = "orizzontale", elementi: Optional[List[Dict[str, Any]]] = None,
                     posizioni: Optional[Dict[str, Tuple[float, float]]] = None) -> List[Dict[str, Any]]:
    """
    Disegna come un tavolo solo i tavoli di un'unione del turno e quelli di una stessa
    prenotazione. La tavolata corre lungo la sala (`verso`: orizzontale = per lungo nel
    disegno, come la sala dei Tre Gobbi): ogni tavolo si gira col lato lungo nel verso
    della tavolata, la lunghezza è la somma (+ un pezzo per prolunga), lo spessore
    quello del tavolo più largo. Si piazza il più vicino possibile a dove stanno i suoi
    tavoli, senza toccare altri tavoli né elementi; se il disegno non ha posto resta lì
    sopra (`sopra` = i tavoli coperti: il disegno non è in scala); `non_ci_sta` solo se
    è più lunga della sala. Con le misure vere diventerà il controllo vero.
    """
    PROLUNGA = 16   # px nel disegno, finché non c'è la misura vera
    W, H = 1000, 600   # CANVAS_W × CANVAS_H di Piantina.jsx
    per_nome = {str(t["nome"]): t for t in tavoli}
    usati, nuovi = set(), []
    geo = lambda m: (m["posizione_x"] or 0, m["posizione_y"] or 0, m["larghezza"] or 60, m["altezza"] or 60)
    orizz = verso != "verticale"
    for g in gruppi:
        membri = [per_nome.get(n) for n in g["nomi"]]
        if not membri or any(m is None for m in membri) or any(m["nome"] in usati for m in membri):
            continue
        if len(membri) < 2 and not g.get("prolunghe"):
            continue
        ancora = max(membri, key=lambda m: geo(m)[2] * geo(m)[3])
        ax, ay, aw, ah = geo(ancora)
        L = sum(max(geo(m)[2], geo(m)[3]) for m in membri) + (g.get("prolunghe") or 0) * PROLUNGA
        S = max(min(geo(m)[2], geo(m)[3]) for m in membri)
        w, h = (L, S) if orizz else (S, L)
        nomi = {m["nome"] for m in membri}
        ostacoli = [geo(t) for t in tavoli if t["nome"] not in nomi and t["nome"] not in usati
                    and (t.get("zona") or "") == (ancora.get("zona") or "")]
        ostacoli += [(e.get("posizione_x") or 0, e.get("posizione_y") or 0, e.get("larghezza") or 0, e.get("altezza") or 0)
                     for e in (elementi or []) if (e.get("zona") or "") == (ancora.get("zona") or "")]
        tocca = lambda x, y: [o for o in ostacoli if x < o[0] + o[2] and o[0] < x + w and y < o[1] + o[3] and o[1] < y + h]
        dentro = lambda x, y: x >= 0 and y >= 0 and x + w <= W and y + h <= H
        # posizioni da provare, dalla più vicina al tavolo più grande: prima dove stanno i
        # tavoli dell'unione, poi spostandosi di 10 px in ogni direzione
        cx = (min(geo(m)[0] for m in membri) + max(geo(m)[0] + geo(m)[2] for m in membri)) / 2
        cy = (min(geo(m)[1] for m in membri) + max(geo(m)[1] + geo(m)[3] for m in membri)) / 2
        x0, y0 = cx - w / 2, cy - h / 2
        prove = sorted({(round(x0 + 10 * i), round(y0 + 10 * j)) for i in range(-60, 61) for j in range(-40, 41)},
                       key=lambda p: (p[0] - x0) ** 2 + (p[1] - y0) ** 2)
        prove = [p for p in prove if dentro(*p)]
        scelta = next((p for p in prove if not tocca(*p)), None)
        spostata = (posizioni or {}).get(f"L{g['chiave']}")
        if spostata:   # trascinata a mano in questo turno: resta dove l'hanno messa
            scelta = spostata
        if prove and scelta is None:   # il disegno non ha posto: la mettiamo dove stanno, sopra gli altri
            x, y = prove[0]
            sopra = [t["nome"] for t in tavoli if t["nome"] not in nomi and t["nome"] not in usati
                     and (t.get("zona") or "") == (ancora.get("zona") or "")
                     and x < geo(t)[0] + geo(t)[2] and geo(t)[0] < x + w and y < geo(t)[1] + geo(t)[3] and geo(t)[1] < y + h]
            non_ci_sta = False
        elif scelta is None:           # più lunga della sala intera
            x, y, sopra, non_ci_sta = max(0, x0), max(0, y0), [], True
        else:
            (x, y), sopra, non_ci_sta = scelta, [], False
        usati |= nomi
        nuovi.append({
            **ancora,
            "id": f"L{g['chiave']}", "nome": g["nome"], "forma": "rect",
            "posizione_x": x, "posizione_y": y, "larghezza": w, "altezza": h,
            "posti_min": g.get("posti_min") or sum(m["posti_min"] or 1 for m in membri),
            "posti_max": g.get("posti_max") or sum(m["posti_max"] or 2 for m in membri),
            "dividibile": 0, "diviso_da": None, "legato": g["origine"],
            "unione_id": g.get("unione_id"), "prolunghe": g.get("prolunghe") or 0,
            "membri": [m["id"] for m in membri], "membri_nomi": [m["nome"] for m in membri],
            # i tavoli com'erano da soli: Servizio li disegna separati finché l'unione non serve
            "pezzi": [dict(m) for m in membri],
            "non_ci_sta": non_ci_sta, "sopra": sopra,
        })
    return [t for t in tavoli if t["nome"] not in usati] + nuovi


@router.post("/tavoli/blocchi")
def blocca_tavolo(req: BloccoTavolo, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="il blocco dei tavoli")
    if req.turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    conn = get_clienti_conn()
    try:
        t = conn.execute("SELECT nome FROM tavoli WHERE id = ?", (req.tavolo_id,)).fetchone()
        if not t:
            raise HTTPException(status_code=404, detail="Tavolo non trovato")
        conn.execute("""
            INSERT INTO tavoli_blocchi (data_pasto, turno, tavolo_id, motivo, creato_da)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(data_pasto, turno, tavolo_id) DO UPDATE SET motivo = excluded.motivo
        """, (req.data, req.turno, req.tavolo_id, (req.motivo or "").strip() or None, user.get("username")))
        conn.commit()
        return {"message": f"Tavolo {t['nome']} bloccato", "tavolo_id": req.tavolo_id}
    finally:
        conn.close()


@router.delete("/tavoli/blocchi/{blocco_id}")
def sblocca_tavolo(blocco_id: int, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="il blocco dei tavoli")
    conn = get_clienti_conn()
    try:
        cur = conn.execute("DELETE FROM tavoli_blocchi WHERE id = ?", (blocco_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Blocco non trovato")
        return {"message": "Tavolo sbloccato"}
    finally:
        conn.close()


# ============================================================
# TAVOLI DIVISI per giorno e turno (2026-10-16, mig 196) — solo TRGB
# ============================================================
# Un tavolo flaggato «dividibile» si spezza per un turno in «<nome>A» e «<nome>B»
# (metà posti ciascuno, metà della sagoma) e si assegnano due prenotazioni.

def _divisioni_turno(conn, data: str, turno: str) -> Dict[int, Dict[str, Any]]:
    try:
        rows = conn.execute(
            "SELECT * FROM tavoli_divisioni WHERE data_pasto = ? AND turno = ?", (data, turno)
        ).fetchall()
    except Exception:  # mig 196 non ancora passata
        return {}
    return {r["tavolo_id"]: dict(r) for r in rows}


def _meta_tavolo(t: Dict[str, Any], lato: str, divisione_id: int) -> Dict[str, Any]:
    """Metà A (sinistra/sopra) o B (destra/sotto) di un tavolo diviso."""
    m = dict(t)
    x, y = t.get("posizione_x") or 0, t.get("posizione_y") or 0
    w, h = t.get("larghezza") or 60, t.get("altezza") or 60
    spazio = 4
    if w >= h:
        w2 = (w - spazio) / 2
        m.update(posizione_x=x if lato == "A" else x + w2 + spazio, larghezza=w2)
    else:
        h2 = (h - spazio) / 2
        m.update(posizione_y=y if lato == "A" else y + h2 + spazio, altezza=h2)
    posti = t.get("posti_max") or 2
    nomi = tavoli_srv.nomi_meta(t)
    m.update(
        id=f"{t['id']}{lato}",
        nome=nomi[0] if lato == "A" else nomi[1],
        posti_min=1,
        posti_max=(posti + 1) // 2 if lato == "A" else max(1, posti // 2),
        forma="rect" if t.get("forma") == "diamond" else t.get("forma"),
        diviso_da=t["id"],
        divisione_id=divisione_id,
    )
    return m


def _tavoli_del_turno(conn, data: str, turno: str, rows) -> List[Dict[str, Any]]:
    """I tavoli attivi così come sono quel turno: i divisi diventano le due metà."""
    divisioni = _divisioni_turno(conn, data, turno)
    out: List[Dict[str, Any]] = []
    for r in rows:
        t = dict(r)
        d = divisioni.get(t["id"])
        if d:
            out += [_meta_tavolo(t, "A", d["id"]), _meta_tavolo(t, "B", d["id"])]
        else:
            out.append(t)
    return out


def _nomi_occupati(conn, data: str, turno: str) -> set:
    nomi = set()
    for r in conn.execute(f"""
        SELECT tavolo FROM clienti_prenotazioni
        WHERE data_pasto = ? AND turno = ? AND stato NOT IN {_sql_non_occupano()}
          AND tavolo IS NOT NULL AND tavolo != ''
    """, (data, turno)):
        for n in str(r["tavolo"]).replace(",", "+").split("+"):
            if n.strip():
                nomi.add(n.strip())
    return nomi


class DivisioneTavolo(BaseModel):
    data: str
    turno: str
    tavolo_id: int


@router.post("/tavoli/divisioni")
def dividi_tavolo(req: DivisioneTavolo, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="la divisione dei tavoli")
    if req.turno not in ("pranzo", "cena"):
        raise HTTPException(status_code=400, detail="turno: pranzo o cena")
    conn = get_clienti_conn()
    try:
        t = conn.execute("SELECT * FROM tavoli WHERE id = ? AND attivo = 1", (req.tavolo_id,)).fetchone()
        if not t:
            raise HTTPException(status_code=404, detail="Tavolo non trovato")
        if not t["dividibile"]:
            raise HTTPException(status_code=400, detail=f"Il tavolo {t['nome']} non è segnato come dividibile (Editor Tavoli)")
        if t["nome"] in _nomi_occupati(conn, req.data, req.turno):
            # Ammesso se la metà ha lo stesso nome del tavolo (4 = «4» + «4C») e chi c'è sopra
            # ci sta: dopo la divisione resta sulla metà «4», l'altra si libera.
            meta = tavoli_srv.nomi_meta(dict(t))
            pA, pB = tavoli_srv.posti_meta(t["posti_max"] or 2)
            posti_meta_uguale = pA if meta[0] == t["nome"] else pB if meta[1] == t["nome"] else 0
            sopra = [r["pax"] or 0 for r in conn.execute(f"""
                SELECT pax, tavolo FROM clienti_prenotazioni
                WHERE data_pasto = ? AND turno = ? AND stato NOT IN {_sql_non_occupano()}
            """, (req.data, req.turno)) if t["nome"] in tavoli_srv.nomi_tavolo(r["tavolo"])]
            if not posti_meta_uguale or any(n > posti_meta_uguale for n in sopra):
                raise HTTPException(status_code=400, detail=f"Il tavolo {t['nome']} è assegnato a una prenotazione che non sta in metà tavolo: spostala prima di dividerlo")
        if req.tavolo_id in _blocchi_turno(conn, req.data, req.turno):
            raise HTTPException(status_code=400, detail=f"Il tavolo {t['nome']} è bloccato: sbloccalo prima")
        nA, nB = tavoli_srv.nomi_meta(dict(t))
        doppi = conn.execute("SELECT nome FROM tavoli WHERE nome IN (?, ?) AND attivo = 1 AND id != ?",
                             (nA, nB, t["id"])).fetchall()
        if doppi:
            raise HTTPException(status_code=400, detail=f"Esiste già un tavolo {doppi[0]['nome']}: non posso chiamare così le due metà")
        conn.execute("""
            INSERT OR IGNORE INTO tavoli_divisioni (data_pasto, turno, tavolo_id, creato_da) VALUES (?, ?, ?, ?)
        """, (req.data, req.turno, req.tavolo_id, user.get("username")))
        conn.commit()
        return {"message": f"Tavolo {t['nome']} diviso in {nA} e {nB}"}
    finally:
        conn.close()


@router.delete("/tavoli/divisioni/{divisione_id}")
def riunisci_tavolo(divisione_id: int, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, *RUOLI_BLOCCO_TAVOLI, cosa="la divisione dei tavoli")
    conn = get_clienti_conn()
    try:
        d = conn.execute("""
            SELECT d.*, t.nome, t.nomi_meta FROM tavoli_divisioni d JOIN tavoli t ON t.id = d.tavolo_id WHERE d.id = ?
        """, (divisione_id,)).fetchone()
        if not d:
            raise HTTPException(status_code=404, detail="Divisione non trovata")
        occupate = set(tavoli_srv.nomi_meta(dict(d))) & _nomi_occupati(conn, d["data_pasto"], d["turno"])
        if occupate:
            raise HTTPException(status_code=400, detail=f"{', '.join(sorted(occupate))} ha una prenotazione: spostala prima di riunire")
        conn.execute("DELETE FROM tavoli_divisioni WHERE id = ?", (divisione_id,))
        conn.commit()
        return {"message": f"Tavolo {d['nome']} riunito"}
    finally:
        conn.close()


# ============================================================
# PIANTINA: sale, elementi non prenotabili, import (2026-10-16, mig 193)
# ============================================================
# La sala è tavoli.zona (testo libero: Osteria, Veranda, Dehor…). Le sale si
# ordinano col minimo «ordine» dei loro tavoli. Gli elementi (bancone, colonne,
# scale, fioriere) stanno in tavoli_elementi e non si prenotano mai.

FORME_TAVOLO = {"rect", "circle", "diamond"}
FORME_ELEMENTO = {"rect", "circle"}


def _elementi_piantina(conn) -> List[Dict[str, Any]]:
    try:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM tavoli_elementi ORDER BY zona, ordine, id"
        ).fetchall()]
    except Exception:  # mig 193 non ancora passata
        return []


def _sale(conn) -> List[str]:
    rows = conn.execute("""
        SELECT zona, MIN(ordine) AS o FROM tavoli WHERE attivo = 1 GROUP BY zona ORDER BY o, zona
    """).fetchall()
    sale = [r["zona"] for r in rows if r["zona"]]
    for e in _elementi_piantina(conn):
        if e["zona"] and e["zona"] not in sale:
            sale.append(e["zona"])
    return sale


class ElementoPiantina(BaseModel):
    zona: str
    forma: str = "rect"
    posizione_x: float = 0
    posizione_y: float = 0
    larghezza: float = 60
    altezza: float = 60
    colore: Optional[str] = None
    etichetta: Optional[str] = None
    ordine: int = 0


@router.post("/tavoli/elementi")
def crea_elemento(req: ElementoPiantina, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, "admin", cosa="piantina")
    if req.forma not in FORME_ELEMENTO:
        raise HTTPException(400, "forma elemento: rect o circle")
    conn = get_clienti_conn()
    try:
        cur = conn.execute("""
            INSERT INTO tavoli_elementi (zona, forma, posizione_x, posizione_y, larghezza, altezza, colore, etichetta, ordine)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (req.zona, req.forma, req.posizione_x, req.posizione_y, req.larghezza, req.altezza,
              req.colore, req.etichetta, req.ordine))
        conn.commit()
        return {"id": cur.lastrowid}
    finally:
        conn.close()


@router.put("/tavoli/elementi/{elemento_id}")
async def modifica_elemento(elemento_id: int, request: Request, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, "admin", cosa="piantina")
    data = await request.json()
    campi = {k: v for k, v in data.items()
             if k in ("zona", "forma", "posizione_x", "posizione_y", "larghezza", "altezza", "colore", "etichetta", "ordine")}
    if campi.get("forma") and campi["forma"] not in FORME_ELEMENTO:
        raise HTTPException(400, "forma elemento: rect o circle")
    if not campi:
        return {"message": "Nessuna modifica"}
    conn = get_clienti_conn()
    try:
        conn.execute(
            f"UPDATE tavoli_elementi SET {', '.join(f'{k} = ?' for k in campi)} WHERE id = ?",
            [*campi.values(), elemento_id],
        )
        conn.commit()
        return {"id": elemento_id}
    finally:
        conn.close()


@router.delete("/tavoli/elementi/{elemento_id}")
def elimina_elemento(elemento_id: int, user: dict = Depends(get_current_user)):
    verifica_ruoli(user, "admin", cosa="piantina")
    conn = get_clienti_conn()
    try:
        conn.execute("DELETE FROM tavoli_elementi WHERE id = ?", (elemento_id,))
        conn.commit()
        return {"id": elemento_id}
    finally:
        conn.close()


@router.post("/tavoli/importa")
async def importa_piantina(request: Request, user: dict = Depends(get_current_user)):
    """
    Importa una piantina da JSON: {"sostituisci": true, "tavoli": [...], "elementi": [...]}.
    Tavoli per nome: se esiste (anche disattivato) si aggiorna e riattiva, se no si crea.
    sostituisci=true: prima disattiva tutti i tavoli e cancella gli elementi (le
    prenotazioni non si toccano: il tavolo è un testo sulla prenotazione).
    """
    verifica_ruoli(user, "admin", cosa="piantina")
    data = await request.json()
    tavoli_in = data.get("tavoli") or []
    elementi_in = data.get("elementi") or []
    if not isinstance(tavoli_in, list) or not isinstance(elementi_in, list):
        raise HTTPException(400, "formato: {tavoli: [...], elementi: [...]}")
    for t in tavoli_in:
        if not str(t.get("nome") or "").strip():
            raise HTTPException(400, "ogni tavolo deve avere un nome")
        if (t.get("forma") or "rect") not in FORME_TAVOLO:
            raise HTTPException(400, f"tavolo {t.get('nome')}: forma rect, circle o diamond")
    conn = get_clienti_conn()
    try:
        if data.get("sostituisci"):
            conn.execute("UPDATE tavoli SET attivo = 0")
            conn.execute("DELETE FROM tavoli_elementi")
        creati = aggiornati = 0
        for i, t in enumerate(tavoli_in):
            nome = str(t["nome"]).strip()
            valori = {
                "zona": t.get("zona") or "sala",
                "posti_min": int(t.get("posti_min") or 1),
                "posti_max": int(t.get("posti_max") or t.get("posti_min") or 2),
                "combinabile": int(t.get("combinabile", 1)),
                "posizione_x": float(t.get("posizione_x") or 0),
                "posizione_y": float(t.get("posizione_y") or 0),
                "larghezza": float(t.get("larghezza") or 60),
                "altezza": float(t.get("altezza") or 60),
                "forma": t.get("forma") or "rect",
                "ordine": int(t.get("ordine", i)),
                "note": t.get("note"),
            }
            esiste = conn.execute("SELECT id FROM tavoli WHERE nome = ?", (nome,)).fetchone()
            if esiste:
                conn.execute(
                    f"UPDATE tavoli SET {', '.join(f'{k} = ?' for k in valori)}, attivo = 1 WHERE id = ?",
                    [*valori.values(), esiste["id"]],
                )
                aggiornati += 1
            else:
                cols = ["nome", *valori.keys()]
                conn.execute(
                    f"INSERT INTO tavoli ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                    [nome, *valori.values()],
                )
                creati += 1
        n_el = 0
        for i, e in enumerate(elementi_in):
            forma = e.get("forma") or "rect"
            if forma not in FORME_ELEMENTO:
                forma = "rect"
            conn.execute("""
                INSERT INTO tavoli_elementi (zona, forma, posizione_x, posizione_y, larghezza, altezza, colore, etichetta, ordine)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (e.get("zona") or "sala", forma, float(e.get("posizione_x") or 0), float(e.get("posizione_y") or 0),
                  float(e.get("larghezza") or 60), float(e.get("altezza") or 60),
                  e.get("colore"), e.get("etichetta"), int(e.get("ordine", i))))
            n_el += 1
        conn.commit()
        return {"tavoli_creati": creati, "tavoli_aggiornati": aggiornati, "elementi": n_el, "sale": _sale(conn)}
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(500, str(e))
    finally:
        conn.close()


# ============================================================
# ENDPOINT: LAYOUT TAVOLI (Fase 2)
# ============================================================

@router.get("/tavoli/layout")
def get_layouts(user: dict = Depends(get_current_user)):
    """Lista layout salvati."""
    conn = get_clienti_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM tavoli_layout ORDER BY attivo DESC, nome"
        ).fetchall()
        return {"layout": [dict(r) for r in rows]}
    finally:
        conn.close()


@router.post("/tavoli/layout", dependencies=[Depends(solo_admin(cosa="i layout della sala"))])
def crea_layout(
    req: LayoutSave,
    user: dict = Depends(get_current_user),
):
    """Salva un nuovo layout."""
    conn = get_clienti_conn()
    try:
        cur = conn.execute("""
            INSERT INTO tavoli_layout (nome, descrizione, tavoli_attivi, posizioni)
            VALUES (?, ?, ?, ?)
        """, (req.nome, req.descrizione, req.tavoli_attivi, req.posizioni))
        conn.commit()
        return {"id": cur.lastrowid, "message": f"Layout '{req.nome}' salvato"}
    except Exception as e:
        if "UNIQUE" in str(e):
            raise HTTPException(status_code=400, detail=f"Layout '{req.nome}' esiste gia'")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.put("/tavoli/layout/{layout_id}", dependencies=[Depends(solo_admin(cosa="i layout della sala"))])
def aggiorna_layout(
    layout_id: int,
    req: LayoutSave,
    user: dict = Depends(get_current_user),
):
    """Aggiorna un layout esistente."""
    conn = get_clienti_conn()
    try:
        conn.execute("""
            UPDATE tavoli_layout SET nome = ?, descrizione = ?,
                tavoli_attivi = ?, posizioni = ?
            WHERE id = ?
        """, (req.nome, req.descrizione, req.tavoli_attivi, req.posizioni, layout_id))
        conn.commit()
        return {"message": f"Layout '{req.nome}' aggiornato"}
    finally:
        conn.close()


@router.put("/tavoli/layout/{layout_id}/attiva", dependencies=[Depends(solo_admin(cosa="i layout della sala"))])
def attiva_layout(
    layout_id: int,
    user: dict = Depends(get_current_user),
):
    """Attiva un layout (disattiva tutti gli altri)."""
    conn = get_clienti_conn()
    try:
        conn.execute("UPDATE tavoli_layout SET attivo = 0")
        conn.execute("UPDATE tavoli_layout SET attivo = 1 WHERE id = ?", (layout_id,))

        # Carica le posizioni del layout e applicale ai tavoli
        layout = conn.execute(
            "SELECT tavoli_attivi, posizioni FROM tavoli_layout WHERE id = ?", (layout_id,)
        ).fetchone()
        if layout:
            tavoli_attivi = json.loads(layout["tavoli_attivi"] or "[]")
            # Disattiva tutti, riattiva solo quelli nel layout
            conn.execute("UPDATE tavoli SET attivo = 0")
            if tavoli_attivi:
                placeholders = ",".join("?" * len(tavoli_attivi))
                conn.execute(f"UPDATE tavoli SET attivo = 1 WHERE id IN ({placeholders})", tavoli_attivi)

            # Applica posizioni se salvate
            posizioni = json.loads(layout["posizioni"] or "{}")
            for tid_str, pos in posizioni.items():
                conn.execute("""
                    UPDATE tavoli SET posizione_x = ?, posizione_y = ?,
                        larghezza = ?, altezza = ?
                    WHERE id = ?
                """, (
                    pos.get("x", 0), pos.get("y", 0),
                    pos.get("w", 60), pos.get("h", 60),
                    int(tid_str),
                ))

        conn.commit()
        return {"message": "Layout attivato", "id": layout_id}
    except Exception as e:
        logger.exception("Errore attivazione layout")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.delete("/tavoli/layout/{layout_id}", dependencies=[Depends(solo_admin(cosa="i layout della sala"))])
def elimina_layout(
    layout_id: int,
    user: dict = Depends(get_current_user),
):
    """Elimina un layout."""
    conn = get_clienti_conn()
    try:
        conn.execute("DELETE FROM tavoli_layout WHERE id = ?", (layout_id,))
        conn.commit()
        return {"message": "Layout eliminato"}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: COMBINAZIONI TAVOLI (Fase 2)
# ============================================================

@router.get("/tavoli/combinazioni")
def get_combinazioni(user: dict = Depends(get_current_user)):
    """Lista combinazioni tavoli."""
    conn = get_clienti_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM tavoli_combinazioni ORDER BY uso_frequente DESC, nome"
        ).fetchall()
        return {"combinazioni": [dict(r) for r in rows]}
    finally:
        conn.close()


def _id_combinazione(x):
    """Un tavolo intero (id) o una sua metà («11A»/«11B»)."""
    if isinstance(x, str) and x[:-1].isdigit() and x[-1:] in ("A", "B"):
        return x
    return int(x)


@router.post("/tavoli/combinazioni", dependencies=[Depends(solo_admin(cosa="le combinazioni di tavoli"))])
def crea_combinazione(
    req: CombinazioneCreate,
    user: dict = Depends(get_current_user),
):
    """Crea una nuova combinazione di tavoli."""
    conn = get_clienti_conn()
    try:
        try:
            ids = [_id_combinazione(x) for x in json.loads(req.tavoli_ids)]
        except (ValueError, TypeError):
            raise HTTPException(status_code=400, detail="tavoli_ids: lista di id (o metà, es. «11A»)")
        prolunghe = max(0, req.prolunghe or 0)
        if len(ids) < 2 and not (len(ids) == 1 and prolunghe > 0):
            raise HTTPException(status_code=400, detail="Servono almeno due tavoli, o un tavolo con la prolunga")
        cur = conn.execute("""
            INSERT INTO tavoli_combinazioni (nome, tavoli_ids, posti, posti_min, zona, prolunghe, uso_frequente, note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (req.nome, json.dumps(ids), req.posti, req.posti_min, req.zona, prolunghe, req.uso_frequente, req.note))
        conn.commit()
        return {"id": cur.lastrowid, "message": f"Combinazione '{req.nome}' creata"}
    finally:
        conn.close()


class CombinazioneUpdate(BaseModel):
    nome: Optional[str] = None
    posti: Optional[int] = None
    posti_min: Optional[int] = None
    prolunghe: Optional[int] = None


@router.put("/tavoli/combinazioni/{combo_id}", dependencies=[Depends(solo_admin(cosa="le combinazioni di tavoli"))])
def modifica_combinazione(combo_id: int, req: CombinazioneUpdate):
    """Posti della combinazione decisi da chi conosce la sala (es. 0+1 coi capotavola = 6), non la somma."""
    campi = {k: v for k, v in (req.model_dump() if hasattr(req, "model_dump") else req.dict()).items() if v is not None}
    if not campi:
        return {"message": "Nessuna modifica"}
    if campi.get("posti") is not None and campi["posti"] < 1:
        raise HTTPException(status_code=400, detail="Posti massimi almeno 1")
    conn = get_clienti_conn()
    try:
        if campi.get("prolunghe") == 0:
            r = conn.execute("SELECT tavoli_ids FROM tavoli_combinazioni WHERE id = ?", (combo_id,)).fetchone()
            if r and len(json.loads(r["tavoli_ids"] or "[]")) < 2:
                raise HTTPException(status_code=400, detail="Un tavolo solo è una combinazione solo con la prolunga")
        cur = conn.execute(
            f"UPDATE tavoli_combinazioni SET {', '.join(f'{k} = ?' for k in campi)} WHERE id = ?",
            [*campi.values(), combo_id],
        )
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Combinazione non trovata")
        return {"message": "Combinazione aggiornata", "id": combo_id}
    finally:
        conn.close()


@router.get("/tavoli/combinazioni/proposte")
def proposte_combinazioni(user: dict = Depends(get_current_user)):
    """Coppie di tavoli combinabili vicini sulla piantina (stessa sala), non ancora salvate."""
    conn = get_clienti_conn()
    try:
        tav = [dict(r) for r in conn.execute(
            "SELECT id, nome, zona, posti_min, posti_max, posizione_x x, posizione_y y, larghezza w, altezza h "
            "FROM tavoli WHERE attivo = 1 AND combinabile = 1")]
        esistenti = set()
        for r in conn.execute("SELECT tavoli_ids FROM tavoli_combinazioni"):
            try:
                esistenti.add(tuple(sorted(int(x) for x in json.loads(r["tavoli_ids"]))))
            except Exception:
                pass
        out = []
        for i, a in enumerate(tav):
            for b in tav[i + 1:]:
                if a["zona"] != b["zona"]:
                    continue
                dx = max(0, max(a["x"], b["x"]) - min(a["x"] + a["w"], b["x"] + b["w"]))
                dy = max(0, max(a["y"], b["y"]) - min(a["y"] + a["h"], b["y"] + b["h"]))
                if max(dx, dy) <= 25 and tuple(sorted((a["id"], b["id"]))) not in esistenti:
                    out.append({"nome": f"{a['nome']}+{b['nome']}", "tavoli_ids": [a["id"], b["id"]], "zona": a["zona"],
                                "posti": (a["posti_max"] or 0) + (b["posti_max"] or 0),
                                "posti_min": max(a["posti_min"] or 1, b["posti_min"] or 1)})
        return {"proposte": out}
    finally:
        conn.close()


@router.delete("/tavoli/combinazioni/{combo_id}", dependencies=[Depends(solo_admin(cosa="le combinazioni di tavoli"))])
def elimina_combinazione(
    combo_id: int,
    user: dict = Depends(get_current_user),
):
    """Elimina una combinazione."""
    conn = get_clienti_conn()
    try:
        conn.execute("DELETE FROM tavoli_combinazioni WHERE id = ?", (combo_id,))
        conn.commit()
        return {"message": "Combinazione eliminata"}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: MAPPA TAVOLI per data/turno (Fase 2)
# ============================================================

@router.get("/tavoli/mappa/{data}/{turno}")
def get_mappa_tavoli(
    data: str,
    turno: str,
    user: dict = Depends(get_current_user),
):
    """
    Stato completo dei tavoli per la mappa serale.
    Ritorna tavoli con prenotazione assegnata e lista prenotazioni senza tavolo.
    """
    conn = get_clienti_conn()
    try:
        # Tutti i tavoli attivi con posizioni
        tavoli = _tavoli_del_turno(conn, data, turno, conn.execute("""
            SELECT * FROM tavoli WHERE attivo = 1
            ORDER BY ordine, zona, nome
        """).fetchall())

        # Prenotazioni del turno (non cancellate)
        # COALESCE: preferisci nome CRM, fallback a snapshot TheFork (migraz. 068)
        prenotazioni = conn.execute(f"""
            SELECT
                p.id, p.cliente_id, p.ora_pasto, p.stato, p.pax,
                p.tavolo, p.nota_ristorante, p.allergie_segnalate,
                p.turno, p.occasione, p.seggioloni,
                COALESCE(NULLIF(c.nome, ''), p.nome_ospite) AS nome,
                COALESCE(NULLIF(c.cognome, ''), p.cognome_ospite) AS cognome,
                c.telefono, c.vip, c.allergie
            FROM clienti_prenotazioni p
            LEFT JOIN clienti c ON p.cliente_id = c.id
            WHERE p.data_pasto = ? AND p.turno = ?
              AND p.stato NOT IN {_sql_non_occupano()}
            ORDER BY p.ora_pasto
        """, (data, turno)).fetchall()

        # Mappa tavolo_nome → prenotazione
        tavolo_pren = {}
        senza_tavolo = []
        for p in prenotazioni:
            pdict = dict(p)
            if pdict.get("tavolo"):
                # Gestisci combinazioni "4+5" o "4,5"
                nomi_tavoli = []
                for sep in ["+", ","]:
                    if sep in pdict["tavolo"]:
                        nomi_tavoli = [t.strip() for t in pdict["tavolo"].split(sep)]
                        break
                if not nomi_tavoli:
                    nomi_tavoli = [pdict["tavolo"].strip()]

                for nome_t in nomi_tavoli:
                    tavolo_pren[nome_t] = pdict
            else:
                senza_tavolo.append(pdict)

        # Tavoli uniti: le unioni fatte dalla mappa per questo turno, poi quelle di una stessa prenotazione
        gruppi = []
        for u in tavoli_srv.unioni_turno(conn, data, turno):
            gruppi.append({"chiave": f"u{u['id']}", "nome": u["nome"], "nomi": u["nomi"], "unione_id": u["id"],
                           "posti_min": u["posti_min"], "posti_max": u["posti_max"], "prolunghe": u["prolunghe"],
                           "origine": "unione"})
        try:   # unioni da TheFork staccate dalla sala: quei tavoli non si disegnano uniti
            staccate = {r[0] for r in conn.execute(
                "SELECT creato_da FROM tavoli_unioni WHERE data_pasto = ? AND turno = ? AND staccata = 1", (data, turno))}
        except Exception:
            staccate = set()
        for p in prenotazioni:
            nomi = tavoli_srv.nomi_tavolo(p["tavolo"])
            if len(nomi) >= 2 and f"thefork:{p['id']}" not in staccate:
                gruppi.append({"chiave": f"p{p['id']}", "nome": "+".join(nomi), "nomi": nomi, "origine": "prenotazione"})
        posizioni = _posizioni_turno(conn, data, turno)
        tavoli = [dict(t) for t in tavoli]
        for t in tavoli:   # tavoli spostati a mano per questo turno
            if str(t["id"]) in posizioni:
                t["posizione_x"], t["posizione_y"] = posizioni[str(t["id"])]
                t["spostato"] = True
        tavoli = _unisci_in_mappa(tavoli, gruppi,
                                  (_get_config(conn).get("verso_tavolate") or "orizzontale"),
                                  _elementi_piantina(conn), posizioni)

        # Arricchisci tavoli con info prenotazione
        blocchi = _blocchi_turno(conn, data, turno)
        tavoli_result = []
        for t in tavoli:
            td = dict(t)
            pren = tavolo_pren.get(td["nome"])
            if pren is None and td.get("membri_nomi"):
                pren = next((tavolo_pren[n] for n in td["membri_nomi"] if n in tavolo_pren), None)
            td["prenotazione"] = pren
            td["occupato"] = pren is not None
            td["blocco"] = blocchi.get(td["id"]) if not td.get("membri") else next(
                (blocchi[i] for i in td["membri"] if i in blocchi), None)
            td["stato_tavolo"] = pren["stato"] if pren else ("BLOCCATO" if td["blocco"] else "LIBERO")
            if td.get("pezzi"):
                # Da che ora serve l'unione: l'arrivo della prima prenotazione che ha proprio quei tavoli.
                # Prima di allora i tavoli sono ancora singoli (Marco 2026-11-28: 1+2+0 delle 21:30
                # nascondeva chi alle 19:30 era all'1 e al 2).
                insieme = set(td["membri_nomi"])
                ore = sorted(str(p["ora_pasto"])[:5] for p in prenotazioni
                             if p["ora_pasto"] and set(tavoli_srv.nomi_tavolo(p["tavolo"])) == insieme)
                td["dalle"] = ore[0] if ore else None
                for m in td["pezzi"]:
                    m["prenotazione"], m["occupato"] = None, False
                    m["blocco"] = blocchi.get(m["id"])
                    m["stato_tavolo"] = "BLOCCATO" if m["blocco"] else "LIBERO"
            tavoli_result.append(td)

        # Combinazioni attive
        combinazioni = conn.execute(
            "SELECT * FROM tavoli_combinazioni ORDER BY uso_frequente DESC, nome"
        ).fetchall()

        # Layout attivo
        layout_attivo = conn.execute(
            "SELECT id, nome FROM tavoli_layout WHERE attivo = 1"
        ).fetchone()

        return {
            "data": data,
            "turno": turno,
            "tavoli": tavoli_result,
            "senza_tavolo": senza_tavolo,
            "combinazioni": [dict(c) for c in combinazioni],
            "layout_attivo": dict(layout_attivo) if layout_attivo else None,
            "elementi": _elementi_piantina(conn),
            "sale": _sale(conn),
            "sale_stato": sale_srv.elenco(conn, data, turno),
        }
    finally:
        conn.close()


@router.put("/tavoli/assegna/{pren_id}")
async def assegna_tavolo(
    pren_id: int,
    request: Request,
    user: dict = Depends(get_current_user),
):
    """Assegna (o rimuovi) un tavolo a una prenotazione."""
    data = await request.json()
    tavolo = data.get("tavolo", "")
    conn = get_clienti_conn()
    try:
        conn.execute(
            "UPDATE clienti_prenotazioni SET tavolo = ?, updated_at = datetime('now','localtime') WHERE id = ?",
            (tavolo, pren_id),
        )
        conn.commit()
        tavoli_srv.dividi_se_meta(conn, pren_id, user.get("username"))
        tavoli_srv.togli_unione_superata(conn, pren_id)   # unione arrivata da TheFork e non più valida
        return {"message": f"Tavolo assegnato: '{tavolo}'" if tavolo else "Tavolo rimosso", "id": pren_id}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: MODIFICA PRENOTAZIONE
# (Route con {pren_id} DOPO quelle con path fissi!)
# ============================================================

def _verso_preventivo(pren_id: int, prima: dict, user: dict) -> None:
    """Prenotazione collegata a un preventivo: persone, giorno, ora e stato cambiati passano di là
    (servizio platform, Marco 2026-11-29). Non blocca mai la modifica."""
    from app.services.evento_confermato_service import prenotazione_cambiata_sicuro
    prenotazione_cambiata_sicuro(pren_id, prima, (user or {}).get("username"))


@router.put("/{pren_id}")
def modifica_prenotazione(
    pren_id: int,
    req: PrenotazioneUpdate,
    user: dict = Depends(get_current_user),
):
    """Modifica una prenotazione esistente (form «Modifica» del Planning, 2026-10-28)."""
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="la modifica delle prenotazioni")
    if req.stato is not None and req.stato not in stati_srv.codici():
        raise HTTPException(status_code=400, detail=f"Stato non valido: {req.stato}")
    conn = get_clienti_conn()
    try:
        existing = conn.execute(
            "SELECT * FROM clienti_prenotazioni WHERE id = ?", (pren_id,)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")

        config = _get_config(conn)
        soglia = config.get("soglia_pranzo_cena", "15:00")

        # Spostata in un turno chiuso → bloccata (restare dov'era si può sempre)
        nuova_data = req.data_pasto or existing["data_pasto"]
        nuovo_turno = _calcola_turno(req.ora_pasto, soglia) if req.ora_pasto is not None else (
            existing["turno"] or _calcola_turno(existing["ora_pasto"], soglia))
        vecchio_turno = existing["turno"] or _calcola_turno(existing["ora_pasto"], soglia)
        if (nuova_data, nuovo_turno) != (existing["data_pasto"], vecchio_turno):
            _blocca_se_chiuso(config, nuova_data, nuovo_turno)

        updates = []
        values = []

        fields = {
            "data_pasto": req.data_pasto,
            "ora_pasto": req.ora_pasto,
            "pax": req.pax,
            "tavolo": req.tavolo,
            "canale": req.canale,
            "nota_ristorante": req.nota_ristorante,
            "nota_cliente": req.nota_cliente,
            "occasione": req.occasione,
            "allergie_segnalate": req.allergie_segnalate,
            "tavolo_esterno": req.tavolo_esterno,
            "seggioloni": req.seggioloni,
            "stato": req.stato,
            "cliente_id": req.cliente_id,
        }

        for field, value in fields.items():
            if value is not None:
                updates.append(f"{field} = ?")
                values.append(value)

        if req.durata_min is not None:   # 0 = torna alla regola del turno
            updates.append("durata_min = ?")
            values.append(req.durata_min or None)

        # Ricalcola turno se cambia l'ora
        if req.ora_pasto is not None:
            updates.append("turno = ?")
            values.append(_calcola_turno(req.ora_pasto, soglia))

        # «Tenuto fino al» (In opzione): cambiarlo = proroga, l'avviso riparte per la data nuova.
        # Passando a «In opzione» senza data: la proposta di config (come dal pulsante).
        nuova = _data_ok(req.tenuto_fino_al) if req.tenuto_fino_al is not None else (existing["tenuto_fino_al"] or None)
        if req.stato in stati_srv.gruppo("incerta") and req.stato != existing["stato"] and not nuova:
            from app.services.prenotazioni_attese_service import tenuto_fino_proposto
            nuova = tenuto_fino_proposto(conn, req.data_pasto or existing["data_pasto"])
        if nuova != (existing["tenuto_fino_al"] or None):
            updates += ["tenuto_fino_al = ?", "opzione_avvisata = NULL"]
            values.append(nuova)

        updates.append("updated_at = datetime('now','localtime')")
        values.append(pren_id)

        menu_mano = None
        if req.menu is not None:
            menu_mano = req.menu.model_dump() if hasattr(req.menu, "model_dump") else req.menu.dict()
            _menu_in_libreria(menu_mano, user)   # prima dell'UPDATE: la libreria scrive con la sua connessione

        conn.execute(
            f"UPDATE clienti_prenotazioni SET {', '.join(updates)} WHERE id = ?",
            values,
        )
        if req.menu is not None:   # menù messo a mano: dalla libreria o nuovo; nome vuoto = tolto (2026-12-12)
            from app.services import prenotazioni_menu_service as menu_srv
            try:
                menu_srv.metti_su_prenotazione(conn, pren_id, menu_mano)
            except ValueError as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail="Il menù scelto non è più in libreria" if str(e) == "menu" else f"Menù non salvato: {e}")
        conn.commit()
        tavoli_srv.dividi_se_meta(conn, pren_id, user.get("username"))
        tavoli_srv.togli_unione_superata(conn, pren_id)   # unione arrivata da TheFork e non più valida
        if req.stato is not None and req.stato != existing["stato"]:
            from app.services.prenotazioni_attese_service import avvisa_posto_liberato_sicuro
            avvisa_posto_liberato_sicuro(pren_id, existing["stato"], req.stato)

        thefork = invio_tf.dopo_modifica(pren_id, dict(existing))
        _verso_preventivo(pren_id, dict(existing), user)
        return {"message": "Prenotazione aggiornata", "id": pren_id, "thefork": thefork}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Errore modifica prenotazione")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# ============================================================
# ENDPOINT: CAMBIO STATO RAPIDO
# ============================================================

@router.patch("/{pren_id}/stato")
def cambio_stato(
    pren_id: int,
    req: StatoUpdate,
    user: dict = Depends(get_current_user),
):
    """Cambio stato con i passaggi permessi della tabella prenotazioni_stati_transizioni."""
    if req.stato not in stati_srv.codici():
        raise HTTPException(status_code=400, detail=f"Stato non valido: {req.stato}")

    conn = get_clienti_conn()
    try:
        existing = conn.execute(
            "SELECT stato, data_pasto, tenuto_fino_al, thefork_booking_id FROM clienti_prenotazioni WHERE id = ?",
            (pren_id,),
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")

        stato_attuale = existing["stato"]
        transizioni_ok = stati_srv.transizioni(stato_attuale)
        if req.stato not in transizioni_ok:
            raise HTTPException(
                status_code=400,
                detail=f"Da «{stati_srv.etichetta(stato_attuale)}» non si passa a «{stati_srv.etichetta(req.stato)}». "
                       f"Possibili: {', '.join(stati_srv.etichetta(t) for t in transizioni_ok) or 'nessuno'}",
            )

        sets, vals = ["stato = ?", "updated_at = datetime('now','localtime')"], [req.stato]
        if req.stato in stati_srv.gruppo("incerta"):
            # In opzione: la data scelta, o quella che c'era, o la proposta di config.
            # Con un preventivo in attesa vale la sua scadenza (la data resta solo come appunto).
            from app.services.prenotazioni_attese_service import tenuto_fino_proposto
            tenuto = _data_ok(req.tenuto_fino_al) or existing["tenuto_fino_al"] \
                or tenuto_fino_proposto(conn, existing["data_pasto"])
            if tenuto != existing["tenuto_fino_al"]:
                sets += ["tenuto_fino_al = ?", "opzione_avvisata = NULL"]
                vals.append(tenuto)
        conn.execute(
            f"UPDATE clienti_prenotazioni SET {', '.join(sets)} WHERE id = ?",
            (*vals, pren_id),
        )
        conn.commit()
        from app.services.prenotazioni_attese_service import avvisa_posto_liberato_sicuro
        avvisa_posto_liberato_sicuro(pren_id, stato_attuale, req.stato)
        try:  # richiesta dal sito accettata/rifiutata → email al cliente
            from app.services.prenotazioni_sito_service import dopo_cambio_stato
            dopo_cambio_stato(pren_id, stato_attuale, req.stato)
        except Exception as e:  # noqa: BLE001
            logger.warning("email cambio stato #%s: %s", pren_id, e)

        thefork = invio_tf.dopo_modifica(pren_id, {"stato": stato_attuale})
        _verso_preventivo(pren_id, {"stato": stato_attuale}, user)
        return {"message": f"Stato aggiornato: {stato_attuale} → {req.stato}", "id": pren_id, "thefork": thefork}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Errore cambio stato")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


class RiconfermataReq(BaseModel):
    valore: bool = True


@router.patch("/{pren_id}/riconfermata")
def segna_riconfermata(pren_id: int, req: RiconfermataReq, user: dict = Depends(get_current_user)):
    """
    «Confermato»: il cliente ha confermato che viene (mig 250). Non è uno stato: la prenotazione
    resta Prenotata, con un segno che si mette (valore=true) e si toglie (false = passo indietro).
    """
    verifica_ruoli(user, "admin", "sala", "sommelier", "capo_sala", cosa="la conferma di una prenotazione")
    conn = get_clienti_conn()
    try:
        r = conn.execute("SELECT stato FROM clienti_prenotazioni WHERE id = ?", (pren_id,)).fetchone()
        if not r:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")
        if req.valore and r["stato"] != "RECORDED":
            raise HTTPException(status_code=400, detail=f"Si conferma solo una prenotazione «{stati_srv.etichetta('RECORDED')}»")
        conn.execute(
            "UPDATE clienti_prenotazioni SET riconfermata_at = ?, updated_at = datetime('now','localtime') WHERE id = ?",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S") if req.valore else None, pren_id))
        conn.commit()
        return {"id": pren_id, "riconfermata": req.valore}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: CANCELLA PRENOTAZIONE (soft delete → CANCELED)
# ============================================================

@router.delete("/{pren_id}")
def cancella_prenotazione(
    pren_id: int,
    user: dict = Depends(get_current_user),
):
    """Cancella una prenotazione (soft: stato → CANCELED)."""
    conn = get_clienti_conn()
    try:
        existing = conn.execute(
            "SELECT stato FROM clienti_prenotazioni WHERE id = ?", (pren_id,)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")

        conn.execute(
            "UPDATE clienti_prenotazioni SET stato = 'CANCELED', updated_at = datetime('now','localtime') WHERE id = ?",
            (pren_id,),
        )
        conn.commit()
        from app.services.prenotazioni_attese_service import avvisa_posto_liberato_sicuro
        avvisa_posto_liberato_sicuro(pren_id, existing["stato"], "CANCELED")
        thefork = invio_tf.dopo_modifica(pren_id, {"stato": existing["stato"]})
        _verso_preventivo(pren_id, {"stato": existing["stato"]}, user)

        return {"message": "Prenotazione cancellata", "id": pren_id, "thefork": thefork}
    finally:
        conn.close()


# ============================================================
# ENDPOINT: LINK WHATSAPP
# ============================================================

@router.post("/{pren_id}/unisci-in/{altra_id}")
def unisci_prenotazione_doppia(
    pren_id: int,
    altra_id: int,
    user: dict = Depends(get_current_user),
):
    """
    Doppione TheFork / a mano: la prenotazione inserita a mano (`pren_id`, senza id
    TheFork) confluisce in quella TheFork (`altra_id`) e poi si elimina. Si copiano
    sulla TheFork la nota staff (in coda), le allergie, il tavolo e il cliente se lì
    mancano. Non si annulla (conterebbe come cancellazione del cliente).
    """
    conn = get_clienti_conn()
    try:
        a = conn.execute("SELECT * FROM clienti_prenotazioni WHERE id = ?", (pren_id,)).fetchone()
        b = conn.execute("SELECT * FROM clienti_prenotazioni WHERE id = ?", (altra_id,)).fetchone()
        if not a or not b:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")
        if a["thefork_booking_id"]:
            raise HTTPException(status_code=400, detail="Si elimina solo la prenotazione inserita a mano, non quella TheFork")
        if a["data_pasto"] != b["data_pasto"]:
            raise HTTPException(status_code=400, detail="Le due prenotazioni sono in giorni diversi")
        upd = {}
        if a["nota_ristorante"] and (a["nota_ristorante"] not in (b["nota_ristorante"] or "")):
            upd["nota_ristorante"] = " · ".join(x for x in (b["nota_ristorante"], a["nota_ristorante"]) if x)
        for campo in ("allergie_segnalate", "tavolo", "cliente_id", "occasione", "seggioloni",
                      "nota_cliente", "menu_evento", "preventivo_id"):
            if campo in a.keys() and a[campo] and not b[campo]:
                upd[campo] = a[campo]
        if a["reminder_inviato"] and not b["reminder_inviato"]:
            upd["reminder_inviato"] = 1
        if upd:
            conn.execute(
                f"UPDATE clienti_prenotazioni SET {', '.join(f'{k} = ?' for k in upd)}, "
                "updated_at = datetime('now','localtime') WHERE id = ?",
                [*upd.values(), altra_id],
            )
        try:  # il preventivo segue la prenotazione tenuta
            conn.execute("UPDATE clienti_preventivi SET prenotazione_id = ? WHERE prenotazione_id = ?", (altra_id, pren_id))
        except Exception:
            pass
        conn.execute("DELETE FROM clienti_prenotazioni WHERE id = ?", (pren_id,))
        conn.commit()
        return {"tenuta": altra_id, "eliminata": pren_id, "copiati": list(upd.keys()),
                "clienti_diversi": bool(a["cliente_id"] and b["cliente_id"] and a["cliente_id"] != b["cliente_id"])}
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


def _stato_riconferma(p: Dict[str, Any], uscite: Optional[Dict[str, int]]) -> str:
    """no = mai aperta · aperta = WhatsApp aperto dal tasto ma il messaggio non risulta uscito ·
    mandata = uscito (o non verificabile: archivio WhatsApp assente)."""
    if not p.get("reminder_inviato"):
        return "no"
    if uscite is None:
        return "mandata"
    ultimo = uscite.get(p.get("telefono"))
    if not ultimo:
        return "aperta"
    quando = p.get("reminder_at")
    if not quando:
        return "mandata"   # toccata prima che si segnasse l'ora: un messaggio uscito verso il numero c'è
    try:
        dal = datetime.strptime(quando, "%Y-%m-%d %H:%M:%S").timestamp()
    except ValueError:
        return "mandata"
    return "mandata" if ultimo >= dal else "aperta"


@router.post("/{pren_id}/inviato")
def segna_messaggio_inviato(
    pren_id: int,
    tipo: str = Query(default="reminder"),
    user: dict = Depends(get_current_user),
):
    """Segna come inviato il messaggio WhatsApp di riconferma (reminder) o di conferma."""
    colonna = {"reminder": "reminder_inviato", "conferma": "conferma_inviata"}.get(tipo)
    if not colonna:
        raise HTTPException(status_code=400, detail="tipo: reminder o conferma")
    conn = get_clienti_conn()
    try:
        ora = ", reminder_at = datetime('now','localtime')" if tipo == "reminder" else ""
        cur = conn.execute(
            f"UPDATE clienti_prenotazioni SET {colonna} = 1{ora}, updated_at = datetime('now','localtime') WHERE id = ?",
            (pren_id,),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")
        return {"id": pren_id, colonna: 1}
    finally:
        conn.close()


_GIORNI_IT = ("lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica")
_MESI_IT = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
            "settembre", "ottobre", "novembre", "dicembre")


def _quando_a_parole(data_pasto: Optional[str], turno: Optional[str], oggi: Optional[date] = None) -> str:
    """Il giorno della prenotazione detto com'è rispetto a oggi, per i messaggi ({quando}):
    «stasera» / «oggi a pranzo», «domani sera» / «domani a pranzo», altrimenti «sabato 5 dicembre».
    Marco 2026-11-27: la riconferma mandata il giorno stesso diceva «domani» invece di «stasera»."""
    try:
        d = datetime.strptime(data_pasto or "", "%Y-%m-%d").date()
    except ValueError:
        return data_pasto or ""
    oggi = oggi or date.today()
    pranzo = (turno or "") == "pranzo"
    if d == oggi:
        return "oggi a pranzo" if pranzo else "stasera"
    if d == oggi + timedelta(days=1):
        return "domani a pranzo" if pranzo else "domani sera"
    return f"{_GIORNI_IT[d.weekday()]} {d.day} {_MESI_IT[d.month - 1]}"


@router.get("/{pren_id}/wa-link")
def get_wa_link(
    pren_id: int,
    tipo: str = Query(default="conferma"),
    user: dict = Depends(get_current_user),
):
    """Genera link WhatsApp precompilato per conferma o reminder."""
    conn = get_clienti_conn()
    try:
        row = conn.execute("""
            SELECT p.*, c.nome, c.cognome, c.telefono
            FROM clienti_prenotazioni p
            LEFT JOIN clienti c ON p.cliente_id = c.id
            WHERE p.id = ?
        """, (pren_id,)).fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")

        telefono = row["telefono"]
        if not telefono:
            raise HTTPException(status_code=400, detail="Cliente senza telefono")

        config = _get_config(conn)
        template_key = f"template_wa_{tipo}"
        template = config.get(template_key, "Ciao {nome}, confermiamo la prenotazione per {pax} persone il {data} alle {ora}.")

        try:
            data_txt = datetime.strptime(row["data_pasto"], "%Y-%m-%d").strftime("%d/%m/%Y")
        except (TypeError, ValueError):
            data_txt = row["data_pasto"]
        soglia = config.get("soglia_pranzo_cena", "15:00")
        quando = _quando_a_parole(row["data_pasto"], row["turno"] or _calcola_turno(row["ora_pasto"], soglia))
        messaggio = fill_template(template,
            nome=row["nome"] or "",
            cognome=row["cognome"] or "",
            pax=row["pax"],
            data=data_txt,
            ora=(row["ora_pasto"] or "")[:5],
            quando=quando,
        )

        link = build_wa_link(telefono, messaggio)
        if not link:
            raise HTTPException(status_code=400, detail="Numero di telefono non valido")

        return {"link": link, "messaggio": messaggio, "telefono": telefono}
    finally:
        conn.close()


# ============================================================
# ARCHIVIO: tutte le prenotazioni con filtri (redesign 2026-10-19)
# Prima stava in Clienti (/clienti/prenotazioni/lista); la tabella è del modulo
# Prenotazioni, quindi l'archivio vive qui. Il nome cliente arriva dal LEFT JOIN
# come nel Planning.
# ============================================================
@router.get("/archivio/")
def archivio_prenotazioni(
    q: Optional[str] = None,
    stato: Optional[str] = None,
    canale: Optional[str] = None,
    data_da: Optional[str] = None,
    data_a: Optional[str] = None,
    ordine: str = Query("pasto_desc", description="pasto_desc | pasto_asc | inserita_desc | inserita_asc"),
    limit: int = Query(50, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    # Ordinamento scelto dall'elenco (Marco 2026-11-27): per giorno e ora del pasto, o per quando è stata inserita
    ordina = {
        "pasto_desc": "p.data_pasto DESC, p.ora_pasto DESC, p.id DESC",
        "pasto_asc": "p.data_pasto ASC, p.ora_pasto ASC, p.id ASC",
        "inserita_desc": "p.data_prenotazione DESC, p.id DESC",
        "inserita_asc": "p.data_prenotazione IS NULL, p.data_prenotazione ASC, p.id ASC",
    }.get(ordine)
    if not ordina:
        raise HTTPException(status_code=400, detail="ordine: pasto_desc, pasto_asc, inserita_desc o inserita_asc")
    conn = get_clienti_conn()
    try:
        where, params = [], []
        if stato:
            where.append("p.stato = ?"); params.append(stato)
        if canale:
            where.append("p.canale = ?"); params.append(canale)
        if data_da:
            where.append("p.data_pasto >= ?"); params.append(data_da)
        if data_a:
            where.append("p.data_pasto <= ?"); params.append(data_a)
        if q:
            where.append("(c.nome LIKE ? OR c.cognome LIKE ? OR c.nome2 LIKE ? OR c.cognome2 LIKE ? "
                         "OR p.nota_ristorante LIKE ? OR p.nota_cliente LIKE ? OR p.occasione LIKE ?)")
            params.extend([f"%{q}%"] * 7)
        where_sql = " AND ".join(where) if where else "1=1"
        totale = conn.execute(
            f"SELECT COUNT(*) FROM clienti_prenotazioni p LEFT JOIN clienti c ON c.id = p.cliente_id WHERE {where_sql}",
            params).fetchone()[0]
        rows = conn.execute(f"""
            SELECT p.*, c.nome AS cliente_nome, c.cognome AS cliente_cognome,
                   c.telefono AS cliente_telefono, c.vip AS cliente_vip
            FROM clienti_prenotazioni p
            LEFT JOIN clienti c ON c.id = p.cliente_id
            WHERE {where_sql}
            ORDER BY {ordina}
            LIMIT ? OFFSET ?""", params + [limit, offset]).fetchall()
        return {"prenotazioni": [dict(r) for r in rows], "totale": totale, "limit": limit, "offset": offset}
    finally:
        conn.close()


@router.get("/archivio/riepilogo/")
def archivio_riepilogo():
    """I tre numeri in testa all'archivio: prenotazioni, no-show, persone medie a tavolo."""
    conn = get_clienti_conn()
    try:
        tot = conn.execute("SELECT COUNT(*) FROM clienti_prenotazioni").fetchone()[0]
        no_show = conn.execute("SELECT COUNT(*) FROM clienti_prenotazioni WHERE stato = 'NO_SHOW'").fetchone()[0]
        pax = conn.execute("SELECT AVG(pax) FROM clienti_prenotazioni "
                           "WHERE stato IN ('SEATED','ARRIVED','BILL','LEFT')").fetchone()[0]
        return {"totale": tot, "no_show": no_show, "pax_medio": round(pax, 1) if pax else 0}
    finally:
        conn.close()
