# @version: v1.11 — allegati delle bozze (2026-12-11): POST /email/caricamento/{segreto} (link usa-e-getta, senza login),
#   POST /email/bozze con `allegati` (riferimenti), POST /email/in/{id}/rispondi con `bozza_id` (i file della bozza partono
#   con la risposta), limiti degli allegati in PUT impostazioni caselle
# v1.10 — stati degli scambi: POST /email/posta/{id}/stato, GET /email/posta con stato, da_riguardare, raggruppa (2026-12-03)
# v1.8 — tre tipi di casella (comune, personale, PEC) su POST /email/caselle/ (campo tipo); PEC solo per chi ha
#   Clienti › «Posta · PEC»; DELETE /email/caselle/{id} (solo mai lette); POST /email/posta/{id}/gestita (2026-12-02)
# v1.7 — caselle PERSONALI (2026-12-02): GET/POST /email/mie/ (ognuno la propria, sub clienti/posta_mia), campi
#   proprietario e q su POST /email/caselle/; posta, bozze, cestino, prova e giro filtrati su ciò che l'utente può vedere
# v1.6 — posta letta e lavorata da chi ha Clienti › Posta nella matrice Moduli (admin + capo sala); configurazione caselle solo admin (2026-11-24)
# v1.5 — POST /email/posta/{id}/cestina: «🗑 Cestina» dalla pagina Posta (2026-11-21)
# v1.4 — bozze e invii: /email/bozze (crea, elenco, invia, annulla) (2026-11-20)
# v1.3 — le altre caselle del locale in sola lettura: /email/caselle/, /email/posta (2026-11-19)
# v1.2 — «Rispondi» dalla Posta: /email/in/{id}/bozza-risposta e /rispondi (2026-11-16)
# v1.1 — posta in arrivo in sola lettura: /email/in, /email/lettura (2026-11-13)
# v1.0 — Config canale email dal gestionale (sessione 2026-08-03)
# -*- coding: utf-8 -*-
"""
Router Email — TRGB Gestionale

Modulo: platform (mattone M.D)
Classificazione: [core]
Endpoint prefix: /email
Config: `email_settings.json` nella cartella dati del locale (+ .env come fallback)
Frontend: Impostazioni Sistema → tab Email

PERCHÉ QUI E NON NEL .env
-------------------------
Marco (2026-08-03): «non possiamo configurarli dal gestionale in modo che in
altre installazioni possano gestirli dalla configurazione?». Sì — ed è anche il
modo giusto per il prodotto vendibile: ogni locale ha la sua cartella dati,
quindi la sua casella, senza che nessuno debba aprire un terminale sul server.

Quello che NON si fa è scrivere nel `.env` dall'app: le variabili d'ambiente si
leggono all'avvio, quindi servirebbe un restart a ogni salvataggio (e il restart
è la finestra in cui i DB SQLite si sono già corrotti), e daremmo al processo web
il permesso di riscrivere il file che contiene tutti gli altri segreti.

La password non esce MAI da questa API: la UI mostra solo "impostata / non
impostata" e può sostituirla.

POSTA IN ARRIVO (v1.1, 2026-11-13) — email_in_service
-----------------------------------------------------
  GET  /email/in                 elenco (giorni, dal, stato, preventivo_id, abbinamento, q)
  GET  /email/in/{id}            una mail: testo intero (ripulito), allegati, preventivo
  POST /email/in/{id}/stato      {"stato": "gestita" | "nuova"}
  GET  /email/in/{id}/bozza-risposta   a, cc, oggetto «RE: …», citazione proposti (v1.2)
  POST /email/in/{id}/rispondi   manda la risposta dalla casella (In-Reply-To/References), la
                                 registra e segna la mail gestita (v1.2, 2026-11-16)
  GET  /email/lettura/           impostazioni della lettura IMAP + salute del job
  PUT  /email/lettura/           impostazioni (nessun segreto: le credenziali sono quelle SMTP)
  POST /email/lettura/giro       un giro adesso
Solo admin (M.G): la casella contiene anche mail che non sono dei preventivi. Le
risposte ai preventivi si vedono anche da /preventivi/{id}/risposte coi ruoli del
modulo. Il contenuto delle mail è dato di terzi: si mostra come testo, mai come HTML.

LE ALTRE CASELLE DEL LOCALE (v1.3, 2026-11-19) — email_caselle_service
---------------------------------------------------------------------
  GET  /email/caselle/                  impostazioni + caselle (senza password) + salute per casella
  PUT  /email/caselle/impostazioni      attiva, minuti, giorni, limiti, mittenti massivi, segni spam
  POST /email/caselle/                  crea o modifica una casella (password facoltativa: cifrata)
  POST /email/caselle/{id}/prova        login + cartelle trovate, senza scaricare niente
  POST /email/caselle/giro              un giro adesso (tutte, o ?casella=id)
  GET  /email/posta                     mail di tutte le caselle (+ quella del gestionale)
  GET  /email/posta/{id}                una mail per intero, altre copie, risposte mandate
  POST /email/posta/{id}/cestina        nel Cestino della casella (v1.5, 2026-11-21: solo da in arrivo/spam,
                                        mai la PEC; email_scrittura_service.cestina)
Solo admin. Sul server di posta l'unica rotta che sposta è /cestina; nessuna manda.

CASELLE PERSONALI (v1.7, 2026-12-02) — Marco: «una casella personale legata al mio utente»
-----------------------------------------------------------------------------------------
  GET  /email/mie/                      le caselle di chi chiama (senza password) + se può averne
  POST /email/mie/                      crea o sistema la PROPRIA casella (nasce sua; l'AI la legge)
Una casella con `proprietario` la vedono lui, il superadmin e Q. Chi vede cosa lo decide
email_caselle_service.consentite(): TUTTE le rotte di posta/bozze/cestino passano da _vede().
Chi ha solo Clienti › «Posta · casella personale» entra nella pagina Posta e vede la sua.

TIPI, PEC, GESTITA (v1.8, 2026-12-02) — Marco: comuni, personali, PEC a parte; «da gestire» anche sulle altre
---------------------------------------------------------------------------------------------------------
  POST   /email/caselle/              campo `tipo`: comune | personale (+ proprietario) | pec
  DELETE /email/caselle/{id}          toglie una casella dall'elenco (tutte, dal 3/12): le mail lette restano in archivio, nascoste
  GET    /email/posta?senza_pec=true  «Tutte» senza le PEC (la pagina le tiene su un pulsante loro)
  POST   /email/posta/{id}/gestita    {"gestita": true|false} — fuori da «da rispondere», niente sul server di posta
  POST   /email/posta/{id}/stato      {"stato", "nota", "riguarda_il", "fonte"} — stato dello SCAMBIO (v1.10, 2026-12-03,
                                      email_stati_service); GET /email/posta?stato=…&da_riguardare=true&raggruppa=true
Le PEC del locale le vede solo chi ha Clienti › «Posta · PEC» (matrice Moduli, nasce per admin).

BOZZE E INVII (v1.4, 2026-11-20) — email_scrittura_service
---------------------------------------------------------
  GET  /email/bozze                 bozze (stato, rif_fonte, rif_id)
  POST /email/bozze                 prepara una mail: risposta (rif_fonte + rif_id) o nuova (casella, a, oggetto);
                                    caselle in Mail → cartella Bozze; trgb@ → resta in TRGB (pagina Posta)
  POST /email/bozze/{id}/invia      la manda (SMTP della casella, copia nell'Inviata, via dalle Bozze); PEC no
  POST /email/bozze/{id}/annulla    annulla (e la toglie dalle Bozze se c'è ancora)
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Body, Depends, File, HTTPException, Query, UploadFile
from pydantic import BaseModel

from app.services import (email_allegati_service, email_caselle_service, email_in_service,
                          email_scrittura_service, email_service)
from app.services.auth_service import get_current_user, is_admin
from app.services.permessi import ha_ruoli, ha_sotto_modulo, richiede_ruoli, richiede_sotto_modulo

router = APIRouter(prefix="/email", tags=["Email"])


def _solo_admin(current_user: Dict[str, Any]):
    if not is_admin((current_user or {}).get("role")):
        raise HTTPException(status_code=403, detail="Solo admin può toccare il canale email")


class EmailConfigIn(BaseModel):
    host: Optional[str] = None
    port: Optional[str] = None
    user: Optional[str] = None
    password: Optional[str] = None      # assente/vuota = lascia quella già salvata
    from_addr: Optional[str] = None
    from_name: Optional[str] = None
    test_to: Optional[str] = None       # destinatario dell'email di prova


@router.get("/config/")
def get_config_ep(current_user: Dict[str, Any] = Depends(get_current_user)):
    _solo_admin(current_user)
    return email_service.stato()


@router.put("/config/")
def put_config_ep(
    payload: EmailConfigIn,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    _solo_admin(current_user)
    try:
        return {"ok": True, "stato": email_service.salva_config(**payload.dict())}
    except ValueError as e:
        # Caso tipico: manca TRGB_SECRET_KEY. Il messaggio contiene già una
        # chiave pronta da incollare nel .env, quindi va mostrato per intero.
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/test/")
def test_ep(
    payload: Dict[str, str] = Body(default={}),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Email di prova. Senza 'to' usa il destinatario di prova salvato."""
    _solo_admin(current_user)
    return email_service.invia_test((payload or {}).get("to"))


# ─────────────────────────────────────────────
# POSTA IN ARRIVO (sola lettura della casella) — 2026-11-13
# ─────────────────────────────────────────────

# Leggere e lavorare la posta: chi ha Gestione Clienti › Posta nella matrice Moduli
# (2026-11-24: admin + capo sala, si cambia da Impostazioni Sistema › Moduli).
# Configurare le caselle (server, password, prova, giro automatico) resta solo admin.
_POSTA = richiede_sotto_modulo("clienti", "posta", cosa="la posta del locale")
_ADMIN_POSTA = richiede_ruoli("admin", cosa="la configurazione delle caselle")
# Casella personale (2026-12-02): chi può collegare la PROPRIA (matrice Moduli, nasce per admin).
_POSTA_MIA = richiede_sotto_modulo("clienti", "posta_mia", cosa="la casella personale")


def _posta_o_mia(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Passa chi ha la posta del locale O la casella personale. Cosa vede lo dice _vede()."""
    if not (ha_sotto_modulo(current_user, "clienti", "posta") or ha_sotto_modulo(current_user, "clienti", "posta_mia")):
        raise HTTPException(status_code=403, detail="Accesso riservato a chi ha Clienti › Posta (la posta).")
    return current_user


def _locale(user: Dict[str, Any]) -> bool:
    """Ha la posta del locale (caselle senza proprietario + quella del gestionale)."""
    return ha_sotto_modulo(user, "clienti", "posta")


def _vede(user: Dict[str, Any]) -> set:
    """Gli id delle caselle che l'utente può vedere e lavorare (personali comprese)."""
    return email_caselle_service.consentite(user, locali=_locale(user),
                                            pec=ha_sotto_modulo(user, "clienti", "posta_pec"))


def _http(e: Exception) -> HTTPException:
    msg = str(e)
    return HTTPException(status_code=404 if "(404)" in msg else 403 if "(403)" in msg else 410 if "(410)" in msg else 400,
                         detail=msg)


class StatoMailIn(BaseModel):
    stato: str            # gestita | nuova


class LetturaConfigIn(BaseModel):
    attiva: Optional[bool] = None
    imap_host: Optional[str] = None
    imap_port: Optional[str] = None
    minuti: Optional[int] = None
    giorni_primo_import: Optional[int] = None
    max_mb: Optional[int] = None
    max_caratteri: Optional[int] = None
    max_per_giro: Optional[int] = None


@router.get("/in")
def elenco_in_ep(
    giorni: Optional[int] = Query(None, ge=1, le=3650, description="Mail con data negli ultimi N giorni"),
    dal: Optional[str] = Query(None, description="AAAA-MM-GG oppure AAAA-MM-GG HH:MM"),
    stato: Optional[str] = Query(None, pattern="^(nuova|gestita)$"),
    preventivo_id: Optional[int] = Query(None, ge=1),
    abbinamento: Optional[str] = Query(None, pattern="^(in_reply_to|numero|mittente|nessuno)$"),
    q: Optional[str] = Query(None, max_length=200),
    anche_nuove: bool = Query(False, description="In più tutte le mail ancora «nuova»"),
    limite: int = Query(100, ge=1, le=500),
    user: Dict[str, Any] = Depends(_POSTA),
):
    """Mail arrivate nella casella del gestionale, dalla più recente, col preventivo
    abbinato (numero, cliente, evento, scadenza della conferma) e un estratto."""
    try:
        return email_in_service.elenco(giorni=giorni, stato=stato, preventivo_id=preventivo_id, q=q,
                                       dal=dal, abbinamento=abbinamento, anche_nuove=anche_nuove,
                                       limite=limite)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/in/{email_id}")
def leggi_in_ep(email_id: int, user: Dict[str, Any] = Depends(_POSTA)):
    m = email_in_service.leggi(email_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return m


@router.post("/in/{email_id}/stato")
def stato_in_ep(email_id: int, payload: StatoMailIn, user: Dict[str, Any] = Depends(_POSTA)):
    try:
        m = email_in_service.imposta_stato(email_id, payload.stato, user["username"])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not m:
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return m


class RispostaIn(BaseModel):
    testo: str
    a: Optional[str] = None            # vuoto = chi ha scritto la mail
    cc: Optional[str] = None           # None = gli altri del thread; "" = nessuno
    oggetto: Optional[str] = None      # vuoto = «RE: <oggetto>»
    cita: bool = True                  # in fondo la mail a cui si risponde, con «>»
    segna_gestita: bool = True
    bozza_id: Optional[int] = None     # la bozza di Q da cui parte il testo: i SUOI allegati partono con la risposta


@router.get("/in/{email_id}/bozza-risposta")
def bozza_risposta_ep(email_id: int, user: Dict[str, Any] = Depends(_POSTA)):
    b = email_in_service.bozza_risposta(email_id)
    if not b:
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return b


@router.post("/in/{email_id}/rispondi")
def rispondi_ep(email_id: int, payload: RispostaIn, user: Dict[str, Any] = Depends(_POSTA)):
    """Manda la risposta dalla casella del gestionale come risposta vera (stessa
    conversazione). Un errore SMTP non è un 500: torna ok=false ed è registrato."""
    try:
        allegati = None
        if payload.bozza_id:
            b = email_scrittura_service.leggi_bozza(payload.bozza_id)
            if not b or b["casella"] != "trgb" or b["rif_id"] != email_id or b["stato"] != "bozza":
                raise ValueError("La bozza non è di questa mail")
            allegati = email_allegati_service.per_invio(payload.bozza_id)
        res = email_in_service.rispondi(
            email_id, payload.testo, user["username"],
            a=payload.a if payload.a else None,
            cc=payload.cc, oggetto=payload.oggetto, cita=payload.cita, segna_gestita=payload.segna_gestita,
            allegati=allegati)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if res is None:
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return res


@router.get("/lettura/")
def lettura_stato_ep(user: Dict[str, Any] = Depends(_POSTA)):
    return email_in_service.stato()


@router.put("/lettura/")
def lettura_config_ep(payload: LetturaConfigIn, user: Dict[str, Any] = Depends(_ADMIN_POSTA)):
    try:
        return email_in_service.salva_config(payload.dict(exclude_none=True))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/lettura/giro")
def lettura_giro_ep(user: Dict[str, Any] = Depends(_POSTA)):
    """Un giro di lettura adesso (lo stesso che gira da solo ogni N minuti)."""
    return email_in_service.esegui_giro()


# ─────────────────────────────────────────────
# LE ALTRE CASELLE DEL LOCALE (sola lettura) — 2026-11-19
# ─────────────────────────────────────────────

class CaselleImpostazioniIn(BaseModel):
    attiva: Optional[bool] = None
    minuti: Optional[int] = None
    giorni_primo_import: Optional[int] = None
    giorni_flag: Optional[int] = None
    max_mb: Optional[int] = None
    max_caratteri: Optional[int] = None
    max_per_giro: Optional[int] = None
    mittenti_massivi: Optional[str] = None
    segni_spam: Optional[List[str]] = None
    # allegati delle bozze (2026-12-11)
    allegato_max_mb: Optional[int] = None
    allegati_totale_max_mb: Optional[int] = None
    allegati_tipi: Optional[List[str]] = None
    caricamento_minuti: Optional[int] = None
    allegati_giorni: Optional[int] = None


class CasellaIn(BaseModel):
    id: Optional[str] = None             # vuoto = casella nuova
    indirizzo: Optional[str] = None
    nome: Optional[str] = None
    imap_host: Optional[str] = None
    imap_port: Optional[str] = None
    utente: Optional[str] = None
    password: Optional[str] = None       # vuota = resta quella che c'è
    attiva: Optional[bool] = None
    ruoli: Optional[List[str]] = None    # in_arrivo, inviata, spam, cestino
    cartelle: Optional[Dict[str, List[str]]] = None
    tipo: Optional[str] = None           # comune | personale | pec (solo da /caselle/)
    proprietario: Optional[str] = None   # username: casella personale; "" = del locale (solo da /caselle/)
    q: Optional[bool] = None             # la legge anche l'AI dal connettore (solo da /caselle/)


@router.get("/caselle/")
def caselle_stato_ep(user: Dict[str, Any] = Depends(_posta_o_mia)):
    out = email_caselle_service.stato(solo=_vede(user))
    out["vede_trgb"] = _locale(user)
    out["puo_personale"] = ha_sotto_modulo(user, "clienti", "posta_mia")
    out["io"] = user["username"]
    if ha_ruoli(user, "admin"):
        from app.services import auth_service
        out["utenti"] = sorted(auth_service.USERS, key=str.lower)     # per «Di chi è» in Impostazioni › Email
    return out


@router.get("/mie/")
def mie_caselle_ep(user: Dict[str, Any] = Depends(_POSTA_MIA)):
    """Le caselle personali di chi chiama (senza password), con la salute della lettura."""
    mie = email_caselle_service.consentite(user, locali=False)
    mie = {c["id"] for c in email_caselle_service.config()["caselle"]
           if c["id"] in mie and c["proprietario"].lower() == user["username"].lower()}
    st = email_caselle_service.stato(solo=mie)
    return {"caselle": st["caselle"], "chiave_cifratura": st["chiave_cifratura"]}


@router.post("/mie/")
def mia_casella_salva_ep(payload: CasellaIn, user: Dict[str, Any] = Depends(_POSTA_MIA)):
    """Crea o sistema la PROPRIA casella: nasce legata a chi la crea. Di chi è e se la legge
    l'AI non si cambiano da qui (li decide l'amministratore)."""
    try:
        return email_caselle_service.salva_casella(payload.dict(exclude_none=True), di=user["username"])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/caselle/impostazioni")
def caselle_impostazioni_ep(payload: CaselleImpostazioniIn, user: Dict[str, Any] = Depends(_ADMIN_POSTA)):
    try:
        return email_caselle_service.salva_impostazioni(payload.dict(exclude_none=True))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/caselle/")
def casella_salva_ep(payload: CasellaIn, user: Dict[str, Any] = Depends(_ADMIN_POSTA)):
    dati = payload.dict(exclude_none=True)
    # la casella personale di un altro la sistema solo il superadmin (l'admin non la vede)
    if dati.get("id") and dati["id"] not in _vede(user):
        raise HTTPException(status_code=404, detail="Casella non trovata")
    if dati.get("proprietario"):
        from app.services import auth_service
        vero = next((u for u in auth_service.USERS if u.lower() == dati["proprietario"].strip().lower()), None)
        if not vero:
            raise HTTPException(status_code=400, detail=f"Utente «{dati['proprietario']}» non trovato")
        dati["proprietario"] = vero
    try:
        return email_caselle_service.salva_casella(dati)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/caselle/{casella_id}")
def casella_elimina_ep(casella_id: str, user: Dict[str, Any] = Depends(_ADMIN_POSTA)):
    """Toglie una casella dall'elenco (tutte, dal 3/12/2026): TRGB smette di leggerla. Le mail
    già lette restano in archivio, nascoste; tornano se la casella si ricollega."""
    if casella_id not in _vede(user):
        raise HTTPException(status_code=404, detail="Casella non trovata")
    try:
        return email_caselle_service.elimina_casella(casella_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/caselle/giro")
def caselle_giro_ep(casella: Optional[str] = Query(None, max_length=200),
                    user: Dict[str, Any] = Depends(_posta_o_mia)):
    """Un giro adesso (lo stesso che gira da solo ogni N minuti)."""
    if casella and casella not in _vede(user):
        raise HTTPException(status_code=404, detail="Casella non trovata")
    return email_caselle_service.esegui_giro(solo=casella)


@router.post("/caselle/{casella_id}/prova")
def casella_prova_ep(casella_id: str, user: Dict[str, Any] = Depends(_posta_o_mia)):
    """Collegamento di prova: l'admin sulle caselle che vede, ognuno sulla propria."""
    c = email_caselle_service.trova(casella_id)
    if not c or c["id"] != casella_id or casella_id not in _vede(user):
        raise HTTPException(status_code=404, detail="Casella non trovata")
    if not (ha_ruoli(user, "admin") or c["proprietario"].lower() == user["username"].lower()):
        raise HTTPException(status_code=403, detail="Accesso riservato agli amministratori (la configurazione delle caselle).")
    return email_caselle_service.prova(casella_id)


@router.get("/posta")
def posta_elenco_ep(
    dal: Optional[str] = Query(None, description="AAAA-MM-GG oppure AAAA-MM-GG HH:MM"),
    giorni: Optional[int] = Query(None, ge=1, le=3650),
    casella: Optional[str] = Query(None, max_length=200),
    dove: Optional[str] = Query(None, description="in_arrivo,spam,cestino,inviata (separati da virgola)"),
    q: Optional[str] = Query(None, max_length=200),
    solo_da_rispondere: bool = Query(False),
    anche_massive: bool = Query(True),
    anche_trgb: bool = Query(True),
    senza_pec: bool = Query(False, description="true = senza le caselle PEC («Tutte» della pagina)"),
    stato: Optional[str] = Query(None, description="da_guardare,tocca_a_me,aspetto_loro,chiusa (separati da virgola)"),
    da_riguardare: bool = Query(False, description="true = solo ciò che va riguardato (da guardare, tocca a me, aspetto loro alla data)"),
    raggruppa: bool = Query(False, description="true = una riga per scambio (la mail più recente)"),
    limite: int = Query(100, ge=1, le=500),
    user: Dict[str, Any] = Depends(_posta_o_mia),
):
    try:
        return email_caselle_service.elenco(
            dal=dal, giorni=giorni, casella=casella, dove=[x.strip() for x in dove.split(",")] if dove else None,
            q=q, solo_da_rispondere=solo_da_rispondere, anche_massive=anche_massive, anche_trgb=anche_trgb,
            limite=limite, solo=_vede(user), vede_trgb=_locale(user), senza_pec=senza_pec,
            stati=[x.strip() for x in stato.split(",")] if stato else None,
            da_riguardare=da_riguardare, raggruppa=raggruppa)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/posta/{email_id}")
def posta_leggi_ep(email_id: int, user: Dict[str, Any] = Depends(_posta_o_mia)):
    m = email_caselle_service.leggi(email_id, solo=_vede(user), vede_trgb=_locale(user))
    if not m:
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return m


class GestitaIn(BaseModel):
    gestita: bool = True


@router.post("/posta/{email_id}/gestita")
def posta_gestita_ep(email_id: int, payload: GestitaIn, user: Dict[str, Any] = Depends(_posta_o_mia)):
    """«✓ Gestita»: la mail esce da «da rispondere» e dal giro. Non tocca il server di posta."""
    if email_caselle_service.casella_di_mail(email_id) not in _vede(user):
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return email_caselle_service.segna_gestita(email_id, payload.gestita, user["username"])


class StatoScambioIn(BaseModel):
    stato: str                              # da_guardare | tocca_a_me | aspetto_loro | chiusa
    nota: Optional[str] = None
    riguarda_il: Optional[str] = None       # AAAA-MM-GG, solo con aspetto_loro
    fonte: str = "casella"                  # casella | trgb


@router.post("/posta/{email_id}/stato")
def posta_stato_ep(email_id: int, payload: StatoScambioIn, user: Dict[str, Any] = Depends(_posta_o_mia)):
    """Lo stato dello SCAMBIO a cui appartiene la mail (email_stati_service): vale per tutte le
    sue mail, in ogni casella. Non tocca il server di posta. «da_guardare» toglie lo stato messo a mano."""
    from app.services import email_stati_service
    if payload.fonte == "trgb":
        if not _locale(user):
            raise HTTPException(status_code=404, detail="Mail non trovata")
    elif payload.fonte != "casella" or email_caselle_service.casella_di_mail(email_id) not in _vede(user):
        raise HTTPException(status_code=404, detail="Mail non trovata")
    cfg = email_caselle_service.config()
    try:
        r = email_stati_service.imposta(
            email_id, payload.stato, user["username"], nota=payload.nota, riguarda_il=payload.riguarda_il,
            fonte=payload.fonte, nostri=set(email_caselle_service.indirizzi_nostri(cfg)),
            indirizzi={c["id"]: c["indirizzo"] for c in cfg["caselle"]})
    except email_stati_service.ErroreStato as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not r:
        raise HTTPException(status_code=404, detail="Mail non trovata")
    return r


@router.post("/posta/{email_id}/cestina")
def posta_cestina_ep(email_id: int, user: Dict[str, Any] = Depends(_posta_o_mia)):
    """Sposta la mail nel Cestino della sua casella (anche in Mail sul Mac: le caselle sono IMAP)."""
    try:
        email_scrittura_service.verifica_accesso(_vede(user), _locale(user), email_id=email_id)
        return email_scrittura_service.cestina(email_id, user["username"])
    except email_scrittura_service.ErroreScrittura as e:
        raise _http(e)


# ─────────────────────────────────────────────
# BOZZE E INVII — 2026-11-20
# ─────────────────────────────────────────────

class BozzaIn(BaseModel):
    testo: str
    rif_fonte: Optional[str] = None      # casella | trgb (vuoto = mail nuova)
    rif_id: Optional[int] = None
    casella: Optional[str] = None        # da quale casella (obbligatoria per una mail nuova)
    a: Optional[str] = None              # vuoto = chi ha scritto
    cc: Optional[str] = None             # None = gli altri del thread; "" = nessuno
    oggetto: Optional[str] = None
    cita: bool = True
    allegati: Optional[List[str]] = None  # riferimenti a file che TRGB ha già (utenza:12, pratica:3/40, bozza:7)


@router.get("/bozze")
def bozze_ep(stato: Optional[str] = Query("bozza"), rif_fonte: Optional[str] = Query(None, pattern="^(casella|trgb)$"),
             rif_id: Optional[int] = Query(None, ge=1), user: Dict[str, Any] = Depends(_posta_o_mia)):
    try:
        return {"bozze": email_scrittura_service.bozze(stato=stato or None, rif_fonte=rif_fonte, rif_id=rif_id,
                                                       solo=_vede(user), vede_trgb=_locale(user))}
    except email_scrittura_service.ErroreScrittura as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/bozze")
def bozza_crea_ep(payload: BozzaIn, user: Dict[str, Any] = Depends(_posta_o_mia)):
    try:
        email_scrittura_service.verifica_accesso(_vede(user), _locale(user), rif_fonte=payload.rif_fonte,
                                                 rif_id=payload.rif_id, casella=payload.casella)
        email_scrittura_service.verifica_riferimenti(_vede(user), _locale(user), payload.allegati)
        return email_scrittura_service.crea_bozza(
            payload.testo, user["username"], rif_fonte=payload.rif_fonte, rif_id=payload.rif_id,
            casella=payload.casella, a=payload.a if payload.a else None, cc=payload.cc, oggetto=payload.oggetto,
            cita=payload.cita, allegati_rif=payload.allegati)
    except email_scrittura_service.ErroreScrittura as e:
        raise _http(e)


@router.post("/caricamento/{segreto}")
def caricamento_ep(segreto: str, file: List[UploadFile] = File(...)):
    """Link di caricamento usa-e-getta (2026-12-11): aggiunge file a UNA bozza. Niente login:
    il permesso è il segreto nell'indirizzo, creato da un admin dal connettore (posta_bozza /
    posta_bozza_allega), che vale pochi minuti e per una bozza sola. Non legge e non manda niente.
        curl -F "file=@uno.pdf" -F "file=@due.pdf" <indirizzo>
    """
    lim = email_allegati_service.limiti()
    tetto = lim["un_file_mb"] * 1024 * 1024
    letti = []
    for f in file:
        dati = f.file.read(tetto + 1)                   # un byte in più: basta a far dire «troppo grande»
        letti.append((f.filename or "allegato", dati))
    try:
        return email_scrittura_service.carica_da_link(segreto, letti)
    except email_scrittura_service.ErroreScrittura as e:
        raise _http(e)


@router.post("/bozze/{bozza_id}/invia")
def bozza_invia_ep(bozza_id: int, user: Dict[str, Any] = Depends(_posta_o_mia)):
    """Un errore SMTP non è un 500: torna ok=false e la bozza resta da mandare."""
    try:
        email_scrittura_service.verifica_accesso(_vede(user), _locale(user), bozza_id=bozza_id)
        return email_scrittura_service.invia_bozza(bozza_id, user["username"])
    except email_scrittura_service.ErroreScrittura as e:
        raise _http(e)


@router.post("/bozze/{bozza_id}/annulla")
def bozza_annulla_ep(bozza_id: int, user: Dict[str, Any] = Depends(_posta_o_mia)):
    try:
        email_scrittura_service.verifica_accesso(_vede(user), _locale(user), bozza_id=bozza_id)
        return email_scrittura_service.annulla_bozza(bozza_id, user["username"])
    except email_scrittura_service.ErroreScrittura as e:
        raise _http(e)
