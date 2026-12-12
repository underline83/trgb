# @version: v1.1 (2026-12-12) — il menù messo a mano su una prenotazione: dalla libreria o scritto nuovo (mig 270), il nuovo può entrare in libreria; v1.0 (2026-11-29) — menù particolari per data e turno (mig 259)
# -*- coding: utf-8 -*-
"""
Menù particolari — Modulo: prenotazioni — [core]

Marco, 29/11/2026: «se in una data c'è un menù particolare, dopo aver scelto data e ora devi mostrarlo:
"In questa data è possibile scegliere solo questo menù", lo esponi completo di tutto e prezzo, e chiedi
conferma della prenotazione. Se invece in quella data è possibile fare un menù oppure scegliere alla
carta metti entrambe le opzioni».

    modo 'solo'    in quella data e turno si prenota solo con quel menù (il cliente lo conferma)
    modo 'scelta'  menù oppure alla carta: il cliente sceglie

I menù sono quelli della libreria dei preventivi (clienti_menu_template, modulo clienti): qui si leggono
soltanto, con le loro portate e il prezzo a persona. Le portate restano in italiano in tutte le lingue
(Marco 29/11, proposta A): i titoli li traduce il widget.

Lo usano il percorso unico (prenotazioni_inserimento_service, passo «stato»), il widget e il form.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

MODI = ("solo", "scelta")
TURNI = ("pranzo", "cena")


def _tabella(conn) -> bool:
    return bool(conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='prenotazioni_menu_giorni'").fetchone())


def _libreria(menu_id: int) -> Optional[Dict[str, Any]]:
    """Il menù della libreria (modulo clienti, sola lettura)."""
    try:
        from app.services import menu_templates_service
        return menu_templates_service.get_template(int(menu_id))
    except Exception:  # noqa: BLE001
        return None


def prezzo(menu: Dict[str, Any]) -> Dict[str, Any]:
    """Prezzo a persona al netto dello sconto, in numeri: lo scrive il widget nella sua lingua.
    {"persona": 80.0} oppure {"senza_vino": 70.0, "con_vino": 85.0} per il doppio prezzo."""
    sconto = float(menu.get("sconto") or 0)
    if menu.get("pricing_mode") == "corpo" and menu.get("doppio_prezzo"):
        return {"senza_vino": max(0.0, float(menu.get("prezzo_corpo") or 0) - sconto),
                "con_vino": max(0.0, float(menu.get("prezzo_corpo_vino") or 0) - sconto)}
    return {"persona": float(menu.get("prezzo_persona") or 0)}


def prezzo_testo(menu: Dict[str, Any]) -> str:
    p = prezzo(menu)
    eu = lambda x: (f"{x:.2f}".rstrip("0").rstrip(".")).replace(".", ",")  # noqa: E731
    if "persona" in p:
        return f"{eu(p['persona'])} €"
    return f"{eu(p['senza_vino'])} / {eu(p['con_vino'])} €"


def per_il_cliente(menu: Dict[str, Any]) -> Dict[str, Any]:
    """Quello che il cliente vede: nome, descrizione, portate per categoria, prezzo."""
    portate: List[Dict[str, Any]] = []
    for r in menu.get("righe") or []:
        nome = (r.get("name") or "").strip()
        if not nome:
            continue
        portate.append({"categoria": (r.get("category_name") or "").strip() or None, "nome": nome,
                        "descrizione": (r.get("description") or "").strip() or None})
    return {"id": menu.get("id"), "nome": menu.get("nome"), "descrizione": (menu.get("descrizione") or "").strip() or None,
            "portate": portate, "prezzo": prezzo(menu), "prezzo_testo": prezzo_testo(menu)}


def del_turno(conn, data: str, turno: str) -> Optional[Dict[str, Any]]:
    """Il menù particolare di quel giorno e turno, oppure None. {"id", "modo", "note", "menu": {...}}"""
    if not _tabella(conn):
        return None
    r = conn.execute("SELECT id, menu_id, modo, note FROM prenotazioni_menu_giorni WHERE data = ? AND turno = ?",
                     (str(data)[:10], turno)).fetchone()
    if not r:
        return None
    m = _libreria(r["menu_id"])
    if not m:
        return None   # il menù è stato tolto dalla libreria: il giorno torna normale
    return {"id": r["id"], "modo": r["modo"], "note": r["note"], "menu": per_il_cliente(m)}


def elenco(conn, da: Optional[str] = None) -> List[Dict[str, Any]]:
    if not _tabella(conn):
        return []
    righe = conn.execute(
        "SELECT * FROM prenotazioni_menu_giorni WHERE (? IS NULL OR data >= ?) ORDER BY data, turno", (da, da)).fetchall()
    out = []
    for r in righe:
        m = _libreria(r["menu_id"])
        out.append({**dict(r), "menu_nome": (m or {}).get("nome"), "prezzo_testo": prezzo_testo(m) if m else None,
                    "menu_mancante": m is None})
    return out


def salva(conn, data: str, turno: str, menu_id: int, modo: str, note: Optional[str], utente: Optional[str]) -> Dict[str, Any]:
    from datetime import date
    try:
        date.fromisoformat(str(data)[:10])
    except ValueError:
        raise ValueError("data")
    if turno not in TURNI:
        raise ValueError("turno")
    if modo not in MODI:
        raise ValueError("modo")
    if not _libreria(menu_id):
        raise ValueError("menu")
    conn.execute("""
        INSERT INTO prenotazioni_menu_giorni (data, turno, menu_id, modo, note, creato_da)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT (data, turno) DO UPDATE SET menu_id = excluded.menu_id, modo = excluded.modo,
            note = excluded.note, updated_at = datetime('now', 'localtime')
    """, (str(data)[:10], turno, int(menu_id), modo, (note or "").strip() or None, utente))
    conn.commit()
    return del_turno(conn, data, turno) or {}


def togli(conn, riga_id: int) -> bool:
    if not _tabella(conn):
        return False
    cur = conn.execute("DELETE FROM prenotazioni_menu_giorni WHERE id = ?", (int(riga_id),))
    conn.commit()
    return cur.rowcount > 0


def libreria(conn=None) -> List[Dict[str, Any]]:
    """I menù della libreria, per la tendina in Impostazioni."""
    try:
        from app.services import menu_templates_service
        return [{"id": t["id"], "nome": t["nome"], "stagione": t.get("stagione"), "prezzo_testo": prezzo_testo(t)}
                for t in menu_templates_service.lista_templates()]
    except Exception:  # noqa: BLE001
        return []


# ── Il menù di UNA prenotazione, messo a mano dal form (2026-12-12, mig 270) ──────────────────────────
# Marco: «un modo per mettere un menu; magari leggendo sia tra i template dei preventivi che farlo nuovo».
# Sulla prenotazione resta una copia (nome, prezzo, piatti): si può ritoccare senza cambiare la libreria.

def testo_piatti(menu: Dict[str, Any]) -> str:
    """I piatti di un menù della libreria in righe di testo, con la portata come titoletto."""
    righe: List[str] = []
    ultima = None
    for r in menu.get("righe") or []:
        nome = (r.get("name") or "").strip()
        if not nome:
            continue
        cat = (r.get("category_name") or "").strip()
        if cat and cat != ultima:
            if righe:
                righe.append("")
            righe.append(cat.upper())
            ultima = cat
        righe.append(nome)
    return "\n".join(righe)


def libreria_per_form() -> List[Dict[str, Any]]:
    """I menù della libreria coi piatti già in testo: il form li copia sulla prenotazione."""
    try:
        from app.services import menu_templates_service
        out = []
        for t in menu_templates_service.lista_templates():
            m = menu_templates_service.get_template(int(t["id"])) or t
            out.append({"id": t["id"], "nome": t["nome"], "stagione": t.get("stagione"),
                        "prezzo_testo": prezzo_testo(m), "testo": testo_piatti(m)})
        return out
    except Exception:  # noqa: BLE001
        return []


def righe_da_testo(testo: Optional[str]) -> List[Dict[str, Any]]:
    """Il contrario di testo_piatti: una riga TUTTA MAIUSCOLA è la portata, le altre sono i piatti."""
    righe: List[Dict[str, Any]] = []
    cat = None
    for r in (testo or "").splitlines():
        r = r.strip()
        if not r:
            continue
        if r == r.upper() and any(ch.isalpha() for ch in r):
            cat = r.capitalize()
            continue
        righe.append({"name": r, "category_name": cat, "price": 0})
    return righe


def salva_in_libreria(menu: Dict[str, Any]) -> Optional[int]:
    """Il menù scritto nuovo entra anche nella libreria dei preventivi (Marco 2026-12-12: «se li salvasse, ci sta»).
    Ritorna l'id del menù di libreria. Apre la sua connessione: chiamarla PRIMA di scrivere sulla prenotazione."""
    import re
    from app.services import menu_templates_service
    nome = (menu.get("nome") or "").strip()
    if not nome:
        return None
    m = re.search(r"\d+(?:[.,]\d+)?", menu.get("prezzo") or "")
    prezzo_n = float(m.group(0).replace(",", ".")) if m else 0.0
    t = menu_templates_service.crea_template(
        {"nome": nome, "prezzo_persona": prezzo_n, "pricing_mode": "corpo", "prezzo_corpo": prezzo_n},
        righe=righe_da_testo(menu.get("testo")))
    return int(t["id"]) if t else None


def _colonne_menu(conn) -> bool:
    return "menu_testo" in {r[1] for r in conn.execute("PRAGMA table_info(clienti_prenotazioni)")}


def metti_su_prenotazione(conn, pren_id: int, menu: Optional[Dict[str, Any]]) -> None:
    """Scrive (o toglie, se manca il nome) il menù sulla prenotazione. Non fa commit.
    menu = {"template_id", "nome", "prezzo", "testo"}. Solleva ValueError("menu") se il menù di libreria non c'è."""
    if not _colonne_menu(conn):
        raise ValueError("migrazione 270 non ancora eseguita")
    pulito = lambda v: (str(v).strip() or None) if v is not None else None  # noqa: E731
    nome = pulito((menu or {}).get("nome"))
    if not nome:
        conn.execute("UPDATE clienti_prenotazioni SET menu_template_id = NULL, menu_nome = NULL, menu_testo = NULL, "
                     "menu_prezzo = NULL WHERE id = ?", (int(pren_id),))
        return
    tid = menu.get("template_id")
    if tid and not _libreria(int(tid)):
        raise ValueError("menu")
    conn.execute("UPDATE clienti_prenotazioni SET menu_template_id = ?, menu_nome = ?, menu_testo = ?, menu_prezzo = ? "
                 "WHERE id = ?", (int(tid) if tid else None, nome[:120], pulito(menu.get("testo")),
                                  (pulito(menu.get("prezzo")) or "")[:60] or None, int(pren_id)))


def scelta_valida(info: Optional[Dict[str, Any]], scelta: Optional[str]) -> Optional[str]:
    """Il menù che va sulla prenotazione dato quello che ha scelto chi prenota.
    Ritorna 'menu', 'carta' o None (nessun menù particolare quel turno)."""
    if not info:
        return None
    s = (scelta or "").strip().lower()
    if s in ("menu", "carta"):
        return s
    return None
