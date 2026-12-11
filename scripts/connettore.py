#!/usr/bin/env python3
# Modulo: platform (M.K) — connettore MCP. Doc: docs/connettore_mcp.md
"""
TRGB — le autorizzazioni del connettore MCP di claude.ai.

Ogni autorizzazione («famiglia») nasce con utente e PIN dalla pagina /oauth/pin e passa
di rinnovo in rinnovo. Revocarla chiude accesso e rinnovo: Claude dovrà autorizzare di nuovo.

Uso (sul VPS, dalla cartella del backend, con la venv):

    python3 scripts/connettore.py                 # elenca le autorizzazioni aperte
    python3 scripts/connettore.py --tutte         # anche quelle chiuse
    python3 scripts/connettore.py --revoca <famiglia>
    python3 scripts/connettore.py --revoca-utente <username>

Gli ACCESSI ESTERNI (dal 2026-12-11, docs/connettore_accessi_esterni.md): i servizi che non
sono Claude né Q. Le stesse cose si fanno da Claude/Q con gli strumenti accessi_esterni_*.

    python3 scripts/connettore.py --accessi [--tutte]      # gli accessi esterni
    python3 scripts/connettore.py --aree                   # le aree che si possono dare
    python3 scripts/connettore.py --nuovo-accesso "Agente X" \
        --ritorno https://servizio.esempio.com/oauth/callback --aree prenotazioni,pratiche \
        [--scade 2027-01-31] [--note "a cosa serve"]       # sempre in sola lettura
    python3 scripts/connettore.py --revoca-accesso <id> [--motivo "…"]
    python3 scripts/connettore.py --registro [--giorni 7] [--accesso <id>] [--esterni]

Il locale è TRGB_LOCALE (default tregobbi).
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.connettore import accessi  # noqa: E402
from app.models.connettore_db import get_connettore_conn, init_connettore_db  # noqa: E402


def adesso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def elenca(tutte: bool) -> None:
    c = get_connettore_conn()
    righe = c.execute("""
        SELECT t.famiglia, t.username, COALESCE(k.nome, t.client_id) AS client,
               MIN(t.creato_il) AS dal, MAX(t.usato_il) AS ultimo_uso,
               SUM(t.revocato_il IS NULL AND t.tipo = 'rinnovo') AS aperta
        FROM connettore_oauth_token t
        LEFT JOIN connettore_oauth_clienti k ON k.client_id = t.client_id
        GROUP BY t.famiglia ORDER BY dal DESC
    """).fetchall()
    c.close()
    righe = [r for r in righe if tutte or r["aperta"]]
    if not righe:
        print("Nessuna autorizzazione" + ("" if tutte else " aperta") + ".")
        return
    for r in righe:
        stato = "aperta" if r["aperta"] else "chiusa"
        print(f"{r['famiglia']}  {r['username']:<12} {stato:<7} dal {r['dal']}  "
              f"ultimo uso {r['ultimo_uso'] or '—'}  [{r['client']}]")


def revoca(where: str, valore: str) -> None:
    c = get_connettore_conn()
    n = c.execute(f"""UPDATE connettore_oauth_token SET revocato_il = ?, motivo = 'revocato da script'
                      WHERE {where} = ? AND revocato_il IS NULL""", (adesso(), valore)).rowcount
    c.commit()
    c.close()
    print(f"Revocati {n} token.")


def stampa_accessi(tutte: bool) -> None:
    righe = accessi.elenco(tutti=tutte)
    if not righe:
        print("Nessun accesso esterno" + ("" if tutte else " attivo") + ".")
        return
    for a in righe:
        stato = "attivo" if a["attivo"] else ("revocato" if a["revocato_il"] else "scaduto")
        print(f"{a['id']:>3}  {a['nome']:<24} {stato:<8} {a['livello_nome']}  aree: {', '.join(a['aree'])}")
        print(f"     ritorni: {', '.join(a['ritorni'])}")
        print(f"     creato da {a['creato_da']} il {a['creato_il']}"
              + (f", scade il {a['scade_il']}" if a["scade_il"] else "")
              + f"; autorizzazioni aperte {a['autorizzazioni_aperte']}, ultimo uso {a['ultimo_uso'] or '—'}")


def stampa_registro(giorni: int, accesso_id, esterni: bool) -> None:
    for r in accessi.riepilogo(giorni, solo_esterni=esterni, accesso_id=accesso_id):
        chi = f"{r.get('accesso_nome')} ({r.get('chi')})" if r.get("accesso_nome") else (r.get("chi") or "—")
        print(f"{chi:<32} chiamate {r['chiamate']:>5}  scritture {r['scritture']:>4}  "
              f"errori {r['errori']:>3}  negate {r['negate']:>3}  ultima {r['ultima']}")
    print()
    for r in accessi.registro(giorni=giorni, accesso_id=accesso_id, solo_esterni=esterni, limite=200)["chiamate"]:
        chi = f"{r.get('accesso_nome')}/{r.get('chi')}" if r.get("accesso_nome") else (r.get("chi") or "—")
        print(f"{r['quando']}  {chi:<24} {r['esito']:<6} {r['strumento']:<28} "
              f"{r.get('dettaglio') or ''}  {r.get('argomenti') or ''}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tutte", action="store_true")
    p.add_argument("--revoca", metavar="FAMIGLIA")
    p.add_argument("--revoca-utente", metavar="USERNAME")
    p.add_argument("--accessi", action="store_true")
    p.add_argument("--aree", nargs="?", const="", metavar="AREE")   # da solo le elenca; con --nuovo-accesso le assegna
    p.add_argument("--nuovo-accesso", metavar="NOME")
    p.add_argument("--ritorno", action="append", default=[], metavar="URL")
    p.add_argument("--scade", metavar="AAAA-MM-GG")
    p.add_argument("--note")
    p.add_argument("--revoca-accesso", metavar="ID", type=int)
    p.add_argument("--motivo")
    p.add_argument("--registro", action="store_true")
    p.add_argument("--giorni", type=int, default=7)
    p.add_argument("--accesso", metavar="ID", type=int)
    p.add_argument("--esterni", action="store_true")
    a = p.parse_args()
    init_connettore_db()
    try:
        if a.nuovo_accesso:
            if not a.aree:
                p.error("--nuovo-accesso vuole anche --aree area1,area2 (python3 scripts/connettore.py --aree le elenca)")
            nuovo = accessi.crea(a.nuovo_accesso, a.ritorno, a.aree.split(","), creato_da="script",
                                 scade_il=a.scade, note=a.note)
            print(f"Creato l'accesso {nuovo['id']} «{nuovo['nome']}», sola lettura, aree: {', '.join(nuovo['aree'])}.")
            print("Ora il servizio si collega a /mcp e un amministratore lo autorizza con utente e PIN.")
            sys.exit(0)
        if a.revoca_accesso:
            r = accessi.revoca(a.revoca_accesso, da="script", motivo=a.motivo)
            print(f"Revocato «{r['nome']}»: {r['token_chiusi']} token chiusi.")
            sys.exit(0)
    except (accessi.AccessoErrore, accessi.AccessoNonTrovato) as e:
        sys.exit(f"Non fatto: {e}")
    if a.aree is not None:
        for k, v in accessi.AREE.items():
            print(f"{k:<14} {v}")
        print("Mai agli esterni: " + ", ".join(accessi.RISERVATE))
    elif a.accessi:
        stampa_accessi(a.tutte)
    elif a.registro:
        stampa_registro(a.giorni, a.accesso, a.esterni)
    elif a.revoca:
        revoca("famiglia", a.revoca)
    elif a.revoca_utente:
        revoca("username", a.revoca_utente)
    else:
        elenca(a.tutte)
