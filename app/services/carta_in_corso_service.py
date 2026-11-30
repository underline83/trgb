# Modulo: platform (lettura condivisa del modulo menu_carta) — [core]
# -*- coding: utf-8 -*-
"""
Carta in corso — lettura read-only per gli altri moduli (2026-10-19).

Perché esiste: il PDF dei preventivi (modulo clienti) mostra i dolci della
carta attiva («@dolci_carta» nelle condizioni), così cambia da solo quando
cambia la carta. Regola 4 dei moduli: niente import tra router, il dato
cross-modulo passa da un servizio platform. Questo è quel servizio: legge
menu_editions / menu_dish_publications (foodcost.db, mig 098) e non scrive mai.
"""

from __future__ import annotations

import logging
import re

from app.models.foodcost_db import get_foodcost_connection

logger = logging.getLogger("trgb.carta_in_corso")


def _virgolette(s: str) -> str:
    """"Solero" → “Solero” (le virgolette dritte in carta, curve in stampa)."""
    return re.sub(r'"([^"]+)"', "“\\1”", s)


def _breve(desc: str | None) -> str:
    """Prima frase della descrizione di carta, in minuscolo e senza punto finale:
    «Semifreddo alla vaniglia, … e amaretti. Per l'opera…» → «semifreddo alla
    vaniglia, … e amaretti» (come nel menù gruppi stampato)."""
    d = (desc or "").strip()
    if not d:
        return ""
    frase = re.split(r"(?<=[.!?])\s", d, maxsplit=1)[0].rstrip(".")
    return frase[:1].lower() + frase[1:]


def piatti_sezione(sezione: str) -> list[dict]:
    """Piatti visibili di una sezione della carta in_carta, in ordine:
    [{nome, breve}] (breve = prima frase della descrizione). Lista vuota se
    non c'è una carta in corso o la sezione è vuota."""
    try:
        conn = get_foodcost_connection()
    except Exception:                               # noqa: BLE001
        logger.exception("foodcost.db non raggiungibile")
        return []
    try:
        ed = conn.execute(
            "SELECT id FROM menu_editions WHERE stato = 'in_carta' LIMIT 1"
        ).fetchone()
        if not ed:
            return []
        rows = conn.execute(
            """SELECT COALESCE(NULLIF(TRIM(p.titolo_override), ''), r.menu_name) AS nome,
                      COALESCE(NULLIF(TRIM(p.descrizione_override), ''), r.menu_description) AS descr
               FROM menu_dish_publications p
               LEFT JOIN recipes r ON r.id = p.recipe_id
               WHERE p.edition_id = ? AND p.sezione = ? AND p.is_visible = 1
               ORDER BY p.sort_order, p.id""",
            (ed[0], sezione),
        ).fetchall()
        return [{"nome": _virgolette(r[0].strip()), "breve": _breve(r[1])}
                for r in rows if r[0] and r[0].strip()]
    except Exception:                               # noqa: BLE001 — tabelle assenti su DB vecchi
        logger.exception("Lettura carta in corso fallita")
        return []
    finally:
        conn.close()


def dolci_in_carta() -> list[dict]:
    return piatti_sezione("dolci")


def edizioni() -> list[dict]:
    """Le edizioni della carta che hanno una data d'inizio, dalla più vecchia:
    id, nome, data_inizio, data_fine (None = ancora in corso), stato.
    Serve alle Statistiche per dividere le vendite «per menù» (2026-11-30)."""
    conn = get_foodcost_connection()
    try:
        rows = conn.execute(
            "SELECT id, nome, data_inizio, data_fine, stato FROM menu_editions "
            "WHERE COALESCE(data_inizio, '') <> '' ORDER BY data_inizio, id"
        ).fetchall()
        return [dict(r) for r in rows]
    except Exception as e:  # noqa: BLE001 — tabella assente (modulo menu_carta non attivo)
        logger.warning("edizioni della carta non leggibili: %s", e)
        return []
    finally:
        conn.close()
