# @version: v3.2-sconto-merce (2026-12-11) — la merce a titolo di sconto (SC + N1) esce dal totale da pagare (mig 269)
# v3.1-note-credito (2026-10-02) — sync anche passive_credit_note → TD04 (A.1 fase 1)
# -*- coding: utf-8 -*-
"""
Router per integrazione Fatture in Cloud API v2.

IMPORTANTE: la sync scrive nella tabella UNIFICATA fe_fatture (stessa usata
dall'import XML), con fonte='fic' e fic_id per la deduplica.
Questo permette a dashboard, categorie, matching e finanza di funzionare
automaticamente senza modifiche.

Endpoint:
  GET  /fic/status            — stato connessione + info azienda
  POST /fic/connect            — salva access token e recupera company_id
  POST /fic/disconnect         — rimuove token
  POST /fic/sync               — sincronizza fatture ricevute → fe_fatture
  GET  /fic/fatture            — lista fatture FIC (da fe_fatture con fonte='fic')
  GET  /fic/sync-log           — storico sincronizzazioni
  GET  /fic/fornitori          — lista fornitori da FIC (live)
  GET  /fic/da-registrare      — documenti ancora «Da registrare» su FIC (live, sola lettura)
  POST /fic/da-registrare/importa — li importa in fe_fatture dall'XML (lo fa anche ogni sync)
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.services.auth_service import get_current_user

# ─── CONFIG ───────────────────────────────────────────────
from app.services.permessi import richiede_ruoli

# PERMESSI (2026-09-01, M.G) — Modulo: acquisti
# Prima: `dependencies=[Depends(get_current_user)]` = qualsiasi ruolo
# autenticato, `viewer` compreso. Era aperta la POST /fic/connect, che sovrascrive l'access token di Fatture in Cloud: si poteva puntare il gestionale a un'altra azienda.
# Ruoli allineati a modules.json (`acquisti/impostazioni`). Verificato che nessuna pagina
# aperta a ruoli operativi (sala, sommelier, cucina) chiami questi endpoint.
# Contesto: docs/audit_permessi_2026-09-01.md
router = APIRouter(
    prefix="/fic",
    tags=["fattureincloud"],
    dependencies=[
        Depends(richiede_ruoli("admin", cosa="acquisti")),
    ],
)

from app.utils.locale_data import locale_data_path

# R6.5 — path tenant-aware. Modulo: acquisti (FattureInCloud sync).
DB_PATH = locale_data_path("foodcost.db")
FIC_BASE = "https://api-v2.fattureincloud.it"


# ─── HELPERS ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_config(conn) -> Optional[Dict]:
    """Ritorna la config FIC o None se non configurato."""
    row = conn.execute("SELECT * FROM fic_config WHERE id = 1").fetchone()
    return dict(row) if row else None


def fic_headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }


def fic_get(token: str, path: str, params: dict = None) -> dict:
    """GET sincrono verso API FIC."""
    url = f"{FIC_BASE}{path}"
    print(f"🔵 FIC GET {url} params={params}")
    r = httpx.get(
        url,
        headers=fic_headers(token),
        params=params,
        timeout=30,
    )
    if r.status_code != 200:
        print(f"🔴 FIC error {r.status_code}: {r.text[:300]}")
        raise HTTPException(
            status_code=r.status_code,
            detail=f"Fatture in Cloud API error ({r.status_code}): {r.text[:500]}",
        )
    return r.json()


# ─── SYNC PROGRESS (module-level) ─────────────────────────
_sync_progress: Dict[str, Any] = {
    "running": False,
    "phase": "",           # "count" | "lista" | "dettaglio" | "done"
    "total": 0,            # totale documenti da API
    "current": 0,          # documento corrente in elaborazione
    "phase1_done": 0,      # documenti processati in fase 1 (lista)
    "phase2_total": 0,     # documenti che necessitano dettaglio
    "phase2_done": 0,      # documenti con dettaglio completato
    "nuove": 0,
    "aggiornate": 0,
    "errori": 0,
    "last_fornitore": "",  # ultimo fornitore elaborato (feedback visivo)
}

def _reset_progress():
    _sync_progress.update({
        "running": False, "phase": "", "total": 0, "current": 0,
        "phase1_done": 0, "phase2_total": 0, "phase2_done": 0,
        "nuove": 0, "aggiornate": 0, "errori": 0, "last_fornitore": "",
    })


# ─── MODELS ───────────────────────────────────────────────
class ConnectRequest(BaseModel):
    access_token: str = Field(..., description="Token personale FIC")


class SyncResultItem(BaseModel):
    fornitore: str = ""
    numero: str = ""
    data: str = ""
    totale: float = 0
    stato: str = ""  # "nuova" | "aggiornata" | "merged_xml"
    tipo: str = ""   # "" = fattura | "nc" = nota di credito (A.1 fase 1)

class SyncResult(BaseModel):
    nuove: int = 0
    aggiornate: int = 0
    duplicate_xml: int = 0
    merged_xml: int = 0
    errori: int = 0
    righe_importate: int = 0
    totale_api: int = 0
    note_credito: int = 0   # note di credito processate (A.1 fase 1)
    da_registrare_importate: int = 0   # fatture prese da «Da registrare» (2026-11-26)
    da_registrare_errori: int = 0
    note: str = ""
    error_details: list[str] = []
    items: list[SyncResultItem] = []
    senza_dettaglio: list[SyncResultItem] = []


# ─── ENDPOINTS ────────────────────────────────────────────

@router.get("/status", summary="Stato connessione Fatture in Cloud")
def fic_status(current_user: Any = Depends(get_current_user)):
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            return {"connected": False}

        try:
            data = fic_get(cfg["access_token"], "/user/companies")
            companies = data.get("data", {}).get("companies", [])

            # Conta fatture per fonte
            counts = conn.execute("""
                SELECT
                    COALESCE(fonte, 'xml') as fonte,
                    COUNT(*) as n
                FROM fe_fatture
                GROUP BY COALESCE(fonte, 'xml')
            """).fetchall()
            count_map = {r["fonte"]: r["n"] for r in counts}

            return {
                "connected": True,
                "company_id": cfg["company_id"],
                "company_name": cfg["company_name"],
                "fatture_xml": count_map.get("xml", 0),
                "fatture_fic": count_map.get("fic", 0),
                "companies": [
                    {"id": c["id"], "name": c.get("name", "")}
                    for c in companies
                ],
            }
        except Exception as e:
            return {
                "connected": False,
                "error": str(e),
                "token_saved": True,
            }
    finally:
        conn.close()


@router.post("/connect", summary="Salva token e collega azienda")
def fic_connect(
    req: ConnectRequest,
    current_user: Any = Depends(get_current_user),
):
    """Salva il token, recupera le aziende, seleziona la prima."""
    token = req.access_token.strip()

    try:
        data = fic_get(token, "/user/companies")
    except HTTPException:
        raise HTTPException(400, "Token non valido o API non raggiungibile")

    companies = data.get("data", {}).get("companies", [])
    if not companies:
        raise HTTPException(400, "Nessuna azienda trovata per questo token")

    company = companies[0]
    cid = company["id"]
    cname = company.get("name", "")

    conn = get_db()
    try:
        conn.execute(
            """
            INSERT INTO fic_config (id, access_token, company_id, company_name, updated_at)
            VALUES (1, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(id) DO UPDATE SET
                access_token = excluded.access_token,
                company_id   = excluded.company_id,
                company_name = excluded.company_name,
                updated_at   = CURRENT_TIMESTAMP
            """,
            (token, cid, cname),
        )
        conn.commit()
        return {
            "ok": True,
            "company_id": cid,
            "company_name": cname,
            "message": f"Collegato a: {cname} (ID {cid})",
        }
    finally:
        conn.close()


@router.post("/disconnect", summary="Scollega Fatture in Cloud")
def fic_disconnect(current_user: Any = Depends(get_current_user)):
    conn = get_db()
    try:
        conn.execute("DELETE FROM fic_config WHERE id = 1")
        conn.commit()
        return {"ok": True, "message": "Scollegato da Fatture in Cloud"}
    finally:
        conn.close()


# ── SCONTO MERCE (2026-12-11, mig 269) ─────────────────────────────
# Fatture in Cloud dà come lordo (amount_gross) e come rata il totale del
# documento, merce a titolo di sconto compresa. Quanto è sconto merce lo dice
# solo l'XML dello SDI (righe con TipoCessionePrestazione = SC e Natura N1).
# Regola di Marco: dal totale da pagare si tolgono SOLO quelle righe.
# fe_fatture.sconto_merce: NULL = non controllata, 0 = niente, > 0 = già tolto
# da totale_fattura e imponibile_totale.

# Tetto TECNICO (non una soglia operativa): quante fatture già in archivio la
# sync ricontrolla per giro. Ogni controllo sono due chiamate (dettaglio FIC +
# XML): a blocchi la sync non si allunga, e in pochi giri l'archivio è fatto.
SCONTO_MERCE_VERIFICHE_PER_SYNC = 25


def _verifica_sconto_merce(conn, fattura_db_id: int, doc_data: dict) -> Optional[float]:
    """
    Controlla se la fattura ha merce a titolo di sconto e porta al netto
    totale_fattura / imponibile_totale. `doc_data` è il dettaglio FIC
    (fieldset=detailed).

    Ritorna lo sconto applicato (0 se non ce n'è), None se non si è potuto
    controllare (XML non scaricabile): la fattura resta «non controllata» e
    si riprova alla sync dopo.
    """
    import logging
    from app.utils.fatturapa_parser import download_and_parse, sconto_merce_applicabile

    log = logging.getLogger("fattureincloud")

    riga_db = conn.execute(
        "SELECT sconto_merce FROM fe_fatture WHERE id = ?", (fattura_db_id,)
    ).fetchone()
    if riga_db is None:
        return None
    salvato = riga_db["sconto_merce"]

    def _a_zero_con_valore(item: dict) -> bool:
        vat = item.get("vat")
        aliquota = vat.get("value") if isinstance(vat, dict) else vat
        try:
            importo = float(item.get("qty") or 0) * float(item.get("net_price") or 0)
        except (TypeError, ValueError):
            importo = 0.0
        return (not aliquota) and importo > 0

    # Solo le fatture con una riga a IVA zero e un valore possono avere sconto
    # merce: le altre non si scaricano.
    candidata = any(_a_zero_con_valore(i) for i in (doc_data.get("items_list") or []))
    if not candidata and not salvato:
        return 0.0

    sconto = 0.0
    if candidata:
        url = doc_data.get("attachment_url") or ""
        if doc_data.get("e_invoice") and url:
            try:
                parsed = download_and_parse(url, timeout=20)
            except Exception as e:
                log.warning(f"[sconto_merce] fattura={fattura_db_id}: XML non letto ({str(e)[:120]})")
                return None
            sconto = sconto_merce_applicabile(parsed)
            if not sconto and (parsed.get("sconto_merce") or 0) > 0:
                # Righe SC ci sono, ma il fornitore chiede un'altra cifra: non si decide qui.
                log.warning(
                    f"[sconto_merce] fattura={fattura_db_id}: righe sconto merce "
                    f"{parsed.get('sconto_merce')} ma ImportoPagamento "
                    f"{parsed.get('importo_pagamento_totale')} su totale "
                    f"{parsed.get('totale_documento')}: lasciata com'è"
                )

    lordo = float(doc_data.get("amount_gross") or 0)
    netto_iva = float(doc_data.get("amount_net") or 0)
    if sconto and (not lordo or sconto >= lordo):
        return None

    if lordo:
        conn.execute(
            """UPDATE fe_fatture SET
                   sconto_merce = ?,
                   totale_fattura = ?,
                   imponibile_totale = CASE WHEN ? > 0 THEN ? ELSE imponibile_totale END,
                   importo_pagamento = CASE
                       WHEN ? > 0 AND importo_pagamento IS NOT NULL
                            AND ABS(importo_pagamento - ?) < 0.01 THEN ?
                       ELSE importo_pagamento END
               WHERE id = ?""",
            (
                sconto,
                round(lordo - sconto, 2),
                netto_iva, round(netto_iva - sconto, 2),
                sconto, lordo, round(lordo - sconto, 2),
                fattura_db_id,
            ),
        )
    else:
        conn.execute(
            "UPDATE fe_fatture SET sconto_merce = ? WHERE id = ?", (sconto, fattura_db_id)
        )
    if sconto:
        log.info(f"[sconto_merce] fattura={fattura_db_id}: tolti {sconto} dal totale da pagare")
    return sconto


def _fetch_detail_and_righe(conn, token: str, cid: int, fic_id: int, fattura_db_id: int) -> dict:
    """
    Fetcha il dettaglio di un documento da FIC e aggiorna:
    - numero_fattura (invoice_number)
    - pagato (da payments_list)
    - dedup con XML (ora che abbiamo invoice_number)
    - righe in fe_righe (da items_list, o fallback XML SDI)
    Ritorna dict con contatori: {"righe": N, "merged": 0|1, "fonte_righe": "fic"|"xml"|""}
    """
    result = {"righe": 0, "merged": 0, "no_detail": False, "fonte_righe": ""}
    try:
        detail = fic_get(token, f"/c/{cid}/received_documents/{fic_id}", {
            "fieldset": "detailed",
        })
        doc_data = detail.get("data", {}) or {}

        # ── CAMPI DAL DETTAGLIO ──────────────────────────
        invoice_number = doc_data.get("invoice_number", "") or ""
        entity = doc_data.get("entity", {}) or {}
        fornitore_piva = entity.get("vat_number", "") or ""
        doc_date = doc_data.get("date", "") or ""
        e_invoice = bool(doc_data.get("e_invoice"))
        attachment_url = doc_data.get("attachment_url") or ""

        # ── STATO PAGAMENTO + DATI SCADENZA ──────────────
        payments = doc_data.get("payments_list") or []
        if payments:
            all_paid = all(
                (p.get("status", "") == "paid" or p.get("paid_date"))
                for p in payments
            )
            pagato = 1 if all_paid else 0
        else:
            pagato = 0

        # Estrai dati pagamento dalla prima rata (scadenza principale)
        fic_data_scadenza = None
        fic_importo_pagamento = None
        if payments:
            # Prendi la prima rata non pagata, oppure la prima in assoluto
            pmt = next((p for p in payments if p.get("status") != "paid"), payments[0])
            fic_data_scadenza = pmt.get("due_date") or None
            fic_importo_pagamento = pmt.get("amount") or None

        # ── DEDUP CON XML (ora che abbiamo invoice_number) ───
        # Cerca se esiste un duplicato XML con stessa piva+numero+data
        if fornitore_piva and invoice_number and doc_date:
            xml_dup = conn.execute(
                """SELECT id FROM fe_fatture
                WHERE fornitore_piva = ? AND numero_fattura = ? AND data_fattura = ?
                  AND COALESCE(fonte, 'xml') = 'xml' AND id != ?
                  -- stesso genere di documento (nota di credito vs fattura, A.1 fase 1)
                  AND (COALESCE(tipo_documento, 'TD01') = 'TD04') = (
                      SELECT COALESCE(tipo_documento, 'TD01') = 'TD04'
                      FROM fe_fatture WHERE id = ?)""",
                (fornitore_piva, invoice_number, doc_date, fattura_db_id, fattura_db_id),
            ).fetchone()

            if xml_dup:
                xml_id = xml_dup["id"]
                # Sposta le righe XML sotto il record FIC
                conn.execute(
                    "UPDATE fe_righe SET fattura_id = ? WHERE fattura_id = ?",
                    (fattura_db_id, xml_id),
                )
                # Copia xml_hash e xml_filename dal record XML al FIC
                conn.execute(
                    """UPDATE fe_fatture SET
                        xml_hash = (SELECT xml_hash FROM fe_fatture WHERE id = ?),
                        xml_filename = (SELECT xml_filename FROM fe_fatture WHERE id = ?)
                    WHERE id = ?""",
                    (xml_id, xml_id, fattura_db_id),
                )
                # Elimina il duplicato XML
                conn.execute("DELETE FROM fe_fatture WHERE id = ?", (xml_id,))
                result["merged"] = 1

        # Aggiorna header con dati dal dettaglio + pagamento
        # Post G.5: la colonna fe_fatture.pagato è stata rimossa (mig 112).
        # Il flag pagato letto da FIC viene salvato in fic_pagato_raw (info "raw" da FIC).
        # Lo stato di pagamento "vero" lo gestiamo via cg_uscite (creata sotto se necessario).
        conn.execute(
            """UPDATE fe_fatture SET
                numero_fattura = ?,
                fic_pagato_raw = ?,
                data_scadenza = COALESCE(data_scadenza, ?),
                importo_pagamento = COALESCE(importo_pagamento, ?)
            WHERE id = ?""",
            (invoice_number, pagato, fic_data_scadenza, fic_importo_pagamento, fattura_db_id),
        )

        # Sconto merce (mig 269): porta al netto totale e imponibile. Non blocca il resto.
        try:
            _verifica_sconto_merce(conn, fattura_db_id, doc_data)
        except Exception as _e:
            print(f"⚠️ FIC sconto merce fattura={fattura_db_id}: {_e}")

        # Se FIC dice che è pagata e cg_uscite non riflette ancora questo stato,
        # propaga su cg_uscite.stato='PAGATO_MANUALE' (banca non riconciliata, è
        # solo dichiarazione FIC: l'utente potrà poi abbinare al movimento banca).
        if pagato == 1:
            try:
                from app.services.fatture_stato_service import set_stato, get_stato
                stato_cg_attuale = get_stato(conn, fattura_db_id)
                # Non sovrascrivere 'pagato' (riconciliata banca, ha precedenza)
                if stato_cg_attuale not in ("pagato", "pagato_manuale"):
                    set_stato(conn, fattura_db_id, "pagato_manuale", force=True)
            except Exception as _e:
                logging.getLogger("fattureincloud").warning(
                    f"[fic_propaga_pagato] fattura={fattura_db_id}: {_e}"
                )

        # ── RIGHE / ITEMS ────────────────────────────────
        items_list = doc_data.get("items_list") or []

        # ★ FALLBACK XML: se FIC non ha righe strutturate ma la fattura e'
        # elettronica con XML allegato, proviamo a estrarre le righe dal
        # tracciato SDI (DettaglioLinee). Vedi app/utils/fatturapa_parser.py.
        if not items_list and e_invoice and attachment_url:
            try:
                from app.utils.fatturapa_parser import download_and_parse
                parsed = download_and_parse(attachment_url, timeout=25)
                xml_righe = parsed.get("righe", []) or []
                if xml_righe:
                    # Rimuovi righe precedenti (re-sync pulito)
                    conn.execute(
                        "DELETE FROM fe_righe WHERE fattura_id = ?",
                        (fattura_db_id,),
                    )
                    for xr in xml_righe:
                        conn.execute(
                            """
                            INSERT INTO fe_righe (
                                fattura_id, numero_linea, descrizione,
                                quantita, unita_misura, prezzo_unitario,
                                prezzo_totale, aliquota_iva, categoria_grezza,
                                codice_articolo, fic_item_id, fic_product_id,
                                detraibilita_iva, stock
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                fattura_db_id,
                                xr.get("numero_linea") or 0,
                                xr.get("descrizione", ""),
                                xr.get("quantita"),
                                xr.get("unita_misura", ""),
                                xr.get("prezzo_unitario"),
                                xr.get("prezzo_totale"),
                                xr.get("aliquota_iva"),
                                "",   # categoria_grezza non presente in SDI
                                xr.get("codice_articolo", ""),
                                None, None,  # fic_item_id / fic_product_id
                                None, 0,     # detraibilita / stock
                            ),
                        )
                        result["righe"] += 1
                    result["fonte_righe"] = "xml"
                    # Auto-categorizza anche le righe da XML
                    try:
                        from app.routers.fe_categorie_router import auto_categorize_righe
                        auto_categorize_righe(conn, fattura_db_id, fornitore_piva)
                    except Exception as ce:
                        print(f"⚠️ auto_categorize XML fail fic_id={fic_id}: {ce}")
                    return result
            except Exception as xe:
                # Non bloccare: passa al ramo no_detail
                print(f"⚠️ XML fallback fallito fic_id={fic_id}: {xe}")

        if not items_list:
            # Controlla se ci sono già righe (es. da XML import separato)
            existing_righe = conn.execute(
                "SELECT COUNT(*) FROM fe_righe WHERE fattura_id = ?", (fattura_db_id,)
            ).fetchone()[0]
            if existing_righe == 0:
                result["no_detail"] = True
            return result

        # Rimuovi righe precedenti per questa fattura (re-sync pulito)
        conn.execute("DELETE FROM fe_righe WHERE fattura_id = ?", (fattura_db_id,))

        for idx, item in enumerate(items_list, start=1):
            # Tutti i campi dall'API FIC
            descrizione = item.get("name", "") or item.get("description", "") or ""
            codice = item.get("code", "") or ""
            quantita = item.get("qty", None)
            unita_misura = item.get("measure", "") or ""
            prezzo_unitario = item.get("net_price", None)
            fic_item_id = item.get("id", None)
            fic_product_id = item.get("product_id", None)
            detraibilita_iva = item.get("deductibility_vat_percentage", None)
            stock = item.get("stock", 0) or 0
            categoria = item.get("category", "") or ""

            # Calcola totale riga = qty * net_price
            prezzo_totale = None
            if quantita and prezzo_unitario:
                prezzo_totale = round(quantita * prezzo_unitario, 2)

            # IVA: oggetto con 'value' (percentuale), es. {"id": 3, "value": 10}
            vat_info = item.get("vat") or {}
            if isinstance(vat_info, dict):
                aliquota_iva = vat_info.get("value", None)
            else:
                aliquota_iva = vat_info

            conn.execute(
                """
                INSERT INTO fe_righe (
                    fattura_id, numero_linea, descrizione,
                    quantita, unita_misura, prezzo_unitario,
                    prezzo_totale, aliquota_iva, categoria_grezza,
                    codice_articolo, fic_item_id, fic_product_id,
                    detraibilita_iva, stock
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fattura_db_id, idx, descrizione,
                    quantita, unita_misura, prezzo_unitario,
                    prezzo_totale, aliquota_iva, categoria,
                    codice, fic_item_id, fic_product_id,
                    detraibilita_iva, stock,
                ),
            )
            result["righe"] += 1

        result["fonte_righe"] = "fic"

        # Auto-categorizza righe in base a mapping prodotto + default fornitore
        from app.routers.fe_categorie_router import auto_categorize_righe
        auto_categorize_righe(conn, fattura_db_id, fornitore_piva)

    except Exception as e:
        # Log completo su stdout per diagnosi, NON swallowiare silenziosamente
        import traceback
        print(f"⚠️ FIC detail error fic_id={fic_id}: {e}")
        traceback.print_exc()

    return result


@router.get("/sync/count", summary="Conta veloce fatture da sincronizzare")
def fic_sync_count(
    anno: int = Query(None, description="Anno (default: corrente)"),
    current_user: Any = Depends(get_current_user),
):
    """Chiama l'API FIC con per_page=1 per ottenere il totale rapidamente."""
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")
        token = cfg["access_token"]
        cid = cfg["company_id"]
        if not anno:
            anno = datetime.now().year
        params = {
            "type": "expense",
            # 2026-11-26: FIC rifiuta per_page < 5 (422 «The per page must be
            # at least 5»). Il totale sta comunque in `total`.
            "per_page": 5,
            "page": 1,
            "q": f"date >= '{anno}-01-01' and date <= '{anno}-12-31'",
        }
        data = fic_get(token, f"/c/{cid}/received_documents", params)
        total = data.get("total", 0)
        return {"anno": anno, "total": total}
    finally:
        conn.close()


def _leggi_da_registrare(token: str, cid, max_pagine: int = 50) -> tuple[list, Optional[int]]:
    """Elenco live di «Acquisti › Da registrare» di FIC, così come lo dà FIC."""
    documenti: list = []
    totale = None
    pagina = 1
    while pagina <= max_pagine:
        data = fic_get(token, f"/c/{cid}/received_documents/pending", {"per_page": 100, "page": pagina})
        blocco = data.get("data") or []
        documenti.extend(blocco)
        if totale is None:
            totale = data.get("total")
        ultima = data.get("last_page") or pagina
        if not blocco or pagina >= ultima:
            break
        pagina += 1
    return documenti, totale


def _importa_da_registrare(token: str, cid) -> dict:
    """
    Modulo: acquisti. Decisione di Marco del 2026-11-26.
    Importa in TRGB le fatture elettroniche ferme in «Da registrare» su FIC,
    senza aspettare che qualcuno le registri fra le Spese: scarica l'XML
    allegato e lo passa alla STESSA strada dell'import XML manuale
    (`fe_import._process_single_xml`), quindi stessi controlli:
      - già importato (stesso XML) → saltato;
      - già presente da FIC (piva+numero+data) → agganciato, niente doppione.
    Quando poi il documento viene registrato su FIC, la sync lo ritrova per
    piva+numero+data e lo unisce (dedup vs XML, già esistente).
    Su FIC non scrive niente. Un documento che non si scarica o non si legge
    finisce in `errori` e non ferma gli altri.
    """
    from app.routers import fe_import
    from app.utils.fatturapa_parser import extract_xml_bytes

    documenti, totale = _leggi_da_registrare(token, cid)
    importate: list = []
    gia_presenti: list = []
    errori: list = []
    senza_xml = 0

    conn = fe_import._get_conn()
    try:
        fe_import._ensure_tables(conn)
        cur = conn.cursor()
        for d in documenti:
            nome = (d.get("filename") or "").strip() or f"fic_da_registrare_{d.get('id')}.xml"
            url = d.get("attachment_url")
            if not url or not nome.lower().endswith((".xml", ".p7m")):
                senza_xml += 1
                continue
            try:
                r = httpx.get(url, timeout=30, follow_redirects=True)
                if r.status_code != 200:
                    raise RuntimeError(f"download HTTP {r.status_code}")
                xml = extract_xml_bytes(r.content)
                fe_import._process_single_xml(xml, nome, cur, conn, importate, gia_presenti, errori)
            except Exception as e:  # un documento rotto non ferma gli altri
                errori.append({"filename": nome, "errore": str(e)[:200], "oggetto": d.get("subject")})
    finally:
        conn.close()

    return {
        "su_fic": totale if totale is not None else len(documenti),
        "importate": importate,
        "gia_presenti": len(gia_presenti),
        "senza_xml": senza_xml,
        "errori": errori,
    }


@router.get("/da-registrare", summary="Documenti ricevuti su FIC ancora «Da registrare» (live)")
def fic_da_registrare():
    """
    Modulo: acquisti.
    Legge da Fatture in Cloud i documenti di «Acquisti › Da registrare»
    (`/received_documents/pending`): le fatture elettroniche arrivate dallo SDI
    che nessuno ha ancora registrato fra le Spese. Sola lettura: i documenti
    sono restituiti così come li dà FIC.
    """
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")
        token = cfg["access_token"]
        cid = cfg["company_id"]
    finally:
        conn.close()
    documenti, totale = _leggi_da_registrare(token, cid)
    return {
        "totale": totale if totale is not None else len(documenti),
        "letti": len(documenti),
        "documenti": documenti,
    }


@router.post("/da-registrare/importa", summary="Importa in TRGB le fatture ferme in «Da registrare» su FIC")
def fic_da_registrare_importa():
    """Modulo: acquisti. Vedi `_importa_da_registrare`. Lo fa già ogni sync;
    questo endpoint serve a lanciarlo da solo."""
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")
        token = cfg["access_token"]
        cid = cfg["company_id"]
    finally:
        conn.close()
    return _importa_da_registrare(token, cid)


@router.get("/sync/progress", summary="Progresso sincronizzazione in corso")
def fic_sync_progress(current_user: Any = Depends(get_current_user)):
    """Ritorna lo stato attuale della sincronizzazione."""
    return dict(_sync_progress)


@router.post("/sync", summary="Sincronizza fatture ricevute → fe_fatture", response_model=SyncResult)
def fic_sync(
    anno: int = Query(None, description="Anno da sincronizzare (default: anno corrente)"),
    force_detail: bool = Query(False, description="Forza re-fetch dettaglio per tutte le fatture (ripara numeri mancanti)"),
    current_user: Any = Depends(get_current_user),
):
    """
    Scarica fatture ricevute da FIC e le scrive nella tabella UNIFICATA fe_fatture.

    Fase 1 — Lista: pagina tutte le fatture, inserisce/aggiorna header in fe_fatture.
    Fase 2 — Dettaglio: per ogni fattura nuova/aggiornata, fetcha il dettaglio
             con items_list e payments_list per popolare fe_righe e stato pagamento.

    Deduplica:
    - Per fic_id: se la fattura FIC è già presente (fonte='fic'), la aggiorna.
    - Per piva+numero+data: se la fattura esiste già da XML, la salta (conta come 'duplicate_xml').
    """
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")

        token = cfg["access_token"]
        cid = cfg["company_id"]
        if not anno:
            anno = datetime.now().year

        # Crea record nel log
        cur = conn.execute(
            "INSERT INTO fic_sync_log (started_at) VALUES (CURRENT_TIMESTAMP)"
        )
        log_id = cur.lastrowid
        conn.commit()

        nuove = 0
        aggiornate = 0
        duplicate_xml = 0
        errori = 0
        righe_importate = 0
        skipped_non_fattura = 0  # mig 061 / problemi.md A1
        page = 1
        totale_api = 0
        error_details: list[str] = []

        # A.1 fase 1 (2026-10-02): oltre alle spese (`expense`) scarichiamo le
        # note di credito (`passive_credit_note`), salvate con
        # tipo_documento='TD04'. Le query di costo le escludono via
        # app/services/fatture_filtri.escludi_nc → i numeri non cambiano.
        DOC_TYPES = ["expense", "passive_credit_note"]
        type_idx = 0
        doc_type = DOC_TYPES[type_idx]
        totale_api_per_tipo: dict[str, int] = {}
        note_credito = 0
        sync_items: list[dict] = []

        # Traccia documenti per cui fetchare il dettaglio (fic_id → fattura_db_id)
        docs_to_detail = []

        # ── PROGRESS INIT ────────────────────────────────────
        _reset_progress()
        _sync_progress["running"] = True
        _sync_progress["phase"] = "lista"

        # ── FASE 1: LISTA (header) ──────────────────────────
        while True:
            try:
                req_params = {
                    "type": doc_type,
                    "per_page": 50,
                    "page": page,
                }
                if anno:
                    req_params["q"] = f"date >= '{anno}-01-01' and date <= '{anno}-12-31'"

                data = fic_get(token, f"/c/{cid}/received_documents", req_params)
            except HTTPException:
                # Fallback senza filtro data
                if page == 1 and anno:
                    try:
                        data = fic_get(token, f"/c/{cid}/received_documents", {
                            "type": doc_type,
                            "per_page": 50,
                            "page": page,
                        })
                    except HTTPException as he:
                        errori += 1
                        error_details.append(f"Fase1 API fallback pag.{page}: {he.detail}")
                        break
                else:
                    errori += 1
                    error_details.append(f"Fase1 API errore pag.{page}")
                    break

            items = data.get("data", [])
            totale_api_per_tipo[doc_type] = data.get("total", len(items))
            totale_api = sum(totale_api_per_tipo.values())
            last_page = data.get("last_page", page)
            _sync_progress["total"] = totale_api
            is_nc_doc = (doc_type == "passive_credit_note")
            tipo_doc_db = "TD04" if is_nc_doc else None
            tipo_item = "nc" if is_nc_doc else ""

            for doc in items:
                try:
                    fic_id = doc["id"]
                    doc_date = doc.get("date", "") or ""
                    doc_number = doc.get("number", "") or ""

                    # Filtro anno lato server (safety net)
                    if anno and doc_date and not doc_date.startswith(str(anno)):
                        continue

                    entity = doc.get("entity", {}) or {}
                    fornitore_nome = entity.get("name", "") or "Sconosciuto"
                    fornitore_piva = entity.get("vat_number", "") or ""
                    _sync_progress["last_fornitore"] = fornitore_nome

                    # ── FILTRO NON-FATTURA (mig 061 / problemi.md A1) ──
                    # FIC esporta come "received_documents expense" anche
                    # registrazioni di prima nota (affitti, spese cassa) che
                    # non hanno né numero di documento né P.IVA del fornitore.
                    # Questi record non devono finire in fe_fatture.
                    #
                    # Upgrade (mig 062): oltre a skippare, salvo un warning in
                    # fic_sync_warnings così Marco può controllarli dal pannello
                    # e sapere se FIC ha cambiato formato (es. una vera fattura
                    # senza P.IVA in futuro).
                    if not (doc_number or "").strip() and not (fornitore_piva or "").strip():
                        skipped_non_fattura += 1
                        sync_items.append({
                            "fornitore": fornitore_nome,
                            "numero": "",
                            "data": doc_date or "",
                            "totale": doc.get("amount_gross", 0) or 0,
                            "stato": "skipped_non_fattura",
                        })
                        # Persist warning (dedup via UNIQUE (tipo, fic_document_id))
                        try:
                            conn.execute(
                                """
                                INSERT OR IGNORE INTO fic_sync_warnings
                                    (sync_at, tipo, fornitore_nome, fornitore_piva,
                                     numero_documento, data_documento, importo,
                                     fic_document_id, raw_payload_json)
                                VALUES (CURRENT_TIMESTAMP, 'non_fattura', ?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    fornitore_nome,
                                    fornitore_piva or "",
                                    doc_number or "",
                                    doc_date or "",
                                    float(doc.get("amount_gross", 0) or 0),
                                    fic_id,
                                    json.dumps(doc, ensure_ascii=False),
                                ),
                            )
                        except Exception as wex:
                            # Non bloccante: se il warning fallisce, skippo comunque
                            error_details.append(f"Warning insert fallito per fic_id={fic_id}: {wex}")
                        _sync_progress["phase1_done"] += 1
                        continue

                    # Importi
                    amount_net = doc.get("amount_net", 0) or 0
                    amount_vat = doc.get("amount_vat", 0) or 0
                    amount_gross = doc.get("amount_gross", 0) or 0
                    if not amount_gross and (amount_net or amount_vat):
                        amount_gross = amount_net + amount_vat

                    # ── DEDUPLICA ──────────────────────────────────

                    # 1) Già presente come FIC? → aggiorna
                    existing_fic = conn.execute(
                        "SELECT id FROM fe_fatture WHERE fic_id = ?", (fic_id,)
                    ).fetchone()

                    if existing_fic:
                        db_id = existing_fic["id"]

                        # Controlla se serve aggiornare l'header
                        cur_row = conn.execute(
                            "SELECT fornitore_nome, fornitore_piva, data_fattura, "
                            "imponibile_totale, iva_totale, totale_fattura, numero_fattura, "
                            "COALESCE(sconto_merce, 0) AS sconto_merce "
                            "FROM fe_fatture WHERE id = ?", (db_id,)
                        ).fetchone()

                        # Sconto merce (mig 269): in archivio totale e imponibile sono al
                        # netto dello sconto merce; FIC li dà lordi. Il confronto e la
                        # riscrittura tengono conto dello sconto già tolto, altrimenti a
                        # ogni sync la fattura tornerebbe al totale del documento.
                        _sm = cur_row["sconto_merce"] or 0
                        amount_net_db = round(amount_net - _sm, 2) if (_sm and amount_net) else amount_net
                        amount_gross_db = round(amount_gross - _sm, 2) if (_sm and amount_gross) else amount_gross

                        header_changed = (
                            cur_row["fornitore_nome"] != fornitore_nome
                            or cur_row["fornitore_piva"] != fornitore_piva
                            or cur_row["data_fattura"] != doc_date
                            or round(cur_row["imponibile_totale"] or 0, 2) != round(amount_net_db, 2)
                            or round(cur_row["iva_totale"] or 0, 2) != round(amount_vat, 2)
                            or round(cur_row["totale_fattura"] or 0, 2) != round(amount_gross_db, 2)
                        )

                        if is_nc_doc:
                            conn.execute(
                                "UPDATE fe_fatture SET tipo_documento = 'TD04' "
                                "WHERE id = ? AND COALESCE(tipo_documento, '') != 'TD04'",
                                (db_id,),
                            )
                            note_credito += 1

                        if header_changed:
                            if doc_number:
                                conn.execute(
                                    """UPDATE fe_fatture SET
                                        fornitore_nome=?, fornitore_piva=?, numero_fattura=?,
                                        data_fattura=?, imponibile_totale=?, iva_totale=?,
                                        totale_fattura=?, valuta=? WHERE fic_id=?""",
                                    (fornitore_nome, fornitore_piva, doc_number, doc_date,
                                     amount_net_db, amount_vat, amount_gross_db, "EUR", fic_id),
                                )
                            else:
                                conn.execute(
                                    """UPDATE fe_fatture SET
                                        fornitore_nome=?, fornitore_piva=?,
                                        data_fattura=?, imponibile_totale=?, iva_totale=?,
                                        totale_fattura=?, valuta=? WHERE fic_id=?""",
                                    (fornitore_nome, fornitore_piva, doc_date,
                                     amount_net_db, amount_vat, amount_gross_db, "EUR", fic_id),
                                )

                        # Ri-fetch dettaglio solo se mancano dati o force_detail
                        needs_detail = force_detail or not cur_row["numero_fattura"]
                        if not needs_detail:
                            # Controlla se mancano righe o dati pagamento
                            extra = conn.execute(
                                "SELECT (SELECT COUNT(*) FROM fe_righe WHERE fattura_id = ?) as n_righe, "
                                "data_scadenza FROM fe_fatture WHERE id = ?",
                                (db_id, db_id)
                            ).fetchone()
                            needs_detail = (extra["n_righe"] == 0) or (extra["data_scadenza"] is None)

                        if needs_detail:
                            docs_to_detail.append((fic_id, db_id))

                        if header_changed or needs_detail:
                            aggiornate += 1
                            sync_items.append({"fornitore": fornitore_nome, "numero": doc_number or "", "data": doc_date or "", "totale": amount_gross or 0, "stato": "aggiornata", "tipo": tipo_item})

                        continue

                    # 2) Già presente da XML? (match su piva + numero + data)
                    if fornitore_piva and doc_number and doc_date:
                        existing_xml = conn.execute(
                            """
                            SELECT id FROM fe_fatture
                            WHERE fornitore_piva = ?
                              AND numero_fattura = ?
                              AND data_fattura = ?
                              AND COALESCE(fonte, 'xml') = 'xml'
                              -- stesso genere di documento: una nota di credito
                              -- può avere lo stesso numero della fattura che storna
                              AND (COALESCE(tipo_documento, 'TD01') = 'TD04') = ?
                            """,
                            (fornitore_piva, doc_number, doc_date, 1 if is_nc_doc else 0),
                        ).fetchone()

                        if existing_xml:
                            conn.execute(
                                "UPDATE fe_fatture SET fic_id = ? WHERE id = ?",
                                (fic_id, existing_xml["id"]),
                            )
                            # Fetcha dettaglio anche per XML linkate (righe + pagato)
                            docs_to_detail.append((fic_id, existing_xml["id"]))
                            duplicate_xml += 1
                            if is_nc_doc:
                                note_credito += 1
                            sync_items.append({"fornitore": fornitore_nome, "numero": doc_number or "", "data": doc_date or "", "totale": amount_gross or 0, "stato": "merged_xml", "tipo": tipo_item})
                            continue

                    # 3) Nuova fattura → inserisci
                    now = datetime.now().isoformat(sep=" ", timespec="seconds")
                    cur2 = conn.execute(
                        """
                        INSERT INTO fe_fatture (
                            fornitore_nome, fornitore_piva,
                            numero_fattura, data_fattura,
                            imponibile_totale, iva_totale, totale_fattura,
                            valuta, data_import, fonte, fic_id, tipo_documento
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'fic', ?, ?)
                        """,
                        (
                            fornitore_nome, fornitore_piva,
                            doc_number, doc_date,
                            amount_net, amount_vat, amount_gross,
                            "EUR", now, fic_id, tipo_doc_db,
                        ),
                    )
                    new_db_id = cur2.lastrowid
                    docs_to_detail.append((fic_id, new_db_id))
                    nuove += 1
                    if is_nc_doc:
                        note_credito += 1
                    sync_items.append({"fornitore": fornitore_nome, "numero": doc_number or "", "data": doc_date or "", "totale": amount_gross or 0, "stato": "nuova", "tipo": tipo_item})

                except Exception as e:
                    errori += 1
                    err_msg = f"Fase1 doc fic_id={doc.get('id', '?')}: {e}"
                    error_details.append(err_msg)
                    print(f"⚠️ {err_msg}")
                finally:
                    _sync_progress["phase1_done"] += 1
                    _sync_progress["nuove"] = nuove
                    _sync_progress["aggiornate"] = aggiornate
                    _sync_progress["errori"] = errori

            conn.commit()

            if page >= last_page:
                # Finite le pagine di questo tipo: passa al tipo successivo
                type_idx += 1
                if type_idx >= len(DOC_TYPES):
                    break
                doc_type = DOC_TYPES[type_idx]
                page = 1
                continue
            page += 1

        # ── FASE 2: DETTAGLIO (righe + pagato + dedup XML) ──
        merged_xml = 0
        senza_dettaglio: list[dict] = []
        _sync_progress["phase"] = "dettaglio"
        _sync_progress["phase2_total"] = len(docs_to_detail)
        _sync_progress["phase2_done"] = 0
        for i, (fic_id, fattura_db_id) in enumerate(docs_to_detail):
            try:
                res = _fetch_detail_and_righe(conn, token, cid, fic_id, fattura_db_id)
                righe_importate += res["righe"]
                merged_xml += res["merged"]
                if res.get("no_detail"):
                    # Recupera info fattura per la segnalazione
                    fat_info = conn.execute(
                        "SELECT fornitore_nome, numero_fattura, data_fattura, totale_fattura FROM fe_fatture WHERE id = ?",
                        (fattura_db_id,)
                    ).fetchone()
                    if fat_info:
                        senza_dettaglio.append({
                            "fornitore": fat_info["fornitore_nome"] or "",
                            "numero": fat_info["numero_fattura"] or "",
                            "data": fat_info["data_fattura"] or "",
                            "totale": fat_info["totale_fattura"] or 0,
                            "stato": "senza_dettaglio",
                        })
            except Exception as e:
                errori += 1
                error_details.append(f"Fase2 dettaglio fic_id={fic_id}, db_id={fattura_db_id}: {e}")

            _sync_progress["phase2_done"] = i + 1
            _sync_progress["errori"] = errori

            # Commit ogni 20 documenti
            if (i + 1) % 20 == 0:
                conn.commit()

        conn.commit()

        # Fase 2b (2026-12-11, mig 269) — sconto merce sulle fatture già in
        # archivio: quelle mai controllate che hanno una riga a IVA zero con un
        # valore. A blocchi (SCONTO_MERCE_VERIFICHE_PER_SYNC), le più recenti
        # prima. Un errore qui non fa fallire la sync.
        try:
            _sync_progress["phase"] = "sconto_merce"
            da_verificare = conn.execute(
                """
                SELECT f.id, f.fic_id
                FROM fe_fatture f
                WHERE f.fic_id IS NOT NULL
                  AND f.sconto_merce IS NULL
                  AND COALESCE(f.tipo_documento, 'TD01') != 'TD04'
                  AND EXISTS (
                      SELECT 1 FROM fe_righe r
                      WHERE r.fattura_id = f.id
                        AND COALESCE(r.aliquota_iva, 0) = 0
                        AND COALESCE(r.prezzo_totale, 0) > 0)
                ORDER BY f.data_fattura DESC
                LIMIT ?
                """,
                (SCONTO_MERCE_VERIFICHE_PER_SYNC,),
            ).fetchall()
            for riga in da_verificare:
                try:
                    det = fic_get(token, f"/c/{cid}/received_documents/{riga['fic_id']}", {
                        "fieldset": "detailed",
                    })
                    _verifica_sconto_merce(conn, riga["id"], det.get("data", {}) or {})
                except Exception as e:
                    error_details.append(f"Sconto merce fic_id={riga['fic_id']}: {str(e)[:160]}")
            conn.commit()
        except Exception as e:
            error_details.append(f"Sconto merce: {str(e)[:200]}")
            print(f"⚠️ FIC sconto merce: {e}")

        # Fase 3 (2026-11-26) — «Da registrare»: le fatture arrivate dallo SDI
        # e non ancora registrate fra le Spese di FIC. Dopo le fasi 1-2, così
        # quelle già registrate sono già in fe_fatture e non si duplicano.
        # Un errore qui non fa fallire la sync.
        dr_importate = 0
        dr_errori = 0
        try:
            _sync_progress["phase"] = "da_registrare"
            dr = _importa_da_registrare(token, cid)
            dr_importate = len(dr["importate"])
            dr_errori = len(dr["errori"])
            for e in dr["errori"]:
                error_details.append(f"Da registrare — {e.get('filename')}: {e.get('errore')}")
        except Exception as e:
            dr_errori = 1
            error_details.append(f"Da registrare: {str(e)[:200]}")
            print(f"⚠️ FIC da registrare: {e}")

        # Aggiorna log
        note = (
            f"Anno {anno}: {nuove} nuove, {aggiornate} agg, "
            f"{duplicate_xml} già da XML (fase1), {merged_xml} uniti (fase2), "
            f"{skipped_non_fattura} non-fatture skippate, "
            f"{note_credito} note di credito, "
            f"{righe_importate} righe, totale API: {totale_api}, "
            f"da registrare: {dr_importate} importate, {dr_errori} errori"
        )
        conn.execute(
            """
            UPDATE fic_sync_log SET
                finished_at = CURRENT_TIMESTAMP,
                nuove = ?, aggiornate = ?, errori = ?,
                note = ?
            WHERE id = ?
            """,
            (nuove, aggiornate, errori, note, log_id),
        )
        conn.commit()

        _sync_progress["phase"] = "done"
        _sync_progress["running"] = False

        return SyncResult(
            nuove=nuove,
            aggiornate=aggiornate,
            duplicate_xml=duplicate_xml,
            merged_xml=merged_xml,
            errori=errori,
            righe_importate=righe_importate,
            totale_api=totale_api,
            note_credito=note_credito,
            da_registrare_importate=dr_importate,
            da_registrare_errori=dr_errori,
            note=f"Sincronizzazione {anno} completata",
            error_details=error_details[:50],  # max 50 errori dettagliati
            items=[SyncResultItem(**it) for it in sync_items],
            senza_dettaglio=[SyncResultItem(**it) for it in senza_dettaglio],
        )
    except Exception:
        _sync_progress["phase"] = "done"
        _sync_progress["running"] = False
        raise
    finally:
        conn.close()


@router.get("/fatture", summary="Lista fatture ricevute sincronizzate da FIC")
def fic_fatture_list(
    anno: int = Query(None),
    fornitore: str = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=10, le=200),
    current_user: Any = Depends(get_current_user),
):
    """Lista fatture dalla tabella unificata fe_fatture, filtrate per fonte='fic'."""
    conn = get_db()
    try:
        where = ["COALESCE(f.fonte, 'xml') = 'fic'"]
        params = []

        if anno:
            where.append("f.data_fattura LIKE ?")
            params.append(f"{anno}-%")
        if fornitore:
            where.append("f.fornitore_nome LIKE ?")
            params.append(f"%{fornitore}%")

        where_sql = " WHERE " + " AND ".join(where)
        offset = (page - 1) * per_page

        total = conn.execute(
            f"SELECT COUNT(*) FROM fe_fatture f{where_sql}", params
        ).fetchone()[0]

        # Post G.5: usa fe_fatture_with_stato per ricostruire pagato da cg_uscite.stato
        rows = conn.execute(
            f"""
            SELECT f.id, f.fic_id, f.numero_fattura as numero, f.data_fattura as data,
                   f.imponibile_totale as importo_netto,
                   f.iva_totale as importo_iva,
                   f.totale_fattura as importo_totale,
                   f.fornitore_nome, f.fornitore_piva, f.fonte,
                   COALESCE(f.pagato, 0) as pagato,
                   COALESCE(f.fic_pagato_raw, 0) as fic_pagato_raw,
                   (SELECT COUNT(*) FROM fe_righe r WHERE r.fattura_id = f.id) as n_righe
            FROM fe_fatture_with_stato f{where_sql}
            ORDER BY f.data_fattura DESC
            LIMIT ? OFFSET ?
            """,
            (*params, per_page, offset),
        ).fetchall()

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "fatture": [dict(r) for r in rows],
        }
    finally:
        conn.close()


@router.get("/sync-log", summary="Storico sincronizzazioni")
def fic_sync_log(
    limit: int = Query(20, ge=1, le=100),
    current_user: Any = Depends(get_current_user),
):
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM fic_sync_log ORDER BY started_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return {"log": [dict(r) for r in rows]}
    finally:
        conn.close()


@router.get("/warnings", summary="Lista warning sync FIC (mig 062 / problemi.md A1)")
def fic_warnings_list(
    tipo: str = Query("", description="Filtro per tipo (es. 'non_fattura'). Vuoto = tutti"),
    visto: Optional[int] = Query(None, description="0=non visti, 1=visti, null=tutti"),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=10, le=200),
    current_user: Any = Depends(get_current_user),
):
    """
    Lista warning generati dal sync FIC (es. prima-nota senza P.IVA).
    Marco può usare questa lista per verificare se FIC ha iniziato a inviare
    documenti in formato inatteso (es. fatture vere senza P.IVA).
    """
    conn = get_db()
    try:
        where = []
        params: list = []
        if tipo:
            where.append("tipo = ?")
            params.append(tipo)
        if visto is not None:
            where.append("COALESCE(visto, 0) = ?")
            params.append(int(bool(visto)))

        where_sql = (" WHERE " + " AND ".join(where)) if where else ""
        offset = (page - 1) * per_page

        total = conn.execute(
            f"SELECT COUNT(*) FROM fic_sync_warnings{where_sql}", params
        ).fetchone()[0]

        rows = conn.execute(
            f"""
            SELECT id, sync_at, tipo, fornitore_nome, fornitore_piva,
                   numero_documento, data_documento, importo,
                   fic_document_id, COALESCE(visto, 0) AS visto,
                   visto_at, note
            FROM fic_sync_warnings
            {where_sql}
            ORDER BY sync_at DESC, id DESC
            LIMIT ? OFFSET ?
            """,
            params + [per_page, offset],
        ).fetchall()

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "warnings": [dict(r) for r in rows],
        }
    finally:
        conn.close()


@router.get("/warnings/count", summary="Conta warning non visti (per badge)")
def fic_warnings_count(
    visto: int = Query(0, description="0=non visti, 1=visti"),
    current_user: Any = Depends(get_current_user),
):
    conn = get_db()
    try:
        # La tabella può non esistere su DB vecchi — difensivo
        try:
            total = conn.execute(
                "SELECT COUNT(*) FROM fic_sync_warnings WHERE COALESCE(visto, 0) = ?",
                (int(bool(visto)),),
            ).fetchone()[0]
        except sqlite3.OperationalError:
            total = 0
        return {"count": total}
    finally:
        conn.close()


@router.get("/warnings/{warning_id}", summary="Dettaglio warning + raw payload FIC")
def fic_warning_detail(
    warning_id: int,
    current_user: Any = Depends(get_current_user),
):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM fic_sync_warnings WHERE id = ?", (warning_id,)
        ).fetchone()
        if not row:
            raise HTTPException(404, "Warning non trovato")
        out = dict(row)
        # Parse raw_payload_json per UI più comoda
        raw = out.get("raw_payload_json")
        if raw:
            try:
                out["raw_payload"] = json.loads(raw)
            except Exception:
                out["raw_payload"] = None
        return out
    finally:
        conn.close()


@router.post("/warnings/{warning_id}/visto", summary="Marca warning come visto")
def fic_warning_mark_seen(
    warning_id: int,
    note: str = Query("", description="Nota opzionale"),
    current_user: Any = Depends(get_current_user),
):
    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT id FROM fic_sync_warnings WHERE id = ?", (warning_id,)
        ).fetchone()
        if not existing:
            raise HTTPException(404, "Warning non trovato")
        conn.execute(
            """
            UPDATE fic_sync_warnings
               SET visto = 1,
                   visto_at = CURRENT_TIMESTAMP,
                   note = CASE WHEN ? = '' THEN note ELSE ? END
             WHERE id = ?
            """,
            (note, note, warning_id),
        )
        conn.commit()
        return {"ok": True, "id": warning_id}
    finally:
        conn.close()


@router.post("/warnings/{warning_id}/unvisto", summary="Rimetti warning come non visto")
def fic_warning_mark_unseen(
    warning_id: int,
    current_user: Any = Depends(get_current_user),
):
    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT id FROM fic_sync_warnings WHERE id = ?", (warning_id,)
        ).fetchone()
        if not existing:
            raise HTTPException(404, "Warning non trovato")
        conn.execute(
            """
            UPDATE fic_sync_warnings
               SET visto = 0, visto_at = NULL
             WHERE id = ?
            """,
            (warning_id,),
        )
        conn.commit()
        return {"ok": True, "id": warning_id}
    finally:
        conn.close()


@router.get("/fornitori", summary="Lista fornitori da Fatture in Cloud (live)")
def fic_fornitori(
    q: str = Query("", description="Filtro nome fornitore"),
    current_user: Any = Depends(get_current_user),
):
    """Chiama l'API FIC in tempo reale per la lista fornitori."""
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")

        token = cfg["access_token"]
        cid = cfg["company_id"]

        params = {"per_page": 100, "fieldset": "basic"}
        if q:
            params["q"] = f"name contains '{q}'"

        data = fic_get(token, f"/c/{cid}/entities/suppliers", params)
        suppliers = data.get("data", [])

        return {
            "total": len(suppliers),
            "fornitori": [
                {
                    "id": s["id"],
                    "name": s.get("name", ""),
                    "vat_number": s.get("vat_number", ""),
                    "tax_code": s.get("tax_code", ""),
                }
                for s in suppliers
            ],
        }
    finally:
        conn.close()


@router.get("/debug-detail/{fic_id}", summary="Debug: dettaglio raw da FIC API")
def debug_fic_detail(
    fic_id: int,
    try_xml: bool = Query(True, description="Se True e is_detailed=false, tenta parsing XML da attachment_url"),
    current_user: Any = Depends(get_current_user),
):
    """
    Restituisce il payload grezzo dell'API FIC per un documento specifico.

    Se `try_xml=True` e la fattura e' senza items_list ma ha attachment_url
    + e_invoice=true, tenta anche il parsing del XML SDI allegato per
    mostrare una preview delle righe effettive.
    """
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")

        token = cfg["access_token"]
        cid = cfg["company_id"]

        detail = fic_get(token, f"/c/{cid}/received_documents/{fic_id}", {
            "fieldset": "detailed",
        })
        doc_data = detail.get("data", {}) or {}

        items = doc_data.get("items_list") or []
        payments = doc_data.get("payments_list") or []

        e_inv = doc_data.get("e_invoice")
        is_detailed = doc_data.get("is_detailed")
        attachment_url = doc_data.get("attachment_url") or ""
        attachment_preview_url = doc_data.get("attachment_preview_url") or ""

        # Preview parsing XML se applicabile (fattura elettronica senza righe)
        xml_parse = None
        if try_xml and e_inv and not items and attachment_url:
            try:
                from app.utils.fatturapa_parser import download_and_parse
                parsed = download_and_parse(attachment_url, timeout=20)
                righe_preview = parsed.get("righe", []) or []
                xml_parse = {
                    "ok": True,
                    "n_righe": len(righe_preview),
                    "numero_xml": parsed.get("numero", ""),
                    "data_xml": parsed.get("data", ""),
                    "fornitore_piva": parsed.get("fornitore_piva", ""),
                    "totale_xml": parsed.get("totale_documento"),
                    "righe_preview": righe_preview[:5],
                }
            except Exception as e:
                xml_parse = {"ok": False, "error": str(e)[:300]}

        return {
            "fic_id": fic_id,
            # Alias invoice_number → numero (frontend legge `numero`)
            "numero": doc_data.get("invoice_number", ""),
            "invoice_number": doc_data.get("invoice_number", ""),
            "date": doc_data.get("date", ""),
            "entity_name": (doc_data.get("entity", {}) or {}).get("name", ""),
            "is_detailed": is_detailed,
            "auto_calculate": doc_data.get("auto_calculate"),
            "type": doc_data.get("type"),
            "n_items": len(items),
            "items_list_raw": items,
            "n_payments": len(payments),
            "payments_preview": payments[:3],
            "e_invoice": e_inv,
            "attachment_url": attachment_url[:200] + ("..." if len(attachment_url) > 200 else ""),
            "attachment_url_full": attachment_url,
            "attachment_preview_url": attachment_preview_url[:200] + ("..." if len(attachment_preview_url) > 200 else ""),
            "raw_keys": list(doc_data.keys()),
            "xml_parse": xml_parse,
        }
    finally:
        conn.close()


# ─── REFETCH RIGHE DA XML (retroattivo) ──────────────────────────

def _refetch_righe_xml_single(conn, token: str, cid: int, db_id: int) -> dict:
    """
    Helper: per una singola fattura (fe_fatture.id), chiama FIC detail,
    scarica XML da attachment_url, parsa e reinserisce fe_righe.

    Ritorna:
      {"ok": bool, "db_id": int, "fic_id": int, "righe": N,
       "numero": "...", "fornitore": "...", "error": "..."}
    """
    row = conn.execute(
        """SELECT id, fic_id, numero_fattura, fornitore_piva, fornitore_nome
           FROM fe_fatture WHERE id = ?""",
        (db_id,),
    ).fetchone()
    if not row:
        return {"ok": False, "db_id": db_id, "error": "fattura non trovata"}

    fic_id = row["fic_id"]
    if not fic_id:
        return {
            "ok": False, "db_id": db_id,
            "error": "fattura senza fic_id (non da FIC)",
        }

    try:
        detail = fic_get(token, f"/c/{cid}/received_documents/{fic_id}", {
            "fieldset": "detailed",
        })
        doc_data = detail.get("data", {}) or {}
        attachment_url = doc_data.get("attachment_url") or ""
        e_invoice = bool(doc_data.get("e_invoice"))
        entity = doc_data.get("entity", {}) or {}
        fornitore_piva = entity.get("vat_number", "") or row["fornitore_piva"] or ""

        if not e_invoice:
            return {
                "ok": False, "skipped": True, "reason": "non_fe",
                "db_id": db_id, "fic_id": fic_id,
                "error": "non e' fattura elettronica (no XML disponibile)",
            }
        if not attachment_url:
            return {
                "ok": False, "db_id": db_id, "fic_id": fic_id,
                "error": "attachment_url mancante da FIC",
            }

        from app.utils.fatturapa_parser import download_and_parse
        parsed = download_and_parse(attachment_url, timeout=25)
        xml_righe = parsed.get("righe", []) or []

        if not xml_righe:
            return {
                "ok": False, "db_id": db_id, "fic_id": fic_id,
                "error": "XML scaricato ma nessun DettaglioLinee trovato",
            }

        # Pulisci righe precedenti e reinserisci
        conn.execute("DELETE FROM fe_righe WHERE fattura_id = ?", (db_id,))
        for xr in xml_righe:
            conn.execute(
                """
                INSERT INTO fe_righe (
                    fattura_id, numero_linea, descrizione,
                    quantita, unita_misura, prezzo_unitario,
                    prezzo_totale, aliquota_iva, categoria_grezza,
                    codice_articolo, fic_item_id, fic_product_id,
                    detraibilita_iva, stock
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    db_id,
                    xr.get("numero_linea") or 0,
                    xr.get("descrizione", ""),
                    xr.get("quantita"),
                    xr.get("unita_misura", ""),
                    xr.get("prezzo_unitario"),
                    xr.get("prezzo_totale"),
                    xr.get("aliquota_iva"),
                    "",
                    xr.get("codice_articolo", ""),
                    None, None,
                    None, 0,
                ),
            )

        # Auto-categorizza
        try:
            from app.routers.fe_categorie_router import auto_categorize_righe
            auto_categorize_righe(conn, db_id, fornitore_piva)
        except Exception as ce:
            print(f"⚠️ auto_categorize dopo refetch XML fail db_id={db_id}: {ce}")

        return {
            "ok": True,
            "db_id": db_id,
            "fic_id": fic_id,
            "righe": len(xml_righe),
            "numero": parsed.get("numero", row["numero_fattura"] or ""),
            "fornitore": row["fornitore_nome"] or parsed.get("fornitore_denominazione", ""),
        }
    except HTTPException as he:
        return {
            "ok": False, "db_id": db_id, "fic_id": fic_id,
            "error": f"FIC API {he.status_code}: {str(he.detail)[:200]}",
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "ok": False, "db_id": db_id, "fic_id": fic_id,
            "error": str(e)[:300],
        }


@router.post("/refetch-righe-xml/{db_id}", summary="Recupera righe da XML SDI per una fattura")
def fic_refetch_righe_xml(
    db_id: int,
    current_user: Any = Depends(get_current_user),
):
    """
    Per una singola fattura (fe_fatture.id), scarica l'XML dalla FIC via
    attachment_url e rigenera le righe in fe_righe parsando il DettaglioLinee.

    Usare dopo il sync normale per recuperare le righe di fatture dove
    FIC restituisce items_list vuoto (is_detailed=false).
    """
    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")
        token = cfg["access_token"]
        cid = cfg["company_id"]

        res = _refetch_righe_xml_single(conn, token, cid, db_id)
        conn.commit()
        return res
    finally:
        conn.close()


@router.post("/bulk-refetch-righe-xml", summary="Recupero massivo righe da XML per fatture FIC senza dettaglio")
def fic_bulk_refetch_righe_xml(
    anno: int = Query(None, description="Filtra per anno (default: tutti)"),
    solo_senza_righe: bool = Query(True, description="Solo fatture con n_righe=0"),
    limit: int = Query(50, ge=1, le=500, description="Max fatture per batch (default 50 per evitare timeout nginx)"),
    max_seconds: int = Query(90, ge=10, le=600, description="Tempo massimo wallclock prima di tornare stato parziale"),
    current_user: Any = Depends(get_current_user),
):
    """
    Esegue il recupero righe da XML su TUTTE le fatture FIC che hanno
    n_righe=0 e sono fatture elettroniche (e_invoice).

    Per ogni fattura chiama l'API FIC per ottenere attachment_url,
    scarica l'XML, parsa DettaglioLinee, popola fe_righe.

    NOTA: per evitare timeout nginx/proxy, il batch e' piccolo (default 50)
    e si ferma automaticamente dopo `max_seconds` secondi tornando lo
    stato parziale. Lanciare piu' volte dalla UI finche' `candidate` = 0.

    Body: nessuno. Query params: anno, solo_senza_righe, limit, max_seconds.
    """
    import time as _time
    t0 = _time.time()

    conn = get_db()
    try:
        cfg = get_config(conn)
        if not cfg:
            raise HTTPException(400, "Fatture in Cloud non collegato")
        token = cfg["access_token"]
        cid = cfg["company_id"]

        # Trova candidate: fatture FIC che:
        #  - hanno fic_id
        #  - hanno n_righe = 0 (solo_senza_righe=True) oppure tutte
        #  - opzionale filtro anno su data_fattura
        where_clauses = [
            "fic_id IS NOT NULL",
            "COALESCE(fonte, '') = 'fic'",
        ]
        params: list = []

        if solo_senza_righe:
            where_clauses.append(
                "(SELECT COUNT(*) FROM fe_righe r WHERE r.fattura_id = fe_fatture.id) = 0"
            )
        if anno:
            where_clauses.append("substr(data_fattura, 1, 4) = ?")
            params.append(str(anno))

        sql = f"""
            SELECT id FROM fe_fatture
            WHERE {' AND '.join(where_clauses)}
            ORDER BY data_fattura DESC, id DESC
            LIMIT ?
        """
        params.append(limit)
        rows = conn.execute(sql, params).fetchall()
        candidate_ids = [r["id"] for r in rows]

        risultati = []
        ok_count = 0
        fail_count = 0
        skipped_count = 0  # non-FE: niente XML, non recuperabili
        righe_recuperate = 0
        stopped_by_timeout = False

        for db_id in candidate_ids:
            # Stop se stiamo per sforare il budget tempo (nginx proxy timeout)
            if _time.time() - t0 > max_seconds:
                stopped_by_timeout = True
                break

            res = _refetch_righe_xml_single(conn, token, cid, db_id)
            risultati.append(res)
            if res.get("ok"):
                ok_count += 1
                righe_recuperate += res.get("righe", 0)
            elif res.get("skipped"):
                skipped_count += 1
            else:
                fail_count += 1
            # Commit intermedio ogni 5 per non perdere progressi se poi c'e' timeout
            processed = ok_count + fail_count + skipped_count
            if processed % 5 == 0:
                conn.commit()

        conn.commit()

        # Quante restano da processare? (ricalcolo dopo il commit)
        # Nota: le non-FE (skipped) restano senza righe per sempre,
        # quindi le escludiamo dal conteggio "rimanenti" utili.
        rimanenti = 0
        try:
            rem_rows = conn.execute(
                f"""SELECT COUNT(*) AS n FROM fe_fatture
                    WHERE {' AND '.join(where_clauses[:-1] if anno else where_clauses)}"""
                + (" AND substr(data_fattura, 1, 4) = ?" if anno else ""),
                ([str(anno)] if anno else []),
            ).fetchone()
            rimanenti_raw = rem_rows["n"] if rem_rows else 0
            # Sottrai le non-FE che sappiamo irrecuperabili
            rimanenti = max(0, rimanenti_raw - skipped_count)
        except Exception:
            pass

        return {
            "ok": True,
            "anno": anno,
            "candidate": len(candidate_ids),
            "processate": len(risultati),
            "ok_count": ok_count,
            "fail_count": fail_count,
            "skipped_non_fe": skipped_count,
            "righe_recuperate": righe_recuperate,
            "stopped_by_timeout": stopped_by_timeout,
            "rimanenti_stima": rimanenti,
            "elapsed_seconds": round(_time.time() - t0, 2),
            "dettaglio": risultati,
        }
    finally:
        conn.close()

