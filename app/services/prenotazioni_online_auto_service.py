# @version: v1.2 — regola «misure»: l'orario si chiude se TheFork vende una misura che in sala non entra, niente numero fisso (Marco 2026-11-30); v1.1 — turno chiuso nel calendario = online chiuso, mai riaperto (2026-11-19); v1.0 — vendita online per fascia decisa dal motore per tavoli (2026-10-29, mig 216)
# -*- coding: utf-8 -*-
"""
Vendita online automatica — Modulo: prenotazioni — [core]

Passo 3 della disponibilità per tavoli. Il problema: un gruppo preso a mano
(o dal sito) TheFork non lo vede, e continua a vendere tavoli che non ci sono.
TheFork dall'API permette solo di aprire o chiudere la vendita online di una
fascia (override availability), non di limitarla: quindi, fascia per fascia,

  online aperto  ⇔  la fascia è aperta, non è piena (limiti TRGB)
                    e il motore per tavoli trova ancora posto per
                    `soglia_online_tavolo` persone (default 6) a quell'ora
                    senza lasciare fuori nessuno.

Regola (prenotazioni_config.online_auto_regola), Marco 2026-11-30:
  misure  (se manca) niente numero fisso: per ogni orario si guarda quali misure (1, 2, 3… persone) TheFork
          sta ancora vendendo e se ognuna entra nei tavoli liberi di TRGB. Ne basta una che non entra e
          l'orario si chiude («preferisco non vendere un 2 su TheFork che non averlo libero»). TheFork non
          accetta il tavolo dall'API (verificato sull'OpenAPI il 30/11), quindi non c'è altro modo.
          Un orario chiuso dal motore riapre quando entrano tutte le misure fino alla più grande che TheFork
          vendeva alla chiusura (scritta nel motivo: «[fino a N]»); se non si sa, fino a `soglia_online_tavolo`.
          Le misure provate vanno da 1 a `online_auto_misure_max` (10 se manca).
  soglia  la regola di prima: aperto finché c'è posto per `soglia_online_tavolo` persone.
  Se TheFork non risponde vale la soglia.

Modalità (prenotazioni_config.online_automatico):
  spento  non calcola niente
  prova   calcola e mostra nel pannello Fasce («il motore chiuderebbe»), non tocca niente
  attivo  apre/chiude in TRGB e su TheFork (via prenotazioni_fasce_service.imposta_fasce)

Una fascia cambiata a mano dalla sala (online_modo = 'manuale') il motore non la
tocca finché qualcuno non la rimette in automatico. Ogni cambio finisce nel
registro delle fasce con il motivo. Si ricalcola dopo ogni cambio di
prenotazioni, sale, blocchi (in background) e comunque ogni 10 minuti.
"""

from __future__ import annotations

import logging
import re
import threading
import time
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

from app.models.clienti_db import get_clienti_conn

log = logging.getLogger("trgb.prenotazioni.online_auto")

UTENTE = "motore tavoli"
MODI = ("spento", "prova", "attivo")
_lock = threading.Lock()
_stato: Dict[str, Any] = {"avviato": False}


def _config(conn) -> Dict[str, str]:
    return {r["chiave"]: r["valore"] for r in conn.execute("SELECT chiave, valore FROM prenotazioni_config")}


def modo(cfg: Dict[str, str]) -> str:
    m = (cfg.get("online_automatico") or "spento").strip().lower()
    return m if m in MODI else "spento"


_cache_vende: Dict[Any, Any] = {}     # (data, misura) -> (quando, orari che TheFork vende)
_CACHE_SECONDI = 300
_FINO_A = re.compile(r"\[fino a (\d+)\]")


def _vende(data: str, misura: int) -> set:
    """Gli orari che TheFork vende oggi per quella misura (in memoria per qualche minuto)."""
    from app.services import thefork_service as tf
    k = (data, misura)
    v = _cache_vende.get(k)
    if v and time.time() - v[0] < _CACHE_SECONDI:
        return v[1]
    ore = set(tf.fasce_prenotabili_online(data, misura))
    if len(_cache_vende) > 2000:
        _cache_vende.clear()
    _cache_vende[k] = (time.time(), ore)
    return ore


def dimentica_vende(data: Optional[str] = None) -> None:
    """Dopo aver aperto o chiuso un orario su TheFork: quello che vende va richiesto di nuovo."""
    for k in [k for k in _cache_vende if data is None or k[0] == data]:
        _cache_vende.pop(k, None)


def _elenco(numeri) -> str:
    n = [str(x) for x in numeri]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " e " + n[-1]


def _int(v, d):
    try:
        return int(v) if v not in (None, "") else d
    except (TypeError, ValueError):
        return d


def _ok(conn) -> bool:
    try:
        conn.execute("SELECT 1 FROM prenotazioni_fasce_auto LIMIT 1")
        return True
    except Exception:  # mig 216 non ancora passata
        return False


def calcola(conn, data: str, turno: str, cfg: Optional[Dict[str, str]] = None,
            adesso: Optional[datetime] = None) -> List[Dict[str, Any]]:
    """Per ogni fascia del turno: il motore vuole l'online aperto o chiuso, e perché."""
    from app.services import prenotazioni_fasce_service as fasce_srv
    from app.services import prenotazioni_tavoli_service as tavoli_srv
    cfg = cfg or _config(conn)
    adesso = adesso or datetime.now()
    soglia = _int(cfg.get("soglia_online_tavolo"), 6)
    fasce = fasce_srv.fasce_giorno(conn, data, turno, cfg)["fasce"]
    if not fasce:
        return []
    # Turno chiuso nel calendario: il motore vuole l'online chiuso, mai riaperto (2026-11-19).
    # Prima giro() lo saltava ma ricalcola_giorno() no: in «attivo» avrebbe riaperto TheFork.
    from app.services.prenotazioni_sito_service import turni_chiusi_motivi
    from datetime import date as _date
    chiusi = turni_chiusi_motivi(cfg, _date.fromisoformat(data[:10]))
    if turno in chiusi:
        motivo = "turno chiuso" + (f" ({chiusi[turno]})" if chiusi[turno] else "")
        return [{"ora": f["ora"], "vuole_aperto": False, "motivo": motivo,
                 "online_aperta": f["online_aperta"], "online_modo": f.get("online_modo")}
                for f in fasce if f["online_aperta"]]
    ver = tavoli_srv.Verificatore(conn, data, turno)
    a_misure = (cfg.get("online_auto_regola") or "misure").strip().lower() != "soglia"
    misura_max = max(1, _int(cfg.get("online_auto_misure_max"), 10))
    fino_a: Dict[str, int] = {}     # per gli orari chiusi dal motore: la misura più grande che TheFork vendeva
    try:
        for r in conn.execute("SELECT ora, motivo FROM prenotazioni_fasce_auto WHERE data_pasto = ? AND turno = ?", (data, turno)):
            m = _FINO_A.search(r["motivo"] or "")
            if m:
                fino_a[r["ora"]] = int(m.group(1))
    except Exception:  # noqa: BLE001  (mig 216 non ancora passata)
        pass
    out = []
    for f in fasce:
        if data == adesso.date().isoformat() and f["ora"] < adesso.strftime("%H:%M"):
            continue   # orario già passato
        if not f["aperta"]:
            continue   # fascia chiusa a mano: online già chiuso
        if f["piena"]:
            vuole, motivo = False, f"fascia piena ({f['coperti']} su {f['max_coperti']} coperti)"
        elif f["online_piena"]:
            vuole, motivo = False, f"online pieno ({f['online']} su {f['max_online']})"
        elif not ver.ha_tavoli:
            vuole, motivo = True, "nessun tavolo in mappa: decide la capienza"
        elif a_misure and (esito := _a_misure(ver, data, f, misura_max, fino_a.get(f["ora"]) or soglia)) is not None:
            vuole, motivo = esito
        else:
            v = ver.verifica(soglia, f["ora"])
            if v["entra"]:
                vuole, motivo = True, f"c'è posto per {soglia} ({v['tavolo']['nome']})"
            else:
                vuole, motivo = False, f"nessun tavolo libero per {soglia} persone alle {f['ora']}"
        out.append({"ora": f["ora"], "vuole_aperto": vuole, "motivo": motivo,
                    "online_aperta": f["online_aperta"], "online_modo": f.get("online_modo")})
    return out


def _a_misure(ver, data: str, f: Dict[str, Any], misura_max: int, riapre_fino_a: int):
    """Regola «misure» per un orario: (vuole_aperto, motivo), oppure None se TheFork non risponde (vale la soglia)."""
    ora = f["ora"]
    entra: Dict[int, bool] = {}

    def ci_sta(n: int) -> bool:
        if n not in entra:
            entra[n] = bool(ver.verifica(n, ora)["entra"])
        return entra[n]

    if not f["online_aperta"]:
        # Chiuso (dal motore: quelli a mano non arrivano all'applicazione): TheFork lì non vende niente, quindi
        # non si può chiedergli. Riapre solo se entra ogni misura fino a quella che vendeva quando si è chiuso.
        fuori = [n for n in range(1, riapre_fino_a + 1) if not ci_sta(n)]
        if fuori:
            return False, f"in sala non entrano {_elenco(fuori)} persone alle {ora}: resta chiuso [fino a {riapre_fino_a}]"
        return True, f"torna posto per tutte le misure fino a {riapre_fino_a}"
    if all(ci_sta(n) for n in range(1, misura_max + 1)):
        return True, f"in sala entra ogni misura fino a {misura_max}"
    try:
        venduti = [n for n in range(1, misura_max + 1) if ora in _vende(data, n)]
    except Exception as e:  # noqa: BLE001 — TheFork giù o non configurato: si ragiona con la soglia
        log.warning("online automatico, misure vendute da TheFork %s: %s", data, e)
        return None
    fuori = [n for n in venduti if not ci_sta(n)]
    if fuori:
        return False, (f"TheFork vende ancora per {_elenco(fuori)} persone alle {ora} e in sala non entrano"
                       f" [fino a {max(venduti)}]")
    if not venduti:
        return True, "TheFork a quest'ora non vende niente"
    return True, f"quello che TheFork vende ({_elenco(venduti)} persone) in sala entra"


def applica(conn, data: str, turno: str, cfg: Optional[Dict[str, str]] = None,
            adesso: Optional[datetime] = None) -> Dict[str, Any]:
    """Calcola, salva in prenotazioni_fasce_auto e (se attivo) apre/chiude le fasce."""
    from app.services import prenotazioni_fasce_service as fasce_srv
    cfg = cfg or _config(conn)
    m = modo(cfg)
    if m == "spento" or not _ok(conn):
        return {"modo": m, "cambi": []}
    voci = calcola(conn, data, turno, cfg, adesso)
    conn.execute("DELETE FROM prenotazioni_fasce_auto WHERE data_pasto = ? AND turno = ?", (data, turno))
    for v in voci:
        conn.execute("""
            INSERT OR REPLACE INTO prenotazioni_fasce_auto (data_pasto, ora, turno, vuole_aperto, motivo, updated_at)
            VALUES (?, ?, ?, ?, ?, datetime('now','localtime'))
        """, (data, v["ora"], turno, 1 if v["vuole_aperto"] else 0, v["motivo"]))
    conn.commit()
    cambi = []
    if m == "attivo":
        for stato in (False, True):
            ore = [v for v in voci if v["online_modo"] != "manuale"
                   and v["vuole_aperto"] == stato and v["online_aperta"] != stato]
            if not ore:
                continue
            motivo = ore[0]["motivo"] if len({v["motivo"] for v in ore}) == 1 else ("posto esaurito" if not stato else "torna posto")
            r = fasce_srv.imposta_fasce(conn, data, turno, [v["ora"] for v in ore], {"online_aperta": stato},
                                        UTENTE, modo="auto", motivo=motivo)
            dimentica_vende(data)
            cambi.append({"ore": [v["ora"] for v in ore], "aperta": stato, "motivo": motivo, "thefork": r.get("thefork")})
            log.info("online %s %s %s: %s", "aperto" if stato else "chiuso", data, [v["ora"] for v in ore], motivo)
    return {"modo": m, "cambi": cambi, "fasce": voci}


def giro(adesso: Optional[datetime] = None) -> Dict[str, Any]:
    """Tutti i turni da oggi a online_automatico_giorni avanti."""
    adesso = adesso or datetime.now()
    with _lock:
        conn = get_clienti_conn()
        try:
            cfg = _config(conn)
            if modo(cfg) == "spento" or not _ok(conn):
                return {"modo": modo(cfg)}
            giorni = _int(cfg.get("online_automatico_giorni"), 14)
            try:
                from app.services.prenotazioni_sito_service import turni_chiusi
            except Exception:
                turni_chiusi = None
            cambi = 0
            for i in range(giorni + 1):
                d = adesso.date() + timedelta(days=i)
                chiusi = turni_chiusi(cfg, d) if turni_chiusi else set()
                for turno in ("pranzo", "cena"):
                    if turno in chiusi:
                        continue
                    try:
                        cambi += len(applica(conn, d.isoformat(), turno, cfg, adesso)["cambi"])
                    except Exception as e:  # noqa: BLE001 — un giorno storto non ferma gli altri
                        log.warning("online automatico %s %s: %s", d, turno, e)
            _stato.update(ultimo=adesso.strftime("%Y-%m-%d %H:%M:%S"), cambi=cambi, modo=modo(cfg))
            return dict(_stato)
        finally:
            conn.close()


def ricalcola_giorno(data: str) -> None:
    """Dopo un cambio (prenotazione, sala, blocco…): ricalcola quel giorno in background."""
    try:
        d = date.fromisoformat(str(data)[:10])
    except ValueError:
        return

    def _lavoro():
        time.sleep(2)  # lascia chiudere la transazione di chi ha chiamato
        with _lock:
            conn = get_clienti_conn()
            try:
                cfg = _config(conn)
                if modo(cfg) == "spento":
                    return
                if d < date.today() or d > date.today() + timedelta(days=_int(cfg.get("online_automatico_giorni"), 14)):
                    return
                for turno in ("pranzo", "cena"):
                    applica(conn, d.isoformat(), turno, cfg)
            except Exception as e:  # noqa: BLE001
                log.warning("online automatico %s: %s", data, e)
            finally:
                conn.close()

    threading.Thread(target=_lavoro, name="online-auto-giorno", daemon=True).start()


_in_coda = threading.Event()


def ricalcola_presto() -> None:
    """Dopo una scrittura qualsiasi sulle prenotazioni: un giro completo fra pochi secondi (una sola volta)."""
    if _in_coda.is_set():
        return
    _in_coda.set()

    def _lavoro():
        time.sleep(3)
        _in_coda.clear()
        try:
            giro()
        except Exception as e:  # noqa: BLE001
            log.warning("online automatico: %s", e)

    threading.Thread(target=_lavoro, name="online-auto-presto", daemon=True).start()


def avvia_periodico(minuti: int = 10) -> None:
    if _stato.get("avviato"):
        return
    _stato["avviato"] = True

    def _ciclo():
        time.sleep(120)
        while True:
            # Moduli a caldo (2026-12-11): a modulo spento il giro aspetta e non fa niente.
            from app.platform.module_loader import lavoro_fermo
            if lavoro_fermo("prenotazioni_router"):
                continue
            # Prima il calendario chiusure (anche col motore spento): turni chiusi
            # → fasce chiuse e online chiuso su TheFork; idempotente. — 2026-11-19
            try:
                from app.services.prenotazioni_chiusure_service import allinea as _allinea_chiusure
                _allinea_chiusure()
            except Exception as e:  # noqa: BLE001
                log.warning("chiusure → fasce/TheFork: %s", e)
            try:
                giro()
            except Exception as e:  # noqa: BLE001
                log.warning("online automatico: %s", e)
            time.sleep(minuti * 60)

    threading.Thread(target=_ciclo, name="online-auto", daemon=True).start()


def stato() -> Dict[str, Any]:
    return dict(_stato)
