# @version: v1.0 — accesso dell'utente di un dipendente dimesso (2026-12-11, mig 267)
# -*- coding: utf-8 -*-
"""
Accesso dei dimessi — che cosa può fare l'utente collegato a un dipendente non più attivo.

Modulo: platform (auth + M.G) — legge in sola lettura l'anagrafica del modulo dipendenti
Classificazione: [core]

LA REGOLA (decisione di Marco, 11/12/2026)
------------------------------------------
- Dipendente ATTIVO                          → accesso «pieno» (il suo ruolo, come sempre).
- Dipendente dimesso CON data di dimissione  → per N mesi dalla data l'utente entra ma può
  solo leggere e scaricare le PROPRIE buste paga («solo_buste»); tutto il resto è 403.
  Passati gli N mesi → «spento»: non entra più (l'utente non si cancella: se il dipendente
  torna attivo, torna com'era).
- Dipendente disattivato SENZA data          → «spento» subito. Sono quelli disattivati
  prima dell'11/12/2026: la regola non è retroattiva. Per riaprire a uno di loro le buste
  basta scrivergli la data di dimissione in anagrafica.
- Admin e superadmin non sono mai toccati (non ci si chiude fuori da soli); un utente
  non collegato a un dipendente nemmeno.

N = `dimessi_mesi_buste_paga` in dipendenti_settings (Dipendenti › Impostazioni), non nel codice.

DOVE SCATTA: in `auth_service.get_current_user` (ogni richiesta autenticata) e al login.
Se il modulo dipendenti non c'è (DB o colonna assenti) non si blocca nessuno.
"""

from __future__ import annotations

import calendar
import sqlite3
from datetime import date
from typing import Any, Dict, Optional

from app.utils.locale_data import locale_data_path

PIENO = "pieno"
SOLO_BUSTE = "solo_buste"
SPENTO = "spento"

SETTING_MESI = "dimessi_mesi_buste_paga"
MESI_DEFAULT_FALLBACK = 6          # ultima difesa: il valore vero sta in dipendenti_settings

RUOLI_MAI_BLOCCATI = ("admin", "superadmin")

MSG_SPENTO = "Accesso non più attivo. Per le tue buste paga contatta l'amministrazione."
MSG_SOLO_BUSTE = "Il tuo accesso è limitato alle tue buste paga."

_PIENO = {"stato": PIENO, "fino": None}


def _piu_mesi(d: date, mesi: int) -> date:
    """d + mesi, col giorno accorciato a fine mese (31/08 + 6 = 28/02)."""
    m = d.month - 1 + mesi
    anno, mese = d.year + m // 12, m % 12 + 1
    return date(anno, mese, min(d.day, calendar.monthrange(anno, mese)[1]))


def _conn() -> Optional[sqlite3.Connection]:
    path = locale_data_path("dipendenti.sqlite3")
    try:
        if not path.exists():
            return None
        return sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=5)
    except Exception:
        return None


def mesi_buste_paga(conn: Optional[sqlite3.Connection] = None) -> int:
    """Per quanti mesi dalla dimissione restano leggibili le buste paga."""
    chiudi = conn is None
    conn = conn or _conn()
    if conn is None:
        return MESI_DEFAULT_FALLBACK
    try:
        row = conn.execute(
            "SELECT value FROM dipendenti_settings WHERE key = ?", (SETTING_MESI,)
        ).fetchone()
        n = int(row[0]) if row is not None else MESI_DEFAULT_FALLBACK
        return n if n >= 0 else MESI_DEFAULT_FALLBACK
    except Exception:
        return MESI_DEFAULT_FALLBACK
    finally:
        if chiudi:
            conn.close()


def stato_dipendente(dipendente_id, oggi: Optional[date] = None) -> Dict[str, Any]:
    """{"stato": pieno | solo_buste | spento, "fino": 'AAAA-MM-GG' | None} per un dipendente."""
    try:
        dip_id = int(dipendente_id)
    except (TypeError, ValueError):
        return dict(_PIENO)
    conn = _conn()
    if conn is None:
        return dict(_PIENO)
    try:
        try:
            row = conn.execute(
                "SELECT attivo, data_dimissione FROM dipendenti WHERE id = ?", (dip_id,)
            ).fetchone()
        except sqlite3.OperationalError:
            return dict(_PIENO)          # colonna non ancora migrata: nessun blocco
        if row is None or row[0]:
            return dict(_PIENO)          # attivo (o collegamento a un id che non c'è più)
        data = (row[1] or "").strip()
        if not data:
            return {"stato": SPENTO, "fino": None}
        try:
            dimesso_il = date.fromisoformat(data[:10])
        except ValueError:
            return {"stato": SPENTO, "fino": None}
        fino = _piu_mesi(dimesso_il, mesi_buste_paga(conn))
        oggi = oggi or date.today()
        if oggi <= fino:
            return {"stato": SOLO_BUSTE, "fino": fino.isoformat()}
        return {"stato": SPENTO, "fino": fino.isoformat()}
    finally:
        conn.close()


def stato_utente(role: Optional[str], dipendente_id) -> Dict[str, Any]:
    """Stato d'accesso di un utente: guarda il ruolo e il dipendente collegato."""
    if role in RUOLI_MAI_BLOCCATI or not dipendente_id:
        return dict(_PIENO)
    return stato_dipendente(dipendente_id)


def percorso_permesso(metodo: str, percorso: str, username: str) -> bool:
    """Che cosa può chiamare un utente «solo_buste».

    Le sue buste paga (elenco + PDF), il rinnovo della sessione, il PIN di sezione
    (la pagina delle buste lo richiede) e il cambio del PROPRIO PIN. Nient'altro.
    """
    metodo = (metodo or "").upper()
    p = (percorso or "").rstrip("/")
    if metodo in ("GET", "HEAD"):
        if p == "/dipendenti/mie-buste-paga":
            return True
        if p.startswith("/dipendenti/mie-buste-paga/") and p.endswith("/pdf"):
            return True
    if metodo == "POST" and p in ("/auth/refresh", "/auth/verifica-pin"):
        return True
    if metodo == "PUT" and p == f"/auth/users/{username}/password":
        return True
    return False
