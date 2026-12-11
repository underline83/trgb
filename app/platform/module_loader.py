# @version: v1.2 — lavori periodici a caldo (2026-12-11); v1.1 «portiere» sui router (2026-12-09); v1.0 R8b (2026-05-02)
# -*- coding: utf-8 -*-
"""
TRGB Module Loader — Feature flags per locale (R8 architettura modulare).

Al boot del backend, legge:
  - locali/<TRGB_LOCALE>/moduli_attivi.json   → quali moduli attivare
  - core/moduli/<id>/module.json              → mapping router_file → module_id

Espone:
  - is_module_active(module_id)         → bool
  - is_router_active(router_file_name)  → bool (usato da main.py per filtrare include_router)
  - get_active_modules()                → set[str]
  - get_module_info()                   → dict diagnostico per GET /system/modules
  - boot_banner()                       → stringa log al boot

Backward-compat assoluta:
  - Se moduli_attivi.json ha "*" o file mancante → tutti i moduli attivi.
  - Modulo "platform" è SEMPRE attivo (infrastruttura, non vendibile).
  - Router senza mapping in nessun module.json → default attivo (per non rompere
    nulla durante la transizione: si aggiunge alla mappa quando si scopre).

Performance: la mappa router→modulo e l'elenco dei moduli si leggono una volta
(lru_cache). I moduli ATTIVI invece si rileggono da soli quando cambia
moduli_attivi.json (v1.1): a ogni chiamata si guarda solo data e misura del file.

Moduli a caldo (v1.1, 2026-12-09 — Fase 1 di docs/spec_console_centrale.md):
  - dipendenze_per(router_file) → il «portiere» da appendere a include_router:
    a ogni richiesta chiede se il modulo del router è attivo ADESSO.
  - TRGB_MODULI_PORTIERE = registra (default) | blocca | off
      off      → nessun portiere: tutto come la v1.0.
      registra → i router si montano come prima (solo i moduli attivi all'avvio);
                 il portiere conta e scrive nel log cosa AVREBBE bloccato, e lascia passare.
      blocca   → si montano TUTTI i router; il portiere risponde 404 a quelli di un
                 modulo spento. Accendere/spegnere un modulo vale subito, senza riavvio.
  - Lavori periodici (promemoria, recuperi, scarichi notturni) — v1.2, 2026-12-11:
    ogni giro chiama lavoro_fermo(router) e a modulo spento non fa niente. In modo
    «blocca» main.py li avvia tutti (router_da_montare), così un modulo acceso a
    caldo li ha già; in «registra»/«off» partono come prima, solo se il modulo è
    attivo all'avvio.

Modulo: platform/loader.
"""
from __future__ import annotations

import json
import os
import logging
from functools import lru_cache
from pathlib import Path
from typing import FrozenSet

# v1.1 — FastAPI serve solo al portiere. Import in cima al file e NON dentro la
# funzione: con «from __future__ import annotations» FastAPI risolve «request: Request»
# guardando i nomi del modulo; se Request fosse locale lo prenderebbe per un parametro
# della query e ogni richiesta risponderebbe 422 (trovato dalle prove, 2026-12-09).
try:
    from fastapi import Depends, HTTPException, Request
except ImportError:  # il loader resta usabile negli script senza FastAPI
    Depends = HTTPException = Request = None

_REPO_ROOT = Path(__file__).resolve().parents[2]
_log = logging.getLogger("trgb.module_loader")


def _current_locale() -> str:
    """Default 'tregobbi' per backward compat con osteria di Marco."""
    return os.environ.get("TRGB_LOCALE", "tregobbi").strip() or "tregobbi"


@lru_cache(maxsize=1)
def _all_module_ids() -> FrozenSet[str]:
    """Tutti i moduli (id) definiti in core/moduli/. Include 'platform'."""
    core_moduli = _REPO_ROOT / "core" / "moduli"
    if not core_moduli.exists():
        # Pre-R8a: la cartella non esiste ancora → fallback a "platform" only
        # (in pratica significa: nessun modulo vendibile noto, ma platform esiste sempre)
        return frozenset({"platform"})
    found = set()
    for p in core_moduli.iterdir():
        if p.is_dir() and (p / "module.json").exists():
            found.add(p.name)
    if "platform" not in found:
        found.add("platform")
    return frozenset(found)


# v1.1 — cache dei moduli attivi legata al file: (locale, data in ns, misura) → insieme.
# Una stat a chiamata (microsecondi); il JSON si rilegge solo quando il file cambia.
_attivi_cache: dict = {"chiave": None, "valore": None}


def _moduli_attivi_file() -> Path:
    return _REPO_ROOT / "locali" / _current_locale() / "moduli_attivi.json"


def get_active_modules() -> FrozenSet[str]:
    """
    Ritorna l'insieme di id moduli attivi per il locale corrente.
    Sempre include 'platform'. Si aggiorna da solo quando cambia moduli_attivi.json.
    """
    f = _moduli_attivi_file()
    try:
        st = f.stat()
        chiave = (str(f), st.st_mtime_ns, st.st_size)
    except OSError:
        chiave = (str(f), None, None)
    if _attivi_cache["chiave"] == chiave and _attivi_cache["valore"] is not None:
        return _attivi_cache["valore"]
    try:
        valore = _leggi_moduli_attivi(f)
    except ValueError as e:
        # File illeggibile (es. letto a metà mentre viene riscritto).
        # A caldo NON si torna a «tutto attivo»: resta l'elenco di prima finché
        # il file non cambia di nuovo. Solo al primo avvio vale il default della v1.0.
        if _attivi_cache["valore"] is not None:
            _log.warning("moduli_attivi.json non leggibile (%s) — tengo l'elenco di prima", e)
            _attivi_cache["chiave"] = chiave
            return _attivi_cache["valore"]
        _log.warning("moduli_attivi.json non leggibile all'avvio (%s) — default '*'", e)
        valore = _all_module_ids()
    _attivi_cache["chiave"] = chiave
    _attivi_cache["valore"] = valore
    return valore


def _leggi_moduli_attivi(f: Path) -> FrozenSet[str]:
    locale = _current_locale()

    if not f.exists():
        # Default backward-compat: tutto attivo
        return _all_module_ids()

    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        moduli = data.get("moduli", ["*"])
    except Exception as e:
        raise ValueError(f"locale={locale}: {e}") from e

    if not isinstance(moduli, list) or "*" in moduli:
        return _all_module_ids()

    # Lista esplicita: aggiungi sempre platform
    return frozenset(moduli) | {"platform"}


@lru_cache(maxsize=1)
def get_router_to_module_map() -> dict:
    """
    Mappa router_file_name → module_id costruita leggendo core/moduli/<id>/module.json.
    Esempio: {'vini_router': 'vini', 'foodcost_router': 'ricette', ...}
    """
    mapping = {}
    core_moduli = _REPO_ROOT / "core" / "moduli"
    if not core_moduli.exists():
        return mapping

    for module_dir in sorted(core_moduli.iterdir()):
        if not module_dir.is_dir():
            continue
        manifest = module_dir / "module.json"
        if not manifest.exists():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception as e:
            _log.warning("module.json non leggibile in %s (%s) — skip", module_dir.name, e)
            continue
        module_id = data.get("id") or module_dir.name
        for router_file in data.get("router_files", []):
            if router_file in mapping and mapping[router_file] != module_id:
                _log.warning(
                    "router '%s' assegnato a 2 moduli (%s, %s) — vince il primo",
                    router_file, mapping[router_file], module_id,
                )
            else:
                mapping[router_file] = module_id

    return mapping


def is_module_active(module_id: str) -> bool:
    """True se il modulo è attivo per il locale corrente. Platform sempre True."""
    if module_id == "platform":
        return True
    return module_id in get_active_modules()


def is_router_active(router_file_name: str) -> bool:
    """
    True se il router è associato a un modulo attivo.
    Router senza mapping (non classificato in nessun module.json): default True
    (per non rompere durante la transizione R8a→R8b).
    """
    mapping = get_router_to_module_map()
    module_id = mapping.get(router_file_name)
    if module_id is None:
        return True  # Default safe: monta tutto quello che non è esplicitamente classificato
    return is_module_active(module_id)


@lru_cache(maxsize=1)
def get_frontend_menu_keys_map() -> dict:
    """
    Mappa module_id → frontend_menu_key (chiave in MODULES_MENU del frontend).
    Es. {'vini': 'vini', 'cassa': 'vendite', 'task_manager': 'tasks'}.
    Moduli con frontend_menu_key=None o assente non hanno voce menu top-level.
    """
    out = {}
    core_moduli = _REPO_ROOT / "core" / "moduli"
    if not core_moduli.exists():
        return out
    for module_dir in core_moduli.iterdir():
        if not module_dir.is_dir():
            continue
        manifest = module_dir / "module.json"
        if not manifest.exists():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception:
            continue
        module_id = data.get("id") or module_dir.name
        key = data.get("frontend_menu_key")
        if key:
            out[module_id] = key
    return out


def get_module_info() -> dict:
    """Info diagnostiche per GET /system/modules. Consumato da R8c useActiveModules."""
    locale = _current_locale()
    active = sorted(get_active_modules())
    all_modules = sorted(_all_module_ids())
    inactive = [m for m in all_modules if m not in active]
    mapping = get_router_to_module_map()
    fmk_map = get_frontend_menu_keys_map()
    # Chiavi frontend dei moduli ATTIVI (per filtro MODULES_MENU lato R8c)
    active_frontend_keys = sorted({fmk_map[m] for m in active if m in fmk_map})
    return {
        "locale": locale,
        "active": active,
        "inactive": inactive,
        "all_modules": all_modules,
        "wildcard": set(active) == set(all_modules),
        "router_count_total": len(mapping),
        "router_count_active": sum(1 for r, m in mapping.items() if is_module_active(m)),
        "frontend_menu_keys": active_frontend_keys,  # R8c
        "frontend_menu_keys_map": fmk_map,           # debug/diagnostic
        "portiere": get_portiere_info(),             # v1.1 moduli a caldo
    }


def boot_banner() -> str:
    """Stringa pronta per log/print al boot del backend."""
    info = get_module_info()
    if info["wildcard"]:
        return (
            f"module_loader — locale={info['locale']} "
            f"moduli attivi=ALL ({len(info['all_modules'])} totali, "
            f"{info['router_count_total']} router classificati)"
        )
    return (
        f"module_loader — locale={info['locale']} "
        f"attivi=[{','.join(info['active'])}] "
        f"inattivi=[{','.join(info['inactive']) or '-'}] "
        f"router_montati={info['router_count_active']}/{info['router_count_total']}"
    )


def reset_cache() -> None:
    """Resetta tutte le cache (utile per test o config reload)."""
    _all_module_ids.cache_clear()
    _attivi_cache["chiave"] = None
    _attivi_cache["valore"] = None
    get_router_to_module_map.cache_clear()
    get_frontend_menu_keys_map.cache_clear()
    _portiere_visti.clear()


# ─────────────────────────────────────────────────────────────────────────────
# v1.1 — Il «portiere»: moduli a caldo
# ─────────────────────────────────────────────────────────────────────────────
MODI_PORTIERE = ("off", "registra", "blocca")
_portiere_visti: dict = {}  # modulo → {"volte": n, "ultimo": "GET /percorso"}


def modo_portiere() -> str:
    """off | registra | blocca (env TRGB_MODULI_PORTIERE, default registra)."""
    modo = os.environ.get("TRGB_MODULI_PORTIERE", "registra").strip().lower() or "registra"
    if modo not in MODI_PORTIERE:
        _log.warning("TRGB_MODULI_PORTIERE=%r non valido — uso 'registra'", modo)
        return "registra"
    return modo


def router_da_montare(router_file_name: str) -> bool:
    """
    True se main.py deve montare il router.
    off/registra: come la v1.0 (solo se il modulo è attivo all'avvio).
    blocca: sempre — poi decide il portiere a ogni richiesta.
    """
    if modo_portiere() == "blocca":
        return True
    return is_router_active(router_file_name)


def dipendenze_per(router_file_name: str) -> list:
    """
    Le dipendenze da appendere a include_router per questo router.
    Lista vuota se non serve nessun portiere: modo off, router della platform,
    router non classificato in nessun module.json (default attivo, come la v1.0).
    """
    if modo_portiere() == "off":
        return []
    module_id = get_router_to_module_map().get(router_file_name)
    if module_id is None or module_id == "platform":
        return []

    if Depends is None:  # FastAPI non installato (script fuori dal backend): nessun portiere
        return []

    # async di proposito: una dipendenza «def» FastAPI la manda in un thread a ogni richiesta.
    async def _portiere(request: Request) -> None:
        if is_module_active(module_id):
            return
        visto = _portiere_visti.setdefault(module_id, {"volte": 0, "ultimo": ""})
        visto["volte"] += 1
        visto["ultimo"] = f"{request.method} {request.url.path}"
        if modo_portiere() == "blocca":
            raise HTTPException(
                status_code=404,
                detail={"codice": "modulo_non_attivo", "modulo": module_id},
            )
        if visto["volte"] == 1:  # una riga sola per modulo: il conto intero è in /system/modules
            _log.warning(
                "portiere (solo registro): il modulo '%s' è spento, avrei bloccato %s",
                module_id, visto["ultimo"],
            )

    return [Depends(_portiere)]


def lavoro_fermo(router_file_name: str) -> bool:
    """
    Per i lavori periodici (thread avviati da main.py): in cima a ogni giro
        if lavoro_fermo("x_router"): continue
    Modulo attivo → False subito, il giro lavora come sempre.
    Modulo spento → aspetta TRGB_MODULI_PAUSA_SPENTO secondi (default 60) e torna
    True: il giro non fa niente e ricontrolla. Così un modulo riacceso riparte da
    solo entro la pausa, e uno spento smette di mandare promemoria e scarichi.
    """
    if is_router_active(router_file_name):
        return False
    try:
        pausa = float(os.environ.get("TRGB_MODULI_PAUSA_SPENTO", "60") or 60)
    except ValueError:
        pausa = 60.0
    if pausa > 0:
        import time
        time.sleep(pausa)
    return True


def get_portiere_info() -> dict:
    """Stato del portiere per GET /system/modules."""
    return {"modo": modo_portiere(), "avrebbe_bloccato": {m: dict(v) for m, v in _portiere_visti.items()}}
    get_frontend_menu_keys_map.cache_clear()
