# @version: v1.0 — Ore del mese: griglia, correzioni in bozza, export che ufficializza (2026-12-04)
# Modulo: dipendenti (sotto-modulo turni) — [core]
# -*- coding: utf-8 -*-
"""
Ore del mese — TRGB Gestionale

A cosa serve: dare allo studio paghe le ore lavorate del mese.

Come gira (deciso da Marco il 2026-12-04):
- La griglia dipendenti × giorni parte dai turni veri, con la pausa già tolta
  (stessa regola del foglio settimana: turni_service.calcola_ore_nette_giorno).
- Una cella si corregge: orari diversi, turno non fatto, turno in più, assenza.
  La correzione resta in BOZZA (turni_ore_mese_correzioni): turni veri, foglio
  settimana e costi non cambiano.
- L'EXPORT (PDF o Excel) rende il mese UFFICIALE: tutte le correzioni in bozza
  vengono riportate sui turni veri. Da lì in poi ogni correzione va subito sul
  turno vero.
- «Torna al programmato» funziona sempre: prima dell'export butta la bozza,
  dopo rimette i turni com'erano (fotografia in originale_json).

Regole di conteggio:
- FERIE e MALATTIA: la giornata vale 0 ore anche se in programma c'era un turno.
  PERMESSO: contano le ore dei turni fatti quel giorno.
- Turni OPZIONALE / ANNULLATO: non contano (come nel foglio settimana).
- Domeniche e festivi: festività a data fissa da dipendenti_settings
  (`ore_mese_festivi_fissi`) + Pasquetta calcolata.

Tabelle: turni_ore_mese, turni_ore_mese_correzioni (mig 264).
"""

from __future__ import annotations

import calendar
import json
import sqlite3
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Set, Tuple

from app.models.dipendenti_db import get_dipendenti_conn
from app.services import turni_service

SERVIZI = ("PRANZO", "CENA")
ASSENZE_A_ZERO_ORE = ("FERIE", "MALATTIA")
ORIGINE_TURNO = "ORE_MESE"
GIORNI_SIGLA = ["L", "M", "M", "G", "V", "S", "D"]
GIORNI_NOME = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
MESI = ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio",
        "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"]


class OreMeseErrore(ValueError):
    """Errore da mostrare all'utente così com'è (il router lo traduce in 400)."""


# ============================================================
# BASE
# ============================================================
def _assicura_tabelle(conn: sqlite3.Connection) -> None:
    """Rete di sicurezza se la migrazione 264 non è ancora girata (DB appena creato)."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS turni_ore_mese (
            anno INTEGER NOT NULL, mese INTEGER NOT NULL,
            ufficiale_il TEXT, ufficiale_da TEXT,
            ultimo_export_il TEXT, ultimo_export_da TEXT, ultimo_export_formato TEXT,
            PRIMARY KEY (anno, mese)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS turni_ore_mese_correzioni (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dipendente_id INTEGER NOT NULL, data TEXT NOT NULL,
            righe_json TEXT NOT NULL DEFAULT '[]',
            assenza_tipo TEXT NOT NULL DEFAULT '',
            note TEXT, originale_json TEXT, applicata_il TEXT, creato_da TEXT,
            creato_il TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            aggiornato_il TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            UNIQUE (dipendente_id, data)
        )
    """)


def _adesso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _valida_mese(anno: int, mese: int) -> None:
    if not (2000 <= int(anno) <= 2100) or not (1 <= int(mese) <= 12):
        raise OreMeseErrore(f"Mese non valido: {mese}/{anno}")


def _estremi(anno: int, mese: int) -> Tuple[str, str]:
    ultimo = calendar.monthrange(anno, mese)[1]
    return f"{anno}-{mese:02d}-01", f"{anno}-{mese:02d}-{ultimo:02d}"


def _pasqua(anno: int) -> date:
    a, b, c = anno % 19, anno // 100, anno % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    return date(anno, (h + l_ - 7 * m + 114) // 31, ((h + l_ - 7 * m + 114) % 31) + 1)


def _festivi_fissi(conn: sqlite3.Connection) -> Set[str]:
    try:
        row = conn.execute(
            "SELECT value FROM dipendenti_settings WHERE key = 'ore_mese_festivi_fissi'"
        ).fetchone()
    except sqlite3.OperationalError:
        row = None
    if not row or not row[0]:
        return set()
    return {p.strip() for p in str(row[0]).split(",") if p.strip()}


def _nome_festivo(d: date, fissi: Set[str]) -> Optional[str]:
    if d == _pasqua(d.year) + timedelta(days=1):
        return "Pasquetta"
    if d.strftime("%m-%d") in fissi:
        return "Festivo"
    return None


def _hhmm(s: Any) -> str:
    """'9:5' / '09:05:00' → '09:05'. Solleva OreMeseErrore se non è un orario."""
    txt = str(s or "").strip()
    try:
        hh, mm = txt.split(":")[:2]
        h, m = int(hh), int(mm)
    except Exception:
        raise OreMeseErrore(f"Orario non valido: «{txt}» (serve HH:MM)")
    if not (0 <= h <= 24 and 0 <= m <= 59) or (h == 24 and m != 0):
        raise OreMeseErrore(f"Orario non valido: «{txt}»")
    return f"{h:02d}:{m:02d}"


# ============================================================
# LETTURA: turni veri, assenze, correzioni
# ============================================================
_SQL_TURNI = """
    SELECT tc.id, tc.dipendente_id, tc.data, tc.turno_tipo_id,
           tc.ora_inizio AS ora_inizio_raw, tc.ora_fine AS ora_fine_raw,
           COALESCE(tc.ora_inizio, tt.ora_inizio) AS ora_inizio,
           COALESCE(tc.ora_fine, tt.ora_fine)     AS ora_fine,
           tc.stato, tc.ore_effettive, tc.origine, tc.origine_ref_id,
           tc.slot_index, tc.note,
           UPPER(COALESCE(tt.servizio, '')) AS servizio
      FROM turni_calendario tc
      JOIN turni_tipi tt ON tt.id = tc.turno_tipo_id
"""


def _turni_veri(conn, da: str, a: str, dipendente_id: Optional[int] = None) -> List[Dict[str, Any]]:
    sql = _SQL_TURNI + " WHERE tc.data BETWEEN ? AND ?"
    par: List[Any] = [da, a]
    if dipendente_id is not None:
        sql += " AND tc.dipendente_id = ?"
        par.append(dipendente_id)
    sql += " ORDER BY tc.data, CASE servizio WHEN 'PRANZO' THEN 0 ELSE 1 END, tc.ora_inizio, tc.id"
    return [dict(r) for r in conn.execute(sql, par).fetchall()]


def _riga_da_turno(t: Dict[str, Any]) -> Dict[str, Any]:
    stato = (t.get("stato") or "CONFERMATO").upper()
    return {
        "turno_id": int(t["id"]),
        "servizio": t.get("servizio") or "",
        "ora_inizio": (t.get("ora_inizio") or "")[:5],
        "ora_fine": (t.get("ora_fine") or "")[:5],
        "lavorato": stato == "CONFERMATO",
        "stato": stato,
        "ore_effettive": t.get("ore_effettive"),
    }


def _conta_ore(righe: List[Dict[str, Any]], pausa_p: int, pausa_c: int) -> Tuple[float, float, int]:
    """(ore lorde, ore nette, minuti di pausa tolti) delle righe lavorate."""
    turni = [
        {
            "ora_inizio": r.get("ora_inizio"), "ora_fine": r.get("ora_fine"),
            "servizio": r.get("servizio"), "stato": "CONFERMATO",
            "ore_effettive": r.get("ore_effettive"),
        }
        for r in righe if r.get("lavorato")
    ]
    if not turni:
        return 0.0, 0.0, 0
    lorde = 0.0
    for t in turni:
        if t["ore_effettive"] is not None:
            try:
                lorde += float(t["ore_effettive"])
            except Exception:
                pass
        else:
            lorde += turni_service.ore_lorde(t["ora_inizio"] or "", t["ora_fine"] or "")
    nette = turni_service.calcola_ore_nette_giorno(turni, pausa_p, pausa_c)
    return round(lorde, 2), round(nette, 2), int(round((lorde - nette) * 60))


def stato_mese(conn: sqlite3.Connection, anno: int, mese: int) -> Dict[str, Any]:
    row = conn.execute(
        "SELECT * FROM turni_ore_mese WHERE anno = ? AND mese = ?", (anno, mese)
    ).fetchone()
    d = dict(row) if row else {}
    return {
        "ufficiale": bool(d.get("ufficiale_il")),
        "ufficiale_il": d.get("ufficiale_il"),
        "ufficiale_da": d.get("ufficiale_da"),
        "ultimo_export_il": d.get("ultimo_export_il"),
        "ultimo_export_da": d.get("ultimo_export_da"),
        "ultimo_export_formato": d.get("ultimo_export_formato"),
    }


def _tipo_contratto(d: Dict[str, Any]) -> str:
    if d.get("intermittente"):
        return "Intermittente"
    if d.get("a_chiamata"):
        return "A chiamata"
    return (d.get("tipo_rapporto") or "").strip() or "Fisso"


# ============================================================
# GRIGLIA DEL MESE
# ============================================================
def griglia(anno: int, mese: int) -> Dict[str, Any]:
    """Tutto quello che serve alla schermata e agli export.

    {
      anno, mese, titolo, stato: {ufficiale, ufficiale_il, ...}, correzioni_in_bozza,
      giorni: [{data, giorno, sigla, domenica, festivo, nome_festivo, chiuso}],
      dipendenti: [{id, nome, cognome, codice_fiscale, tipo, a_chiamata, reparto_id,
                    reparto, livello, qualifica, attivo,
                    celle: {data: {ore, lorde, pausa_min, righe, assenza,
                                   corretta, bozza, programmato, note}},
                    totali: {giorni, ore, ore_festive, ferie, malattia, permesso}}],
    }
    """
    _valida_mese(anno, mese)
    da, a = _estremi(anno, mese)
    conn = get_dipendenti_conn()
    try:
        _assicura_tabelle(conn)
        fissi = _festivi_fissi(conn)
        n_giorni = calendar.monthrange(anno, mese)[1]
        date_mese = [date(anno, mese, g) for g in range(1, n_giorni + 1)]
        try:
            chiusi = set(turni_service.giorni_chiusi_nel_range(date_mese))
        except Exception:
            chiusi = set()

        giorni = []
        speciali: Set[str] = set()
        for d in date_mese:
            iso = d.isoformat()
            nome_f = _nome_festivo(d, fissi)
            dom = d.weekday() == 6
            if dom or nome_f:
                speciali.add(iso)
            giorni.append({
                "data": iso, "giorno": d.day, "sigla": GIORNI_SIGLA[d.weekday()],
                "nome": GIORNI_NOME[d.weekday()],
                "domenica": dom, "festivo": bool(nome_f), "nome_festivo": nome_f,
                "chiuso": iso in chiusi,
            })

        reparti = {
            int(r["id"]): dict(r)
            for r in conn.execute(
                "SELECT id, codice, nome, pausa_pranzo_min, pausa_cena_min FROM reparti"
            ).fetchall()
        }

        turni_per: Dict[Tuple[int, str], List[Dict[str, Any]]] = {}
        for t in _turni_veri(conn, da, a):
            turni_per.setdefault((int(t["dipendente_id"]), t["data"]), []).append(t)

        assenze_per: Dict[Tuple[int, str], Dict[str, Any]] = {}
        for r in conn.execute(
            "SELECT id, dipendente_id, data, tipo, note FROM assenze WHERE data BETWEEN ? AND ?",
            (da, a),
        ).fetchall():
            assenze_per[(int(r["dipendente_id"]), r["data"])] = dict(r)

        corr_per: Dict[Tuple[int, str], Dict[str, Any]] = {}
        for r in conn.execute(
            "SELECT * FROM turni_ore_mese_correzioni WHERE data BETWEEN ? AND ?", (da, a)
        ).fetchall():
            corr_per[(int(r["dipendente_id"]), r["data"])] = dict(r)

        con_dati = {k[0] for k in turni_per} | {k[0] for k in assenze_per} | {k[0] for k in corr_per}
        dip_rows = [dict(r) for r in conn.execute("SELECT * FROM dipendenti").fetchall()]
        dip_rows = [d for d in dip_rows if d.get("attivo") or int(d["id"]) in con_dati]
        dip_rows.sort(key=lambda d: (
            1 if d.get("a_chiamata") else 0,
            (d.get("cognome") or "").lower(), (d.get("nome") or "").lower(),
        ))

        dipendenti = []
        bozze = 0
        for d in dip_rows:
            dip_id = int(d["id"])
            rep = reparti.get(int(d["reparto_id"])) if d.get("reparto_id") else None
            pausa_p = int((rep or {}).get("pausa_pranzo_min") or 0) if rep else 30
            pausa_c = int((rep or {}).get("pausa_cena_min") or 0) if rep else 30

            celle: Dict[str, Dict[str, Any]] = {}
            tot = {"giorni": 0, "ore": 0.0, "ore_festive": 0.0,
                   "ferie": 0, "malattia": 0, "permesso": 0}
            for g in giorni:
                iso = g["data"]
                veri = turni_per.get((dip_id, iso), [])
                ass_vera = assenze_per.get((dip_id, iso))
                corr = corr_per.get((dip_id, iso))
                bozza = bool(corr and not corr.get("applicata_il"))
                if not veri and not ass_vera and not corr:
                    continue

                if bozza:
                    righe = json.loads(corr.get("righe_json") or "[]")
                    assenza = (corr.get("assenza_tipo") or "") or None
                    programmato = [_riga_da_turno(t) for t in veri
                                   if (t.get("stato") or "").upper() != "ANNULLATO"]
                    progr_assenza = ass_vera["tipo"] if ass_vera else None
                else:
                    righe = [_riga_da_turno(t) for t in veri
                             if (t.get("stato") or "").upper() != "ANNULLATO" or corr]
                    assenza = ass_vera["tipo"] if ass_vera else None
                    programmato, progr_assenza = None, None
                    if corr and corr.get("originale_json"):
                        orig = json.loads(corr["originale_json"])
                        programmato = [
                            {"turno_id": o["id"], "servizio": o.get("servizio") or "",
                             "ora_inizio": (o.get("ora_inizio") or "")[:5],
                             "ora_fine": (o.get("ora_fine") or "")[:5],
                             "lavorato": (o.get("stato") or "").upper() == "CONFERMATO"}
                            for o in orig.get("turni", [])
                            if (o.get("stato") or "").upper() != "ANNULLATO"
                        ]
                        progr_assenza = (orig.get("assenza") or {}).get("tipo")

                lorde, nette, pausa_min = _conta_ore(righe, pausa_p, pausa_c)
                if assenza in ASSENZE_A_ZERO_ORE:
                    lorde, nette, pausa_min = 0.0, 0.0, 0

                celle[iso] = {
                    "ore": nette, "lorde": lorde, "pausa_min": pausa_min,
                    "righe": righe, "assenza": assenza,
                    "corretta": bool(corr), "bozza": bozza,
                    "programmato": programmato, "programmato_assenza": progr_assenza,
                    "note": (corr or {}).get("note"),
                }
                if bozza:
                    bozze += 1
                if nette > 0:
                    tot["giorni"] += 1
                    tot["ore"] += nette
                    if iso in speciali:
                        tot["ore_festive"] += nette
                if assenza:
                    chiave = assenza.lower()
                    if chiave in tot:
                        tot[chiave] += 1

            tot["ore"] = round(tot["ore"], 2)
            tot["ore_festive"] = round(tot["ore_festive"], 2)
            dipendenti.append({
                "id": dip_id,
                "nome": d.get("nome") or "", "cognome": d.get("cognome") or "",
                "codice_fiscale": d.get("codice_fiscale") or "",
                "tipo": _tipo_contratto(d),
                "a_chiamata": bool(d.get("a_chiamata")),
                "attivo": bool(d.get("attivo")),
                "reparto_id": d.get("reparto_id"),
                "reparto": (rep or {}).get("nome") or "",
                "livello": d.get("livello") or "", "qualifica": d.get("qualifica") or "",
                "pausa_pranzo_min": pausa_p, "pausa_cena_min": pausa_c,
                "celle": celle, "totali": tot,
            })

        return {
            "anno": anno, "mese": mese, "titolo": f"{MESI[mese - 1]} {anno}",
            "stato": stato_mese(conn, anno, mese),
            "correzioni_in_bozza": bozze,
            "giorni": giorni,
            "dipendenti": dipendenti,
            "reparti": [{"id": r["id"], "nome": r["nome"]} for r in reparti.values()],
        }
    finally:
        conn.close()


# ============================================================
# SCRITTURA: applicare una correzione ai turni veri
# ============================================================
def _fotografia(conn, dipendente_id: int, data: str) -> Dict[str, Any]:
    turni = [
        {
            "id": int(t["id"]), "turno_tipo_id": t["turno_tipo_id"],
            "ora_inizio_raw": t["ora_inizio_raw"], "ora_fine_raw": t["ora_fine_raw"],
            "ora_inizio": t["ora_inizio"], "ora_fine": t["ora_fine"],
            "stato": t["stato"], "ore_effettive": t["ore_effettive"],
            "servizio": t["servizio"],
        }
        for t in _turni_veri(conn, data, data, dipendente_id)
    ]
    ass = conn.execute(
        "SELECT tipo, note FROM assenze WHERE dipendente_id = ? AND data = ?",
        (dipendente_id, data),
    ).fetchone()
    return {"turni": turni, "assenza": dict(ass) if ass else None}


def _applica(conn: sqlite3.Connection, corr: Dict[str, Any]) -> None:
    """Porta sui turni veri lo stato descritto dalla correzione. Non fa commit."""
    dip_id, data, corr_id = int(corr["dipendente_id"]), corr["data"], int(corr["id"])
    righe = json.loads(corr.get("righe_json") or "[]")
    originale = corr.get("originale_json") or json.dumps(
        _fotografia(conn, dip_id, data), ensure_ascii=False
    )
    veri = {int(t["id"]): t for t in _turni_veri(conn, data, data, dip_id)}

    for r in righe:
        tid = r.get("turno_id")
        if tid and int(tid) in veri:
            if r.get("lavorato"):
                conn.execute(
                    """UPDATE turni_calendario
                          SET ora_inizio = ?, ora_fine = ?, stato = 'CONFERMATO',
                              ore_effettive = NULL
                        WHERE id = ?""",
                    (r["ora_inizio"], r["ora_fine"], int(tid)),
                )
            else:
                conn.execute(
                    "UPDATE turni_calendario SET stato = 'ANNULLATO' WHERE id = ?", (int(tid),)
                )
        elif r.get("lavorato"):
            r["turno_id"] = _crea_turno(conn, dip_id, data, r, corr_id)

    desiderata = (corr.get("assenza_tipo") or "").strip()
    esiste = conn.execute(
        "SELECT id FROM assenze WHERE dipendente_id = ? AND data = ?", (dip_id, data)
    ).fetchone()
    if desiderata:
        if esiste:
            conn.execute("UPDATE assenze SET tipo = ? WHERE id = ?", (desiderata, esiste["id"]))
        else:
            conn.execute(
                "INSERT INTO assenze (dipendente_id, data, tipo, note) VALUES (?, ?, ?, ?)",
                (dip_id, data, desiderata, "da Ore del mese"),
            )
    elif esiste:
        conn.execute("DELETE FROM assenze WHERE id = ?", (esiste["id"],))

    conn.execute(
        """UPDATE turni_ore_mese_correzioni
              SET righe_json = ?, originale_json = ?, applicata_il = ?, aggiornato_il = ?
            WHERE id = ?""",
        (json.dumps(righe, ensure_ascii=False), originale, _adesso(), _adesso(), corr_id),
    )


def _crea_turno(conn, dip_id: int, data: str, r: Dict[str, Any], corr_id: int) -> int:
    rep = conn.execute(
        """SELECT r.codice FROM dipendenti d JOIN reparti r ON r.id = d.reparto_id
            WHERE d.id = ?""",
        (dip_id,),
    ).fetchone()
    if not rep:
        raise OreMeseErrore(
            "Questo dipendente non ha un reparto: assegnalo in Anagrafica prima di aggiungere un turno."
        )
    servizio = (r.get("servizio") or "").upper()
    tipo_id = turni_service.trova_o_crea_tipo_default(
        conn, rep["codice"], servizio, r["ora_inizio"], r["ora_fine"]
    )
    slot = conn.execute(
        """SELECT COALESCE(MAX(tc.slot_index), -1) + 1
             FROM turni_calendario tc JOIN turni_tipi tt ON tt.id = tc.turno_tipo_id
            WHERE tc.data = ? AND tt.ruolo = ? AND UPPER(COALESCE(tt.servizio,'')) = ?""",
        (data, rep["codice"], servizio),
    ).fetchone()[0]
    cur = conn.execute(
        """INSERT INTO turni_calendario
           (dipendente_id, turno_tipo_id, data, ora_inizio, ora_fine,
            stato, note, slot_index, origine, origine_ref_id)
           VALUES (?, ?, ?, ?, ?, 'CONFERMATO', ?, ?, ?, ?)""",
        (dip_id, tipo_id, data, r["ora_inizio"], r["ora_fine"],
         "aggiunto da Ore del mese", int(slot), ORIGINE_TURNO, str(corr_id)),
    )
    return int(cur.lastrowid)


def _ripristina(conn: sqlite3.Connection, corr: Dict[str, Any]) -> None:
    """Rimette turni e assenza com'erano prima della correzione applicata."""
    dip_id, data, corr_id = int(corr["dipendente_id"]), corr["data"], int(corr["id"])
    orig = json.loads(corr.get("originale_json") or "{}")
    for o in orig.get("turni", []):
        conn.execute(
            """UPDATE turni_calendario
                  SET ora_inizio = ?, ora_fine = ?, stato = ?, ore_effettive = ?
                WHERE id = ?""",
            (o.get("ora_inizio_raw"), o.get("ora_fine_raw"), o.get("stato") or "CONFERMATO",
             o.get("ore_effettive"), int(o["id"])),
        )
    conn.execute(
        "DELETE FROM turni_calendario WHERE origine = ? AND origine_ref_id = ?",
        (ORIGINE_TURNO, str(corr_id)),
    )
    conn.execute("DELETE FROM assenze WHERE dipendente_id = ? AND data = ?", (dip_id, data))
    ass = orig.get("assenza")
    if ass:
        conn.execute(
            "INSERT INTO assenze (dipendente_id, data, tipo, note) VALUES (?, ?, ?, ?)",
            (dip_id, data, ass.get("tipo"), ass.get("note")),
        )


# ============================================================
# API DEL SERVIZIO
# ============================================================
def salva_correzione(
    dipendente_id: int,
    data: str,
    righe: List[Dict[str, Any]],
    assenza_tipo: Optional[str],
    note: Optional[str],
    utente: str,
) -> Dict[str, Any]:
    """Salva la cella corretta. Mese in bozza → resta bozza. Mese ufficiale →
    va subito sui turni veri."""
    try:
        giorno = date.fromisoformat(data)
    except Exception:
        raise OreMeseErrore(f"Data non valida: {data}")
    assenza = (assenza_tipo or "").strip().upper()
    if assenza and assenza not in turni_service.TIPI_ASSENZA:
        raise OreMeseErrore(f"Assenza non valida: {assenza}")

    conn = get_dipendenti_conn()
    try:
        _assicura_tabelle(conn)
        if not conn.execute("SELECT 1 FROM dipendenti WHERE id = ?", (dipendente_id,)).fetchone():
            raise OreMeseErrore("Dipendente non trovato")
        turni_giorno = _turni_veri(conn, data, data, dipendente_id)
        veri = {int(t["id"]) for t in turni_giorno}

        pulite: List[Dict[str, Any]] = []
        for r in righe or []:
            servizio = str(r.get("servizio") or "").upper().strip()
            if servizio not in SERVIZI:
                raise OreMeseErrore("Ogni turno deve essere di pranzo o di cena")
            tid = r.get("turno_id")
            if tid is not None and int(tid) not in veri:
                raise OreMeseErrore("Uno dei turni non esiste più: ricarica la pagina")
            lavorato = bool(r.get("lavorato", True))
            if tid is None and not lavorato:
                continue  # turno nuovo non fatto = niente
            ini, fin = _hhmm(r.get("ora_inizio")), _hhmm(r.get("ora_fine"))
            if lavorato and turni_service.ore_lorde(ini, fin) <= 0:
                raise OreMeseErrore(f"Entrata e uscita uguali ({ini}): controlla gli orari")
            pulite.append({
                "turno_id": int(tid) if tid is not None else None,
                "servizio": servizio, "ora_inizio": ini, "ora_fine": fin,
                "lavorato": lavorato,
            })

        # La correzione descrive TUTTA la giornata: un turno vero che il client
        # non ha nominato resta com'è (mai farlo sparire in silenzio).
        nominati = {r["turno_id"] for r in pulite if r["turno_id"] is not None}
        for t in turni_giorno:
            if int(t["id"]) in nominati or (t.get("stato") or "").upper() == "ANNULLATO":
                continue
            r = _riga_da_turno(t)
            pulite.append({
                "turno_id": r["turno_id"], "servizio": r["servizio"],
                "ora_inizio": r["ora_inizio"], "ora_fine": r["ora_fine"],
                "lavorato": r["lavorato"],
            })

        esiste = conn.execute(
            "SELECT * FROM turni_ore_mese_correzioni WHERE dipendente_id = ? AND data = ?",
            (dipendente_id, data),
        ).fetchone()
        righe_txt = json.dumps(pulite, ensure_ascii=False)
        nota = (note or "").strip() or None
        if esiste:
            conn.execute(
                """UPDATE turni_ore_mese_correzioni
                      SET righe_json = ?, assenza_tipo = ?, note = ?, aggiornato_il = ?
                    WHERE id = ?""",
                (righe_txt, assenza, nota, _adesso(), esiste["id"]),
            )
            corr_id = int(esiste["id"])
        else:
            cur = conn.execute(
                """INSERT INTO turni_ore_mese_correzioni
                   (dipendente_id, data, righe_json, assenza_tipo, note, creato_da)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (dipendente_id, data, righe_txt, assenza, nota, utente),
            )
            corr_id = int(cur.lastrowid)

        ufficiale = stato_mese(conn, giorno.year, giorno.month)["ufficiale"]
        gia_applicata = bool(esiste and esiste["applicata_il"])
        if ufficiale or gia_applicata:
            corr = dict(conn.execute(
                "SELECT * FROM turni_ore_mese_correzioni WHERE id = ?", (corr_id,)
            ).fetchone())
            _applica(conn, corr)
        conn.commit()
        return {"ok": True, "applicata": bool(ufficiale or gia_applicata)}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def annulla_correzione(dipendente_id: int, data: str) -> Dict[str, Any]:
    """«Torna al programmato»: butta la bozza, o rimette i turni com'erano."""
    conn = get_dipendenti_conn()
    try:
        _assicura_tabelle(conn)
        row = conn.execute(
            "SELECT * FROM turni_ore_mese_correzioni WHERE dipendente_id = ? AND data = ?",
            (dipendente_id, data),
        ).fetchone()
        if not row:
            return {"ok": True, "trovata": False}
        corr = dict(row)
        if corr.get("applicata_il"):
            _ripristina(conn, corr)
        conn.execute("DELETE FROM turni_ore_mese_correzioni WHERE id = ?", (corr["id"],))
        conn.commit()
        return {"ok": True, "trovata": True, "ripristinati_turni": bool(corr.get("applicata_il"))}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ufficializza(anno: int, mese: int, utente: str, formato: str = "") -> Dict[str, Any]:
    """Chiamata dall'export: applica le bozze ai turni veri e segna il mese ufficiale.
    Idempotente: su un mese già ufficiale aggiorna solo «ultimo export»."""
    _valida_mese(anno, mese)
    da, a = _estremi(anno, mese)
    conn = get_dipendenti_conn()
    try:
        _assicura_tabelle(conn)
        bozze = [dict(r) for r in conn.execute(
            """SELECT * FROM turni_ore_mese_correzioni
                WHERE data BETWEEN ? AND ? AND applicata_il IS NULL ORDER BY data""",
            (da, a),
        ).fetchall()]
        for corr in bozze:
            _applica(conn, corr)
        ora = _adesso()
        conn.execute(
            "INSERT OR IGNORE INTO turni_ore_mese (anno, mese) VALUES (?, ?)", (anno, mese)
        )
        conn.execute(
            """UPDATE turni_ore_mese
                  SET ufficiale_il = COALESCE(ufficiale_il, ?),
                      ufficiale_da = COALESCE(ufficiale_da, ?),
                      ultimo_export_il = ?, ultimo_export_da = ?, ultimo_export_formato = ?
                WHERE anno = ? AND mese = ?""",
            (ora, utente, ora, utente, formato or None, anno, mese),
        )
        conn.commit()
        return {"ok": True, "correzioni_applicate": len(bozze), **stato_mese(conn, anno, mese)}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
