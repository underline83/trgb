# @version: v1.8-statistiche (2026-11-30: Prodotti per periodi dai conti di cassa — /statistiche/prodotti/periodi/); v1.4-statistiche (2026-11-30: linguetta Canali — /statistiche/canali/); v1.3-statistiche (2026-10-23: linguetta Sito — /statistiche/sito)
# -*- coding: utf-8 -*-
# Modulo: statistiche
"""
TRGB — Router Statistiche (Modulo Statistiche)

Endpoint per import dati iPratico e query analytics.

1. POST /statistiche/import-ipratico   — Import export iPratico (.xls HTML)
2. GET  /statistiche/mesi              — Lista mesi importati
3. GET  /statistiche/categorie         — Riepilogo categorie (filtro anno/mese)
4. GET  /statistiche/prodotti          — Dettaglio prodotti (filtro anno/mese/categoria)
5. GET  /statistiche/top-prodotti      — Top N prodotti per fatturato
6. GET  /statistiche/trend             — Trend mensile per categoria o prodotto
7. DELETE /statistiche/mese/{anno}/{mese} — Elimina un mese importato
8. GET  /statistiche/storico/yoy       — Storico incassi pluriennale (YoY)
9. GET  /statistiche/storico/weekday   — Media incassi/coperti per giorno settimana
10. GET /statistiche/coperto           — Spesa per coperto per categoria (mese per mese)
11. GET /statistiche/movimenti         — Prodotti in crescita/calo mese su mese
12. GET /statistiche/storico/giorni    — Incassi giornalieri di un mese (cucitura daily+shift)
13. GET /statistiche/sito              — Visite del sito (modulo sito) + prenotazioni dal sito, read-only
14. POST /statistiche/conti/aggiorna   — Rifà subito i mesi presi dai conti di cassa (da novembre 2026)
15. GET  /statistiche/servizio/       — Come lavora la sala: giorni e turni, arrivi, sale, tavoli, mesi (dai conti)
16. GET  /statistiche/canali/         — Da dove arrivano le prenotazioni (canali, coperti, annullate, no-show; sito per provenienza)
17. GET  /statistiche/prodotti/periodi/ — Prodotti dai conti di cassa, una colonna per periodo (mese, settimana del locale, settimana di calendario, menù)

DA NOVEMBRE 2026 (IP.1, deciso con Marco il 2026-10-28) i mesi non si importano più
dal .xls: si calcolano dai conti di cassa iPratico Cloud (servizio platform
`vendite_conti_service`, sola lettura) e si scrivono nelle stesse tabelle
ipratico_categorie/ipratico_prodotti, così tutte le pagine continuano a funzionare.
Un mese caricato a mano dal .xls vince sui conti. Il mese di partenza sta in
`statistiche_conti_config.dal_mese` (default 2026-11).

NOTA cross-modulo: gli endpoint 8-10 leggono `admin_finance.sqlite3`
(daily_closures + shift_closures, modulo cassa/banca) in SOLA LETTURA.
È l'eccezione prevista dalle regole modulari: il modulo statistiche è
l'aggregatore cross-modulo read-only.

Cucitura storica (pre-K.12): `daily_closures` copre 2021 → cutover,
`shift_closures` dal cutover in poi. Il cutover è dinamico =
MIN(date) di shift_closures, quindi il codice sopravvive al refactor
K.12 (quando daily_closures verrà dismessa il ramo daily restituirà 0 righe).

SEMANTICA CUMULATIVA shift_closures (verificata sui dati 2026-07-02):
la riga CENA contiene la chiusura RT CUMULATIVA DI GIORNATA (la Z del
registratore include il pranzo), la riga PRANZO il parziale pranzo.
Provato sull'overlap 1-10 marzo: cena.preconto + fatture(giorno) ==
daily_closures.corrispettivi_tot in 8 giorni su 8; 0 violazioni
cena<pranzo su 102 giorni a 2 turni. Quindi:
  fatturato giorno = cena.preconto + SUM(fatture)      [NON pranzo+cena!]
  fatturato pranzo = pranzo.preconto + pranzo.fatture
  fatturato cena   = (cena.preconto - pranzo.preconto) + cena.fatture
I coperti invece sono REALI per turno (si sommano normalmente).
shift_preconti NON si somma (per omogeneità col metrica daily-era
corrispettivi_tot = RT + fatture; i bonifici/preconti gruppo sono
esclusi in entrambe le ere).
Fatturato daily-era: corrispettivi_tot (RT + fatture).

NB: /admin/finance/shift-closures/stats/daily (modulo cassa) somma
ancora pranzo+cena+preconti: da rivedere con Marco (K.12).
"""

from __future__ import annotations

import os
import sqlite3
import tempfile
from datetime import date as date_type
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from app.services.auth_service import get_current_user, is_admin
from app.services.ipratico_parser import parse_ipratico_html
from app.models.foodcost_db import get_foodcost_connection
from app.utils.locale_data import locale_data_path


from app.services.permessi import richiede_ruoli

# PERMESSI (2026-09-01, M.G) — Modulo: statistiche
# Prima: `dependencies=[Depends(get_current_user)]` = qualsiasi ruolo
# autenticato, `viewer` compreso. Erano aperti incassi storici, coperti e scontrino medio, su un modulo dichiarato admin-only.
# Ruoli allineati a modules.json (`statistiche`). Verificato che nessuna pagina
# aperta a ruoli operativi (sala, sommelier, cucina) chiami questi endpoint.
# Contesto: docs/audit_permessi_2026-09-01.md
# ---------------------------------------------------------
# Mesi dai conti di cassa (da novembre 2026, al posto del .xls)
# ---------------------------------------------------------
import logging
import time
from datetime import date as _date

_log = logging.getLogger("trgb.statistiche")
CONTI_FILENAME = "conti iPratico Cloud"   # segno dei mesi calcolati dai conti
CONTI_DAL_MESE_DEFAULT = "2026-11"
_ultima_sync = {"t": 0.0}


def _conti_dal_mese(conn) -> str:
    conn.execute("CREATE TABLE IF NOT EXISTS statistiche_conti_config (chiave TEXT PRIMARY KEY, valore TEXT)")
    conn.execute("INSERT OR IGNORE INTO statistiche_conti_config (chiave, valore) VALUES ('dal_mese', ?)",
                 (CONTI_DAL_MESE_DEFAULT,))
    return conn.execute("SELECT valore FROM statistiche_conti_config WHERE chiave = 'dal_mese'").fetchone()[0]


def sincronizza_mesi_da_conti(forza: bool = False) -> List[str]:
    """
    Riscrive i mesi da `dal_mese` a oggi con le vendite dei conti di cassa.
    Al massimo una volta ogni 10 minuti (le pagine la chiamano a ogni richiesta).
    Non tocca i mesi caricati a mano dal .xls. Non fa mai fallire una pagina.
    """
    if not forza and time.time() - _ultima_sync["t"] < 600:
        return []
    _ultima_sync["t"] = time.time()
    try:
        from app.services import vendite_conti_service as vc
    except Exception:
        return []
    fatti: List[str] = []
    conn = _get_conn()
    try:
        a, m = (int(x) for x in _conti_dal_mese(conn).split("-")[:2])
        oggi = _date.today()
        while (a, m) <= (oggi.year, oggi.month):
            imp = conn.execute("SELECT filename FROM ipratico_imports WHERE anno = ? AND mese = ?", (a, m)).fetchone()
            if not imp or (imp["filename"] or "").startswith(CONTI_FILENAME):
                r = vc.riepilogo_mese(a, m)
                if r["conti"]:
                    conn.execute("DELETE FROM ipratico_categorie WHERE anno = ? AND mese = ?", (a, m))
                    conn.execute("DELETE FROM ipratico_prodotti WHERE anno = ? AND mese = ?", (a, m))
                    conn.execute("DELETE FROM ipratico_imports WHERE anno = ? AND mese = ?", (a, m))
                    for c in r["categorie"]:
                        conn.execute(
                            "INSERT INTO ipratico_categorie (anno, mese, categoria, quantita, totale_cent) VALUES (?, ?, ?, ?, ?)",
                            (a, m, c["categoria"], round(c["quantita"], 2), int(round(c["totale"] * 100))))
                    for p in r["prodotti"]:
                        conn.execute(
                            "INSERT INTO ipratico_prodotti (anno, mese, categoria, prodotto, quantita, totale_cent, plu, barcode) "
                            "VALUES (?, ?, ?, ?, ?, ?, NULL, NULL)",
                            (a, m, p["categoria"], p["prodotto"], round(p["quantita"], 2), int(round(p["totale"] * 100))))
                    conn.execute(
                        "INSERT INTO ipratico_imports (anno, mese, filename, n_categorie, n_prodotti, totale_euro) VALUES (?, ?, ?, ?, ?, ?)",
                        (a, m, f"{CONTI_FILENAME} · fino al {r['dati_fino_al']}", len(r["categorie"]), len(r["prodotti"]), r["totale"]))
                    fatti.append(f"{a}-{m:02d}")
            a, m = (a + 1, 1) if m == 12 else (a, m + 1)
        conn.commit()
    except Exception:
        _log.exception("Statistiche: mesi dai conti di cassa non aggiornati")
    finally:
        conn.close()
    return fatti


def _sync_conti_dep():
    sincronizza_mesi_da_conti()


router = APIRouter(
    prefix="/statistiche",
    tags=["Statistiche"],
    dependencies=[
        Depends(richiede_ruoli("admin", cosa="statistiche")),
        Depends(_sync_conti_dep),
    ],
)


@router.post("/conti/aggiorna/", summary="Rifà subito i mesi presi dai conti di cassa")
def aggiorna_mesi_da_conti():
    conn = _get_conn()
    try:
        dal = _conti_dal_mese(conn)
        conn.commit()
    finally:
        conn.close()
    return {"dal_mese": dal, "aggiornati": sincronizza_mesi_da_conti(forza=True)}


# ---------------------------------------------------------
# HELPER: connessione DB
# ---------------------------------------------------------
def _get_conn():
    return get_foodcost_connection()


def _require_admin(current_user: Any):
    role = None
    if isinstance(current_user, dict):
        role = current_user.get("role")
    elif hasattr(current_user, "role"):
        role = current_user.role
    if not is_admin(role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo admin può eseguire questa operazione.",
        )


# =============================================================
# 1. IMPORT iPRATICO
# =============================================================
@router.post("/import-ipratico", summary="Importa export mensile iPratico")
async def import_ipratico(
    anno: int = Query(..., description="Anno (es. 2025)"),
    mese: int = Query(..., ge=1, le=12, description="Mese (1-12)"),
    file: UploadFile = File(...),
    current_user: Any = Depends(get_current_user),
):
    """
    Importa un file export iPratico (.xls HTML) per un mese specifico.
    Sovrascrive eventuali dati già presenti per lo stesso anno/mese.
    """
    _require_admin(current_user)

    # Salva file temporaneo
    suffix = Path(file.filename or "export.xls").suffix
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    try:
        content = await file.read()
        tmp.write(content)
        tmp.close()

        categorie, prodotti = parse_ipratico_html(tmp.name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Errore parsing file: {e}")
    finally:
        os.unlink(tmp.name)

    if not categorie and not prodotti:
        raise HTTPException(status_code=400, detail="Nessun dato trovato nel file")

    conn = _get_conn()
    cur = conn.cursor()

    # Elimina dati precedenti per questo mese (upsert)
    cur.execute("DELETE FROM ipratico_categorie WHERE anno = ? AND mese = ?", (anno, mese))
    cur.execute("DELETE FROM ipratico_prodotti WHERE anno = ? AND mese = ?", (anno, mese))
    cur.execute("DELETE FROM ipratico_imports WHERE anno = ? AND mese = ?", (anno, mese))

    # Inserisci categorie
    for c in categorie:
        cur.execute(
            """INSERT INTO ipratico_categorie (anno, mese, categoria, quantita, totale_cent)
               VALUES (?, ?, ?, ?, ?)""",
            (anno, mese, c["categoria"], c["quantita"], c["totale_cent"]),
        )

    # Inserisci prodotti
    for p in prodotti:
        cur.execute(
            """INSERT INTO ipratico_prodotti
               (anno, mese, categoria, prodotto, quantita, totale_cent, plu, barcode)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (anno, mese, p["categoria"], p["prodotto"], p["quantita"],
             p["totale_cent"], p["plu"], p["barcode"]),
        )

    # Log import
    totale = sum(c["totale_cent"] for c in categorie)
    cur.execute(
        """INSERT INTO ipratico_imports (anno, mese, filename, n_categorie, n_prodotti, totale_euro)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (anno, mese, file.filename, len(categorie), len(prodotti), totale / 100.0),
    )

    conn.commit()
    conn.close()

    return {
        "status": "ok",
        "anno": anno,
        "mese": mese,
        "categorie": len(categorie),
        "prodotti": len(prodotti),
        "totale_euro": round(totale / 100.0, 2),
    }


# =============================================================
# 2. LISTA MESI IMPORTATI
# =============================================================
@router.get("/mesi", summary="Lista mesi importati")
def lista_mesi(current_user: Any = Depends(get_current_user)):
    conn = _get_conn()
    rows = conn.execute(
        """SELECT anno, mese, filename, n_categorie, n_prodotti,
                  totale_euro, imported_at
           FROM ipratico_imports
           ORDER BY anno DESC, mese DESC"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# =============================================================
# 3. RIEPILOGO CATEGORIE
# =============================================================
@router.get("/categorie", summary="Riepilogo categorie per mese o totale")
def riepilogo_categorie(
    anno: Optional[int] = Query(None),
    mese: Optional[int] = Query(None),
    current_user: Any = Depends(get_current_user),
):
    """
    Se anno+mese: dati di quel mese.
    Se solo anno: aggregato annuale.
    Se niente: aggregato totale.
    """
    conn = _get_conn()

    sql = """
        SELECT categoria,
               SUM(quantita) as quantita,
               SUM(totale_cent) as totale_cent
        FROM ipratico_categorie
    """
    params = []
    conditions = []

    if anno:
        conditions.append("anno = ?")
        params.append(anno)
    if mese:
        conditions.append("mese = ?")
        params.append(mese)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " GROUP BY categoria ORDER BY SUM(totale_cent) DESC"

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    result = []
    for r in rows:
        result.append({
            "categoria": r["categoria"],
            "quantita": r["quantita"],
            "totale_euro": round(r["totale_cent"] / 100.0, 2),
        })
    return result


# =============================================================
# 4. DETTAGLIO PRODOTTI
# =============================================================
@router.get("/prodotti", summary="Dettaglio prodotti con filtri")
def dettaglio_prodotti(
    anno: Optional[int] = Query(None),
    mese: Optional[int] = Query(None),
    categoria: Optional[str] = Query(None),
    q: Optional[str] = Query(None, description="Ricerca testo nel nome prodotto"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    current_user: Any = Depends(get_current_user),
):
    conn = _get_conn()

    sql = """
        SELECT categoria, prodotto,
               SUM(quantita) as quantita,
               SUM(totale_cent) as totale_cent
        FROM ipratico_prodotti
    """
    params = []
    conditions = []

    if anno:
        conditions.append("anno = ?")
        params.append(anno)
    if mese:
        conditions.append("mese = ?")
        params.append(mese)
    if categoria:
        conditions.append("categoria = ?")
        params.append(categoria)
    if q:
        conditions.append("UPPER(prodotto) LIKE UPPER(?)")
        params.append(f"%{q.strip()}%")

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " GROUP BY categoria, prodotto ORDER BY SUM(totale_cent) DESC"
    sql += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    result = []
    for r in rows:
        qta = r["quantita"]
        tot = r["totale_cent"] / 100.0
        result.append({
            "categoria": r["categoria"],
            "prodotto": r["prodotto"],
            "quantita": qta,
            "totale_euro": round(tot, 2),
            "prezzo_medio": round(tot / qta, 2) if qta > 0 else 0,
        })
    return result


# =============================================================
# 5. TOP PRODOTTI
# =============================================================
@router.get("/top-prodotti", summary="Top N prodotti per fatturato")
def top_prodotti(
    anno: Optional[int] = Query(None),
    mese: Optional[int] = Query(None),
    n: int = Query(20, ge=1, le=100),
    current_user: Any = Depends(get_current_user),
):
    conn = _get_conn()

    sql = """
        SELECT categoria, prodotto,
               SUM(quantita) as quantita,
               SUM(totale_cent) as totale_cent
        FROM ipratico_prodotti
    """
    params = []
    conditions = []

    if anno:
        conditions.append("anno = ?")
        params.append(anno)
    if mese:
        conditions.append("mese = ?")
        params.append(mese)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " GROUP BY categoria, prodotto ORDER BY SUM(totale_cent) DESC LIMIT ?"
    params.append(n)

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    result = []
    for r in rows:
        qta = r["quantita"]
        tot = r["totale_cent"] / 100.0
        result.append({
            "categoria": r["categoria"],
            "prodotto": r["prodotto"],
            "quantita": qta,
            "totale_euro": round(tot, 2),
            "prezzo_medio": round(tot / qta, 2) if qta > 0 else 0,
        })
    return result


# =============================================================
# 6. TREND MENSILE
# =============================================================
@router.get("/trend", summary="Trend mensile per categoria o prodotto")
def trend_mensile(
    anno: Optional[int] = Query(None),
    categoria: Optional[str] = Query(None),
    prodotto: Optional[str] = Query(None),
    current_user: Any = Depends(get_current_user),
):
    """
    Ritorna i dati mese per mese.
    Se categoria: trend della categoria.
    Se prodotto: trend del prodotto specifico.
    Se niente: trend totale.
    """
    conn = _get_conn()

    if prodotto:
        sql = """
            SELECT anno, mese,
                   SUM(quantita) as quantita,
                   SUM(totale_cent) as totale_cent
            FROM ipratico_prodotti
            WHERE UPPER(prodotto) = UPPER(?)
        """
        params = [prodotto]
    elif categoria:
        sql = """
            SELECT anno, mese,
                   SUM(quantita) as quantita,
                   SUM(totale_cent) as totale_cent
            FROM ipratico_categorie
            WHERE categoria = ?
        """
        params = [categoria]
    else:
        sql = """
            SELECT anno, mese,
                   SUM(quantita) as quantita,
                   SUM(totale_cent) as totale_cent
            FROM ipratico_categorie
        """
        params = []

    if anno:
        sql += " AND anno = ?" if "WHERE" in sql else " WHERE anno = ?"
        params.append(anno)

    sql += " GROUP BY anno, mese ORDER BY anno, mese"

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    return [
        {
            "anno": r["anno"],
            "mese": r["mese"],
            "label": f"{r['mese']:02d}/{r['anno']}",
            "quantita": r["quantita"],
            "totale_euro": round(r["totale_cent"] / 100.0, 2),
        }
        for r in rows
    ]


# =============================================================
# 7. ELIMINA MESE
# =============================================================
@router.delete("/mese/{anno}/{mese}", summary="Elimina dati di un mese")
def elimina_mese(
    anno: int,
    mese: int,
    current_user: Any = Depends(get_current_user),
):
    _require_admin(current_user)

    conn = _get_conn()
    cur = conn.cursor()

    cur.execute("DELETE FROM ipratico_categorie WHERE anno = ? AND mese = ?", (anno, mese))
    cur.execute("DELETE FROM ipratico_prodotti WHERE anno = ? AND mese = ?", (anno, mese))
    cur.execute("DELETE FROM ipratico_imports WHERE anno = ? AND mese = ?", (anno, mese))

    conn.commit()
    conn.close()

    return {"status": "ok", "deleted": f"{mese:02d}/{anno}"}


# =============================================================
# HELPER: lettura cross-modulo READ-ONLY da admin_finance
# =============================================================
WEEKDAY_LABELS = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]


def _get_finance_conn_ro() -> sqlite3.Connection:
    """Connessione SOLA LETTURA a admin_finance.sqlite3 (modulo cassa/banca).

    mode=ro a livello SQLite: qualsiasi scrittura accidentale fallisce.
    """
    path = locale_data_path("admin_finance.sqlite3")
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _storico_daily_rows(anno: Optional[int] = None) -> tuple[Optional[str], List[Dict[str, Any]]]:
    """Righe giornaliere unificate daily_closures + shift_closures.

    Ritorna (cutover, rows). Ogni row: date, fatturato, coperti (None se
    fonte daily), fatt_pranzo/fatt_cena/coperti_pranzo/coperti_cena (None se daily).
    """
    conn = _get_finance_conn_ro()
    try:
        cutover = conn.execute("SELECT MIN(date) FROM shift_closures").fetchone()[0]

        rows: List[Dict[str, Any]] = []

        # --- Ramo storico: daily_closures fino al cutover ---
        sql_d = """
            SELECT date, COALESCE(corrispettivi_tot, 0) AS fatt
            FROM daily_closures
            WHERE COALESCE(corrispettivi_tot, 0) > 0
        """
        params_d: List[Any] = []
        if cutover:
            sql_d += " AND date < ?"
            params_d.append(cutover)
        if anno:
            sql_d += " AND CAST(substr(date, 1, 4) AS INTEGER) = ?"
            params_d.append(anno)
        for r in conn.execute(sql_d, params_d):
            rows.append({
                "date": r["date"], "fatturato": r["fatt"],
                "coperti": None, "fatt_pranzo": None, "fatt_cena": None,
                "coperti_pranzo": None, "coperti_cena": None,
            })

        # --- Ramo corrente: shift_closures dal cutover in poi ---
        # ATTENZIONE semantica cumulativa: cena.preconto = Z di GIORNATA
        # (include il pranzo). Vedi docstring modulo. Aggregazione in Python.
        if cutover:
            sql_s = "SELECT date, turno, COALESCE(preconto,0) AS preconto, COALESCE(fatture,0) AS fatture, COALESCE(coperti,0) AS coperti FROM shift_closures"
            params_s: List[Any] = []
            if anno:
                sql_s += " WHERE CAST(substr(date, 1, 4) AS INTEGER) = ?"
                params_s.append(anno)
            per_date: Dict[str, Dict[str, Any]] = {}
            for r in conn.execute(sql_s, params_s):
                d = per_date.setdefault(r["date"], {})
                d[r["turno"]] = {"preconto": r["preconto"], "fatture": r["fatture"], "coperti": r["coperti"]}

            for date_str in per_date:
                turni = per_date[date_str]
                pranzo, cena = turni.get("pranzo"), turni.get("cena")
                if pranzo and cena:
                    # cena.preconto è cumulativo di giornata
                    fatt = cena["preconto"] + pranzo["fatture"] + cena["fatture"]
                    fatt_pranzo = pranzo["preconto"] + pranzo["fatture"]
                    fatt_cena = max(cena["preconto"] - pranzo["preconto"], 0) + cena["fatture"]
                elif cena:
                    fatt = cena["preconto"] + cena["fatture"]
                    fatt_pranzo, fatt_cena = 0, fatt
                elif pranzo:
                    fatt = pranzo["preconto"] + pranzo["fatture"]
                    fatt_pranzo, fatt_cena = fatt, 0
                else:
                    continue
                rows.append({
                    "date": date_str, "fatturato": fatt,
                    "coperti": (pranzo["coperti"] if pranzo else 0) + (cena["coperti"] if cena else 0),
                    "fatt_pranzo": fatt_pranzo, "fatt_cena": fatt_cena,
                    "coperti_pranzo": pranzo["coperti"] if pranzo else 0,
                    "coperti_cena": cena["coperti"] if cena else 0,
                })

        rows.sort(key=lambda x: x["date"])
        return cutover, rows
    finally:
        conn.close()


# =============================================================
# 8. STORICO YoY — incassi pluriennali
# =============================================================
@router.get("/storico/yoy", summary="Storico incassi pluriennale (anno su anno)")
def storico_yoy(current_user: Any = Depends(get_current_user)):
    """
    Fatturato per anno e per mese, su tutta la storia disponibile
    (daily_closures 2021→cutover + shift_closures dal cutover).
    Coperti presenti solo dove la fonte è shift_closures.
    """
    cutover, rows = _storico_daily_rows()

    mensile: Dict[tuple, Dict[str, Any]] = {}
    for r in rows:
        anno = int(r["date"][0:4])
        mese = int(r["date"][5:7])
        key = (anno, mese)
        m = mensile.setdefault(key, {
            "anno": anno, "mese": mese, "fatturato": 0.0,
            "giorni": 0, "coperti": 0, "has_coperti": False,
        })
        m["fatturato"] += r["fatturato"]
        m["giorni"] += 1
        if r["coperti"] is not None:
            m["coperti"] += r["coperti"]
            m["has_coperti"] = True

    mensile_out = []
    for key in sorted(mensile.keys()):
        m = mensile[key]
        mensile_out.append({
            "anno": m["anno"], "mese": m["mese"],
            "fatturato": round(m["fatturato"], 2),
            "giorni": m["giorni"],
            "coperti": m["coperti"] if m["has_coperti"] else None,
        })

    annuale: Dict[int, Dict[str, Any]] = {}
    for m in mensile_out:
        a = annuale.setdefault(m["anno"], {"anno": m["anno"], "fatturato": 0.0, "giorni": 0, "coperti": 0, "has_coperti": False})
        a["fatturato"] += m["fatturato"]
        a["giorni"] += m["giorni"]
        if m["coperti"] is not None:
            a["coperti"] += m["coperti"]
            a["has_coperti"] = True

    annuale_out = []
    for anno in sorted(annuale.keys()):
        a = annuale[anno]
        annuale_out.append({
            "anno": a["anno"],
            "fatturato": round(a["fatturato"], 2),
            "giorni": a["giorni"],
            "media_giorno": round(a["fatturato"] / a["giorni"], 2) if a["giorni"] else 0,
            "coperti": a["coperti"] if a["has_coperti"] else None,
        })

    return {"cutover": cutover, "annuale": annuale_out, "mensile": mensile_out}


# =============================================================
# 9. STORICO WEEKDAY — media per giorno della settimana
# =============================================================
@router.get("/storico/weekday", summary="Media incassi e coperti per giorno della settimana")
def storico_weekday(
    anno: Optional[int] = Query(None, description="Anno; vuoto = tutta la storia"),
    current_user: Any = Depends(get_current_user),
):
    """
    Media fatturato per giorno della settimana (tutta la storia o un anno).
    Split pranzo/cena e coperti solo dove la fonte è shift_closures.
    """
    cutover, rows = _storico_daily_rows(anno)

    agg: Dict[int, Dict[str, Any]] = {
        i: {
            "weekday": i, "label": WEEKDAY_LABELS[i],
            "giorni": 0, "fatt_tot": 0.0,
            "giorni_turni": 0, "fatt_pranzo": 0.0, "fatt_cena": 0.0,
            "coperti": 0, "coperti_pranzo": 0, "coperti_cena": 0,
        }
        for i in range(7)
    }
    for r in rows:
        try:
            wd = date_type.fromisoformat(r["date"]).weekday()
        except ValueError:
            continue
        a = agg[wd]
        a["giorni"] += 1
        a["fatt_tot"] += r["fatturato"]
        if r["coperti"] is not None:
            a["giorni_turni"] += 1
            a["coperti"] += r["coperti"]
            a["coperti_pranzo"] += r["coperti_pranzo"] or 0
            a["coperti_cena"] += r["coperti_cena"] or 0
            a["fatt_pranzo"] += r["fatt_pranzo"] or 0
            a["fatt_cena"] += r["fatt_cena"] or 0

    out = []
    for i in range(7):
        a = agg[i]
        n, nt = a["giorni"], a["giorni_turni"]
        out.append({
            "weekday": i,
            "label": a["label"],
            "giorni": n,
            "fatt_medio": round(a["fatt_tot"] / n, 2) if n else 0,
            "fatt_tot": round(a["fatt_tot"], 2),
            # Dati per turno: solo giorni con fonte shift_closures
            "giorni_turni": nt,
            "coperti_medio": round(a["coperti"] / nt, 1) if nt else None,
            "fatt_pranzo_medio": round(a["fatt_pranzo"] / nt, 2) if nt else None,
            "fatt_cena_medio": round(a["fatt_cena"] / nt, 2) if nt else None,
            "coperti_pranzo_medio": round(a["coperti_pranzo"] / nt, 1) if nt else None,
            "coperti_cena_medio": round(a["coperti_cena"] / nt, 1) if nt else None,
        })

    return {"cutover": cutover, "anno": anno, "weekdays": out}


# =============================================================
# 12. STORICO GIORNI — incassi giornalieri di un mese (fallback pre-cutover)
# =============================================================
@router.get("/storico/giorni", summary="Incassi giornalieri di un mese (cucitura daily+shift)")
def storico_giorni(
    anno: int = Query(..., description="Anno (es. 2026)"),
    mese: int = Query(..., ge=1, le=12, description="Mese 1-12"),
    current_user: Any = Depends(get_current_user),
):
    """
    Righe giornaliere del mese richiesto dalla cucitura daily/shift.
    Usato dalla pagina Coperti & Incassi come fallback per i mesi
    precedenti al cutover chiusure turno (solo incassi, niente coperti).
    """
    cutover, rows = _storico_daily_rows(anno)
    prefix = f"{anno:04d}-{mese:02d}-"
    giorni = [r for r in rows if r["date"].startswith(prefix)]
    return {
        "cutover": cutover,
        "anno": anno,
        "mese": mese,
        "giorni": [
            {
                "date": r["date"],
                "fatturato": round(r["fatturato"], 2),
                "coperti": r["coperti"],
            }
            for r in giorni
        ],
    }


# =============================================================
# 10. SPESA PER COPERTO — incrocio iPratico × coperti
# =============================================================
@router.get("/coperto", summary="Spesa per coperto per categoria, mese per mese")
def spesa_per_coperto(
    anno: int = Query(..., description="Anno (es. 2026)"),
    current_user: Any = Depends(get_current_user),
):
    """
    Per ogni mese dell'anno: coperti e fatturato (da shift_closures),
    scontrino medio, e €/coperto per ogni categoria iPratico.
    Disponibile solo per i mesi coperti da shift_closures (da marzo 2026).
    """
    # Coperti + fatturato mensili dalla cucitura (semantica cumulativa gestita dal helper)
    _, day_rows = _storico_daily_rows(anno)
    mesi_fin: Dict[int, Dict[str, Any]] = {}
    for r in day_rows:
        if r["coperti"] is None:
            continue  # era daily: niente coperti, il mese non è confrontabile
        m = int(r["date"][5:7])
        mf = mesi_fin.setdefault(m, {"coperti": 0, "fatturato": 0.0, "giorni": 0})
        mf["coperti"] += r["coperti"]
        mf["fatturato"] += r["fatturato"]
        mf["giorni"] += 1
    for m in mesi_fin:
        mesi_fin[m]["fatturato"] = round(mesi_fin[m]["fatturato"], 2)

    # Categorie iPratico per mese
    conn = _get_conn()
    cat_rows = conn.execute(
        """SELECT mese, categoria, SUM(quantita) AS quantita, SUM(totale_cent) AS totale_cent
           FROM ipratico_categorie WHERE anno = ?
           GROUP BY mese, categoria""",
        (anno,),
    ).fetchall()
    conn.close()

    cat_per_mese: Dict[int, List[Any]] = {}
    for r in cat_rows:
        cat_per_mese.setdefault(r["mese"], []).append(r)

    out = []
    for mese in sorted(set(mesi_fin.keys()) | set(cat_per_mese.keys())):
        fin_m = mesi_fin.get(mese)
        coperti = fin_m["coperti"] if fin_m else None
        categorie = []
        for r in cat_per_mese.get(mese, []):
            tot = r["totale_cent"] / 100.0
            categorie.append({
                "categoria": r["categoria"],
                "quantita": r["quantita"],
                "totale_euro": round(tot, 2),
                "per_coperto": round(tot / coperti, 2) if coperti else None,
                "pezzi_per_coperto": round(r["quantita"] / coperti, 2) if coperti else None,
            })
        categorie.sort(key=lambda c: c["totale_euro"], reverse=True)
        out.append({
            "mese": mese,
            "coperti": coperti,
            "giorni": fin_m["giorni"] if fin_m else None,
            "fatturato": fin_m["fatturato"] if fin_m else None,
            "scontrino_medio": round(fin_m["fatturato"] / coperti, 2) if fin_m and coperti else None,
            "categorie": categorie,
        })

    return {"anno": anno, "mesi": out}


# =============================================================
# 11. MOVIMENTI PRODOTTI — crescita/calo mese su mese
# =============================================================
@router.get("/movimenti", summary="Prodotti in crescita/calo rispetto al mese precedente importato")
def movimenti_prodotti(
    anno: int = Query(..., description="Anno del mese di riferimento"),
    mese: int = Query(..., ge=1, le=12, description="Mese di riferimento"),
    min_euro: float = Query(50, ge=0, description="Soglia minima € (in uno dei due mesi) per filtrare il rumore"),
    n: int = Query(10, ge=1, le=50, description="Quanti prodotti per lista"),
    current_user: Any = Depends(get_current_user),
):
    """
    Confronta il mese richiesto con il mese immediatamente precedente
    tra quelli importati. Ritorna top crescite, top cali, nuovi e spariti.
    """
    conn = _get_conn()

    # Mese precedente = l'import più recente prima di (anno, mese)
    prev = conn.execute(
        """SELECT anno, mese FROM ipratico_imports
           WHERE (anno < ?) OR (anno = ? AND mese < ?)
           ORDER BY anno DESC, mese DESC LIMIT 1""",
        (anno, anno, mese),
    ).fetchone()

    if not prev:
        conn.close()
        return {"corrente": {"anno": anno, "mese": mese}, "precedente": None,
                "up": [], "down": [], "nuovi": [], "spariti": []}

    def _fetch(a: int, m: int) -> Dict[str, Dict[str, Any]]:
        rows = conn.execute(
            """SELECT categoria, prodotto, SUM(quantita) AS quantita, SUM(totale_cent) AS totale_cent
               FROM ipratico_prodotti WHERE anno = ? AND mese = ?
               GROUP BY categoria, prodotto""",
            (a, m),
        ).fetchall()
        return {f"{r['categoria']}||{r['prodotto']}": r for r in rows}

    cur_map = _fetch(anno, mese)
    prev_map = _fetch(prev["anno"], prev["mese"])
    conn.close()

    deltas, nuovi, spariti = [], [], []
    for key in set(cur_map) | set(prev_map):
        c, p = cur_map.get(key), prev_map.get(key)
        cur_tot = (c["totale_cent"] / 100.0) if c else 0.0
        prev_tot = (p["totale_cent"] / 100.0) if p else 0.0
        if max(cur_tot, prev_tot) < min_euro:
            continue
        r = c or p
        item = {
            "categoria": r["categoria"],
            "prodotto": r["prodotto"],
            "attuale_euro": round(cur_tot, 2),
            "precedente_euro": round(prev_tot, 2),
            "attuale_qta": c["quantita"] if c else 0,
            "precedente_qta": p["quantita"] if p else 0,
            "delta_euro": round(cur_tot - prev_tot, 2),
            "delta_pct": round((cur_tot - prev_tot) / prev_tot * 100, 1) if prev_tot > 0 else None,
        }
        if not p:
            nuovi.append(item)
        elif not c:
            spariti.append(item)
        else:
            deltas.append(item)

    up = sorted([d for d in deltas if d["delta_euro"] > 0], key=lambda d: -d["delta_euro"])[:n]
    down = sorted([d for d in deltas if d["delta_euro"] < 0], key=lambda d: d["delta_euro"])[:n]
    nuovi.sort(key=lambda d: -d["attuale_euro"])
    spariti.sort(key=lambda d: -d["precedente_euro"])

    return {
        "corrente": {"anno": anno, "mese": mese},
        "precedente": {"anno": prev["anno"], "mese": prev["mese"]},
        "min_euro": min_euro,
        "up": up, "down": down,
        "nuovi": nuovi[:n], "spariti": spariti[:n],
    }


# =============================================================
# 13. SITO — visite del sito accanto alle prenotazioni (2026-10-23, mig 210)
# =============================================================
# Aggregatore read-only: le visite vengono dal modulo `sito` (sito_visite_service),
# le prenotazioni da clienti.sqlite3 (modulo prenotazioni), aperto in sola lettura.
# Solo il confronto fra totali per giorno: nessun legame fra persone e clic.
# Prenotazioni «dal sito» = fonte 'widget' (modulo prenotazioni TheFork, canale
# «Booking Module») + fonte 'sito' (widget TRGB), contate sul giorno in cui sono
# state fatte (data_prenotazione), non sul giorno del pasto.
FONTI_PRENOTAZIONI_SITO = ("widget", "sito")


def _prenotazioni_dal_sito(da: str, a: str) -> Dict[str, Any]:
    p = locale_data_path("clienti.sqlite3")
    vuoto = {"per_giorno": {}, "totale": 0, "coperti": 0, "per_fonte": {}}
    if not p.exists():
        return vuoto
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=10)
    try:
        segnaposti = ",".join("?" * len(FONTI_PRENOTAZIONI_SITO))
        righe = conn.execute(
            f"""SELECT substr(data_prenotazione,1,10) AS g, fonte, COUNT(*), COALESCE(SUM(pax),0)
                FROM clienti_prenotazioni
                WHERE fonte IN ({segnaposti}) AND substr(data_prenotazione,1,10) BETWEEN ? AND ?
                GROUP BY g, fonte""",
            (*FONTI_PRENOTAZIONI_SITO, da, a),
        ).fetchall()
    except sqlite3.OperationalError:
        return vuoto
    finally:
        conn.close()
    out = {"per_giorno": {}, "totale": 0, "coperti": 0, "per_fonte": {}}
    for g, fonte, n, pax in righe:
        out["per_giorno"][g] = out["per_giorno"].get(g, 0) + n
        out["per_fonte"][fonte] = out["per_fonte"].get(fonte, 0) + n
        out["totale"] += n
        out["coperti"] += pax
    return out


@router.get("/sito", summary="Visite del sito e prenotazioni dal sito nel periodo")
def sito_visite(
    giorni: int = Query(30, ge=1, le=400, description="Lunghezza del periodo in giorni"),
    a: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$", description="Ultimo giorno (oggi se manca)"),
):
    from app.services import sito_visite_service as sito
    r = sito.riepilogo(giorni, a)
    ora = _prenotazioni_dal_sito(r["periodo"]["da"], r["periodo"]["a"])
    prima = _prenotazioni_dal_sito(r["periodo_prima"]["da"], r["periodo_prima"]["a"])
    for g in r["giorni"]:
        g["prenotazioni"] = ora["per_giorno"].get(g["giorno"], 0)
    r["prenotazioni"] = {
        "totale": ora["totale"], "coperti": ora["coperti"], "per_fonte": ora["per_fonte"],
        "totale_prima": prima["totale"],
        "fonti": list(FONTI_PRENOTAZIONI_SITO),
        "nota": "Prenotazioni fatte nel periodo dal widget TheFork del sito (fonte «widget») e dal widget TRGB (fonte «sito»). Il widget TheFork può stare anche su altri siti: è un confronto, non un legame.",
    }
    return r


# =============================================================
# 17. PRODOTTI PER PERIODI — dai conti di cassa (2026-11-30)
# =============================================================
DIVISIONI_PRODOTTI = ("mese", "settimana", "settimana_calendario", "menu")


def _periodi_prodotti(divisione: str, colonne: int, oggi: _date) -> Dict[str, Any]:
    """Le colonne della pagina Prodotti, dalla più vecchia alla più recente.
    - mese: mesi di calendario;
    - settimana: la settimana del locale, che parte il giorno dopo la chiusura fissa
      (M.L calendario chiusure) — chiusi il mercoledì = da giovedì a martedì;
    - settimana_calendario: da lunedì a domenica;
    - menu: le edizioni della carta con le loro date (servizio carta_in_corso).
    """
    from datetime import timedelta
    info: Dict[str, Any] = {"divisione": divisione, "giorno_chiusura": None}
    periodi: List[Dict[str, Any]] = []

    if divisione == "mese":
        a, m = oggi.year, oggi.month
        for _ in range(colonne):
            dal = _date(a, m, 1)
            al = _date(a + (m == 12), m % 12 + 1, 1) - timedelta(days=1)
            periodi.append({"dal": dal, "al": min(al, oggi), "in_corso": al > oggi})
            a, m = (a - 1, 12) if m == 1 else (a, m - 1)
        periodi.reverse()

    elif divisione in ("settimana", "settimana_calendario"):
        primo_giorno = 0  # lunedì
        chiusura = None
        if divisione == "settimana":
            from app.services import calendario_chiusure
            fisso = calendario_chiusure.config().get("giorno_chiusura_settimanale")
            if fisso is not None and str(fisso) != "":
                chiusura = int(fisso)
                primo_giorno = (chiusura + 1) % 7
            info["giorno_chiusura"] = chiusura
        inizio = oggi - timedelta(days=(oggi.weekday() - primo_giorno) % 7)
        for _ in range(colonne):
            fine = inizio + timedelta(days=6)
            # in etichetta l'ultimo giorno di apertura: il giorno di chiusura resta nei dati
            # (se c'è stata un'apertura straordinaria si conta) ma non nel nome della settimana
            mostrato = fine - timedelta(days=1) if chiusura is not None else fine
            periodi.append({"dal": inizio, "al": min(fine, oggi), "al_etichetta": min(mostrato, oggi),
                            "in_corso": fine > oggi})
            inizio -= timedelta(days=7)
        periodi.reverse()

    else:  # menu
        from app.services import carta_in_corso_service
        ed = [e for e in carta_in_corso_service.edizioni() if e["data_inizio"][:10] <= oggi.isoformat()]
        for i, e in enumerate(ed):
            dal = _date.fromisoformat(e["data_inizio"][:10])
            al = _date.fromisoformat(e["data_fine"][:10]) if e.get("data_fine") else oggi
            if i + 1 < len(ed):  # mai due carte sullo stesso giorno: vince quella che comincia dopo
                al = min(al, _date.fromisoformat(ed[i + 1]["data_inizio"][:10]) - timedelta(days=1))
            if al < dal:
                continue
            periodi.append({"dal": dal, "al": min(al, oggi), "etichetta": e["nome"],
                            "in_corso": not e.get("data_fine") or al > oggi})
        periodi = periodi[-colonne:]

    info["periodi"] = periodi
    return info


@router.get("/prodotti/periodi/", summary="Prodotti dai conti di cassa, una colonna per periodo")
def prodotti_periodi(
    divisione: str = Query("settimana"),
    colonne: int = Query(6, ge=2, le=24),
    turno: Optional[str] = Query(None),
    fino_al: Optional[str] = Query(None, description="AAAA-MM-GG, oggi se manca"),
):
    from app.services import vendite_conti_service as vc
    if divisione not in DIVISIONI_PRODOTTI:
        raise HTTPException(status_code=400, detail=f"Divisione: una fra {', '.join(DIVISIONI_PRODOTTI)}")
    if turno not in (None, "", "pranzo", "cena"):
        raise HTTPException(status_code=400, detail="Turno: pranzo o cena")
    try:
        oggi = _date.fromisoformat(fino_al) if fino_al else _date.today()
    except ValueError:
        raise HTTPException(status_code=400, detail="Data nel formato AAAA-MM-GG")
    info = _periodi_prodotti(divisione, colonne, oggi)
    try:
        r = vc.prodotti_per_periodi(info["periodi"], turno or None)
    except Exception as e:  # cassa non attiva o DB conti assente
        raise HTTPException(status_code=503, detail=f"Conti di cassa non disponibili: {e}")
    r.update({"divisione": divisione, "turno": turno or None, "giorno_chiusura": info["giorno_chiusura"]})
    return r


# =============================================================
# 15. SERVIZIO — dai conti di cassa (IP.1 parte 2, 2026-11-02)
# =============================================================
@router.get("/servizio/", summary="Giorni e turni, orari di arrivo, sale, tavoli, mese per mese (dai conti di cassa)")
def servizio(
    giorni: int = Query(90, ge=7, le=800),
    dal: Optional[str] = Query(None),
    al: Optional[str] = Query(None),
):
    from datetime import timedelta
    from app.services import vendite_conti_service as vc
    try:
        a = _date.fromisoformat(al) if al else _date.today() - timedelta(days=1)
        d = _date.fromisoformat(dal) if dal else a - timedelta(days=giorni - 1)
    except ValueError:
        raise HTTPException(status_code=400, detail="Date nel formato AAAA-MM-GG")
    if abs((a - d).days) > 800:
        raise HTTPException(status_code=400, detail="Al massimo 800 giorni")
    try:
        r = vc.servizio_riepilogo(d, a)
    except Exception as e:  # cassa non attiva o DB conti assente
        raise HTTPException(status_code=503, detail=f"Conti di cassa non disponibili: {e}")
    try:
        aperture = vc.aperture_per_prenotazione(d, a)
    except Exception:
        aperture = {}
    r.update(_prenotazioni_orari(r["dal"], r["al"], aperture))
    return r


# Prenotazioni che si sono presentate (modulo prenotazioni, clienti.sqlite3 in sola lettura)
STATI_VENUTI = ("SEATED", "ARRIVED", "BILL", "LEFT", "PARTIALLY_ARRIVED")


def _prenotazioni_orari(da: str, a: str, aperture: Dict[int, str]) -> Dict[str, Any]:
    """Coperti prenotati per mezz'ora (ora del pasto) e minuti fra l'ora prenotata e
    l'apertura del conto in cassa, sulle prenotazioni abbinate a un conto."""
    from datetime import datetime
    vuoto = {"arrivi_prenotazioni": [], "attesa_comanda": None}
    p = locale_data_path("clienti.sqlite3")
    if not p.exists():
        return vuoto
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=10)
    try:
        segnaposti = ",".join("?" * len(STATI_VENUTI))
        righe = conn.execute(
            f"""SELECT id, data_pasto, substr(ora_pasto,1,5) AS ora, turno, COALESCE(pax,0)
                FROM clienti_prenotazioni
                WHERE data_pasto BETWEEN ? AND ? AND stato IN ({segnaposti}) AND ora_pasto IS NOT NULL""",
            (da, a, *STATI_VENUTI),
        ).fetchall()
    except sqlite3.OperationalError:
        return vuoto
    finally:
        conn.close()
    gruppi: Dict[tuple, Dict[str, Any]] = {}
    attese: Dict[str, List[float]] = {"pranzo": [], "cena": []}
    for pid, giorno, ora, turno, pax in righe:
        if not ora or len(ora) < 5:
            continue
        t = turno if turno in ("pranzo", "cena") else ("pranzo" if ora < "16:00" else "cena")
        mezz = f"{ora[:2]}:{'00' if int(ora[3:5]) < 30 else '30'}"
        g = gruppi.setdefault((t, mezz), {"turno": t, "ora": mezz, "prenotazioni": 0, "coperti": 0})
        g["prenotazioni"] += 1
        g["coperti"] += pax
        ap = aperture.get(pid)
        if ap:
            try:
                m = (datetime.fromisoformat(ap[:19]) - datetime.fromisoformat(f"{giorno} {ora}:00")).total_seconds() / 60
                if -60 <= m <= 180:   # fuori da qui è un abbinamento storto, non un'attesa
                    attese[t].append(m)
            except ValueError:
                pass

    def mediana(v: List[float]):
        if not v:
            return None
        v = sorted(v)
        return round(v[len(v) // 2])

    return {
        "arrivi_prenotazioni": sorted(gruppi.values(), key=lambda x: (x["turno"], x["ora"])),
        "attesa_comanda": {t: {"minuti": mediana(v), "prenotazioni": len(v)} for t, v in attese.items()},
    }


# =============================================================
# 16. CANALI — da dove arrivano le prenotazioni (2026-11-30, mig 261)
# =============================================================
# Marco 2026-11-29: «registriamo cosa arriva da instagram, e se riusciamo a vedere meglio le
# divisioni da altri canali ancor meglio». Aggregatore read-only: prenotazioni da clienti.sqlite3
# (modulo prenotazioni), visite dal modulo sito (sito_visite_service.ingressi). La classificazione
# della provenienza è quella del widget (prenotazioni_inserimento_service.provenienza), così sito e
# prenotazioni parlano la stessa lingua.
#
# Gruppi (dal campo `canale` delle prenotazioni, `fonte` per il widget TRGB):
#   noi      — Telefono, WhatsApp, Email scritte dal form; «Offline» = scritte su TheFork Manager
#   walkin   — Walk-in
#   thefork  — app/portale TheFork, TripAdvisor, Michelin
#   sito     — widget TheFork sul sito («Booking Module», fino al 31/12/2026) + widget TRGB,
#              questo diviso per provenienza (instagram, google, sito…)
CANALI_GRUPPI = (
    ("noi", "Noi (telefono, WhatsApp, email)"),
    ("walkin", "Walk-in"),
    ("thefork", "TheFork e portali"),
    ("sito", "Sito (widget)"),
    ("altro", "Altro"),
)
STATI_ANNULLATE = ("CANCELED", "REFUSED")
STATI_NON_CONTATE = ("WAITLIST",)   # la lista d'attesa non è una prenotazione


def _canale_gruppo(canale: Optional[str], fonte: Optional[str], provenienza: Optional[str]):
    """(gruppo, voce) di una prenotazione."""
    from app.services.prenotazioni_inserimento_service import PROVENIENZE
    c = (canale or "").strip()
    if fonte == "sito":
        return "sito", "Widget TRGB · " + PROVENIENZE.get(provenienza or "", "non si sa")
    if c == "Booking Module":
        return "sito", "Widget TheFork"
    if c == "Walk-in":
        return "walkin", "Walk-in"
    if c == "Offline":
        return "noi", "Scritte su TheFork Manager"
    if c == "TheFork Manager API":
        return "noi", "Mandate da TRGB a TheFork"
    if c in ("TheFork", "TripAdvisor", "Michelin"):
        return "thefork", c
    if c in ("Telefono", "WhatsApp", "Email"):
        return "noi", c
    if fonte == "manuale":
        return "noi", c or "Telefono"
    return "altro", c or "non si sa"


def _canali_conta(da: str, a: str) -> Dict[str, Dict[str, Any]]:
    """Per gruppo e voce: prenotazioni, coperti (non annullate), annullate, no-show — sul giorno del pasto."""
    p = locale_data_path("clienti.sqlite3")
    out: Dict[str, Dict[str, Any]] = {}
    if not p.exists():
        return out
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=10)
    try:
        colonne = {r[1] for r in conn.execute("PRAGMA table_info(clienti_prenotazioni)")}
        prov = "provenienza" if "provenienza" in colonne else "NULL"
        segn = ",".join("?" * len(STATI_NON_CONTATE))
        righe = conn.execute(
            f"""SELECT canale, fonte, {prov}, stato, COUNT(*), COALESCE(SUM(pax), 0)
                FROM clienti_prenotazioni
                WHERE data_pasto BETWEEN ? AND ? AND COALESCE(stato, '') NOT IN ({segn})
                GROUP BY 1, 2, 3, 4""", (da, a, *STATI_NON_CONTATE)).fetchall()
    finally:
        conn.close()
    for canale, fonte, provenienza, stato, n, pax in righe:
        g, voce = _canale_gruppo(canale, fonte, provenienza)
        for chiave in (g, f"{g}\t{voce}"):
            x = out.setdefault(chiave, {"prenotazioni": 0, "coperti": 0, "annullate": 0, "no_show": 0})
            x["prenotazioni"] += n
            if stato in STATI_ANNULLATE:
                x["annullate"] += n
            else:
                x["coperti"] += pax
            if stato == "NO_SHOW":
                x["no_show"] += n
    return out


def _widget_per_provenienza(da: str, a: str) -> Dict[str, Dict[str, int]]:
    """Prenotazioni del widget TRGB per provenienza, sul giorno in cui sono state fatte."""
    p = locale_data_path("clienti.sqlite3")
    if not p.exists():
        return {}
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=10)
    try:
        colonne = {r[1] for r in conn.execute("PRAGMA table_info(clienti_prenotazioni)")}
        if "provenienza" not in colonne:
            return {}
        righe = conn.execute(
            """SELECT COALESCE(provenienza, ''), COUNT(*), COALESCE(SUM(pax), 0) FROM clienti_prenotazioni
               WHERE fonte = 'sito' AND substr(data_prenotazione, 1, 10) BETWEEN ? AND ?
                 AND COALESCE(stato, '') NOT IN ('WAITLIST') GROUP BY 1""", (da, a)).fetchall()
    finally:
        conn.close()
    return {pr: {"prenotazioni": n, "coperti": pax} for pr, n, pax in righe}


def _anno_prima(g: str) -> str:
    d = _date.fromisoformat(g)
    try:
        return d.replace(year=d.year - 1).isoformat()
    except ValueError:   # 29 febbraio
        return d.replace(year=d.year - 1, day=28).isoformat()


@router.get("/canali/", summary="Da dove arrivano le prenotazioni: canali, coperti, annullate, no-show; sito per provenienza")
def canali(
    dal: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$", description="Primo giorno (default: 1° del mese)"),
    al: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$", description="Ultimo giorno (default: oggi)"),
):
    from app.services.prenotazioni_inserimento_service import PROVENIENZE, provenienza as classifica
    oggi = _date.today()
    a = al or oggi.isoformat()
    d = dal or oggi.replace(day=1).isoformat()
    if d > a:
        raise HTTPException(status_code=400, detail="Il primo giorno viene dopo l'ultimo")
    if (_date.fromisoformat(a) - _date.fromisoformat(d)).days > 800:
        raise HTTPException(status_code=400, detail="Al massimo 800 giorni")
    d_p, a_p = _anno_prima(d), _anno_prima(a)
    ora, prima = _canali_conta(d, a), _canali_conta(d_p, a_p)

    def riga(chiave: str) -> Dict[str, Any]:
        x = ora.get(chiave, {"prenotazioni": 0, "coperti": 0, "annullate": 0, "no_show": 0})
        y = prima.get(chiave, {})
        n = x["prenotazioni"]
        return {**x,
                "annullate_pct": round(100 * x["annullate"] / n, 1) if n else None,
                "no_show_pct": round(100 * x["no_show"] / n, 1) if n else None,
                "prenotazioni_prima": y.get("prenotazioni", 0), "coperti_prima": y.get("coperti", 0)}

    tot_coperti = sum(ora.get(g, {}).get("coperti", 0) for g, _ in CANALI_GRUPPI)
    gruppi = []
    for g, nome in CANALI_GRUPPI:
        voci = sorted({k.split("\t", 1)[1] for k in list(ora) + list(prima) if k.startswith(g + "\t")})
        if g not in ora and g not in prima:
            continue
        r = riga(g)
        r.update({"id": g, "nome": nome,
                  "quota_coperti_pct": round(100 * r["coperti"] / tot_coperti, 1) if tot_coperti else None,
                  "voci": sorted((dict(riga(f"{g}\t{v}"), nome=v) for v in voci), key=lambda x: -x["coperti"])})
        gruppi.append(r)

    # Sito per provenienza: visitatori → aprono «Prenota» → prenotano col widget TRGB (giorno della prenotazione)
    from app.services import sito_visite_service as sito_srv
    try:
        ing = sito_srv.ingressi(d, a)
    except Exception:  # noqa: BLE001 — modulo sito spento o DB assente
        ing = {"righe": [], "dati_dal": None}
    dom = None
    try:
        from app.utils.locale_data import locale_info
        domini = (locale_info().get("sito") or {}).get("domini") or []
        dom = domini[0] if domini else None
    except Exception:  # noqa: BLE001
        pass
    per_prov: Dict[str, Dict[str, int]] = {}
    for r in ing["righe"]:
        # «interno» come primo evento = non si sa da dove è entrato (es. arrivato da un'altra pagina del sito
        # che non ha mandato l'evento): non è una provenienza, va con «diretto»
        ref = None if r["provenienza"] in ("interno", "diretto") else r["provenienza"]
        k = classifica(r["utm_source"], ref, dom) or ""
        x = per_prov.setdefault(k, {"visitatori": 0, "clic_prenota": 0, "prenotazioni": 0, "coperti": 0})
        x["visitatori"] += r["visitatori"]
        x["clic_prenota"] += r["clic_prenota"]
    for k, v in _widget_per_provenienza(d, a).items():
        x = per_prov.setdefault(k, {"visitatori": 0, "clic_prenota": 0, "prenotazioni": 0, "coperti": 0})
        x["prenotazioni"] += v["prenotazioni"]
        x["coperti"] += v["coperti"]
    ordine = list(PROVENIENZE) + [""]
    provenienze = [dict(v, id=k or None, nome=PROVENIENZE.get(k, "Diretto / non si sa"))
                   for k, v in sorted(per_prov.items(), key=lambda kv: ordine.index(kv[0]) if kv[0] in ordine else 99)]

    return {
        "periodo": {"dal": d, "al": a}, "periodo_prima": {"dal": d_p, "al": a_p},
        "totali": {
            "prenotazioni": sum(ora.get(g, {}).get("prenotazioni", 0) for g, _ in CANALI_GRUPPI),
            "coperti": tot_coperti,
            "prenotazioni_prima": sum(prima.get(g, {}).get("prenotazioni", 0) for g, _ in CANALI_GRUPPI),
            "coperti_prima": sum(prima.get(g, {}).get("coperti", 0) for g, _ in CANALI_GRUPPI),
        },
        "gruppi": gruppi,
        "provenienze": provenienze,
        "ingressi_dal": ing.get("dati_dal"),
        "note": [
            "Canali sul giorno del pasto; il sito per provenienza sul giorno in cui si prenota.",
            "«Scritte su TheFork Manager» sono le prenotazioni che lo staff segna su TheFork: lì telefono, WhatsApp ed email non si distinguono.",
            "Chi prenota col pulsante «Prenota» di Instagram passa da TheFork e finisce in «TheFork»: TheFork non dice da dove arriva.",
            "Il widget TheFork del sito non dice da dove arriva chi prenota: la provenienza c'è solo col widget TRGB (dal 1° gennaio 2027).",
        ],
    }
