# @version: v1.2 (2026-12-11) — autorizzazioni() dice quando scade ognuna; registro_dal(); riepilogo() segue anche i filtri accesso e utente
# v1.1 (2026-12-11) — autorizzazioni() e revoca_autorizzazione() per il pannello «Connettore» delle Impostazioni
# v1.0 (2026-12-11) — accessi esterni (nome, livello, aree, indirizzi di ritorno, scadenza, revoca) e registro delle chiamate
# -*- coding: utf-8 -*-
"""
accessi.py — gli ACCESSI ESTERNI del connettore MCP e il REGISTRO delle chiamate.
Modulo: platform (M.K). Doc: docs/connettore_accessi_esterni.md.

Fino al 2026-12-11 in /mcp entravano solo Claude (OAuth con utente e PIN, ritorno a
claude.ai) e Q (la sua chiave). Un ACCESSO ESTERNO è un terzo modo, per un servizio che
non è né l'uno né l'altro (decisione di Marco dell'11/12/2026: «aprirlo all'esterno con
sicurezza e tracciamento di quello che viene fatto»):

  · ha un NOME, deciso da chi lo crea: è quello che si legge nel registro e sulla pagina
    di autorizzazione;
  · ha i suoi INDIRIZZI DI RITORNO: l'OAuth accetta quel servizio solo perché esiste un
    accesso attivo con quell'indirizzo (oauth.ritorno_ammesso). Niente più indirizzi nel
    codice per ogni servizio nuovo;
  · ha un LIVELLO, imposto qui e non dalla buona volontà di chi chiama. Oggi c'è solo
    «lettura»: passano soltanto gli strumenti di sola lettura. Gli altri livelli si
    aggiungono quando Marco decide i privilegi;
  · ha le sue AREE: i gruppi di strumenti che può usare. Fuori da quelle non vede e non
    chiama niente. Due aree non si danno mai a un esterno (RISERVATE): il browser come Q
    e la gestione degli accessi stessi;
  · può avere una SCADENZA e si REVOCA: da quel momento i suoi token non aprono più niente.

Resta com'era: per autorizzare serve un amministratore con utente e PIN, e i ruoli di
quell'utente si rileggono a ogni chiamata. L'accesso esterno TOGLIE, non aggiunge: un
esterno può al massimo quello che può l'utente che l'ha autorizzato, dentro livello e aree.

Il REGISTRO segna ogni chiamata a uno strumento, di chiunque (Claude, Q, esterni): quando,
chi, da quale accesso, quale strumento, su cosa (gli argomenti accorciati), con che esito
(ok / errore / negato) e in quanto tempo. I risultati NON si copiano nel registro.

Questo file usa solo sqlite e la libreria standard: si prova anche senza FastAPI né `mcp`.
"""
from __future__ import annotations

import json
import time
from datetime import date, datetime
from typing import Any, Optional
from urllib.parse import urlparse, urlunparse

from app.models.connettore_db import get_connettore_conn

# I livelli. Oggi solo la lettura: gli altri arrivano con la decisione sui privilegi.
LIVELLO_LETTURA = "lettura"
LIVELLI = {LIVELLO_LETTURA: "sola lettura"}

# Le aree: una per gruppo di strumenti del server (server.py le dichiara quando li registra).
AREE = {
    "lettore": "Lettura generale: trgb_mappa e trgb_leggi, cioè QUALSIASI dato del gestionale "
               "che l'utente che autorizza può leggere",
    "pratiche": "Pratiche",
    "personale": "Personale: candidati e scadenze dei dipendenti",
    "scadenziario": "Scadenziario dei pagamenti",
    "prenotazioni": "Prenotazioni",
    "incassi": "Incassi",
    "ricette": "Ricette e ingredienti",
    "posta": "Posta: le caselle del locale e quella del gestionale",
    "whatsapp": "WhatsApp del locale",
    "template": "Template di risposta ai clienti",
    "preventivi": "Preventivi e libreria dei menù",
    "sito": "Visite del sito",
    "notifiche": "Notifiche nel campanello",
}
# Mai a un esterno, qualunque livello abbia: il link che apre il gestionale come Q
# (superadmin) e gli strumenti che creano e revocano gli accessi.
RISERVATE = {
    "browser": "Il gestionale nel browser come Q",
    "connettore": "Gli accessi esterni e il registro",
}
SENZA_AREA = "senza_area"      # uno strumento registrato senza area: agli esterni è chiuso

# Claude entra già da sé (oauth.RITORNI): i suoi indirizzi non diventano un accesso esterno.
HOST_DI_CLAUDE = ("claude.ai", "claude.com")

ESITI = ("ok", "errore", "negato")
_NASCOSTI = ("codice", "pin", "password", "token", "segreto", "chiave")
_MAX_TESTO, _MAX_LISTA, _MAX_ARGOMENTI, _MAX_DETTAGLIO = 120, 10, 1500, 300


class AccessoErrore(ValueError):
    """Un dato sbagliato nel creare o cambiare un accesso: il messaggio è per chi lo ha chiesto."""


class AccessoNonTrovato(LookupError):
    pass


def adesso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _oggi() -> str:
    return datetime.now().astimezone().date().isoformat()


# ── gli indirizzi di ritorno ────────────────────────────────────────────────
def normalizza_ritorno(uri: str) -> str:
    """Lo stesso indirizzo scritto in un modo solo: schema e host in minuscolo, «/» se il
    percorso manca. Solo https, senza frammento né utente: è dove torna il codice OAuth."""
    uri = (uri or "").strip()
    u = urlparse(uri)
    if u.scheme.lower() != "https" or not u.hostname:
        raise AccessoErrore(f"«{uri}» non è un indirizzo https completo.")
    if u.fragment or u.username or u.password:
        raise AccessoErrore(f"«{uri}»: l'indirizzo di ritorno non può avere frammento (#) né utente.")
    if "*" in uri:
        raise AccessoErrore(f"«{uri}»: serve l'indirizzo esatto, senza asterischi.")
    return urlunparse((u.scheme.lower(), u.netloc.lower(), u.path or "/", "", u.query, ""))


def _stesso_ritorno(uri: str) -> Optional[str]:
    try:
        return normalizza_ritorno(uri)
    except AccessoErrore:
        return None


# ── leggere ─────────────────────────────────────────────────────────────────
def _riga(r) -> dict:
    d = dict(r)
    d["aree"] = json.loads(d["aree"] or "[]")
    d["ritorni"] = json.loads(d["ritorni"] or "[]")
    d["scaduto"] = bool(d["scade_il"]) and d["scade_il"] < _oggi()
    d["attivo"] = not d["revocato_il"] and not d["scaduto"]
    d["livello_nome"] = LIVELLI.get(d["livello"], d["livello"])
    return d


def leggi(accesso_id: Any) -> Optional[dict]:
    """Un accesso com'è ADESSO (attivo, scaduto, revocato), o None se non esiste."""
    try:
        accesso_id = int(accesso_id)
    except (TypeError, ValueError):
        return None
    c = get_connettore_conn()
    try:
        r = c.execute("SELECT * FROM connettore_accessi WHERE id = ?", (accesso_id,)).fetchone()
    finally:
        c.close()
    return _riga(r) if r else None


def elenco(tutti: bool = False) -> list[dict]:
    """Gli accessi attivi (tutti=True: anche revocati e scaduti), con le autorizzazioni
    aperte e l'ultimo uso."""
    c = get_connettore_conn()
    try:
        righe = [_riga(r) for r in c.execute("SELECT * FROM connettore_accessi ORDER BY id DESC")]
        for a in righe:
            t = c.execute("""SELECT COUNT(DISTINCT CASE WHEN revocato_il IS NULL AND tipo = 'rinnovo'
                                                         AND scade > ? THEN famiglia END) AS aperte,
                                    MAX(usato_il) AS ultimo_uso
                             FROM connettore_oauth_token WHERE accesso_id = ?""",
                          (int(time.time()), a["id"])).fetchone()
            a["autorizzazioni_aperte"], a["ultimo_uso"] = t["aperte"] or 0, t["ultimo_uso"]
    finally:
        c.close()
    return [a for a in righe if tutti or a["attivo"]]


def per_ritorno(uri: str) -> Optional[dict]:
    """L'accesso ATTIVO che ha questo indirizzo di ritorno, se c'è."""
    cercato = _stesso_ritorno(uri)
    if not cercato:
        return None
    for a in elenco():
        if cercato in a["ritorni"]:
            return a
    return None


# ── il permesso: chiamato a ogni strumento ──────────────────────────────────
def permesso(accesso: Optional[dict], area: Optional[str], sola_lettura: bool) -> Optional[str]:
    """None = può. Altrimenti il motivo del no, in parole. `accesso` None = Claude o Q:
    per loro qui non cambia niente (valgono i ruoli, come prima). Nel dubbio è no."""
    if accesso is None:
        return None
    nome = accesso.get("nome") or "esterno"
    if not accesso.get("attivo"):
        return f"L'accesso «{nome}» è stato chiuso o è scaduto"
    if not area or area in RISERVATE or area not in AREE:
        return f"Questo strumento non si apre agli accessi esterni (accesso «{nome}»)"
    if area not in (accesso.get("aree") or []):
        return f"L'accesso «{nome}» non comprende l'area «{area}»"
    livello = accesso.get("livello")
    if livello == LIVELLO_LETTURA:
        return None if sola_lettura else f"L'accesso «{nome}» è in sola lettura"
    return f"L'accesso «{nome}» ha un livello che questo gestionale non conosce («{livello}»)"


# ── creare, cambiare, revocare ──────────────────────────────────────────────
def _aree_valide(aree) -> list[str]:
    aree = [str(a).strip().lower() for a in (aree or []) if str(a).strip()]
    if not aree:
        raise AccessoErrore("Serve almeno un'area. Aree: " + ", ".join(AREE))
    for a in aree:
        if a in RISERVATE:
            raise AccessoErrore(f"L'area «{a}» non si dà agli accessi esterni.")
        if a not in AREE:
            raise AccessoErrore(f"«{a}» non è un'area. Aree: " + ", ".join(AREE))
    return sorted(set(aree), key=list(AREE).index)


def _ritorni_validi(ritorni, escluso_id: Optional[int] = None) -> list[str]:
    puliti = []
    for uri in ritorni or []:
        n = normalizza_ritorno(str(uri))
        host = urlparse(n).hostname or ""
        if host in HOST_DI_CLAUDE or host.endswith(tuple("." + h for h in HOST_DI_CLAUDE)):
            raise AccessoErrore("Claude entra già dal connettore: i suoi indirizzi non sono un accesso esterno.")
        if n not in puliti:
            puliti.append(n)
    if not puliti:
        raise AccessoErrore("Serve almeno un indirizzo di ritorno (https): è quello che il servizio "
                            "dichiara quando si collega.")
    for a in elenco():
        if a["id"] != escluso_id and set(a["ritorni"]) & set(puliti):
            raise AccessoErrore(f"L'indirizzo di ritorno è già dell'accesso «{a['nome']}» (id {a['id']}).")
    return puliti


def _scadenza_valida(scade_il: Optional[str]) -> Optional[str]:
    if not scade_il:
        return None
    try:
        giorno = date.fromisoformat(str(scade_il)).isoformat()
    except ValueError:
        raise AccessoErrore("La scadenza va scritta AAAA-MM-GG.") from None
    if giorno < _oggi():
        raise AccessoErrore("La scadenza è già passata.")
    return giorno


def crea(nome: str, ritorni, aree, creato_da: str, livello: str = LIVELLO_LETTURA,
         scade_il: Optional[str] = None, note: Optional[str] = None) -> dict:
    """Un accesso nuovo. Non apre ancora niente: il servizio deve collegarsi e un
    amministratore deve autorizzarlo con utente e PIN sulla pagina di TRGB."""
    nome = " ".join((nome or "").split())
    if not nome:
        raise AccessoErrore("All'accesso serve un nome.")
    if len(nome) > 60:
        raise AccessoErrore("Il nome è troppo lungo (60 caratteri al massimo).")
    if livello not in LIVELLI:
        raise AccessoErrore(f"Livello «{livello}» non previsto. Livelli: " + ", ".join(LIVELLI))
    if any(a["nome"].lower() == nome.lower() for a in elenco()):
        raise AccessoErrore(f"C'è già un accesso attivo che si chiama «{nome}».")
    aree, ritorni, scade_il = _aree_valide(aree), _ritorni_validi(ritorni), _scadenza_valida(scade_il)
    c = get_connettore_conn()
    try:
        cur = c.execute("""INSERT INTO connettore_accessi
                               (nome, livello, aree, ritorni, scade_il, note, creato_da, creato_il)
                           VALUES (?,?,?,?,?,?,?,?)""",
                        (nome, livello, json.dumps(aree), json.dumps(ritorni), scade_il,
                         (note or "").strip() or None, creato_da, adesso()))
        c.commit()
        nuovo = cur.lastrowid
    finally:
        c.close()
    print(f"🔌 Accesso esterno «{nome}» creato da {creato_da} (livello {livello}, aree {', '.join(aree)})")
    return leggi(nuovo)


def modifica(accesso_id: int, da: str, aree=None, ritorni=None, scade_il: Optional[str] = None,
             togli_scadenza: bool = False, note: Optional[str] = None) -> dict:
    """Cambia aree, indirizzi di ritorno, scadenza o note di un accesso attivo: vale dalla
    chiamata dopo. Il livello non si cambia da qui."""
    a = leggi(accesso_id)
    if not a:
        raise AccessoNonTrovato(f"L'accesso {accesso_id} non esiste.")
    if a["revocato_il"]:
        raise AccessoErrore(f"L'accesso «{a['nome']}» è revocato: se ne crea uno nuovo.")
    campi: dict[str, Any] = {}
    if aree is not None:
        campi["aree"] = json.dumps(_aree_valide(aree))
    if ritorni is not None:
        campi["ritorni"] = json.dumps(_ritorni_validi(ritorni, escluso_id=a["id"]))
    if togli_scadenza:
        campi["scade_il"] = None
    elif scade_il is not None:
        campi["scade_il"] = _scadenza_valida(scade_il)
    if note is not None:
        campi["note"] = note.strip() or None
    if not campi:
        return a
    campi["modificato_il"] = adesso()
    c = get_connettore_conn()
    try:
        c.execute(f"UPDATE connettore_accessi SET {', '.join(k + ' = ?' for k in campi)} WHERE id = ?",
                  (*campi.values(), a["id"]))
        c.commit()
    finally:
        c.close()
    print(f"🔌 Accesso esterno «{a['nome']}» cambiato da {da}: {', '.join(k for k in campi if k != 'modificato_il')}")
    return leggi(a["id"])


def revoca(accesso_id: int, da: str, motivo: Optional[str] = None) -> dict:
    """Chiude l'accesso e tutte le sue autorizzazioni: dalla chiamata dopo non apre più
    niente, e il suo indirizzo di ritorno non è più ammesso. Non si riapre: se ne crea un altro."""
    a = leggi(accesso_id)
    if not a:
        raise AccessoNonTrovato(f"L'accesso {accesso_id} non esiste.")
    quando = adesso()
    c = get_connettore_conn()
    try:
        if not a["revocato_il"]:
            c.execute("UPDATE connettore_accessi SET revocato_il = ?, revocato_da = ?, motivo = ? WHERE id = ?",
                      (quando, da, (motivo or "").strip() or None, a["id"]))
        n = c.execute("""UPDATE connettore_oauth_token SET revocato_il = ?, motivo = 'accesso revocato'
                         WHERE accesso_id = ? AND revocato_il IS NULL""", (quando, a["id"])).rowcount
        c.commit()
    finally:
        c.close()
    print(f"🔌 Accesso esterno «{a['nome']}» revocato da {da} ({n} token chiusi)")
    return {**leggi(a["id"]), "token_chiusi": n}


# ── le autorizzazioni: chi è collegato adesso ───────────────────────────────
def autorizzazioni(tutte: bool = False) -> list[dict]:
    """Le autorizzazioni OAuth («famiglie»: nascono con utente e PIN e passano di rinnovo in
    rinnovo), dalla più recente: chi ha autorizzato, quale client, da quando, ultimo uso, se
    è ancora aperta e, se è di un accesso esterno, quale. Di default solo le aperte."""
    c = get_connettore_conn()
    try:
        righe = c.execute("""
            SELECT t.famiglia, t.username, COALESCE(k.nome, t.client_id) AS client,
                   MIN(t.creato_il) AS dal, MAX(t.usato_il) AS ultimo_uso, MAX(t.accesso_id) AS accesso_id,
                   SUM(t.revocato_il IS NULL AND t.tipo = 'rinnovo' AND t.scade > ?) AS aperta,
                   MAX(CASE WHEN t.revocato_il IS NULL AND t.tipo = 'rinnovo' THEN t.scade END) AS scade_ts
            FROM connettore_oauth_token t
            LEFT JOIN connettore_oauth_clienti k ON k.client_id = t.client_id
            GROUP BY t.famiglia ORDER BY dal DESC""", (int(time.time()),)).fetchall()
    finally:
        c.close()
    out = []
    for r in righe:
        d = dict(r)
        d["aperta"] = bool(d["aperta"])
        # se nessuno la usa più, si chiude da sola quando scade l'ultimo rinnovo
        ts = d.pop("scade_ts")
        d["scade"] = datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds") if ts else None
        if tutte or d["aperta"]:
            out.append(d)
    return out


def revoca_autorizzazione(famiglia: str, da: str) -> int:
    """Chiude un'autorizzazione (accesso e rinnovo): chi la usava deve farsi autorizzare
    di nuovo con utente e PIN. Torna quanti token ha chiuso."""
    c = get_connettore_conn()
    try:
        if not c.execute("SELECT 1 FROM connettore_oauth_token WHERE famiglia = ?", (famiglia,)).fetchone():
            raise AccessoNonTrovato("Questa autorizzazione non esiste.")
        n = c.execute("""UPDATE connettore_oauth_token SET revocato_il = ?, motivo = ?
                         WHERE famiglia = ? AND revocato_il IS NULL""",
                      (adesso(), f"revocata dal pannello ({da})"[:80], famiglia)).rowcount
        c.commit()
    finally:
        c.close()
    print(f"🔌 Autorizzazione del connettore {famiglia} revocata da {da} ({n} token chiusi)")
    return n


def ultimo_uso(chi: str) -> Optional[str]:
    """Quando `chi` (un utente, o «Q») ha chiamato l'ultima volta uno strumento, dal registro."""
    c = get_connettore_conn()
    try:
        r = c.execute("SELECT MAX(quando) FROM connettore_registro WHERE chi = ?", (chi,)).fetchone()
    finally:
        c.close()
    return r[0] if r else None


def registro_dal() -> Optional[str]:
    """Da quando c'è il registro: la prima chiamata segnata (None se è ancora vuoto)."""
    c = get_connettore_conn()
    try:
        r = c.execute("SELECT MIN(quando) FROM connettore_registro").fetchone()
    finally:
        c.close()
    return r[0] if r else None


# ── il registro ─────────────────────────────────────────────────────────────
def _accorcia(x: Any, chiave: str = "") -> Any:
    if any(n in chiave.lower() for n in _NASCOSTI) and x not in (None, "", False):
        return "[nascosto]"
    if isinstance(x, str):
        return x if len(x) <= _MAX_TESTO else x[:_MAX_TESTO] + f"… (+{len(x) - _MAX_TESTO})"
    if isinstance(x, dict):
        return {str(k): _accorcia(v, str(k)) for k, v in list(x.items())[:40]}
    if isinstance(x, (list, tuple)):
        corta = [_accorcia(v, chiave) for v in list(x)[:_MAX_LISTA]]
        return corta + [f"… (+{len(x) - _MAX_LISTA})"] if len(x) > _MAX_LISTA else corta
    if isinstance(x, (int, float, bool)) or x is None:
        return x
    if hasattr(x, "model_dump"):
        return _accorcia(x.model_dump(exclude_none=True), chiave)
    return _accorcia(str(x), chiave)


def riassumi(argomenti: Optional[dict]) -> Optional[str]:
    """Gli argomenti di una chiamata per il registro: senza i vuoti, testi accorciati,
    codici e simili nascosti. Serve a capire SU COSA si è lavorato, non a rifare la chiamata."""
    pieni = {k: v for k, v in (argomenti or {}).items() if v is not None}
    if not pieni:
        return None
    testo = json.dumps(_accorcia(pieni), ensure_ascii=False, default=str)
    return testo if len(testo) <= _MAX_ARGOMENTI else testo[:_MAX_ARGOMENTI] + "…"


def registra(strumento: str, area: Optional[str], chi: Optional[str], accesso: Optional[dict],
             esito: str, ms: Optional[int] = None, argomenti: Optional[dict] = None,
             dettaglio: Optional[str] = None, scrive: bool = False) -> None:
    """Una riga nel registro. Non alza MAI: un registro che non scrive non deve fermare
    lo strumento (lo dice nel log del backend)."""
    try:
        riga = (time.time(), adesso(), chi, (accesso or {}).get("id"), (accesso or {}).get("nome"),
                strumento, area, 1 if scrive else 0, esito if esito in ESITI else "errore",
                (dettaglio or "")[:_MAX_DETTAGLIO] or None, riassumi(argomenti), ms)
        c = get_connettore_conn()
        try:
            c.execute("""INSERT INTO connettore_registro
                             (ts, quando, chi, accesso_id, accesso_nome, strumento, area, scrive,
                              esito, dettaglio, argomenti, ms)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", riga)
            c.commit()
        finally:
            c.close()
    except Exception as e:                                   # noqa: BLE001 — vedi sopra
        print(f"⚠️  Registro del connettore non scritto ({strumento}): {type(e).__name__}: {e}")


def _dove(giorni: Optional[int], accesso_id: Optional[int], solo_esterni: bool, chi: Optional[str],
          strumento: Optional[str], esito: Optional[str], solo_scritture: bool) -> tuple[str, list]:
    dove, valori = ["1=1"], []
    if giorni:
        dove.append("ts >= ?"); valori.append(time.time() - int(giorni) * 86400)
    if accesso_id:
        dove.append("accesso_id = ?"); valori.append(int(accesso_id))
    if solo_esterni:
        dove.append("accesso_id IS NOT NULL")
    if chi:
        dove.append("LOWER(chi) = ?"); valori.append(chi.strip().lower())
    if strumento:
        dove.append("strumento = ?"); valori.append(strumento.strip())
    if esito:
        dove.append("esito = ?"); valori.append(esito)
    if solo_scritture:
        dove.append("scrive = 1")
    return " AND ".join(dove), valori


def registro(giorni: Optional[int] = 7, accesso_id: Optional[int] = None, solo_esterni: bool = False,
             chi: Optional[str] = None, strumento: Optional[str] = None, esito: Optional[str] = None,
             solo_scritture: bool = False, limite: int = 100) -> dict:
    """Le chiamate dalla più recente, coi filtri; `quante` conta tutte quelle che
    rispondono ai filtri, anche oltre `limite`."""
    dove, valori = _dove(giorni, accesso_id, solo_esterni, chi, strumento, esito, solo_scritture)
    c = get_connettore_conn()
    try:
        quante = c.execute(f"SELECT COUNT(*) FROM connettore_registro WHERE {dove}", valori).fetchone()[0]
        righe = c.execute(f"""SELECT id, quando, chi, accesso_id, accesso_nome, strumento, area, scrive,
                                     esito, dettaglio, argomenti, ms
                              FROM connettore_registro WHERE {dove} ORDER BY id DESC LIMIT ?""",
                          (*valori, max(1, min(int(limite), 500)))).fetchall()
    finally:
        c.close()
    out = []
    for r in righe:
        d = {k: v for k, v in dict(r).items() if v is not None}
        d["scrive"] = bool(r["scrive"])
        if r["argomenti"]:
            try:
                d["argomenti"] = json.loads(r["argomenti"])
            except ValueError:
                pass                                         # tagliati a metà: restano testo
        out.append(d)
    return {"quante": quante, "mostrate": len(out), "chiamate": out}


def riepilogo(giorni: Optional[int] = 7, solo_esterni: bool = False, accesso_id: Optional[int] = None,
              chi: Optional[str] = None) -> list[dict]:
    """Chi ha fatto quanto: per ogni voce (accesso esterno, oppure Claude/Q col nome
    dell'utente) le chiamate, quante scritture, errori, negate e l'ultima."""
    dove, valori = _dove(giorni, accesso_id, solo_esterni, chi, None, None, False)
    c = get_connettore_conn()
    try:
        righe = c.execute(f"""SELECT accesso_id, accesso_nome, chi, COUNT(*) AS chiamate,
                                     SUM(scrive = 1 AND esito = 'ok') AS scritture,
                                     SUM(esito = 'errore') AS errori, SUM(esito = 'negato') AS negate,
                                     MAX(quando) AS ultima
                              FROM connettore_registro WHERE {dove}
                              GROUP BY accesso_id, accesso_nome, chi ORDER BY MAX(ts) DESC""", valori).fetchall()
    finally:
        c.close()
    return [{k: v for k, v in dict(r).items() if v is not None} for r in righe]
