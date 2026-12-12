# @version: v1.3-sconto-merce (2026-12-11) — merce a titolo di sconto fuori dal totale da pagare (mig 269)
# v1.2-zip-support
# -*- coding: utf-8 -*-
"""
Router per importazione fatture elettroniche XML (uso statistico / controllo acquisti).

- Salva i dati nelle tabelle:
    fe_fatture
    fe_righe

- Usa il DB: app/data/foodcost.db
- Supporta upload di file XML singoli, multipli, e archivi ZIP contenenti XML.

LIMITI INFRASTRUTTURA:
  - Upload max: 100 MB  (nginx client_max_body_size)
  - Timeout:    600s     (nginx proxy_read_timeout + frontend AbortController 10 min)
  Se si cambia il limite, aggiornare anche:
    1. nginx config  → client_max_body_size
    2. frontend      → FattureImpostazioni.jsx (UPLOAD_TIMEOUT_MS)
    3. questo file   → docstring
"""

import datetime
import hashlib
import io
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, List

from fastapi import APIRouter, Body, Depends, File, HTTPException, Query, UploadFile, status
from app.services.auth_service import get_current_user

from app.services.permessi import richiede_ruoli

# PERMESSI (2026-09-01, M.G) — Modulo: acquisti
# Prima: `dependencies=[Depends(get_current_user)]` = qualsiasi ruolo
# autenticato, `viewer` compreso. Erano aperte le fatture fornitori e la DELETE che le cancella.
# Ruoli allineati a modules.json (`acquisti`). Verificato che nessuna pagina
# aperta a ruoli operativi (sala, sommelier, cucina) chiami questi endpoint.
# Contesto: docs/audit_permessi_2026-09-01.md
router = APIRouter(
    prefix="/contabilita/fe",
    tags=["contabilita-fe"],
    dependencies=[
        Depends(richiede_ruoli("admin", "contabile", cosa="acquisti")),
    ],
)

# -------------------------------------------------------------------
# DB HELPERS
# -------------------------------------------------------------------

from app.utils.locale_data import locale_data_path
from app.services.fatture_filtri import escludi_nc, segno_nc
from app.services.spalmatura_regole import carica_regole, regola_attiva

# R6.5 — path tenant-aware. Modulo: acquisti (fatture elettroniche import).
FOODCOST_DB_PATH = locale_data_path("foodcost.db")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(FOODCOST_DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def _ensure_tables(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS fe_fatture (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            fornitore_nome    TEXT NOT NULL,
            fornitore_piva    TEXT,
            numero_fattura    TEXT,
            data_fattura      TEXT,
            imponibile_totale REAL,
            iva_totale        REAL,
            totale_fattura    REAL,
            valuta            TEXT DEFAULT 'EUR',
            xml_hash          TEXT UNIQUE,
            xml_filename      TEXT,
            data_import       TEXT,
            -- Anagrafica fornitore (da XML CedentePrestatore)
            fornitore_cf      TEXT,
            fornitore_indirizzo TEXT,
            fornitore_cap     TEXT,
            fornitore_citta   TEXT,
            fornitore_provincia TEXT,
            fornitore_nazione TEXT
        );
        """
    )

    # Migrate: add columns if missing (existing DBs)
    try:
        cur.execute("SELECT fornitore_cf FROM fe_fatture LIMIT 1")
    except sqlite3.OperationalError:
        for col, typ in [
            ("fornitore_cf", "TEXT"),
            ("fornitore_indirizzo", "TEXT"),
            ("fornitore_cap", "TEXT"),
            ("fornitore_citta", "TEXT"),
            ("fornitore_provincia", "TEXT"),
            ("fornitore_nazione", "TEXT"),
        ]:
            try:
                cur.execute(f"ALTER TABLE fe_fatture ADD COLUMN {col} {typ}")
            except sqlite3.OperationalError:
                pass

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS fe_righe (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            fattura_id       INTEGER NOT NULL,
            numero_linea     INTEGER,
            descrizione      TEXT,
            quantita         REAL,
            unita_misura     TEXT,
            prezzo_unitario  REAL,
            prezzo_totale    REAL,
            aliquota_iva     REAL,
            categoria_grezza TEXT,
            note_analisi     TEXT,
            FOREIGN KEY (fattura_id) REFERENCES fe_fatture(id) ON DELETE CASCADE
        );
        """
    )

    # A7-02/A2-03: indice sulla colonna di join più usata (elenco fatture, CE,
    # matching ricette). Idempotente; copre anche le installazioni nuove.
    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_fe_righe_fattura ON fe_righe(fattura_id)"
    )

    conn.commit()


# -------------------------------------------------------------------
# XML HELPERS
# -------------------------------------------------------------------

def _find_text(root: ET.Element, tag: str) -> str | None:
    """
    Cerca il primo nodo con nome `tag` ignorando il namespace FatturaPA.
    """
    el = root.find(f".//{{*}}{tag}")
    if el is not None and el.text is not None:
        return el.text.strip()
    return None


def _find_text_in(parent: ET.Element, tag: str) -> str | None:
    """Cerca un tag dentro un parent specifico (ignora namespace)."""
    if parent is None:
        return None
    el = parent.find(f".//{{*}}{tag}")
    if el is not None and el.text is not None:
        return el.text.strip()
    return None


def _find_node(root: ET.Element, tag: str) -> ET.Element | None:
    """Trova il primo nodo con nome `tag` (ignora namespace)."""
    return root.find(f".//{{*}}{tag}")


def _extract_fornitore(root: ET.Element) -> tuple[str | None, str | None]:
    """Estrae nome e P.IVA dal CedentePrestatore."""
    info = _extract_fornitore_full(root)
    return info["nome"], info["piva"]


def _extract_fornitore_full(root: ET.Element) -> dict:
    """
    Estrae dati completi del fornitore (CedentePrestatore) dalla FatturaPA:
    nome, piva, cf, indirizzo, cap, citta, provincia, nazione.
    """
    result = {
        "nome": None, "piva": None, "cf": None,
        "indirizzo": None, "cap": None, "citta": None,
        "provincia": None, "nazione": None,
    }
    cedente = _find_node(root, "CedentePrestatore")
    if cedente is not None:
        nome = _find_text_in(cedente, "Denominazione")
        if nome is None:
            n = _find_text_in(cedente, "Nome")
            c = _find_text_in(cedente, "Cognome")
            if n and c:
                nome = f"{n} {c}"
            elif c:
                nome = c
        result["nome"] = nome

        piva = _find_text_in(cedente, "IdCodice")
        result["piva"] = piva
        result["cf"] = _find_text_in(cedente, "CodiceFiscale")
        if result["piva"] is None:
            result["piva"] = result["cf"]

        # Sede (indirizzo)
        sede = _find_node(cedente, "Sede")
        if sede is not None:
            result["indirizzo"] = _find_text_in(sede, "Indirizzo")
            result["cap"] = _find_text_in(sede, "CAP")
            result["citta"] = _find_text_in(sede, "Comune")
            result["provincia"] = _find_text_in(sede, "Provincia")
            result["nazione"] = _find_text_in(sede, "Nazione")
    else:
        # Fallback per XML non standard
        result["nome"] = _find_text(root, "Denominazione") or _find_text(root, "Nome")
        result["piva"] = _find_text(root, "IdCodice") or _find_text(root, "CodiceFiscale")

    return result


def _extract_dati_pagamento(root: ET.Element) -> dict:
    """
    Estrae dati di pagamento dal blocco <DatiPagamento> della FatturaPA.
    Ritorna dict con:
      - condizioni_pagamento: TP01 (a rate), TP02 (completo), TP03 (anticipo)
      - modalita_pagamento: MP01..MP23 (contanti, bonifico, carta, ecc.)
      - data_scadenza: YYYY-MM-DD (prima scadenza trovata)
      - importo_pagamento: float (importo del primo dettaglio pagamento)
    """
    result = {
        "condizioni_pagamento": None,
        "modalita_pagamento": None,
        "data_scadenza": None,
        "importo_pagamento": None,
    }
    dati_pag = _find_node(root, "DatiPagamento")
    if dati_pag is None:
        return result

    result["condizioni_pagamento"] = _find_text_in(dati_pag, "CondizioniPagamento")

    # Cerca il primo DettaglioPagamento
    dettaglio = _find_node(dati_pag, "DettaglioPagamento")
    if dettaglio is not None:
        result["modalita_pagamento"] = _find_text_in(dettaglio, "ModalitaPagamento")
        result["data_scadenza"] = _find_text_in(dettaglio, "DataScadenzaPagamento")
        imp = _find_text_in(dettaglio, "ImportoPagamento")
        if imp:
            imp = imp.replace(",", ".")
            try:
                result["importo_pagamento"] = float(imp)
            except ValueError:
                pass

    return result


def _to_float(v: str | None) -> float | None:
    if v is None:
        return None
    v = v.replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


# -------------------------------------------------------------------
# ZIP HELPERS
# -------------------------------------------------------------------

def _extract_xmls_from_zip(zip_content: bytes, zip_filename: str) -> List[tuple[str, bytes]]:
    """
    Estrae tutti i file .xml da un archivio ZIP (anche annidato in sottocartelle).
    Supporta anche ZIP contenenti altri ZIP (un livello).
    Ritorna lista di (filename, content).
    """
    results: List[tuple[str, bytes]] = []
    try:
        with zipfile.ZipFile(io.BytesIO(zip_content)) as zf:
            for entry in zf.namelist():
                lower = entry.lower()
                # salta directory e file nascosti (es. __MACOSX)
                if entry.endswith("/") or "/__MACOSX" in entry or entry.startswith("__MACOSX"):
                    continue
                if lower.endswith(".xml"):
                    xml_data = zf.read(entry)
                    # usa solo il nome file, non il path interno allo zip
                    fname = entry.split("/")[-1] if "/" in entry else entry
                    results.append((fname, xml_data))
                elif lower.endswith(".zip"):
                    # ZIP annidato — un livello di ricorsione
                    inner_zip = zf.read(entry)
                    try:
                        inner_results = _extract_xmls_from_zip(inner_zip, entry)
                        results.extend(inner_results)
                    except Exception:
                        pass  # ZIP corrotto interno, skip
    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File {zip_filename}: archivio ZIP non valido o corrotto",
        )
    return results


def _process_single_xml(
    content: bytes,
    filename: str,
    cur: sqlite3.Cursor,
    conn: sqlite3.Connection,
    importate: List[Dict[str, Any]],
    gia_presenti: List[Dict[str, Any]],
    errori: List[Dict[str, Any]],
) -> None:
    """
    Processa un singolo XML di fattura: dedup, parse, inserisci in DB.
    """
    if not content:
        return

    xml_hash = hashlib.sha256(content).hexdigest()

    # controllo duplicati
    cur.execute(
        "SELECT id, fornitore_nome, numero_fattura, data_fattura "
        "FROM fe_fatture WHERE xml_hash = ?",
        (xml_hash,),
    )
    existing = cur.fetchone()
    if existing:
        # ── Arricchimento: se la fattura esiste ma manca data_scadenza, prova a estrarla ──
        needs_pag = cur.execute(
            "SELECT data_scadenza FROM fe_fatture WHERE id = ?", (existing["id"],)
        ).fetchone()
        if needs_pag and needs_pag["data_scadenza"] is None:
            try:
                root_existing = ET.fromstring(content)
                pag_existing = _extract_dati_pagamento(root_existing)
                if any(v for v in pag_existing.values()):
                    upd = []
                    prm = []
                    if pag_existing["condizioni_pagamento"]:
                        upd.append("condizioni_pagamento = ?"); prm.append(pag_existing["condizioni_pagamento"])
                    if pag_existing["modalita_pagamento"]:
                        upd.append("modalita_pagamento = ?"); prm.append(pag_existing["modalita_pagamento"])
                    if pag_existing["data_scadenza"]:
                        upd.append("data_scadenza = ?"); prm.append(pag_existing["data_scadenza"])
                    if pag_existing["importo_pagamento"] is not None:
                        upd.append("importo_pagamento = ?"); prm.append(pag_existing["importo_pagamento"])
                    if upd:
                        prm.append(existing["id"])
                        cur.execute(f"UPDATE fe_fatture SET {', '.join(upd)} WHERE id = ?", prm)
                        conn.commit()
                        gia_presenti.append(
                            {
                                "filename": filename,
                                "fattura_id": existing["id"],
                                "fornitore": existing["fornitore_nome"],
                                "numero_fattura": existing["numero_fattura"],
                                "data_fattura": existing["data_fattura"],
                                "arricchita_pagamento": True,
                            }
                        )
                        return
            except ET.ParseError:
                pass

        gia_presenti.append(
            {
                "filename": filename,
                "fattura_id": existing["id"],
                "fornitore": existing["fornitore_nome"],
                "numero_fattura": existing["numero_fattura"],
                "data_fattura": existing["data_fattura"],
            }
        )
        return

    # parsing XML
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        errori.append({"filename": filename, "errore": "XML non valido"})
        return

    # HEADER: tipo documento, fornitore, numero, data
    tipo_documento = _find_text(root, "TipoDocumento")  # TD01, TD04, TD16-TD19, ...

    # Autofatture: TD16-TD21, TD27 — il CedentePrestatore e' noi stessi
    AUTOFATTURA_TYPES = {"TD16", "TD17", "TD18", "TD19", "TD20", "TD21", "TD27"}
    is_autofattura = 1 if tipo_documento in AUTOFATTURA_TYPES else 0

    # Fornitore: estrai specificamente da CedentePrestatore (con anagrafica completa)
    forn_info = _extract_fornitore_full(root)
    fornitore_nome = forn_info["nome"]
    fornitore_piva = forn_info["piva"]

    numero_fattura = _find_text(root, "Numero")
    data_fattura_str = _find_text(root, "Data")

    imponibile_str = _find_text(root, "ImponibileImporto")
    iva_str = _find_text(root, "Imposta")
    totale_str = _find_text(root, "ImportoTotaleDocumento")

    imponibile_totale = _to_float(imponibile_str)
    iva_totale = _to_float(iva_str)

    # PAGAMENTO: estrai DatiPagamento (condizioni, modalità, scadenza, importo)
    pag_info = _extract_dati_pagamento(root)
    totale_fattura = _to_float(totale_str)

    # Sconto merce (2026-12-11, mig 269): le righe SC + N1 stanno nel totale del
    # documento ma non vanno pagate. totale_fattura va in archivio al netto;
    # totale_documento resta quello dell'XML e serve ai confronti con FIC.
    totale_documento = totale_fattura
    sconto_merce = 0.0
    try:
        from app.utils.fatturapa_parser import parse_fatturapa, sconto_merce_applicabile
        sconto_merce = sconto_merce_applicabile(parse_fatturapa(content))
    except Exception:
        sconto_merce = 0.0
    if sconto_merce and totale_fattura is not None and sconto_merce < totale_fattura:
        totale_fattura = round(totale_fattura - sconto_merce, 2)
    else:
        sconto_merce = 0.0

    now = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")

    # ── Deduplica cross-fonte: se la fattura esiste già da FIC, aggiorna con hash XML ──
    # Strategia:
    #   1. Match esatto: piva + numero + data (fatture FIC con numero compilato)
    #   2. Fallback: piva + data + totale (fatture FIC con numero vuoto)
    fic_existing = None
    if fornitore_piva and data_fattura_str:
        if numero_fattura:
            cur.execute(
                """
                SELECT id FROM fe_fatture
                WHERE fornitore_piva = ?
                  AND numero_fattura = ?
                  AND data_fattura = ?
                  AND COALESCE(fonte, 'xml') = 'fic'
                """,
                (fornitore_piva, numero_fattura, data_fattura_str),
            )
            fic_existing = cur.fetchone()

        # Fallback 1: match per piva + data + totale (FIC spesso non ha numero_fattura)
        if not fic_existing and totale_fattura is not None:
            cur.execute(
                """
                SELECT id FROM fe_fatture
                WHERE fornitore_piva = ?
                  AND data_fattura = ?
                  AND ABS(totale_fattura + COALESCE(sconto_merce, 0) - ?) < 0.02
                  AND COALESCE(fonte, 'xml') = 'fic'
                """,
                (fornitore_piva, data_fattura_str, totale_documento),
            )
            fic_existing = cur.fetchone()

        # Fallback 2: match per piva + data sola se c'è esattamente 1 FIC senza numero
        # (gestisce fatture con sconto/storno dove il totale XML ≠ totale FIC)
        if not fic_existing:
            cur.execute(
                """
                SELECT id FROM fe_fatture
                WHERE fornitore_piva = ?
                  AND data_fattura = ?
                  AND (numero_fattura IS NULL OR numero_fattura = '')
                  AND COALESCE(fonte, 'xml') = 'fic'
                """,
                (fornitore_piva, data_fattura_str),
            )
            candidates = cur.fetchall()
            if len(candidates) == 1:
                fic_existing = candidates[0]
        if fic_existing:
            fic_id = fic_existing["id"]
            # La fattura è già presente da FIC — arricchisci con dati XML
            # Aggiorna campi XML + importi (XML ha i valori precisi dal SdI)
            update_fields = [
                "xml_hash = ?", "xml_filename = ?",
                "tipo_documento = ?", "is_autofattura = ?",
            ]
            update_params = [xml_hash, filename, tipo_documento, is_autofattura]

            # Numero fattura: aggiorna se FIC non ce l'ha
            if numero_fattura:
                update_fields.append("numero_fattura = CASE WHEN numero_fattura IS NULL OR numero_fattura = '' THEN ? ELSE numero_fattura END")
                update_params.append(numero_fattura)

            if imponibile_totale is not None:
                update_fields.append("imponibile_totale = ?")
                update_params.append(imponibile_totale)
            if iva_totale is not None:
                update_fields.append("iva_totale = ?")
                update_params.append(iva_totale)
            if totale_fattura is not None:
                update_fields.append("totale_fattura = ?")
                update_params.append(totale_fattura)
                update_fields.append("sconto_merce = ?")
                update_params.append(sconto_merce)

            # Anagrafica fornitore da XML
            if forn_info["cf"]:
                update_fields.append("fornitore_cf = ?")
                update_params.append(forn_info["cf"])
            if forn_info["indirizzo"]:
                update_fields.append("fornitore_indirizzo = ?")
                update_params.append(forn_info["indirizzo"])
            if forn_info["cap"]:
                update_fields.append("fornitore_cap = ?")
                update_params.append(forn_info["cap"])
            if forn_info["citta"]:
                update_fields.append("fornitore_citta = ?")
                update_params.append(forn_info["citta"])
            if forn_info["provincia"]:
                update_fields.append("fornitore_provincia = ?")
                update_params.append(forn_info["provincia"])
            if forn_info["nazione"]:
                update_fields.append("fornitore_nazione = ?")
                update_params.append(forn_info["nazione"])

            # Dati pagamento da XML
            if pag_info["condizioni_pagamento"]:
                update_fields.append("condizioni_pagamento = ?")
                update_params.append(pag_info["condizioni_pagamento"])
            if pag_info["modalita_pagamento"]:
                update_fields.append("modalita_pagamento = ?")
                update_params.append(pag_info["modalita_pagamento"])
            if pag_info["data_scadenza"]:
                update_fields.append("data_scadenza = ?")
                update_params.append(pag_info["data_scadenza"])
            if pag_info["importo_pagamento"] is not None:
                update_fields.append("importo_pagamento = ?")
                update_params.append(pag_info["importo_pagamento"])

            update_params.append(fic_id)
            cur.execute(
                f"UPDATE fe_fatture SET {', '.join(update_fields)} WHERE id = ?",
                update_params,
            )

            # Arricchisci con righe XML se la fattura FIC non ne ha
            existing_righe = cur.execute(
                "SELECT COUNT(*) AS cnt FROM fe_righe WHERE fattura_id = ?", (fic_id,)
            ).fetchone()["cnt"]

            if existing_righe == 0:
                dettaglio_linee_fic = root.findall(".//{*}DettaglioLinee")
                righe_aggiunte = 0
                for line in dettaglio_linee_fic:
                    numero_linea_str = _find_text(line, "NumeroLinea")
                    descrizione = _find_text(line, "Descrizione")
                    quantita_str = _find_text(line, "Quantita")
                    prezzo_unitario_str = _find_text(line, "PrezzoUnitario")
                    prezzo_totale_str = _find_text(line, "PrezzoTotale")
                    um = _find_text(line, "UnitaMisura")
                    aliquota_str = _find_text(line, "AliquotaIVA")
                    numero_linea = int(numero_linea_str) if numero_linea_str else None

                    cur.execute(
                        """INSERT INTO fe_righe (
                            fattura_id, numero_linea, descrizione,
                            quantita, unita_misura,
                            prezzo_unitario, prezzo_totale, aliquota_iva,
                            categoria_grezza, note_analisi
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (fic_id, numero_linea, descrizione,
                         _to_float(quantita_str), um,
                         _to_float(prezzo_unitario_str), _to_float(prezzo_totale_str),
                         _to_float(aliquota_str), None, None),
                    )
                    righe_aggiunte += 1

                # Auto-categorizza righe arricchite
                if righe_aggiunte > 0:
                    from app.routers.fe_categorie_router import auto_categorize_righe
                    auto_categorize_righe(conn, fic_id, fornitore_piva)

                nota = f"arricchita con {righe_aggiunte} righe da XML" if righe_aggiunte > 0 else "già presente da Fatture in Cloud"
            else:
                nota = "già presente da Fatture in Cloud (righe già presenti)"

            gia_presenti.append(
                {
                    "filename": filename,
                    "fattura_id": fic_id,
                    "fornitore": fornitore_nome,
                    "numero_fattura": numero_fattura,
                    "data_fattura": data_fattura_str,
                    "nota": nota,
                }
            )
            return

    cur.execute(
        """
        INSERT INTO fe_fatture (
            fornitore_nome, fornitore_piva,
            numero_fattura, data_fattura,
            imponibile_totale, iva_totale, totale_fattura,
            valuta, xml_hash, xml_filename, data_import,
            tipo_documento, is_autofattura, fonte,
            fornitore_cf, fornitore_indirizzo, fornitore_cap,
            fornitore_citta, fornitore_provincia, fornitore_nazione,
            condizioni_pagamento, modalita_pagamento,
            data_scadenza, importo_pagamento, sconto_merce
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'xml', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            fornitore_nome or "Sconosciuto",
            fornitore_piva,
            numero_fattura,
            data_fattura_str,
            imponibile_totale,
            iva_totale,
            totale_fattura,
            "EUR",
            xml_hash,
            filename,
            now,
            tipo_documento,
            is_autofattura,
            forn_info["cf"],
            forn_info["indirizzo"],
            forn_info["cap"],
            forn_info["citta"],
            forn_info["provincia"],
            forn_info["nazione"],
            pag_info["condizioni_pagamento"],
            pag_info["modalita_pagamento"],
            pag_info["data_scadenza"],
            pag_info["importo_pagamento"],
            sconto_merce,
        ),
    )
    fattura_id = cur.lastrowid

    # Righe fattura
    dettaglio_linee = root.findall(".//{*}DettaglioLinee")

    for line in dettaglio_linee:
        numero_linea_str = _find_text(line, "NumeroLinea")
        descrizione = _find_text(line, "Descrizione")
        quantita_str = _find_text(line, "Quantita")
        prezzo_unitario_str = _find_text(line, "PrezzoUnitario")
        prezzo_totale_str = _find_text(line, "PrezzoTotale")
        um = _find_text(line, "UnitaMisura")
        aliquota_str = _find_text(line, "AliquotaIVA")

        numero_linea = int(numero_linea_str) if numero_linea_str else None

        cur.execute(
            """
            INSERT INTO fe_righe (
                fattura_id, numero_linea, descrizione,
                quantita, unita_misura,
                prezzo_unitario, prezzo_totale, aliquota_iva,
                categoria_grezza, note_analisi
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                fattura_id,
                numero_linea,
                descrizione,
                _to_float(quantita_str),
                um,
                _to_float(prezzo_unitario_str),
                _to_float(prezzo_totale_str),
                _to_float(aliquota_str),
                None,
                None,
            ),
        )

    # Auto-categorizza righe in base a mapping prodotto + default fornitore
    from app.routers.fe_categorie_router import auto_categorize_righe
    auto_categorize_righe(conn, fattura_id, fornitore_piva)

    conn.commit()

    importate.append(
        {
            "filename": filename,
            "fattura_id": fattura_id,
            "fornitore": fornitore_nome or "Sconosciuto",
            "numero_fattura": numero_fattura,
            "data_fattura": data_fattura_str,
            "totale_fattura": totale_fattura,
        }
    )


# -------------------------------------------------------------------
# ENDPOINTS PRINCIPALI
# -------------------------------------------------------------------

@router.post(
    "/import",
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
    summary="Importa file XML e/o ZIP di fatture elettroniche",
)
async def import_fatture_xml(
    files: List[UploadFile] = File(...),
):
    """
    Importa fatture elettroniche nel DB foodcost.db.
    Accetta:
    - File XML singoli o multipli (FatturaPA)
    - Archivi ZIP contenenti file XML (anche in sottocartelle)
    - Mix di XML e ZIP nella stessa richiesta
    Evita duplicati usando un hash SHA256 del contenuto XML.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    importate: List[Dict[str, Any]] = []
    gia_presenti: List[Dict[str, Any]] = []
    errori: List[Dict[str, Any]] = []

    for file in files:
        content = await file.read()
        if not content:
            continue

        fname = file.filename or "unknown"
        lower = fname.lower()

        if lower.endswith(".zip"):
            # estrai tutti gli XML dallo ZIP
            xml_entries = _extract_xmls_from_zip(content, fname)
            for xml_name, xml_content in xml_entries:
                _process_single_xml(
                    xml_content, xml_name, cur, conn,
                    importate, gia_presenti, errori,
                )
        elif lower.endswith(".xml"):
            _process_single_xml(
                content, fname, cur, conn,
                importate, gia_presenti, errori,
            )
        else:
            errori.append({"filename": fname, "errore": "Formato non supportato (solo XML e ZIP)"})

    conn.close()

    arricchite_pag = [g for g in gia_presenti if g.get("arricchita_pagamento")]

    result: Dict[str, Any] = {
        "importate": importate,
        "gia_presenti": gia_presenti,
    }
    if arricchite_pag:
        result["arricchite_pagamento"] = len(arricchite_pag)
    if errori:
        result["errori"] = errori

    return result


@router.post(
    "/fatture/merge-duplicati",
    summary="Unisce fatture duplicate FIC+XML: sposta righe da XML a FIC e cancella copia XML",
)
def merge_duplicati():
    """
    Trova fatture duplicate (stessa piva + data + totale, una FIC e una XML),
    sposta righe e metadati XML nella fattura FIC, poi cancella la copia XML.
    Approccio incrementale: scorre le fatture FIC e cerca match XML uno a uno.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    # Step 1: prendi tutte le fatture FIC
    cur.execute("""
        SELECT id, fornitore_nome, fornitore_piva, data_fattura, totale_fattura, numero_fattura, xml_hash,
               COALESCE(sconto_merce, 0) AS sconto_merce
        FROM fe_fatture
        WHERE COALESCE(fonte, 'xml') = 'fic'
    """)
    fic_rows = cur.fetchall()

    merged = []
    for fic in fic_rows:
        fic_id = fic["id"]
        piva = fic["fornitore_piva"]
        data = fic["data_fattura"]
        totale = fic["totale_fattura"]

        if not piva or not data or totale is None:
            continue

        # Se la FIC ha già xml_hash, è già stata unita
        if fic["xml_hash"]:
            continue

        # Step 2: cerca match XML per questa fattura FIC
        cur.execute("""
            SELECT id, xml_hash, xml_filename, numero_fattura,
                   tipo_documento, is_autofattura,
                   fornitore_cf, fornitore_indirizzo, fornitore_cap,
                   fornitore_citta, fornitore_provincia, fornitore_nazione
            FROM fe_fatture
            WHERE fornitore_piva = ?
              AND data_fattura = ?
              AND ABS(totale_fattura + COALESCE(sconto_merce, 0) - ?) < 0.02
              AND COALESCE(fonte, 'xml') = 'xml'
              AND xml_hash IS NOT NULL
              AND id != ?
            LIMIT 1
        """, (piva, data, round(totale + (fic["sconto_merce"] or 0), 2), fic_id))
        xml_row = cur.fetchone()

        if not xml_row:
            continue

        xml_id = xml_row["id"]

        # Salva valori XML prima di cancellare
        xml_hash = xml_row["xml_hash"]
        xml_filename = xml_row["xml_filename"]
        xml_numero = xml_row["numero_fattura"]
        xml_tipo = xml_row["tipo_documento"]
        xml_auto = xml_row["is_autofattura"]

        # Step 3: sposta righe da XML a FIC (se FIC non ne ha)
        fic_righe_cnt = cur.execute(
            "SELECT COUNT(*) AS cnt FROM fe_righe WHERE fattura_id = ?", (fic_id,)
        ).fetchone()["cnt"]
        xml_righe_cnt = cur.execute(
            "SELECT COUNT(*) AS cnt FROM fe_righe WHERE fattura_id = ?", (xml_id,)
        ).fetchone()["cnt"]

        if fic_righe_cnt == 0 and xml_righe_cnt > 0:
            cur.execute(
                "UPDATE fe_righe SET fattura_id = ? WHERE fattura_id = ?",
                (fic_id, xml_id),
            )
            righe_spostate = xml_righe_cnt
        else:
            righe_spostate = 0

        # Step 4: PRIMA cancella copia XML (libera vincolo UNIQUE su xml_hash)
        cur.execute("DELETE FROM fe_righe WHERE fattura_id = ?", (xml_id,))
        cur.execute("DELETE FROM fe_fatture WHERE id = ?", (xml_id,))

        # Step 5: POI aggiorna FIC con metadati XML (ora xml_hash è libero)
        cur.execute("""
            UPDATE fe_fatture SET
                xml_hash = ?, xml_filename = ?,
                numero_fattura = CASE WHEN numero_fattura IS NULL OR numero_fattura = '' THEN ? ELSE numero_fattura END,
                tipo_documento = COALESCE(?, tipo_documento),
                is_autofattura = COALESCE(?, is_autofattura)
            WHERE id = ?
        """, (xml_hash, xml_filename, xml_numero, xml_tipo, xml_auto, fic_id))

        merged.append({
            "fic_id": fic_id,
            "xml_id_rimosso": xml_id,
            "fornitore": fic["fornitore_nome"],
            "data": fic["data_fattura"],
            "totale": fic["totale_fattura"],
            "righe_spostate": righe_spostate,
        })

    conn.commit()
    conn.close()

    return {"merged": len(merged), "dettagli": merged}


@router.delete(
    "/fatture",
    summary="Svuota tutte le fatture importate (reset completo)",
)
def reset_fatture():
    """
    Elimina tutte le fatture e righe dal DB.
    Utile per reimportare da zero.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()
    cur.execute("DELETE FROM fe_righe")
    cur.execute("DELETE FROM fe_fatture")
    conn.commit()
    conn.close()
    return {"status": "ok", "message": "Tutte le fatture sono state eliminate."}


@router.get(
    "/fatture",
    summary="Elenco fatture elettroniche importate con filtri",
)
def list_fatture(
    search: str | None = Query(None, description="Cerca per fornitore, numero, P.IVA"),
    year: int | None = Query(None),
    month: str | None = Query(None),
    fornitore: str | None = Query(None, description="Nome fornitore esatto"),
    fornitore_piva: str | None = Query(None, description="P.IVA fornitore esatta"),
    importo_min: float | None = Query(None),
    importo_max: float | None = Query(None),
    categoria: str | None = Query(None),
    limit: int = Query(500, ge=1, le=50000),
    offset: int = Query(0, ge=0),
):
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    where_parts = ["1=1"]
    params: list = []

    if search:
        where_parts.append(
            "(UPPER(f.fornitore_nome) LIKE ? OR f.fornitore_piva LIKE ? OR f.numero_fattura LIKE ?)"
        )
        q = f"%{search.upper()}%"
        params.extend([q, f"%{search}%", f"%{search}%"])

    if year is not None:
        where_parts.append("substr(f.data_fattura, 1, 4) = ?")
        params.append(str(year))

    if month is not None:
        where_parts.append("substr(f.data_fattura, 6, 2) = ?")
        params.append(month.zfill(2))

    if fornitore:
        where_parts.append("f.fornitore_nome = ?")
        params.append(fornitore)

    if fornitore_piva:
        where_parts.append(
            "(f.fornitore_piva = ? OR (f.fornitore_piva IS NULL AND f.fornitore_nome = ?))"
        )
        params.extend([fornitore_piva, fornitore_piva])

    if importo_min is not None:
        where_parts.append("COALESCE(f.totale_fattura, 0) >= ?")
        params.append(importo_min)

    if importo_max is not None:
        where_parts.append("COALESCE(f.totale_fattura, 0) <= ?")
        params.append(importo_max)

    need_cat_join = categoria is not None
    cat_join = ""
    if need_cat_join:
        cat_join = f"""
            {_CAT_JOIN}
            LEFT JOIN fe_categorie c ON fc.categoria_id = c.id
        """
        if categoria == "(Non categorizzato)":
            where_parts.append("fc.categoria_id IS NULL")
        else:
            where_parts.append("c.nome = ?")
            params.append(categoria)

    where_sql = " AND ".join(where_parts)

    # Count totale
    cur.execute(f"""
        SELECT COUNT(*) AS cnt,
               -- note di credito in elenco ma non nel totale (A.1 fase 1)
               ROUND(SUM(CASE WHEN {escludi_nc("f")} THEN COALESCE(f.totale_fattura, 0) ELSE 0 END), 2) AS tot
        FROM fe_fatture f {cat_join}
        WHERE {where_sql}
    """, params)
    summary = dict(cur.fetchone())

    # Join esclusione fornitori per flag escluso_acquisti
    excl_join = """
        LEFT JOIN fe_fornitore_categoria fc_excl
          ON (f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' AND f.fornitore_piva = fc_excl.fornitore_piva)
          OR (COALESCE(f.fornitore_piva, '') = '' AND f.fornitore_nome = fc_excl.fornitore_nome AND fc_excl.fornitore_piva IS NULL)
    """
    # Post G.5: leggiamo da fe_fatture_with_stato (VIEW) che ricostruisce
    # pagato + stato_pagamento via JOIN cg_uscite. Source of truth è cg_uscite.stato.
    cur.execute(f"""
        SELECT
            f.id, f.fornitore_nome, f.fornitore_piva,
            f.numero_fattura, f.data_fattura,
            f.imponibile_totale, f.iva_totale, f.totale_fattura,
            f.valuta, f.xml_filename, f.data_import,
            COALESCE(f.fonte, 'xml') AS fonte,
            COALESCE(f.pagato, 0) AS pagato,
            COALESCE(f.stato_pagamento, 'da_pagare') AS stato_pagamento,
            f.cg_uscite_stato,
            f.data_scadenza, f.modalita_pagamento, f.importo_pagamento,
            (SELECT COUNT(*) FROM fe_righe r WHERE r.fattura_id = f.id) AS n_righe,
            COALESCE(f.is_autofattura, 0) AS is_autofattura,
            COALESCE(f.tipo_documento, 'TD01') AS tipo_documento,
            f.rateizzata_in_spesa_fissa_id,
            COALESCE(fc_excl.escluso_acquisti, 0) AS escluso_acquisti
        FROM fe_fatture_with_stato f {cat_join} {excl_join}
        WHERE {where_sql}
        ORDER BY COALESCE(f.data_fattura, '') DESC, f.id DESC
        LIMIT ? OFFSET ?
    """, params + [limit, offset])
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    return {"fatture": rows, "total": summary["cnt"] or 0, "totale_importo": summary["tot"] or 0}


@router.post(
    "/fatture/segna-pagate",
    summary="Segna una o più fatture come pagate (manuale, senza riconciliazione banca)",
)
def segna_fatture_pagate(
    payload: Dict[str, Any] = Body(...),
    current_user: Any = Depends(get_current_user),
):
    """
    Body: {
        fattura_ids: [1, 2, 3],
        metodo_pagamento: "CONTO_CORRENTE" | "CARTA" | "CONTANTI",
        data_pagamento?: "2026-03-15",
        note?: "..."
    }
    Post G.5: scrive solo su cg_uscite.stato='PAGATO_MANUALE'.
    fe_fatture.pagato e .stato_pagamento sono stati rimossi (mig 112);
    la VIEW fe_fatture_with_stato li ricostruisce per le query di lettura.
    """
    from app.services.fatture_stato_service import set_stato, _ensure_cg_uscita

    conn = _get_conn()
    _ensure_tables(conn)

    ids = payload.get("fattura_ids", [])
    if not ids:
        conn.close()
        return {"ok": False, "error": "Nessuna fattura selezionata"}

    metodo = payload.get("metodo_pagamento", "CONTO_CORRENTE")
    if metodo not in ("CONTO_CORRENTE", "CARTA", "CONTANTI"):
        metodo = "CONTO_CORRENTE"

    data_pag = payload.get("data_pagamento") or datetime.datetime.now().strftime("%Y-%m-%d")
    note = payload.get("note", "")
    oggi = datetime.datetime.now().strftime("%Y-%m-%d")

    aggiornate = 0
    skip_pagata = 0  # già PAGATO via banca

    for fid in ids:
        # Garantisce cg_uscite (per fatture orfane non ancora proiettate)
        uid = _ensure_cg_uscita(conn, fid)
        if uid is None:
            continue

        existing = conn.execute(
            "SELECT id, stato FROM cg_uscite WHERE id = ?", (uid,)
        ).fetchone()
        if existing and existing["stato"] == "PAGATO":
            # PAGATO = riconciliata banca, non sovrascrivere
            skip_pagata += 1
            continue

        # Set stato + dettagli pagamento manuale
        # (set_stato cambia solo il flag stato; metodo/data/importo li aggiorniamo qui)
        result = set_stato(conn, fid, "pagato_manuale")
        if not result.get("ok"):
            continue
        conn.execute("""
            UPDATE cg_uscite
            SET data_pagamento = ?,
                importo_pagato = totale,
                metodo_pagamento = ?,
                in_pagamento_at = NULL,
                pagamento_batch_id = NULL,
                note = CASE WHEN ? != '' THEN COALESCE(note, '') || ' ' || ? ELSE note END,
                updated_at = ?
            WHERE id = ?
        """, (data_pag, metodo, note, note, oggi, uid))
        aggiornate += 1

    conn.commit()
    conn.close()

    return {
        "ok": True,
        "aggiornate": aggiornate,
        "skip_pagata_banca": skip_pagata,
        "fatture": len(ids),
        "metodo": metodo,
    }


@router.put(
    "/fatture/{fattura_id}/stato-pagamento",
    summary="Cambia stato pagamento (Modulo M, 2026-04-27)",
)
def update_stato_pagamento(
    fattura_id: int,
    payload: Dict[str, Any] = Body(...),
    current_user: Any = Depends(get_current_user),
):
    """
    Cambia lo stato_pagamento di una fattura.

    Body: { "stato": "da_pagare" | "da_verificare" | "pagato_manuale" }

    NOTA: lo stato 'pagato' (definitivo) NON è settabile via questo endpoint —
    si attiva automaticamente all'INSERT di banca_fatture_link e si rimuove
    automaticamente al DELETE. Per uscire da 'pagato' bisogna prima cancellare
    la riconciliazione bancaria.

    Coerenza: la funzione sincronizza anche `cg_uscite.stato` per coerenza
    cross-tabella (es. PAGATO_MANUALE / PROGRAMMATO / SCADUTO).
    """
    from app.services.fatture_stato_service import set_stato
    import logging
    logger = logging.getLogger("fe_import")
    nuovo_stato = (payload or {}).get("stato")
    user_label = (current_user or {}).get("username") or (current_user or {}).get("email") or "?"
    logger.info(f"[stato-pagamento] user={user_label} fattura={fattura_id} → {nuovo_stato}")

    if not nuovo_stato:
        raise HTTPException(status_code=400, detail="Body manca campo 'stato'")

    conn = _get_conn()
    try:
        # Post G.5: set_stato scrive direttamente su cg_uscite
        # (nessuna sync extra necessaria: la VIEW si aggiorna sola)
        result = set_stato(conn, fattura_id, nuovo_stato)
        if not result.get("ok"):
            return result  # shape {ok: false, error: "..."}

        # Per pagato_manuale settiamo anche data_pagamento e metodo
        # (campi extra che set_stato non gestisce)
        if nuovo_stato == "pagato_manuale":
            oggi = datetime.datetime.now().strftime("%Y-%m-%d")
            conn.execute("""
                UPDATE cg_uscite
                SET data_pagamento = COALESCE(data_pagamento, ?),
                    importo_pagato = totale,
                    metodo_pagamento = COALESCE(metodo_pagamento, 'CONTO_CORRENTE'),
                    updated_at = ?
                WHERE fattura_id = ?
            """, (oggi, oggi, fattura_id))
        elif nuovo_stato in ("da_pagare", "da_verificare"):
            # Reset campi pagamento (utente ha annullato)
            conn.execute("""
                UPDATE cg_uscite
                SET data_pagamento = NULL,
                    importo_pagato = 0,
                    metodo_pagamento = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE fattura_id = ?
            """, (fattura_id,))

        conn.commit()
        logger.info(f"[stato-pagamento] OK fattura={fattura_id} {result.get('vecchio_stato')} → {nuovo_stato}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[stato-pagamento] FAIL fattura={fattura_id}: {type(e).__name__}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Errore stato-pagamento: {type(e).__name__}: {e}")
    finally:
        conn.close()


@router.post(
    "/fatture/segna-non-pagate",
    summary="Riporta fatture a non pagate",
)
def segna_fatture_non_pagate(
    payload: Dict[str, Any] = Body(...),
    current_user: Any = Depends(get_current_user),
):
    """
    Body: { fattura_ids: [1, 2, 3] }

    Iter 2026-04-27: try/except esterno + logging dettagliato per evitare
    eccezioni silenziose che chiudono la connessione (causa "errore di rete"
    lato client invece di un HTTP 5xx esplicito).
    """
    import logging
    logger = logging.getLogger("fe_import")
    user_label = (current_user or {}).get("username") or (current_user or {}).get("email") or "?"
    ids = payload.get("fattura_ids", [])
    logger.info(f"[segna-non-pagate] START user={user_label} ids={ids}")

    try:
        from app.services.fatture_stato_service import set_stato

        conn = _get_conn()
        _ensure_tables(conn)

        if not ids:
            conn.close()
            return {"ok": False, "error": "Nessuna fattura selezionata"}

        oggi = datetime.datetime.now().strftime("%Y-%m-%d")

        n_aggiornate = 0
        skip_pagata_banca = 0
        for fid in ids:
            # Verifica se è PAGATO via banca (no toccare)
            existing = conn.execute(
                "SELECT id, stato, data_scadenza FROM cg_uscite WHERE fattura_id = ?", (fid,)
            ).fetchone()
            if existing and existing["stato"] == "PAGATO":
                skip_pagata_banca += 1
                continue

            # Riporta a PROGRAMMATO (set_stato lo mappa correttamente)
            # Se la scadenza è passata, post-update aggiorniamo a SCADUTO
            result = set_stato(conn, fid, "da_pagare")
            if not result.get("ok"):
                continue

            # Reset campi pagamento + check scadenza per derivare SCADUTO
            cg_id = existing["id"] if existing else None
            scad = existing["data_scadenza"] if existing else None
            cg_stato_finale = "SCADUTO" if scad and scad < oggi else "PROGRAMMATO"
            conn.execute("""
                UPDATE cg_uscite
                SET stato = ?, data_pagamento = NULL, importo_pagato = 0,
                    metodo_pagamento = NULL, updated_at = ?
                WHERE fattura_id = ?
            """, (cg_stato_finale, oggi, fid))
            n_aggiornate += 1

        conn.commit()
        conn.close()

        logger.info(f"[segna-non-pagate] OK aggiornate={n_aggiornate} skip_banca={skip_pagata_banca}")
        return {
            "ok": True,
            "fatture": len(ids),
            "aggiornate": n_aggiornate,
            "skip_pagata_banca": skip_pagata_banca,
        }
    except Exception as e:
        logger.error(f"[segna-non-pagate] FAIL ids={ids}: {type(e).__name__}: {e}", exc_info=True)
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Errore segna-non-pagate: {type(e).__name__}: {e}")


@router.get(
    "/fatture/{fattura_id}",
    response_model=Dict[str, Any],
    summary="Dettaglio di una fattura con righe",
)
def get_fattura_detail(fattura_id: int):
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
            f.id, f.fornitore_nome, f.fornitore_piva,
            f.numero_fattura, f.data_fattura,
            f.imponibile_totale, f.iva_totale, f.totale_fattura,
            f.valuta, f.xml_filename, f.data_import,
            COALESCE(f.fonte, 'xml') AS fonte,
            COALESCE(f.pagato, 0) AS pagato,
            COALESCE(f.stato_pagamento, 'da_pagare') AS stato_pagamento,
            f.cg_uscite_stato,
            COALESCE(f.tipo_documento, 'TD01') AS tipo_documento,
            -- v2.0 campi pianificazione finanziaria (mig 056)
            f.data_scadenza               AS data_scadenza_xml,
            f.modalita_pagamento          AS modalita_pagamento_xml,
            f.condizioni_pagamento,
            f.data_prevista_pagamento,
            f.data_effettiva_pagamento,
            f.iban_beneficiario,
            f.modalita_pagamento_override,
            f.rateizzata_in_spesa_fissa_id,
            -- fallback da anagrafica fornitore / spesa fissa target
            s.iban                        AS iban_fornitore,
            s.modalita_pagamento_default  AS mp_fornitore,
            sf.titolo                     AS rateizzata_sf_titolo,
            sf.iban                       AS rateizzata_sf_iban
        FROM fe_fatture_with_stato f
        LEFT JOIN suppliers       s  ON f.fornitore_piva = s.partita_iva
        LEFT JOIN cg_spese_fisse  sf ON f.rateizzata_in_spesa_fissa_id = sf.id
        WHERE f.id = ?
        """,
        (fattura_id,),
    )
    fattura = cur.fetchone()
    if not fattura:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Fattura non trovata"
        )

    # G.3.1b: leggo competenza_anno_mese separatamente per non rompere la view
    # `fe_fatture_with_stato` (potrebbe non esporre il campo nuovo).
    # C1 / G.3.2: leggo anche spalmatura_mesi + spalmatura_data_inizio (mig 135).
    try:
        _comp = cur.execute(
            "SELECT competenza_anno_mese, spalmatura_mesi, spalmatura_data_inizio "
            "FROM fe_fatture WHERE id = ?",
            (fattura_id,),
        ).fetchone()
        competenza_override = _comp["competenza_anno_mese"] if _comp else None
        spalmatura_mesi = _comp["spalmatura_mesi"] if _comp else None
        spalmatura_data_inizio = _comp["spalmatura_data_inizio"] if _comp else None
    except sqlite3.OperationalError:
        # Colonna non esiste ancora (DB legacy pre-mig 133/135)
        competenza_override = None
        spalmatura_mesi = None
        spalmatura_data_inizio = None

    # Sconto merce (mig 269): letto a parte, come sopra, per non dipendere dalla view.
    try:
        _sm = cur.execute(
            "SELECT sconto_merce FROM fe_fatture WHERE id = ?", (fattura_id,)
        ).fetchone()
        sconto_merce = float(_sm["sconto_merce"] or 0) if _sm else 0.0
    except sqlite3.OperationalError:
        sconto_merce = 0.0

    # C.2 (2026-05-18): JOIN con categorie/sottocategorie per editor inline
    # nel tab CE. Espone categoria_id, sottocategoria_id, *_nome, categoria_auto
    # (per distinguere assegnata da utente vs ereditata da fornitore).
    cur.execute(
        """
        SELECT
            r.id, r.fattura_id,
            r.numero_linea, r.descrizione,
            r.quantita, r.unita_misura,
            r.prezzo_unitario, r.prezzo_totale,
            r.aliquota_iva, r.categoria_grezza, r.note_analisi,
            COALESCE(r.codice_articolo, '') AS codice_articolo,
            r.categoria_id,
            r.sottocategoria_id,
            COALESCE(r.categoria_auto, 0) AS categoria_auto,
            c.nome  AS categoria_nome,
            s.nome  AS sottocategoria_nome
        FROM fe_righe r
        LEFT JOIN fe_categorie     c ON r.categoria_id     = c.id
        LEFT JOIN fe_sottocategorie s ON r.sottocategoria_id = s.id
        WHERE r.fattura_id = ?
        ORDER BY r.numero_linea ASC, r.id ASC
        """,
        (fattura_id,),
    )
    righe = cur.fetchall()

    # v2.0: arricchisci con dati dell'uscita collegata in cg_uscite
    # (stato workflow, eventuale batch di pagamento, metodo pagamento manuale)
    cur.execute(
        """
        SELECT
            u.id                  AS uscita_id,
            u.stato               AS uscita_stato,
            u.importo_pagato,
            u.data_pagamento,
            u.metodo_pagamento,
            u.banca_movimento_id,
            u.pagamento_batch_id,
            u.in_pagamento_at,
            pb.titolo             AS batch_titolo,
            pb.stato              AS batch_stato
        FROM cg_uscite u
        LEFT JOIN cg_pagamenti_batch pb ON u.pagamento_batch_id = pb.id
        WHERE u.fattura_id = ?
        LIMIT 1
        """,
        (fattura_id,),
    )
    uscita_row = cur.fetchone()
    uscita = dict(uscita_row) if uscita_row else None

    conn.close()

    fattura_dict = dict(fattura)

    # Chain COALESCE Python-side, simmetrica a /controllo-gestione/uscite
    data_scadenza_effettiva = (
        fattura_dict.get("data_effettiva_pagamento")
        or fattura_dict.get("data_prevista_pagamento")
        or fattura_dict.get("data_scadenza_xml")
    )
    modalita_pagamento_effettiva = (
        fattura_dict.get("modalita_pagamento_override")
        or fattura_dict.get("modalita_pagamento_xml")
        or fattura_dict.get("mp_fornitore")
    )
    iban_effettivo = (
        fattura_dict.get("iban_beneficiario")
        or fattura_dict.get("rateizzata_sf_iban")
        or fattura_dict.get("iban_fornitore")
    )

    # C.2 / Tab CE — Aggregazione righe per (categoria, sottocategoria).
    # Stessa gerarchia di conto_economico.py:_aggregate_fatture_per_categoria:
    #   1. fe_righe.categoria_id          (per riga, granulare)
    #   2. fe_fornitore_categoria         (fallback fornitore)
    #   3. 'Non categorizzato'
    # Espone anche ffc.escluso_acquisti: il frontend può avvertire l'utente
    # "questa fattura NON entra nel CE perché il fornitore è escluso".
    conn_ce = _get_conn()
    try:
        categorie_rows = conn_ce.execute("""
            SELECT
                COALESCE(fcat_riga.nome, fcat_forn.nome, 'Non categorizzato') AS categoria,
                COALESCE(fsub_riga.nome, fsub_forn.nome, '—')                 AS sottocategoria,
                COUNT(r.id)                                                   AS righe_count,
                COALESCE(SUM(r.prezzo_totale), 0)                             AS importo,
                COALESCE(fcat_riga.id, fcat_forn.id)                          AS cat_id,
                COALESCE(fsub_riga.id, fsub_forn.id)                          AS sub_id
            FROM fe_righe r
            LEFT JOIN fe_fatture f ON r.fattura_id = f.id
            LEFT JOIN fe_fornitore_categoria ffc
                   ON f.fornitore_piva = ffc.fornitore_piva
            LEFT JOIN fe_categorie       fcat_riga ON r.categoria_id     = fcat_riga.id
            LEFT JOIN fe_sottocategorie  fsub_riga ON r.sottocategoria_id = fsub_riga.id
            LEFT JOIN fe_categorie       fcat_forn ON ffc.categoria_id   = fcat_forn.id
            LEFT JOIN fe_sottocategorie  fsub_forn ON ffc.sottocategoria_id = fsub_forn.id
            WHERE r.fattura_id = ?
            GROUP BY COALESCE(fcat_riga.nome, fcat_forn.nome, 'Non categorizzato'),
                     COALESCE(fsub_riga.nome, fsub_forn.nome, '—')
            ORDER BY importo DESC
        """, (fattura_id,)).fetchall()
        categoria_aggregata = [dict(r) for r in categorie_rows]

        # Mig 191: quale regola di spalmatura di default si applica a ogni
        # gruppo (solo se la fattura non ha una spalmatura manuale, che vince).
        regole = carica_regole(conn_ce)
        mese_comp = (competenza_override
                     or (fattura_dict.get("data_fattura") or "")[:7])
        for g in categoria_aggregata:
            g["spalmatura_regola_mesi"] = None
            if (regole["cat"] or regole["sub"]) and not spalmatura_mesi and mese_comp:
                g["spalmatura_regola_mesi"] = regola_attiva(regole, g["cat_id"], g["sub_id"], mese_comp)

        escl_row = conn_ce.execute("""
            SELECT COALESCE(ffc.escluso_acquisti, 0) AS escluso_acquisti
            FROM fe_fatture f
            LEFT JOIN fe_fornitore_categoria ffc
                   ON f.fornitore_piva = ffc.fornitore_piva
            WHERE f.id = ?
            LIMIT 1
        """, (fattura_id,)).fetchone()
        escluso_acquisti = bool(escl_row["escluso_acquisti"]) if escl_row else False
    finally:
        conn_ce.close()

    return {
        **fattura_dict,
        "data_scadenza_effettiva": data_scadenza_effettiva,
        "modalita_pagamento_effettiva": modalita_pagamento_effettiva,
        "iban_effettivo": iban_effettivo,
        "is_rateizzata": fattura_dict.get("rateizzata_in_spesa_fissa_id") is not None,
        "uscita": uscita,
        "righe": [dict(r) for r in righe],
        # G.3.1b: override competenza P&L (override su data_fattura)
        "competenza_anno_mese": competenza_override,
        # C1 / G.3.2: spalmatura competenza su N mesi (priorità su competenza_anno_mese)
        "spalmatura_mesi": spalmatura_mesi,
        "spalmatura_data_inizio": spalmatura_data_inizio,
        # Mig 269: merce a titolo di sconto, già tolta da totale_fattura e imponibile_totale.
        # Totale del documento = totale_fattura + sconto_merce.
        "sconto_merce": sconto_merce,
        # C.2 / Tab CE: aggregazione categorie + flag escluso_acquisti
        "categoria_aggregata": categoria_aggregata,
        "escluso_acquisti": escluso_acquisti,
    }


# -------------------------------------------------------------------
# A.1 fase 3 — Note di credito collegate alla fattura (mig 223)
# -------------------------------------------------------------------
# Logica in app/services/note_credito_service.py: la quota della NC si somma
# al pagato dell'uscita della fattura, come un secondo bonifico.

@router.get(
    "/fatture/{fattura_id}/note-credito",
    response_model=Dict[str, Any],
    summary="Note di credito collegate (fattura) o fatture stornate (nota)",
)
def get_note_credito_fattura(fattura_id: int):
    from app.services.note_credito_service import elenco, NotaCreditoErrore
    conn = _get_conn()
    try:
        return elenco(conn, fattura_id)
    except NotaCreditoErrore as e:
        raise HTTPException(status_code=404, detail=str(e))
    finally:
        conn.close()


@router.post(
    "/fatture/{fattura_id}/note-credito",
    response_model=Dict[str, Any],
    summary="Collega una nota di credito alla fattura che storna",
)
def post_collega_nota_credito(fattura_id: int, payload: Dict[str, Any] = Body(...)):
    """Body: {nota_id: int, importo?: float}. Senza importo usa tutto il
    residuo della nota fino allo scoperto della fattura."""
    from app.services.note_credito_service import collega, NotaCreditoErrore
    nota_id = payload.get("nota_id")
    if not nota_id:
        raise HTTPException(status_code=400, detail="nota_id obbligatorio")
    conn = _get_conn()
    try:
        res = collega(conn, fattura_id, int(nota_id), payload.get("importo"))
        conn.commit()
        return res
    except NotaCreditoErrore as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.delete(
    "/note-credito/collegamenti/{collegamento_id}",
    response_model=Dict[str, Any],
    summary="Scollega una nota di credito dalla fattura",
)
def delete_collegamento_nota_credito(collegamento_id: int):
    from app.services.note_credito_service import scollega, NotaCreditoErrore
    conn = _get_conn()
    try:
        res = scollega(conn, collegamento_id)
        conn.commit()
        return res
    except NotaCreditoErrore as e:
        conn.rollback()
        raise HTTPException(status_code=404, detail=str(e))
    finally:
        conn.close()


# -------------------------------------------------------------------
# C.2 / TAB CE — Impatto fattura nel Conto Economico
# -------------------------------------------------------------------

@router.get(
    "/fatture/{fattura_id}/ce-impatto",
    response_model=Dict[str, Any],
    summary="Impatto della fattura nel Conto Economico (per tab CE nel dettaglio)",
)
def get_fattura_ce_impatto(fattura_id: int):
    """
    Ritorna informazioni sull'impatto P&L di UNA fattura:
      - mese (o range mesi se spalmata) in cui appare nel CE
      - importo per mese (totale / N mesi se spalmata)
      - categoria principale (riga con importo maggiore)
      - ricavi totale del mese di riferimento
      - totale categoria nel mese di riferimento
      - % sui ricavi, % sulla categoria

    Riusa la stessa logica gerarchica di conto_economico.py per garantire
    coerenza con il CE renderizzato.
    """
    import logging
    _log = logging.getLogger("fe_import")

    conn = _get_conn()
    try:
        # ─── 1. Carica metadati fattura per determinare competenza ───
        f = conn.execute("""
            SELECT id, data_fattura, fornitore_piva,
                   COALESCE(imponibile_totale, totale_fattura, 0) AS importo_lordo,
                   COALESCE(tipo_documento, 'TD01') AS tipo_documento
            FROM fe_fatture WHERE id = ?
        """, (fattura_id,)).fetchone()
        if not f:
            raise HTTPException(status_code=404, detail="Fattura non trovata")
        data_fattura = f["data_fattura"]
        piva = f["fornitore_piva"]

        # competenza_anno_mese + spalmatura (mig 133/135) possono non esistere
        # in DB legacy — try/except difensivo.
        try:
            comp_row = conn.execute("""
                SELECT competenza_anno_mese, spalmatura_mesi, spalmatura_data_inizio
                FROM fe_fatture WHERE id = ?
            """, (fattura_id,)).fetchone()
            comp_override = comp_row["competenza_anno_mese"] if comp_row else None
            spalm_mesi = comp_row["spalmatura_mesi"] if comp_row else None
            spalm_inizio = comp_row["spalmatura_data_inizio"] if comp_row else None
        except sqlite3.OperationalError:
            comp_override = None
            spalm_mesi = None
            spalm_inizio = None

        # ─── 2. Determina mesi di competenza ───
        nomi_mesi = ["", "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio",
                     "Giugno", "Luglio", "Agosto", "Settembre", "Ottobre",
                     "Novembre", "Dicembre"]

        def fmt_mese(yyyy_mm: str) -> str:
            try:
                y, m = yyyy_mm.split("-")
                return f"{nomi_mesi[int(m)]} {y}"
            except Exception:
                return yyyy_mm

        def mesi_range(start_iso: str, n: int) -> list[str]:
            """Da '2026-01-01' + 12 → ['2026-01','2026-02',...,'2026-12']."""
            y, m = int(start_iso[:4]), int(start_iso[5:7])
            out = []
            for _ in range(n):
                out.append(f"{y:04d}-{m:02d}")
                m += 1
                if m > 12:
                    m = 1; y += 1
            return out

        if spalm_mesi and spalm_inizio and spalm_mesi > 0:
            modalita = "spalmatura"
            mesi_coinvolti = mesi_range(spalm_inizio, int(spalm_mesi))
            mese_riferimento = mesi_coinvolti[0]
            if len(mesi_coinvolti) > 1:
                mese_label = f"{fmt_mese(mesi_coinvolti[0])} → {fmt_mese(mesi_coinvolti[-1])}"
            else:
                mese_label = fmt_mese(mesi_coinvolti[0])
        elif comp_override:
            modalita = "competenza_override"
            mesi_coinvolti = [comp_override]
            mese_riferimento = comp_override
            mese_label = fmt_mese(comp_override)
        else:
            if not data_fattura:
                raise HTTPException(status_code=400, detail="Fattura senza data: impossibile dedurre competenza")
            modalita = "competenza_singola"
            mesi_coinvolti = [data_fattura[:7]]
            mese_riferimento = data_fattura[:7]
            mese_label = fmt_mese(data_fattura[:7])

        # ─── 3. Importo P&L per mese (totale / N mesi se spalmata) ───
        # Sommo le righe (= imponibile categorizzato). Se spalmata, divido.
        riga = conn.execute("""
            SELECT COALESCE(SUM(prezzo_totale), 0) AS tot_righe,
                   COUNT(*)                       AS n_righe
            FROM fe_righe WHERE fattura_id = ?
        """, (fattura_id,)).fetchone()
        tot_righe = float(riga["tot_righe"] or 0)
        # Nota di credito: riduce il costo del mese (A.1 fase 2), come nel CE
        if f["tipo_documento"] == "TD04":
            tot_righe = -tot_righe
        if modalita == "spalmatura":
            importo_pl_per_mese = round(tot_righe / int(spalm_mesi), 2)
        else:
            importo_pl_per_mese = round(tot_righe, 2)

        # ─── 4. Categoria principale (riga con importo maggiore) ───
        cat_row = conn.execute("""
            SELECT
                COALESCE(fcat_riga.nome, fcat_forn.nome, 'Non categorizzato') AS categoria,
                COALESCE(fsub_riga.nome, fsub_forn.nome, '—')                 AS sottocategoria,
                COALESCE(SUM(r.prezzo_totale), 0)                             AS importo
            FROM fe_righe r
            LEFT JOIN fe_fatture f ON r.fattura_id = f.id
            LEFT JOIN fe_fornitore_categoria ffc ON f.fornitore_piva = ffc.fornitore_piva
            LEFT JOIN fe_categorie       fcat_riga ON r.categoria_id     = fcat_riga.id
            LEFT JOIN fe_sottocategorie  fsub_riga ON r.sottocategoria_id = fsub_riga.id
            LEFT JOIN fe_categorie       fcat_forn ON ffc.categoria_id   = fcat_forn.id
            LEFT JOIN fe_sottocategorie  fsub_forn ON ffc.sottocategoria_id = fsub_forn.id
            WHERE r.fattura_id = ?
            GROUP BY COALESCE(fcat_riga.nome, fcat_forn.nome, 'Non categorizzato'),
                     COALESCE(fsub_riga.nome, fsub_forn.nome, '—')
            ORDER BY importo DESC
            LIMIT 1
        """, (fattura_id,)).fetchone()
        if cat_row:
            categoria_principale = cat_row["categoria"]
            sottocategoria_principale = cat_row["sottocategoria"]
        else:
            categoria_principale = "Non categorizzato"
            sottocategoria_principale = "—"

        # ─── 5. Totale categoria nel mese di riferimento ───
        # Aggrega tutte le righe del mese che vanno nella stessa categoria,
        # rispettando la gerarchia categoria_riga > categoria_fornitore.
        # Filtro mese: spalmatura > competenza_override > data_fattura
        # ATTENZIONE: per semplificare uso comp_override OR data_fattura.
        # Le spalmate del mese non sono incluse qui (sarebbero un altro layer).
        anno_ref, mese_ref = int(mese_riferimento[:4]), int(mese_riferimento[5:7])
        primo_mese = f"{anno_ref:04d}-{mese_ref:02d}-01"
        try:
            cat_totale_row = conn.execute(f"""
                SELECT COALESCE(SUM({segno_nc("f")} * r.prezzo_totale), 0) AS tot_cat
                FROM fe_righe r
                JOIN fe_fatture f ON r.fattura_id = f.id
                LEFT JOIN fe_fornitore_categoria ffc ON f.fornitore_piva = ffc.fornitore_piva
                LEFT JOIN fe_categorie       fcat_riga ON r.categoria_id     = fcat_riga.id
                LEFT JOIN fe_categorie       fcat_forn ON ffc.categoria_id   = fcat_forn.id
                WHERE COALESCE(fcat_riga.nome, fcat_forn.nome, 'Non categorizzato') = ?
                  AND COALESCE(f.competenza_anno_mese, strftime('%Y-%m', f.data_fattura)) = ?
                  AND COALESCE(f.is_autofattura, 0) = 0
                  -- note di credito col segno meno, come nel CE (A.1 fase 2)
                  AND COALESCE(ffc.escluso_acquisti, 0) = 0
            """, (categoria_principale, mese_riferimento)).fetchone()
        except sqlite3.OperationalError:
            cat_totale_row = conn.execute(f"""
                SELECT COALESCE(SUM({segno_nc("f")} * r.prezzo_totale), 0) AS tot_cat
                FROM fe_righe r
                JOIN fe_fatture f ON r.fattura_id = f.id
                LEFT JOIN fe_fornitore_categoria ffc ON f.fornitore_piva = ffc.fornitore_piva
                LEFT JOIN fe_categorie       fcat_riga ON r.categoria_id     = fcat_riga.id
                LEFT JOIN fe_categorie       fcat_forn ON ffc.categoria_id   = fcat_forn.id
                WHERE COALESCE(fcat_riga.nome, fcat_forn.nome, 'Non categorizzato') = ?
                  AND strftime('%Y-%m', f.data_fattura) = ?
                  AND COALESCE(f.is_autofattura, 0) = 0
                  -- note di credito col segno meno, come nel CE (A.1 fase 2)
                  AND COALESCE(ffc.escluso_acquisti, 0) = 0
            """, (categoria_principale, mese_riferimento)).fetchone()
        totale_categoria_mese = round(float(cat_totale_row["tot_cat"] or 0), 2)
    finally:
        conn.close()

    # ─── 6. Ricavi del mese di riferimento (vendite_aggregator) ───
    from datetime import date
    import calendar
    ultimo_g = calendar.monthrange(anno_ref, mese_ref)[1]
    ultimo_mese = f"{anno_ref:04d}-{mese_ref:02d}-{ultimo_g:02d}"
    ricavi_mese = 0.0
    try:
        VENDITE_DB = locale_data_path("admin_finance.sqlite3")
        v_conn = sqlite3.connect(VENDITE_DB)
        v_conn.row_factory = sqlite3.Row
        try:
            from app.services.vendite_aggregator import totali_periodo
            v = totali_periodo(v_conn, primo_mese, ultimo_mese)
            ricavi_mese = float(v.get("totale_corrispettivi", 0) or 0)
        finally:
            v_conn.close()
    except Exception as e:
        _log.warning(f"ce-impatto: ricavi non disponibili: {e}")

    # ─── 7. Percentuali ───
    perc_su_ricavi = round((importo_pl_per_mese / ricavi_mese * 100), 2) if ricavi_mese > 0 else None
    perc_su_categoria = round((importo_pl_per_mese / totale_categoria_mese * 100), 2) if totale_categoria_mese > 0 else None

    # ─── 8. Link al CE pre-popolato sul mese ───
    link_ce = f"/controllo-gestione/conto-economico?anno={anno_ref}&mese={mese_ref}"

    return {
        "fattura_id": fattura_id,
        "modalita": modalita,
        "mese_label": mese_label,
        "mesi_coinvolti": mesi_coinvolti,
        "importo_pl_per_mese": importo_pl_per_mese,
        "categoria_principale": categoria_principale,
        "sottocategoria_principale": sottocategoria_principale,
        "ricavi_mese_riferimento": round(ricavi_mese, 2),
        "totale_categoria_mese": totale_categoria_mese,
        "perc_su_ricavi": perc_su_ricavi,
        "perc_su_categoria": perc_su_categoria,
        "link_ce": link_ce,
    }


# -------------------------------------------------------------------
# ENDPOINT STATISTICHE
# -------------------------------------------------------------------

@router.get(
    "/stats/fornitori",
    summary="Riepilogo acquisti per fornitore",
)
def stats_fornitori(
    year: int | None = Query(None, description="Anno di riferimento (es. 2025)"),
):
    """
    Ritorna un riepilogo per fornitore:
    - numero fatture
    - totale acquisti
    - primo / ultimo acquisto
    Filtrabile per anno (sulla data fattura).
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    params: list = []
    where_clauses: list[str] = ["f.data_fattura IS NOT NULL", "COALESCE(f.is_autofattura, 0) = 0", escludi_nc("f")]

    if year is not None:
        where_clauses.append("substr(f.data_fattura, 1, 4) = ?")
        params.append(str(year))

    where_sql = " AND ".join(where_clauses)

    cur.execute(
        f"""
        SELECT
            sub.fornitore_nome,
            sub.fornitore_piva,
            sub.numero_fatture,
            sub.totale_fatture,
            sub.primo_acquisto,
            sub.ultimo_acquisto,
            fc.categoria_id,
            cat.nome AS categoria_nome,
            COALESCE(fc.escluso_acquisti, 0) AS escluso_acquisti
        FROM (
            SELECT
                f.fornitore_nome,
                f.fornitore_piva,
                COUNT(*) AS numero_fatture,
                SUM(COALESCE(f.totale_fattura, 0)) AS totale_fatture,
                MIN(f.data_fattura) AS primo_acquisto,
                MAX(f.data_fattura) AS ultimo_acquisto
            FROM fe_fatture f
            WHERE {where_sql}
            GROUP BY f.fornitore_nome, f.fornitore_piva
        ) sub
        LEFT JOIN fe_fornitore_categoria fc
            ON (sub.fornitore_piva IS NOT NULL AND sub.fornitore_piva != '' AND sub.fornitore_piva = fc.fornitore_piva)
            OR (COALESCE(sub.fornitore_piva, '') = '' AND sub.fornitore_nome = fc.fornitore_nome AND fc.fornitore_piva IS NULL)
        LEFT JOIN fe_categorie cat ON fc.categoria_id = cat.id
        ORDER BY sub.totale_fatture DESC
        """,
        params,
    )

    rows = [dict(r) for r in cur.fetchall()]

    # ── Conteggi righe con/senza categoria per fornitore ──
    # Per ogni fornitore conta: righe_totali, righe con categoria_id assegnata
    cat_params: list = []
    cat_where = ["f.data_fattura IS NOT NULL", "COALESCE(f.is_autofattura, 0) = 0", escludi_nc("f")]
    if year is not None:
        cat_where.append("substr(f.data_fattura, 1, 4) = ?")
        cat_params.append(str(year))

    cat_where_sql = " AND ".join(cat_where)
    cur.execute(
        f"""
        SELECT
            CASE WHEN f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' THEN f.fornitore_piva ELSE f.fornitore_nome END AS forn_key,
            COUNT(r.id) AS righe_totali,
            SUM(CASE WHEN r.categoria_id IS NOT NULL THEN 1 ELSE 0 END) AS righe_categorizzate,
            SUM(CASE WHEN r.categoria_id IS NOT NULL AND COALESCE(r.categoria_auto, 0) = 1 THEN 1 ELSE 0 END) AS righe_auto
        FROM fe_righe r
        JOIN fe_fatture f ON r.fattura_id = f.id
        WHERE {cat_where_sql}
          AND COALESCE(r.prezzo_totale, 0) != 0
        GROUP BY forn_key
        """,
        cat_params,
    )
    cat_map = {r["forn_key"]: (r["righe_totali"], r["righe_categorizzate"], r["righe_auto"]) for r in cur.fetchall()}

    # ── Conteggi dati pagamento per fornitore ──
    pag_params: list = []
    pag_where = ["f.data_fattura IS NOT NULL", "COALESCE(f.is_autofattura, 0) = 0", escludi_nc("f")]
    if year is not None:
        pag_where.append("substr(f.data_fattura, 1, 4) = ?")
        pag_params.append(str(year))
    pag_where_sql = " AND ".join(pag_where)

    cur.execute(
        f"""
        SELECT
            CASE WHEN f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' THEN f.fornitore_piva ELSE f.fornitore_nome END AS forn_key,
            COUNT(*) AS fat_totali,
            SUM(CASE WHEN f.data_scadenza IS NOT NULL THEN 1 ELSE 0 END) AS fat_con_scadenza
        FROM fe_fatture f
        WHERE {pag_where_sql}
        GROUP BY forn_key
        """,
        pag_params,
    )
    pag_map = {r["forn_key"]: (r["fat_totali"], r["fat_con_scadenza"]) for r in cur.fetchall()}

    # ── Fornitori con default pagamento ──
    cur.execute("SELECT partita_iva, giorni_pagamento, modalita_pagamento_default FROM suppliers WHERE giorni_pagamento IS NOT NULL OR modalita_pagamento_default IS NOT NULL")
    sup_map = {r["partita_iva"]: {"giorni": r["giorni_pagamento"], "mp": r["modalita_pagamento_default"]} for r in cur.fetchall()}

    conn.close()

    for row in rows:
        key = row["fornitore_piva"] or row["fornitore_nome"]
        righe_tot, righe_cat, righe_auto = cat_map.get(key, (0, 0, 0))
        row["righe_totali"] = righe_tot
        row["righe_categorizzate"] = righe_cat
        row["righe_auto"] = righe_auto
        # cat_status: "ok" tutte manuali, "auto" ha ereditate, "partial" alcune, "none" nessuna, "empty" 0 righe
        if righe_tot == 0:
            row["cat_status"] = "empty"
        elif righe_cat == righe_tot and righe_auto == 0:
            row["cat_status"] = "ok"
        elif righe_cat == righe_tot and righe_auto > 0:
            row["cat_status"] = "auto"
        elif righe_cat > 0:
            row["cat_status"] = "partial"
        else:
            row["cat_status"] = "none"

        # ── Flag dati pagamento ──
        fat_tot, fat_scad = pag_map.get(key, (0, 0))
        sup_info = sup_map.get(row.get("fornitore_piva") or "", {})
        ha_default = bool(sup_info.get("giorni") or sup_info.get("mp"))
        # pag_status: "ok" tutte con scadenza, "partial" alcune, "none" nessuna, "default" ha default fornitore ma non da fatture
        if fat_scad == fat_tot and fat_tot > 0:
            row["pag_status"] = "ok"
        elif fat_scad > 0:
            row["pag_status"] = "partial"
        elif ha_default:
            row["pag_status"] = "default"
        else:
            row["pag_status"] = "none"
        row["fat_con_scadenza"] = fat_scad
        row["fat_totali_pag"] = fat_tot
        row["ha_default_pagamento"] = ha_default

    return rows


@router.get(
    "/fornitori/{fornitore_key}/anagrafica",
    summary="Anagrafica fornitore (da XML)",
)
def fornitore_anagrafica(fornitore_key: str):
    """
    Ritorna i dati anagrafici del fornitore estratti dalle fatture XML.
    Cerca per P.IVA, fallback per nome.
    Prende i dati dalla fattura più recente che li ha.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
            fornitore_nome, fornitore_piva, fornitore_cf,
            fornitore_indirizzo, fornitore_cap, fornitore_citta,
            fornitore_provincia, fornitore_nazione
        FROM fe_fatture
        WHERE (fornitore_piva = ? OR fornitore_nome = ?)
          AND fornitore_indirizzo IS NOT NULL
        ORDER BY data_fattura DESC
        LIMIT 1
        """,
        (fornitore_key, fornitore_key),
    )
    row = cur.fetchone()
    conn.close()

    if row:
        return dict(row)
    return {
        "fornitore_nome": fornitore_key,
        "fornitore_piva": None,
        "fornitore_cf": None,
        "fornitore_indirizzo": None,
        "fornitore_cap": None,
        "fornitore_citta": None,
        "fornitore_provincia": None,
        "fornitore_nazione": None,
    }


@router.get(
    "/stats/mensili",
    summary="Riepilogo acquisti mensili per anno",
)
def stats_mensili(
    year: int | None = Query(None, description="Anno di riferimento (es. 2025)"),
):
    """
    Riepilogo mensile (per anno) degli acquisti:
    - numero fatture
    - totale fatture per mese
    Se year è None, ritorna tutti gli anni presenti.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    where = f"f.data_fattura IS NOT NULL AND {_EXCL_WHERE}"
    params: list = []
    if year is not None:
        where += " AND substr(f.data_fattura, 1, 4) = ?"
        params.append(str(year))

    cur.execute(f"""
        SELECT
            substr(f.data_fattura, 1, 4) AS anno,
            substr(f.data_fattura, 6, 2) AS mese,
            COUNT(*) AS numero_fatture,
            SUM(COALESCE(f.totale_fattura, 0)) AS totale_fatture
        FROM fe_fatture f
        {_EXCL_JOIN}
        WHERE {where}
        GROUP BY anno, mese
        ORDER BY {'mese ASC' if year is not None else 'anno DESC, mese ASC'}
    """, params)

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


# -------------------------------------------------------------------
# ENDPOINT STATISTICHE AVANZATE (dashboard v2)
# -------------------------------------------------------------------

# Join per categorie fornitore (usato da stats/drill e filtro categoria)
# Gestisce sia fornitore_piva NULL che "" (empty string da FIC)
_CAT_JOIN = """
    LEFT JOIN fe_fornitore_categoria fc
        ON (f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' AND f.fornitore_piva = fc.fornitore_piva)
        OR (COALESCE(f.fornitore_piva, '') = '' AND f.fornitore_nome = fc.fornitore_nome AND fc.fornitore_piva IS NULL)
"""
# Filtro base acquisti: autofatture + fornitori esclusi da acquisti.
# NOTA: `escluso` è SOLO per Ricette/Matching. `escluso_acquisti` è per Acquisti.
_EXCL_JOIN = """
    LEFT JOIN fe_fornitore_categoria fc
        ON (f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' AND f.fornitore_piva = fc.fornitore_piva)
        OR (COALESCE(f.fornitore_piva, '') = '' AND f.fornitore_nome = fc.fornitore_nome AND fc.fornitore_piva IS NULL)
"""
# note di credito escluse: A.1 fase 1 (app/services/fatture_filtri.py)
_EXCL_WHERE = f"COALESCE(f.is_autofattura, 0) = 0 AND {escludi_nc('f')} AND COALESCE(fc.escluso_acquisti, 0) = 0"


@router.get("/stats/drill", summary="Drill-down fatture filtrate per mese e/o categoria")
def stats_drill(
    year: int | None = Query(None),
    month: str | None = Query(None, description="Mese in formato 01-12"),
    categoria: str | None = Query(None, description="Nome categoria (Cat.1)"),
    sottocategoria: str | None = Query(None, description="Nome sottocategoria"),
):
    """
    Ritorna lista fatture filtrate per mese e/o categoria/sottocategoria.
    Filtra tramite fe_righe (categorie prodotto) per coerenza con il grafico categorie.
    Usato dal drill-down della dashboard quando si clicca su un mese o una fetta.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    # Se filtra per categoria o sottocategoria, cerca nelle righe fattura
    use_righe = categoria is not None or sottocategoria is not None

    if use_righe:
        # Drill basato su righe fattura (coerente con grafico categorie)
        excl_join = """LEFT JOIN fe_fornitore_categoria fc_excl
            ON (f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' AND f.fornitore_piva = fc_excl.fornitore_piva)
            OR (COALESCE(f.fornitore_piva, '') = '' AND f.fornitore_nome = fc_excl.fornitore_nome AND fc_excl.fornitore_piva IS NULL)"""

        where_parts = [
            "f.data_fattura IS NOT NULL",
            "COALESCE(f.is_autofattura, 0) = 0",
            escludi_nc("f"),
            "COALESCE(fc_excl.escluso_acquisti, 0) = 0",
            "r.descrizione IS NOT NULL",
            "r.descrizione != ''",
            "COALESCE(r.prezzo_totale, 0) != 0",
        ]
        params: list = []

        if year is not None:
            where_parts.append("substr(f.data_fattura, 1, 4) = ?")
            params.append(str(year))
        if month is not None:
            where_parts.append("substr(f.data_fattura, 6, 2) = ?")
            params.append(month.zfill(2))

        if categoria == "(Non categorizzato)":
            where_parts.append("r.categoria_id IS NULL")
        elif categoria is not None:
            where_parts.append("cat.nome = ?")
            params.append(categoria)

        if sottocategoria is not None:
            where_parts.append("sub.nome = ?")
            params.append(sottocategoria)

        where_sql = " AND ".join(where_parts)

        # Fatture con totale da righe (raggruppate per fattura)
        cur.execute(f"""
            SELECT
                f.id,
                f.fornitore_nome,
                f.fornitore_piva,
                f.numero_fattura,
                f.data_fattura,
                ROUND(SUM(COALESCE(r.prezzo_totale, 0)), 2) AS totale_fattura,
                COALESCE(cat.nome, '') AS categoria
            FROM fe_righe r
            JOIN fe_fatture f ON r.fattura_id = f.id
            {excl_join}
            LEFT JOIN fe_categorie cat ON r.categoria_id = cat.id
            LEFT JOIN fe_sottocategorie sub ON r.sottocategoria_id = sub.id
            WHERE {where_sql}
            GROUP BY f.id
            ORDER BY f.data_fattura DESC, totale_fattura DESC
            LIMIT 200
        """, params)
        rows = [dict(r) for r in cur.fetchall()]

        cur.execute(f"""
            SELECT
                COUNT(DISTINCT f.id) AS n_fatture,
                ROUND(SUM(COALESCE(r.prezzo_totale, 0)), 2) AS totale
            FROM fe_righe r
            JOIN fe_fatture f ON r.fattura_id = f.id
            {excl_join}
            LEFT JOIN fe_categorie cat ON r.categoria_id = cat.id
            LEFT JOIN fe_sottocategorie sub ON r.sottocategoria_id = sub.id
            WHERE {where_sql}
        """, params)
        summary = dict(cur.fetchone())

    else:
        # Drill senza filtro categoria — usa fatture direttamente (più veloce)
        where_parts = ["f.data_fattura IS NOT NULL", _EXCL_WHERE]
        params = []

        if year is not None:
            where_parts.append("substr(f.data_fattura, 1, 4) = ?")
            params.append(str(year))
        if month is not None:
            where_parts.append("substr(f.data_fattura, 6, 2) = ?")
            params.append(month.zfill(2))

        where_sql = " AND ".join(where_parts)

        cur.execute(f"""
            SELECT
                f.id,
                f.fornitore_nome,
                f.fornitore_piva,
                f.numero_fattura,
                f.data_fattura,
                ROUND(COALESCE(f.totale_fattura, 0), 2) AS totale_fattura,
                '' AS categoria
            FROM fe_fatture f
            {_CAT_JOIN}
            WHERE {where_sql}
            ORDER BY f.data_fattura DESC, f.totale_fattura DESC
            LIMIT 200
        """, params)
        rows = [dict(r) for r in cur.fetchall()]

        cur.execute(f"""
            SELECT
                COUNT(*) AS n_fatture,
                ROUND(SUM(COALESCE(f.totale_fattura, 0)), 2) AS totale
            FROM fe_fatture f
            {_CAT_JOIN}
            WHERE {where_sql}
        """, params)
        summary = dict(cur.fetchone())

    conn.close()
    return {"fatture": rows, "n_fatture": summary["n_fatture"], "totale": summary["totale"]}


@router.get("/stats/kpi", summary="KPI principali per la dashboard")
def stats_kpi(
    year: int | None = Query(None),
):
    """
    Ritorna KPI aggregati:
    - totale_spesa, n_fatture, n_fornitori, spesa_media_mensile
    - se year != None, confronta con anno precedente (delta %)
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    def _kpi_for_year(y: int | None, max_date: str | None = None):
        where = f"f.data_fattura IS NOT NULL AND {_EXCL_WHERE}"
        params: list = []
        if y is not None:
            where += " AND substr(f.data_fattura, 1, 4) = ?"
            params.append(str(y))
        if max_date is not None:
            where += " AND f.data_fattura <= ?"
            params.append(max_date)
        cur.execute(f"""
            SELECT
                ROUND(SUM(COALESCE(f.totale_fattura, 0)), 2) AS totale_spesa,
                COUNT(*) AS n_fatture,
                COUNT(DISTINCT CASE WHEN f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' THEN f.fornitore_piva ELSE f.fornitore_nome END) AS n_fornitori,
                COUNT(DISTINCT substr(f.data_fattura, 1, 7)) AS n_mesi
            FROM fe_fatture f {_EXCL_JOIN}
            WHERE {where}
        """, params)
        row = dict(cur.fetchone())
        n_mesi = row.pop("n_mesi", 1) or 1
        row["spesa_media_mensile"] = round((row["totale_spesa"] or 0) / n_mesi, 2)
        return row

    kpi = _kpi_for_year(year)
    kpi["year"] = year

    # Confronto anno precedente — stesso periodo (es. gen-mar 2026 vs gen-mar 2025)
    if year is not None:
        # Trova la data piu' recente nell'anno selezionato
        cur.execute(f"""
            SELECT MAX(f.data_fattura) FROM fe_fatture f
            {_EXCL_JOIN}
            WHERE substr(f.data_fattura, 1, 4) = ? AND f.data_fattura IS NOT NULL
              AND {_EXCL_WHERE}
        """, (str(year),))
        max_row = cur.fetchone()
        max_date_current = max_row[0] if max_row else None

        # Calcola la data equivalente nell'anno precedente
        prev_max_date = None
        if max_date_current:
            prev_max_date = str(year - 1) + max_date_current[4:]  # es. 2026-03-28 → 2025-03-28

        prev = _kpi_for_year(year - 1, max_date=prev_max_date)
        kpi["prev_year"] = year - 1
        kpi["prev_totale_spesa"] = prev["totale_spesa"]
        if prev["totale_spesa"] and prev["totale_spesa"] > 0:
            kpi["delta_pct"] = round(
                ((kpi["totale_spesa"] or 0) - prev["totale_spesa"]) / prev["totale_spesa"] * 100, 1
            )
        else:
            kpi["delta_pct"] = None
    else:
        kpi["prev_year"] = None
        kpi["prev_totale_spesa"] = None
        kpi["delta_pct"] = None

    conn.close()
    return kpi


@router.get("/stats/per-categoria", summary="Spesa per categoria (per donut chart)")
def stats_per_categoria_dashboard(
    year: int | None = Query(None),
):
    """Totale spesa raggruppato per categoria prodotto (fe_righe), con dettaglio sottocategorie."""
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    # Legge da fe_righe (categoria assegnata ai prodotti) — più granulare e aggiornato
    # rispetto a fe_fornitore_categoria (categoria del fornitore)
    where = f"f.data_fattura IS NOT NULL AND COALESCE(f.is_autofattura, 0) = 0 AND {escludi_nc('f')}"
    excl = """LEFT JOIN fe_fornitore_categoria fc_excl
        ON (f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' AND f.fornitore_piva = fc_excl.fornitore_piva)
        OR (COALESCE(f.fornitore_piva, '') = '' AND f.fornitore_nome = fc_excl.fornitore_nome AND fc_excl.fornitore_piva IS NULL)"""
    where += " AND COALESCE(fc_excl.escluso_acquisti, 0) = 0"
    # Escludi righe descrittive (prezzo_totale = 0)
    where += " AND COALESCE(r.prezzo_totale, 0) != 0"

    params: list = []
    if year is not None:
        where += " AND substr(f.data_fattura, 1, 4) = ?"
        params.append(str(year))

    # Categorie principali (da righe fattura)
    cur.execute(f"""
        SELECT
            COALESCE(c.nome, '(Non categorizzato)') AS categoria,
            ROUND(SUM(COALESCE(r.prezzo_totale, 0)), 2) AS totale,
            COUNT(DISTINCT f.id) AS n_fatture
        FROM fe_righe r
        JOIN fe_fatture f ON r.fattura_id = f.id
        {excl}
        LEFT JOIN fe_categorie c ON r.categoria_id = c.id
        WHERE {where}
          AND r.descrizione IS NOT NULL AND r.descrizione != ''
        GROUP BY c.nome
        ORDER BY totale DESC
    """, params)
    rows = [dict(r) for r in cur.fetchall()]

    # Sottocategorie (solo dove r.sottocategoria_id IS NOT NULL)
    cur.execute(f"""
        SELECT
            COALESCE(c.nome, '(Non categorizzato)') AS categoria,
            s.nome AS sottocategoria,
            ROUND(SUM(COALESCE(r.prezzo_totale, 0)), 2) AS totale,
            COUNT(DISTINCT f.id) AS n_fatture
        FROM fe_righe r
        JOIN fe_fatture f ON r.fattura_id = f.id
        {excl}
        LEFT JOIN fe_categorie c ON r.categoria_id = c.id
        LEFT JOIN fe_sottocategorie s ON r.sottocategoria_id = s.id
        WHERE {where}
          AND r.descrizione IS NOT NULL AND r.descrizione != ''
          AND r.sottocategoria_id IS NOT NULL
        GROUP BY c.nome, s.nome
        ORDER BY c.nome, totale DESC
    """, params)
    sub_rows = cur.fetchall()

    # Mappa sottocategorie per categoria
    sub_map: dict = {}
    for sr in sub_rows:
        cat_name = sr["categoria"]
        sub_map.setdefault(cat_name, []).append({
            "sottocategoria": sr["sottocategoria"],
            "totale": sr["totale"],
            "n_fatture": sr["n_fatture"],
        })

    for row in rows:
        row["sottocategorie"] = sub_map.get(row["categoria"], [])

    conn.close()
    return rows


@router.get("/stats/top-fornitori", summary="Top N fornitori con barre")
def stats_top_fornitori(
    year: int | None = Query(None),
    limit: int = Query(10, ge=1, le=50),
):
    """Top fornitori per spesa, con percentuale sul totale."""
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    where = f"f.data_fattura IS NOT NULL AND {_EXCL_WHERE}"
    params: list = []
    if year is not None:
        where += " AND substr(f.data_fattura, 1, 4) = ?"
        params.append(str(year))

    # Totale globale per calcolo %
    cur.execute(f"""
        SELECT ROUND(SUM(COALESCE(f.totale_fattura, 0)), 2) AS totale_globale
        FROM fe_fatture f {_EXCL_JOIN}
        WHERE {where}
    """, params)
    totale_globale = cur.fetchone()["totale_globale"] or 1

    cur.execute(f"""
        SELECT
            f.fornitore_nome,
            f.fornitore_piva,
            ROUND(SUM(COALESCE(f.totale_fattura, 0)), 2) AS totale,
            COUNT(*) AS n_fatture,
            COALESCE(c.nome, '') AS categoria
        FROM fe_fatture f
        {_CAT_JOIN}
        LEFT JOIN fe_categorie c ON fc.categoria_id = c.id
        WHERE {where}
        GROUP BY f.fornitore_nome, f.fornitore_piva
        ORDER BY totale DESC
        LIMIT ?
    """, params + [limit])

    rows = []
    for r in cur.fetchall():
        d = dict(r)
        d["pct"] = round(d["totale"] / totale_globale * 100, 1) if totale_globale else 0
        rows.append(d)

    conn.close()
    return {"fornitori": rows, "totale_globale": totale_globale}


@router.get("/stats/confronto-annuale", summary="Confronto mese per mese anno corrente vs precedente")
def stats_confronto_annuale(
    year: int = Query(..., description="Anno di riferimento"),
):
    """
    Per ogni mese, ritorna spesa anno corrente e anno precedente
    per il grafico di confronto.
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    results = []
    for y in [year - 1, year]:
        cur.execute(f"""
            SELECT
                substr(f.data_fattura, 6, 2) AS mese,
                ROUND(SUM(COALESCE(f.totale_fattura, 0)), 2) AS totale
            FROM fe_fatture f
            {_EXCL_JOIN}
            WHERE f.data_fattura IS NOT NULL
              AND substr(f.data_fattura, 1, 4) = ?
              AND {_EXCL_WHERE}
            GROUP BY mese
            ORDER BY mese ASC
        """, (str(y),))
        data = {r["mese"]: r["totale"] for r in cur.fetchall()}
        results.append({"year": y, "data": data})

    # Costruisci array 12 mesi
    MESI = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
    NOMI_MESI = ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic"]
    chart_data = []
    for i, m in enumerate(MESI):
        prev_val = results[0]["data"].get(m, 0) or 0
        curr_val = results[1]["data"].get(m, 0) or 0
        chart_data.append({
            "mese": NOMI_MESI[i],
            "mese_num": m,
            f"{year - 1}": prev_val,
            f"{year}": curr_val,
        })

    conn.close()
    return {"year": year, "prev_year": year - 1, "chart_data": chart_data}


@router.get("/stats/anomalie", summary="Anomalie e variazioni significative fornitori")
def stats_anomalie(
    year: int = Query(...),
    soglia_pct: float = Query(30, description="Soglia variazione % per segnalazione"),
):
    """
    Identifica fornitori con variazioni significative anno su anno:
    - Nuovi fornitori (non presenti anno precedente)
    - Fornitori scomparsi (presenti anno prec, non quest'anno)
    - Variazioni > soglia_pct
    """
    conn = _get_conn()
    _ensure_tables(conn)
    cur = conn.cursor()

    # Trova la data piu' recente nell'anno selezionato per confronto stesso periodo
    cur.execute(f"""
        SELECT MAX(f.data_fattura) FROM fe_fatture f
        {_EXCL_JOIN}
        WHERE substr(f.data_fattura, 1, 4) = ? AND f.data_fattura IS NOT NULL
          AND {_EXCL_WHERE}
    """, (str(year),))
    max_row = cur.fetchone()
    max_date_current = max_row[0] if max_row else None
    prev_max_date = str(year - 1) + max_date_current[4:] if max_date_current else None

    def _fornitori_per_anno(y, max_date=None):
        extra = ""
        params = [str(y)]
        if max_date:
            extra = " AND f.data_fattura <= ?"
            params.append(max_date)
        cur.execute(f"""
            SELECT
                CASE WHEN f.fornitore_piva IS NOT NULL AND f.fornitore_piva != '' THEN f.fornitore_piva ELSE f.fornitore_nome END AS chiave,
                f.fornitore_nome,
                ROUND(SUM(COALESCE(f.totale_fattura, 0)), 2) AS totale,
                COUNT(*) AS n_fatture
            FROM fe_fatture f
            {_EXCL_JOIN}
            WHERE f.data_fattura IS NOT NULL
              AND substr(f.data_fattura, 1, 4) = ?
              AND {_EXCL_WHERE}
              {extra}
            GROUP BY chiave
        """, params)
        return {r["chiave"]: dict(r) for r in cur.fetchall()}

    curr = _fornitori_per_anno(year)
    prev = _fornitori_per_anno(year - 1, max_date=prev_max_date)

    anomalie = []

    # Nuovi fornitori (non in anno precedente)
    for k, v in curr.items():
        if k not in prev:
            anomalie.append({
                "tipo": "nuovo",
                "fornitore": v["fornitore_nome"],
                "totale_corrente": v["totale"],
                "totale_precedente": 0,
                "delta_pct": None,
                "n_fatture": v["n_fatture"],
            })
        else:
            p = prev[k]
            if p["totale"] and p["totale"] > 0:
                delta = round((v["totale"] - p["totale"]) / p["totale"] * 100, 1)
                if abs(delta) >= soglia_pct:
                    anomalie.append({
                        "tipo": "aumento" if delta > 0 else "diminuzione",
                        "fornitore": v["fornitore_nome"],
                        "totale_corrente": v["totale"],
                        "totale_precedente": p["totale"],
                        "delta_pct": delta,
                        "n_fatture": v["n_fatture"],
                    })

    # Fornitori scomparsi
    for k, p in prev.items():
        if k not in curr:
            anomalie.append({
                "tipo": "scomparso",
                "fornitore": p["fornitore_nome"],
                "totale_corrente": 0,
                "totale_precedente": p["totale"],
                "delta_pct": -100,
                "n_fatture": 0,
            })

    # Ordina per impatto economico
    anomalie.sort(key=lambda x: abs(x.get("totale_corrente", 0) - x.get("totale_precedente", 0)), reverse=True)

    conn.close()
    return anomalie


# ════════════════════════════════════════════════════════════
# G.3.1b — Override competenza fattura acquisti (Marco 2026-05-16)
# ════════════════════════════════════════════════════════════
# Una fattura datata es. 2 febbraio può essere in realtà di competenza
# gennaio (fornitore non ha fatturato il 31 a causa di una festività).
# Endpoint per impostare/cancellare il mese di competenza override.
# La data_fattura NON viene toccata (resta il dato fiscale).
# ════════════════════════════════════════════════════════════

@router.put(
    "/fatture/{fattura_id}/spalmatura",
    summary="Imposta o cancella la spalmatura competenza di una fattura su N mesi (C1 / G.3.2)",
)
def set_fattura_spalmatura(
    fattura_id: int,
    mesi: int = Body(None, embed=True),
    data_inizio: str = Body(None, embed=True),  # 'YYYY-MM-01'
    current_user=Depends(get_current_user),
):
    """Imposta la spalmatura competenza per il Conto Economico.

    Body:
      - mesi + data_inizio   → imposta `spalmatura_mesi` + `spalmatura_data_inizio`
        L'importo della fattura viene diviso per N e attribuito ai mesi del range
        [data_inizio, data_inizio + mesi).
      - mesi=null e data_inizio=null  → cancella la spalmatura (torna al default
        data_fattura o competenza_anno_mese se valorizzato).

    Esempio: assicurazione annuale del 15/01/2026 da €1.200:
      PUT /contabilita/fe/fatture/456/spalmatura  {"mesi": 12, "data_inizio": "2026-01-01"}
      → CE Gen-Dic 2026 vede € 100/mese sotto ASSICURAZIONI.

    Priorità nel service CE: spalmatura > competenza_anno_mese > data_fattura.
    """
    conn = _get_conn()
    cur = conn.cursor()
    try:
        # Verifica colonne (mig 135 applicata?)
        cols = {r[1] for r in cur.execute("PRAGMA table_info(fe_fatture)").fetchall()}
        if "spalmatura_mesi" not in cols:
            raise HTTPException(
                status_code=503,
                detail="Spalmatura non disponibile su questo DB (mig 135 non applicata)",
            )

        row = cur.execute(
            "SELECT id, data_fattura, spalmatura_mesi, spalmatura_data_inizio "
            "FROM fe_fatture WHERE id = ?",
            (fattura_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Fattura id={fattura_id} non trovata")

        # Cancellazione
        if mesi is None and (data_inizio is None or not str(data_inizio).strip()):
            cur.execute(
                "UPDATE fe_fatture SET spalmatura_mesi=NULL, spalmatura_data_inizio=NULL "
                "WHERE id=?",
                (fattura_id,)
            )
            conn.commit()
            return {"id": fattura_id, "spalmatura_mesi": None, "spalmatura_data_inizio": None,
                    "azione": "spalmatura_rimossa"}

        # Validazione
        if mesi is None or not isinstance(mesi, int) or mesi <= 0 or mesi > 120:
            raise HTTPException(status_code=400,
                detail=f"Parametro 'mesi' invalido: {mesi}. Atteso intero 1..120")
        if not data_inizio or not isinstance(data_inizio, str):
            raise HTTPException(status_code=400,
                detail="Parametro 'data_inizio' obbligatorio (formato YYYY-MM-01)")
        # Normalizzazione: accetta YYYY-MM o YYYY-MM-DD, forza al primo del mese
        di = data_inizio.strip()
        if len(di) == 7 and di[4] == "-":
            di = di + "-01"
        import re as _re
        if not _re.match(r"^\d{4}-\d{2}-01$", di):
            raise HTTPException(status_code=400,
                detail=f"data_inizio invalida: {data_inizio}. Atteso YYYY-MM o YYYY-MM-01")

        cur.execute(
            "UPDATE fe_fatture SET spalmatura_mesi=?, spalmatura_data_inizio=? WHERE id=?",
            (mesi, di, fattura_id)
        )
        conn.commit()
        return {
            "id": fattura_id,
            "spalmatura_mesi": mesi,
            "spalmatura_data_inizio": di,
            "data_fattura": row["data_fattura"],
            "azione": "spalmatura_impostata",
        }
    finally:
        conn.close()


@router.put(
    "/fatture/{fattura_id}/competenza",
    summary="Imposta o cancella la competenza P&L override di una fattura (G.3.1b)",
)
def set_fattura_competenza(
    fattura_id: int,
    anno: int = Body(None, embed=True),
    mese: int = Body(None, embed=True),
    current_user=Depends(get_current_user),
):
    """Imposta il mese di competenza override per il Conto Economico.

    Body:
      - anno+mese valorizzati  → imposta `competenza_anno_mese` = 'YYYY-MM'
      - anno=null e mese=null  → cancella l'override (la fattura torna a usare
        `data_fattura` per la competenza, comportamento di default)

    Esempio: fattura datata 2026-02-02 ma di competenza gennaio:
      PUT /contabilita/fe/fatture/123/competenza   {"anno": 2026, "mese": 1}
      → competenza_anno_mese = '2026-01'

    Cancellazione:
      PUT /contabilita/fe/fatture/123/competenza   {"anno": null, "mese": null}
      → competenza_anno_mese = NULL (usa data_fattura)
    """
    conn = _get_conn()
    cur = conn.cursor()
    try:
        # Verifica che la fattura esista
        row = cur.execute(
            "SELECT id, data_fattura, competenza_anno_mese FROM fe_fatture WHERE id = ?",
            (fattura_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Fattura id={fattura_id} non trovata")

        if anno is None and mese is None:
            # Cancella override
            cur.execute(
                "UPDATE fe_fatture SET competenza_anno_mese = NULL WHERE id = ?",
                (fattura_id,)
            )
            conn.commit()
            return {
                "id": fattura_id,
                "competenza_anno_mese": None,
                "data_fattura": row["data_fattura"],
                "azione": "competenza_rimossa",
            }

        # Validazione anno + mese
        if anno is None or mese is None:
            raise HTTPException(
                status_code=400,
                detail="Devi fornire ENTRAMBI anno e mese, oppure entrambi null per cancellare."
            )
        if not (2020 <= anno <= 2100) or not (1 <= mese <= 12):
            raise HTTPException(
                status_code=400,
                detail=f"anno={anno} o mese={mese} fuori range (anno 2020-2100, mese 1-12)"
            )

        nuovo = f"{anno:04d}-{mese:02d}"
        cur.execute(
            "UPDATE fe_fatture SET competenza_anno_mese = ? WHERE id = ?",
            (nuovo, fattura_id)
        )
        conn.commit()
        return {
            "id": fattura_id,
            "competenza_anno_mese": nuovo,
            "data_fattura": row["data_fattura"],
            "competenza_precedente": row["competenza_anno_mese"],
            "azione": "competenza_impostata",
        }
    finally:
        conn.close()
