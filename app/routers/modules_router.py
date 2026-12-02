"""
TRGB — Modules Router

Permessi moduli e sotto-moduli per ruolo.
GET  /settings/modules   — stato moduli con sotto-moduli (tutti gli utenti autenticati)
PUT  /settings/modules   — aggiorna permessi moduli + sotto-moduli (solo admin)
"""

import json
import hashlib
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional

from app.services.auth_service import get_current_user, is_admin
from app.utils.locale_data import locale_data_path

router = APIRouter(prefix="/settings/modules", tags=["modules"])

# R6.5 push 3 — path tenant-aware via locale_data_path() (no più hardcoded
# app/data/). modules.json e i runtime sono dati di locale (configurazione
# permessi specifica del ristorante), vivono in locali/<TRGB_LOCALE>/data/.
# modules.json = seed tracciato in git (default ruoli)
# modules.runtime.json = stato effettivo, NON tracciato (sopravvive ai push)
# modules.runtime.meta.json = hash del seed applicato al runtime (per auto-sync)
MODULES_SEED_FILE = locale_data_path("modules.json")
MODULES_FILE = locale_data_path("modules.runtime.json")
MODULES_META_FILE = locale_data_path("modules.runtime.meta.json")
VALID_ROLES = {
    "superadmin", "admin", "contabile",
    "chef", "sous_chef", "commis",
    "sommelier", "capo_sala", "sala", "viewer",
}


def _seed_hash() -> Optional[str]:
    """Hash SHA-256 del contenuto del seed, None se manca."""
    if not MODULES_SEED_FILE.exists():
        return None
    try:
        h = hashlib.sha256()
        with open(MODULES_SEED_FILE, "rb") as f:
            h.update(f.read())
        return h.hexdigest()
    except Exception:
        return None


def _read_applied_hash() -> Optional[str]:
    if not MODULES_META_FILE.exists():
        return None
    try:
        with open(MODULES_META_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("seed_hash")
    except Exception:
        return None


def _write_applied_hash(h: Optional[str]) -> None:
    MODULES_META_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MODULES_META_FILE, "w", encoding="utf-8") as f:
        json.dump({"seed_hash": h}, f, indent=2)

# Struttura default — usata se modules.json non esiste (es. primo deploy, file perso)
# Aggiornata 2026-04-14 — Allineata al seed con matrice ruoli definita da Marco (sessione 39)
DEFAULT_MODULES = [
    {
        "key": "vini", "label": "Gestione Vini", "icon": "\U0001f377",
        "description": "Carta vini, magazzino, vendite, impostazioni",
        "roles": ["superadmin", "admin", "sommelier", "capo_sala", "sala"],
        "sub": [
            {"key": "carta",     "label": "Carta dei Vini", "roles": ["superadmin", "admin", "sommelier", "capo_sala", "sala"]},
            {"key": "vendite",   "label": "Vendite",        "roles": ["superadmin", "admin", "sommelier", "capo_sala", "sala"]},
            {"key": "magazzino", "label": "Cantina",        "roles": ["superadmin", "admin", "sommelier", "capo_sala", "sala"]},
            {"key": "dashboard", "label": "Dashboard",      "roles": ["superadmin", "admin", "sommelier", "capo_sala", "sala"]},
            {"key": "ipratico",  "label": "iPratico Sync",  "roles": ["superadmin", "admin", "sommelier"]},
            {"key": "settings",  "label": "Impostazioni",   "roles": ["superadmin", "admin", "sommelier"]},
        ],
    },
    {
        "key": "acquisti", "label": "Gestione Acquisti", "icon": "\U0001f4e6",
        "description": "Fatture XML, fornitori, dashboard acquisti, categorie",
        "roles": ["superadmin", "admin", "contabile"],
        "sub": [
            {"key": "dashboard",    "label": "Dashboard",    "roles": ["superadmin", "admin", "contabile"]},
            {"key": "fatture",      "label": "Fatture",      "roles": ["superadmin", "admin", "contabile"]},
            {"key": "fornitori",    "label": "Fornitori",    "roles": ["superadmin", "admin", "contabile"]},
            {"key": "proforme",     "label": "Pro-forme",    "roles": ["superadmin", "admin"]},
            {"key": "impostazioni", "label": "Impostazioni", "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "ricette", "label": "Gestione Cucina", "icon": "\U0001f4d8",
        "description": "Archivio ricette, food cost, ingredienti",
        "roles": ["superadmin", "admin", "chef", "sala", "sommelier", "capo_sala"],
        "sub": [
            {"key": "archivio",    "label": "Archivio",             "roles": ["superadmin", "admin", "chef"]},
            {"key": "ingredienti", "label": "Ingredienti",          "roles": ["superadmin", "admin", "chef"]},
            {"key": "matching",    "label": "Matching",             "roles": ["superadmin", "admin"]},
            {"key": "dashboard",   "label": "Dashboard",            "roles": ["superadmin", "admin", "chef"]},
            # Produzioni e codice lotto (2026-11-26, Marco: «admin, chef, sous chef e commis leggono e scrivono»)
            {"key": "produzioni",  "label": "Produzioni e lotti",   "roles": ["superadmin", "admin", "chef", "sous_chef", "commis"]},
            {"key": "settings",    "label": "Impostazioni",         "roles": ["superadmin", "admin"]},
        ],
    },
    {
        # NUOVO modulo top-level "Selezioni del Giorno" — accorpa Macellaio + Salumi + Formaggi + Pescato.
        # Sostituisce le sub omonime sotto `ricette` (sessione 50, refactor pagina unica /selezioni).
        "key": "selezioni", "label": "Selezioni del Giorno", "icon": "\U0001f37d\ufe0f",
        "description": "Macellaio, salumi, formaggi e pescato del giorno per la sala",
        "roles": ["superadmin", "admin", "chef", "sous_chef", "sala", "sommelier", "capo_sala"],
        "sub": [
            {"key": "macellaio", "label": "Macellaio", "roles": ["superadmin", "admin", "chef", "sous_chef", "sala", "sommelier", "capo_sala"]},
            {"key": "salumi",    "label": "Salumi",    "roles": ["superadmin", "admin", "chef", "sous_chef", "sala", "sommelier", "capo_sala"]},
            {"key": "formaggi",  "label": "Formaggi",  "roles": ["superadmin", "admin", "chef", "sous_chef", "sala", "sommelier", "capo_sala"]},
            {"key": "pescato",   "label": "Pescato",   "roles": ["superadmin", "admin", "chef", "sous_chef", "sala", "sommelier", "capo_sala"]},
        ],
    },
    {
        "key": "vendite", "label": "Gestione Vendite", "icon": "\U0001f4b5",
        "description": "Corrispettivi, chiusure cassa, dashboard vendite",
        "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"],
        "sub": [
            {"key": "fine-turno",   "label": "Chiusura Turno", "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"]},
            {"key": "chiusure",     "label": "Lista Chiusure", "roles": ["superadmin", "admin"]},
            {"key": "riepilogo",    "label": "Riepilogo",      "roles": ["superadmin", "admin", "contabile"]},
            {"key": "dashboard",    "label": "Dashboard",      "roles": ["superadmin", "admin", "contabile"]},
            {"key": "impostazioni", "label": "Impostazioni",   "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "flussi-cassa", "label": "Flussi di Cassa", "icon": "\U0001f3e6",
        "description": "Conti correnti, carta di credito, contanti, mance",
        "roles": ["superadmin", "admin", "contabile", "sala", "sommelier", "capo_sala", "chef"],
        "sub": [
            {"key": "dashboard",    "label": "Dashboard",        "roles": ["superadmin", "admin", "contabile"]},
            {"key": "cc",           "label": "Conti Correnti",   "roles": ["superadmin", "admin", "contabile"]},
            {"key": "crossref",     "label": "Riconciliazione",  "roles": ["superadmin", "admin", "contabile"]},
            {"key": "carta",        "label": "Carta di Credito", "roles": ["superadmin", "admin", "contabile"]},
            {"key": "contanti",     "label": "Contanti",         "roles": ["superadmin", "admin"]},
            {"key": "mance",        "label": "Mance",            "roles": ["superadmin", "admin", "contabile", "sala", "sommelier", "capo_sala", "chef"]},
            {"key": "impostazioni", "label": "Impostazioni",     "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "controllo-gestione", "label": "Controllo di Gestione", "icon": "\U0001f3af",
        "description": "Panorama finanziario unificato \u2014 vendite, acquisti, banca, scadenze, margine",
        "roles": ["superadmin", "admin", "contabile"],
        "sub": [
            {"key": "dashboard",   "label": "Dashboard",   "roles": ["superadmin", "admin", "contabile"]},
            {"key": "uscite",      "label": "Scadenzario", "roles": ["superadmin", "admin", "contabile"]},
            {"key": "confronto",   "label": "Confronto",   "roles": ["superadmin", "admin", "contabile"]},
            {"key": "spese-fisse", "label": "Spese Fisse", "roles": ["superadmin", "admin", "contabile"]},
        ],
    },
    {
        "key": "statistiche", "label": "Statistiche", "icon": "\U0001f4c8",
        "description": "Analisi vendite iPratico, categorie, prodotti, trend",
        "roles": ["superadmin", "admin"],
        "sub": [
            {"key": "dashboard", "label": "Cucina",            "roles": ["superadmin", "admin"]},
            {"key": "coperti",   "label": "Coperti & Incassi", "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "dipendenti", "label": "Dipendenti", "icon": "\U0001f465",
        "description": "Personale, buste paga, turni, scadenze documenti, costi",
        "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "chef", "contabile"],
        "sub": [
            {"key": "anagrafica",   "label": "Anagrafica",   "roles": ["superadmin", "admin"]},
            {"key": "buste-paga",   "label": "Buste Paga",   "roles": ["superadmin", "admin"]},
            {"key": "turni",        "label": "Turni",        "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "chef", "contabile"]},
            {"key": "scadenze",     "label": "Scadenze",     "roles": ["superadmin", "admin"]},
            # Candidati (2026-10-16): CV di persone esterne → solo admin.
            {"key": "candidati",    "label": "Candidati",    "roles": ["superadmin", "admin"]},
            {"key": "costi",        "label": "Costi",        "roles": ["superadmin", "admin"]},
            {"key": "impostazioni", "label": "Impostazioni", "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "prenotazioni", "label": "Prenotazioni", "icon": "\U0001f4c5",
        "description": "Planning giornaliero, gestione prenotazioni, tavoli",
        "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala"],
        "sub": [
            {"key": "planning",     "label": "Planning",      "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala"]},
            {"key": "mappa",        "label": "Mappa Tavoli",  "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala"]},
            {"key": "settimana",    "label": "Settimana",     "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala"]},
            {"key": "tavoli",       "label": "Editor Tavoli", "roles": ["superadmin", "admin"]},
            {"key": "impostazioni", "label": "Impostazioni",  "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "clienti", "label": "Gestione Clienti", "icon": "\U0001f91d",
        "description": "Anagrafica clienti, CRM, tag, note, import TheFork",
        "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"],
        "sub": [
            {"key": "lista",        "label": "Anagrafica",   "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"]},
            {"key": "prenotazioni", "label": "Prenotazioni", "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"]},
            {"key": "preventivi",   "label": "Preventivi",   "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"]},
            # Posta e WhatsApp del locale (2026-11-24, Marco: admin + capo sala). Il backend
            # segue questa matrice (permessi.richiede_sotto_modulo): si cambia da Impostazioni.
            {"key": "posta",        "label": "Posta",        "roles": ["superadmin", "admin", "capo_sala"]},
            # Casella personale (2026-12-02, Marco): chi può collegare e leggere in TRGB la PROPRIA
            # casella aziendale (marco@…). Nasce per admin; si allarga agli altri ruoli da qui.
            {"key": "posta_mia",    "label": "Posta · casella personale", "roles": ["superadmin", "admin"]},
            # PEC (2026-12-02, Marco): stessa pagina Posta ma tenuta a parte per il valore legale.
            # Chi ha la Posta NON vede le PEC se non ha anche questa voce: nasce per soli admin.
            {"key": "posta_pec",    "label": "Posta · PEC",  "roles": ["superadmin", "admin"]},
            {"key": "whatsapp",     "label": "WhatsApp",     "roles": ["superadmin", "admin", "capo_sala"]},
            # Scrivere ai clienti dalla pagina WhatsApp (via YCloud, entro 24 ore): voce a parte,
            # così si può dare la lettura a uno e la scrittura a un altro (Marco, 24/11).
            {"key": "whatsapp_scrivere", "label": "WhatsApp · scrivere", "roles": ["superadmin", "admin", "capo_sala"]},
            {"key": "giftcard",     "label": "Gift Card",    "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"]},
            {"key": "dashboard",    "label": "Dashboard",    "roles": ["superadmin", "admin", "sala", "sommelier", "capo_sala", "contabile"]},
            {"key": "import",       "label": "Import",       "roles": ["superadmin", "admin"]},
            {"key": "impostazioni", "label": "Impostazioni", "roles": ["superadmin", "admin"]},
        ],
    },
    {
        # Modulo pratiche (2026-10-08): pignoramenti, creditori, contenziosi → solo admin.
        "key": "pratiche", "label": "Pratiche", "icon": "\U0001f4c2",
        "description": "Pratiche aperte con enti, fornitori, studi e creditori",
        "roles": ["superadmin", "admin"],
    },
    {
        # Modulo comande (2026-11-24): comande prese in sala, in prova finché non c'è la Cassa.
        # Ruoli decisi da Marco: admin, capo sala, sala, sommelier; impostazioni solo admin.
        "key": "comande", "label": "Comanda", "icon": "\U0001f4dd",
        "description": "Tavoli aperti e comande in sala (in prova finché non c'è la Cassa)",
        "roles": ["superadmin", "admin", "capo_sala", "sala", "sommelier"],
        "sub": [
            {"key": "tavoli",       "label": "Tavoli",       "roles": ["superadmin", "admin", "capo_sala", "sala", "sommelier"]},
            {"key": "invii",        "label": "Invii",        "roles": ["superadmin", "admin", "capo_sala", "sala", "sommelier"]},
            {"key": "impostazioni", "label": "Impostazioni", "roles": ["superadmin", "admin"]},
        ],
    },
    {
        "key": "impostazioni", "label": "Impostazioni", "icon": "\u2699\ufe0f",
        "description": "Utenti, ruoli, configurazione sistema",
        "roles": ["superadmin", "admin"],
    },
]


# Moduli nati dopo il primo deploy: se il runtime (o il seed sul VPS, che non
# e' in git) non li ha, _load() li aggiunge da DEFAULT_MODULES. Si aggiungono
# soltanto: una voce gia' presente non si tocca, i ruoli scelti da UI restano.
MODULI_DA_AGGIUNGERE = ("pratiche", "comande")

# Stessa cosa per i sotto-moduli nati dopo (modulo, sub). Va aggiunto anche al
# runtime: una sub che manca fa ricadere canAccessSub sui ruoli del MODULO
# (per dipendenti: anche sala, chef, sommelier...) e la protezione salta.
SUB_DA_AGGIUNGERE = (("dipendenti", "candidati"), ("clienti", "posta"), ("clienti", "posta_mia"), ("clienti", "posta_pec"), ("clienti", "whatsapp"),
                     ("clienti", "whatsapp_scrivere"), ("ricette", "produzioni"))


def _aggiungi_sub_nuove(data: list) -> bool:
    cambiato = False
    for mod_key, sub_key in SUB_DA_AGGIUNGERE:
        mod = next((m for m in data if m.get("key") == mod_key), None)
        default = next((m for m in DEFAULT_MODULES if m["key"] == mod_key), None)
        if not mod or not default or not isinstance(mod.get("sub"), list):
            continue
        if any(s.get("key") == sub_key for s in mod["sub"]):
            continue
        nuova = next((dict(s) for s in default.get("sub", []) if s["key"] == sub_key), None)
        if not nuova:
            continue
        # al suo posto nell'ordine del default, se il vicino precedente c'è
        chiavi_def = [s["key"] for s in default["sub"]]
        prima = chiavi_def[:chiavi_def.index(sub_key)]
        idx = len(mod["sub"])
        for i, s in enumerate(mod["sub"]):
            if s.get("key") in prima:
                idx = i + 1
        mod["sub"].insert(idx, nuova)
        cambiato = True
    return cambiato


def _aggiungi_moduli_nuovi(data: list) -> bool:
    """Aggiunge a `data` (prima di «impostazioni») i moduli e le sub mancanti. True se ha cambiato qualcosa."""
    presenti = {m.get("key") for m in data}
    cambiato = False
    for key in MODULI_DA_AGGIUNGERE:
        if key in presenti:
            continue
        nuovo = next((dict(m) for m in DEFAULT_MODULES if m["key"] == key), None)
        if not nuovo:
            continue
        idx = next((i for i, m in enumerate(data) if m.get("key") == "impostazioni"), len(data))
        data.insert(idx, nuovo)
        cambiato = True
    if _aggiungi_sub_nuove(data):
        cambiato = True
    return cambiato


def _load() -> list:
    """
    Strategia di caricamento ruoli/permessi moduli:
    1. Se il seed (modules.json) e' stato aggiornato rispetto all'ultimo hash
       applicato (modules.runtime.meta.json), RISCRIVE il runtime dal seed.
       Questo si attiva automaticamente al primo request dopo un push che
       aggiorna il seed — NESSUNA azione manuale richiesta.
    2. Altrimenti, se esiste modules.runtime.json → lo legge (stato effettivo,
       include le modifiche fatte via PUT /settings/modules).
    3. Se il runtime non esiste → bootstrap dal seed (se esiste) o da
       DEFAULT_MODULES hardcoded, e traccia l'hash applicato.

    Conseguenza: le modifiche via UI (PUT) persistono fino a quando il seed
    in git NON cambia. Quando il seed cambia (hash diverso), le modifiche UI
    vengono sovrascritte e i nuovi default prendono il sopravvento. Questo e'
    il comportamento voluto: il seed in git e' la source of truth dopo un
    rilascio ufficiale.
    """
    seed_h = _seed_hash()
    applied_h = _read_applied_hash()

    # Caso 1: seed esiste e differisce dall'hash applicato → re-bootstrap dal seed
    if seed_h is not None and seed_h != applied_h:
        try:
            with open(MODULES_SEED_FILE, "r", encoding="utf-8") as f:
                seed = json.load(f)
        except Exception:
            seed = DEFAULT_MODULES
        _aggiungi_moduli_nuovi(seed)
        _save(seed)
        _write_applied_hash(seed_h)
        return seed

    # Caso 2: runtime esiste e seed non e' cambiato → usa runtime
    if MODULES_FILE.exists():
        with open(MODULES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if _aggiungi_moduli_nuovi(data):
            _save(data)
        return data

    # Caso 3: niente runtime ne' seed → fallback hardcoded
    _save(DEFAULT_MODULES)
    _write_applied_hash(None)
    return DEFAULT_MODULES


def _save(data: list) -> None:
    """Salva sempre su modules.runtime.json (file gitignored)."""
    MODULES_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MODULES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class SubModuleUpdate(BaseModel):
    key: str
    roles: List[str]


class ModuleUpdate(BaseModel):
    key: str
    roles: List[str]
    sub: Optional[List[SubModuleUpdate]] = None


def _force_admin_roles(roles: list) -> list:
    """Assicura che admin e superadmin siano sempre presenti."""
    r = [x for x in roles if x in VALID_ROLES]
    if "admin" not in r:
        r.append("admin")
    if "superadmin" not in r:
        r.append("superadmin")
    return r


@router.get("/")
def get_modules(current_user: dict = Depends(get_current_user)):
    return _load()


@router.post("/reset-to-seed")
def reset_modules_to_seed(current_user: dict = Depends(get_current_user)):
    """
    Forza il reset del runtime ai ruoli del seed (modules.json tracciato in git).
    In condizioni normali NON serve: l'auto-sync di _load() rileva il seed
    aggiornato e riscrive il runtime al primo request dopo il push. Questo
    endpoint resta come "pulsante d'emergenza" (es. runtime corrotto ma
    hash identico, oppure serve forzare comunque).
    Solo admin/superadmin.
    """
    if not is_admin(current_user["role"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accesso riservato agli amministratori")

    if MODULES_SEED_FILE.exists():
        try:
            with open(MODULES_SEED_FILE, "r", encoding="utf-8") as f:
                seed = json.load(f)
        except Exception:
            seed = DEFAULT_MODULES
    else:
        seed = DEFAULT_MODULES

    _save(seed)
    _write_applied_hash(_seed_hash())
    return {"ok": True, "source": "seed" if MODULES_SEED_FILE.exists() else "default", "modules": seed}


@router.put("/")
def update_modules(updates: List[ModuleUpdate], current_user: dict = Depends(get_current_user)):
    if not is_admin(current_user["role"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accesso riservato agli amministratori")

    modules = _load()
    update_map = {u.key: u for u in updates}

    for m in modules:
        upd = update_map.get(m["key"])
        if not upd:
            continue

        if m["key"] == "impostazioni":
            # Impostazioni ha sempre e solo i ruoli admin/superadmin
            m["roles"] = ["superadmin", "admin"]
            continue

        # Aggiorna ruoli modulo
        m["roles"] = _force_admin_roles(upd.roles)

        # Aggiorna sotto-moduli se forniti
        if upd.sub and "sub" in m:
            sub_map = {s.key: s.roles for s in upd.sub}
            for s in m["sub"]:
                if s["key"] in sub_map:
                    new_roles = _force_admin_roles(sub_map[s["key"]])
                    # I ruoli del sotto-modulo non possono superare quelli del modulo padre
                    s["roles"] = [r for r in new_roles if r in m["roles"]]

    _save(modules)
    return modules
