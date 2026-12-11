# TRGB — Architettura a Mattoni Condivisi

> **Tipo:** 📄 pagina wiki · **Stato:** attuale · **Ultima verifica:** —
> **Vedi anche:** [architettura_pattern.md](architettura_pattern.md), [refactor_monorepo.md](refactor_monorepo.md), [mattone_calendar.md](mattone_calendar.md), [roadmap.md](roadmap.md)

**Creato:** 2026-04-13 (sessione 31)
**Ultimo aggiornamento:** 2026-04-19 (sessione 48 — M.E Calendar implementato)
**Scopo:** Mappa delle dipendenze tra moduli e servizi condivisi. Guida l'ordine di sviluppo.

**Stato mattoni:**
- ✅ M.A Notifiche (sessione 31)
- ✅ M.C WA composer (sessione 31)
- ✅ **M.B PDF brand** (sessione 34) — `app/services/pdf_brand.py`, template in `app/templates/pdf/`. Sblocca 10.3 ✅, 4.2 ✅, inventario ✅. Da sblocco: 4.5 P&L, 3.8 cash flow, 6.2 cedolini, 7.3 carta vini NO (motore separato)
- ✅ **M.F Alert engine** (sessione 40) — `app/services/alert_engine.py` + `app/routers/alerts_router.py`. 3 checker: fatture scadenza, dipendenti documenti, vini sottoscorta. Trigger automatico da dashboard, anti-duplicato 12-24h. Genera notifiche via M.A.
- ✅ **M.I UI primitives** (sessione 2026-04-18) — `frontend/src/components/ui/`: `<Btn>`, `<PageLayout>`, `<StatusBadge>`, `<EmptyState>`. Opt-in per pagine nuove.
- ✅ **QrScanner** (2026-10-06) — `frontend/src/components/QrScanner.jsx`: scanner QR a tutto schermo con fotocamera posteriore, `onResult(text)`. BarcodeDetector dove c'è, altrimenti jsQR vendorizzato (`utils/vendor/jsqr.js`, serve su iPhone). Riusarlo per ogni scansione, non riscriverlo.
- ✅ **M.E Calendar** (sessione 48, 2026-04-19) — `frontend/src/components/calendar/`: `<CalendarView>` stateless controllato con 3 viste (mese/settimana/giorno), palette brand, tastiera ←/→/T/M/S/G, demo su `/calendario-demo` (admin only). Spec: [`docs/mattone_calendar.md`](mattone_calendar.md).
- 🟡 **M.G Permessi — FASE 1 FATTA** (2026-09-01) — `app/services/permessi.py`: `richiede_ruoli()` / `solo_admin()` / `solo_superadmin()` come dependency FastAPI, `verifica_ruoli()` / `ha_ruoli()` in forma imperativa. `superadmin` implicito dove c'è `admin`; i nomi ruolo sono **validati all'import**, così un typo fa fallire il boot invece di aprire una porta in silenzio. Sostituisce gli 8 helper reinventati router per router. Dal 2026-11-24 anche `richiede_sotto_modulo(modulo, sub)`: ruoli letti dalla matrice Moduli (fase 1.5, sotto). **Manca** la fase 2 (matrice ruolo × azione configurabile da UI + `<CanDo>` lato frontend): quando arriverà cambierà l'implementazione, non le chiamate. Nato dall'[audit permessi 2026-09-01](audit_permessi_2026-09-01.md).
- ⏳ M.H Import engine — DA FARE
- ✅ **M.K Connettore MCP** (2026-10-08) — `app/connettore/` (`server.py`, `oauth.py`) + `connettore.sqlite3`: TRGB come connettore personalizzato di claude.ai su `/mcp`, OAuth 2.1 con utente e PIN TRGB (solo admin). Gli strumenti chiamano i service dei moduli (oggi `pratiche_service`), mai copie; ogni strumento rifà il controllo M.G e vive solo se il suo modulo è attivo. Per un modulo nuovo: logica nel service senza `Request`, poi lo strumento in `server.py`. Spec: [`connettore_mcp.md`](connettore_mcp.md).
- ✅ **M.L Calendario chiusure** (2026-11-19) — `app/services/calendario_chiusure.py`: UNA risposta a «quel giorno/turno siamo aperti?» dal calendario di Vendite › Chiusure (giorno fisso, giorni chiusi, aperture straordinarie `giorni_aperti`, turni chiusi; pranzo+cena chiusi = giorno chiuso; un giorno chiuso esplicitamente vince sull'apertura). `turni_chiusi(data)`, `chiuso(data, turno)`, `giorni_chiusi(range)`, `turni_chiusi_parziali(range)`, `descrivi()`, `date_esplicite()`. Chi deve reagire a un cambio si iscrive con `al_cambio(fn)` (oggi Prenotazioni → TheFork); il router `closures_config` chiama `notifica_cambio` dopo il salvataggio. Lo usano Turni, Prenotazioni, sito. MAI rileggere `closures_config` a mano.
- ✅ **M.M Ponte di stampa** (2026-11-24) — TRGB stampa sulle stampanti del locale senza vederle: `ponte/ponte.py` (solo libreria standard) gira su un computer nella rete del locale, ogni pochi secondi chiede a `/ponte/lavori/` cosa c'è da stampare, porta i fogli già impaginati alla stampante (porta 9100) e riferisce l'esito; chiama sempre lui, sul router non si apre niente. Pezzi: `app/services/stampa_escpos.py` (righe di un foglio → byte ESC/POS, con `FS .` in testa perché le SOL801 partono in modalità caratteri cinesi), `app/services/ponte_service.py` (stampanti, tempi, token di cui tiene solo l'impronta, coda `ponte_lavori` per i fogli di prova, fonti registrate dai moduli con `registra_fonte`), `app/routers/ponte_router.py`, `app/models/ponte_db.py` (`ponte.sqlite3`), seme `locali/<locale>/seeds/ponte.json`. Chi lo usa: la Comanda (`comande_stampa`, fonte «comande»); domani la Cassa. Le stampanti nascono spente; indirizzi e tempi stanno nel DB. Da fare: avviso M.A quando la stampa è ferma, Raspberry al posto del Mac, cosa fare senza internet. Proposta e fogli: [canvas](https://claude.ai/artifact/9Qck2hjpJGCXwmi6PY6FuK); prova su carta: [operativo/rete.md](operativo/rete.md); uso: `ponte/LEGGIMI.md`.
- ✅ **M.J Pubblicazione web** (sessione 2026-08-03) — `app/services/ftp_publish_service.py` + `app/routers/pubblicazione_router.py` + `frontend/src/components/PubblicaSulSito.jsx`. Carica i PDF pubblici (oggi solo carta vini; il menu pranzo dal 2026-11-08 il sito lo legge da `/pranzo/public/settimana/`) sull'FTP dell'hosting con nome fisso e upload atomico. Config in `.env` sul VPS.
- 🟡 **M.D Email service — PARZIALE** (sessione 2026-07-30; lettura IMAP della posta in arrivo dal 2026-11-13): lo strato basso c'è, `app/services/email_service.py` (SMTP da .env, allegati, esito + `.eml` per archivio, email di prova). L'ha sbloccato il primo workflow che lo rendeva bloccante: la comunicazione UNI-Intermittenti si trasmette solo via email. **Manca ancora** il M.D pieno: template HTML brandizzati, coda/retry, invio asincrono. Vedi [`modulo_intermittenti.md`](modulo_intermittenti.md) e [`roadmap.md`](roadmap.md) §M.

**Regola critica:** il PDF della Carta Vini (`carta_vini_service.py` + endpoints `/vini/carta/pdf*`) ha un motore dedicato e NON deve essere sostituito con M.B. Ha requisiti specifici (TOC, layout calici) che giustificano il motore separato.

---

## Mattoni identificati

Servizi/componenti riutilizzabili che piu' moduli richiedono. Costruirli PRIMA evita rework.

### M.A — Notifiche (backend + frontend)

**Cosa:** sistema centralizzato di notifiche in-app.
**Backend:** `app/services/notifiche.py` → `crea_notifica(destinatari, tipo, titolo, testo, link, urgenza)`
**DB:** tabella `notifiche` (id, destinatario_id, destinatario_ruolo, tipo, titolo, testo, link, urgenza, letta, created_at)
**Frontend:** hook `useNotifiche()` + `<NotificaBadge>` in Header + `<NotifichePanel>` dropdown
**Effort:** M (1 sessione)
**Roadmap:** 9.1

**Chi lo usa:**
| ID | Modulo | Come |
|----|--------|------|
| 9.2 | Bacheca staff | Comunicazioni fissate = notifiche speciali con flag `broadcast` |
| 9.3 | Preventivi | Stato cambiato → notifica staff |
| 9.4 | Prenotazioni | Nuova prenotazione, no-show, cancellazione |
| 9.5 | Dipendenti | Scadenza documento imminente |
| 9.6 | Cantina | Vino sotto scorta |
| 4.6 | FoodCost | Ricetta supera soglia % |
| 3.7 | Flussi | Scadenza fattura/F24/rata |
| 2.7 | Prenotazioni | Lista d'attesa — posto liberato |
| Home | Widget Attenzione | Aggrega notifiche non lette per tipo |

**Push sui dispositivi (2026-11-24, fase 1)** — spec: [spec_notifiche_push.md](spec_notifiche_push.md). Decisione di Marco: push vere dalla PWA adesso, app nativa come obiettivo; per questo il servizio è **a canali** (`webpush` oggi, `apns` domani).
- **Backend:** `app/services/notifiche_push.py` → `manda_a_utente(username, titolo, corpo, link, tag)`, `registra`, `togli`, `stato`, `prova`; `CANALI` = canale → funzione d'invio. Web push senza librerie nuove (RFC 8291 + VAPID con `cryptography`, invio con `httpx`); chiavi del locale generate da sole e cifrate con `TRGB_SECRET_KEY`. MAI chiamare un servizio push a mano.
- **DB:** `notifiche_dispositivi`, `notifiche_push_config` (in `notifiche.sqlite3`, create al boot).
- **Rotte:** `GET /notifiche/push/stato`, `POST /notifiche/push/dispositivi`, `DELETE /notifiche/push/dispositivi/{id}`, `POST /notifiche/push/prova` — tutti i ruoli, ognuno i suoi dispositivi.
- **Frontend:** `utils/push.js` (l'unico punto che parla con le push), `components/NotifichePush.jsx` (riquadro in fondo al pannello del campanello), `public/sw.js` (`push`, `notificationclick`).
- **Fase 2 (2026-11-24):** `crea_notifica` avvisa `notifiche_push.avvia_da_notifica`: la notifica diventa push se il suo tipo è acceso in `notifiche_push_regole` (Impostazioni › Notifiche › «📲 Push sul telefono», `GET/PUT /notifiche/push/regole`, admin), a chi la vede nel campanello (`destinatari`), in un thread. Accesi di partenza: `notifiche_db.PUSH_ACCESE_DI_PARTENZA`. Per mandare a più ruoli: `notifiche_service.crea_per_destinatari` («admin» comprende superadmin); dal connettore: `notifica_crea`. Un tipo nuovo nasce spento: per farlo suonare lo si accende da Impostazioni e gli si dà un nome in `notifiche_push.ETICHETTE`.

---

### M.B — PDF brand service (backend)

**Cosa:** generatore PDF con branding TRGB (header logo, footer, stili uniformi).
**Backend:** `app/services/pdf_brand.py` → `genera_pdf(tipo, dati, titolo)` che restituisce bytes o file path
**Template:** header con logo gobbette + dati osteria, corpo parametrico, footer con numero documento + data
**Libreria:** reportlab (gia' nel progetto) o weasyprint
**Effort:** M (1 sessione per il servizio base + 1 template dimostrativo)
**Roadmap:** 8.5

**Chi lo usa:**
| ID | Modulo | Documento |
|----|--------|-----------|
| 10.3 | Preventivi | PDF preventivo con righe, totale, condizioni |
| 7.3 | Cantina | Carta vini con TOC cliccabile |
| 4.2 | FoodCost | Scheda ricetta con costi ingredienti |
| 4.5 | CG | P&L mensile esportabile |
| 6.2 | Dipendenti | Busta paga/cedolino allegato |
| 3.8 | Flussi | Report cash flow previsionale |

---

### M.C — WA composer (frontend)

**Cosa:** utility centralizzata per comporre e aprire messaggi WhatsApp.
**Frontend:** `utils/whatsapp.js` → `openWhatsApp(telefono, testo)` + `composeFromTemplate(template, variabili)`
**Config:** template WA editabili in Impostazioni per modulo (gia' parziale in Dipendenti cedolini)
**Effort:** S (mezza sessione — la logica esiste sparsa, va consolidata)
**Roadmap:** nuovo, trasversale

**Chi lo usa:**
| ID | Modulo | Messaggio |
|----|--------|-----------|
| 5.2 | CRM | Link rapido da scheda cliente |
| 5.3 | CRM | Auguri compleanno |
| 6.1 | Dipendenti | Invio cedolino (gia' fatto, da migrare al composer) |
| 2.4 | Prenotazioni | Conferma prenotazione |
| 2.7 | Prenotazioni | Notifica posto libero (lista attesa) |
| 10.3 | Preventivi | Invio preventivo PDF |

---

### M.D — Email service brand (backend) 🟡 PARZIALE

**Stato:** strato SMTP FATTO (sessione 2026-07-30), template brand DA FARE. Sbloccato dalla comunicazione UNI-Intermittenti, che si trasmette solo via email.
**Cosa:** servizio invio email; oggi testo semplice + allegati, in futuro template HTML brandizzato.
**Backend:** `app/services/email_service.py` → `invia_email(to, subject, body, allegati)`, `invia_test(to)`, `stato()`, `salva_config()`
**Config:** **configurabile dal gestionale** (Impostazioni Sistema → Email, `app/routers/email_router.py`): sta in `email_settings.json` nella cartella dati del locale — quindi diversa per ogni installazione — con password cifrata (Fernet, chiave `TRGB_SECRET_KEY` nel .env, che nei backup non finisce). Il `.env` (SMTP_*) resta come fallback.
**Config:** SMTP settings in .env, template base HTML con header/footer TRGB
**Effort:** M (1 sessione — SMTP + template engine + template base)
**Roadmap:** 8.6 (parziale)

**Lettura — posta in arrivo** (2026-11-13, mig 230, sistema 5.96): `app/services/email_in_service.py` + `app/models/email_db.py` (DB `email.sqlite3`: `email_in`, `email_in_cursore`, `email_in_giri`). La casella del canale si legge via **IMAP in sola lettura** con le stesse credenziali dell'SMTP (server IMAP: `email_lettura.json` › `.env` `IMAP_HOST` › il server SMTP con «smtp» → «imap», porta 993): INBOX aperta con EXAMINE, `BODY.PEEK`, UID + UIDVALIDITY tenuti; non cancella, non sposta, non cambia flag. Job ogni 5 minuti (thread al boot, `avvia_periodico`); primo avvio = ultimi 60 giorni; cambio di UIDVALIDITY = rilettura della finestra, doppioni fermati dal Message-ID unico; casella irraggiungibile = errore in `email_in_giri` e nuovo tentativo al giro dopo. HTML → testo semplice ripulito (niente tag, immagini, link attivi); allegati solo elencati; oltre `max_mb` solo l'intestazione. I moduli si agganciano con `registra_abbinatore(abbina, dopo, descrivi)` (oggi i preventivi: `preventivi_email_risposte.py`), così la piattaforma non importa nessun modulo. API `GET /email/in`, `GET /email/in/{id}`, `POST /email/in/{id}/stato`, `GET/PUT /email/lettura/`, `POST /email/lettura/giro` (admin); Impostazioni Sistema › Email › «📥 Posta in arrivo»; connettore `posta_trgb_*`. Test: `tests/test_email_in.py`.

**Lettura — le altre caselle del locale** (2026-11-19, mig 239, sistema 6.5): `app/services/email_caselle_service.py` (tabelle `email_posta`, `email_posta_cursore`, `email_posta_giri` in `email.sqlite3`). Stesso motore `CasellaImap` (che ora apre qualsiasi cartella, fa LIST e legge i FLAGS, sempre in sola lettura) su più caselle: config in `email_caselle.json` (caselle, password cifrata con `TRGB_SECRET_KEY` o `.env` `POSTA_PASSWORD_<ID>`), job ogni 10 minuti, primo import 30 giorni. Cartelle trovate da SPECIAL-USE e dal nome; posta in arrivo/spam/cestino interi, Inviata solo intestazioni; flag e presenza riletti per 14 giorni; PEC letta dentro `postacert.eml`; massive separate; «risposto» = flag `\Answered` o mail dell'Inviata che la cita. Rotte `/email/caselle/` e `/email/posta`, MCP `posta_elenco`/`posta_leggi`, UI Impostazioni › Email › «📬 Altre caselle del locale». La casella del gestionale resta in `email_in_service` (abbinamento ai preventivi); `posta_elenco` le unisce.

**Caselle personali** (2026-12-02, sistema 6.25, nessuna migrazione): in `email_caselle.json` ogni casella può avere `proprietario` (username) e `q` (la legge l'AI dal connettore, acceso se manca). `email_caselle_service.consentite(user, locali, via_ai)` è l'UNICO punto che dice quali caselle vede chi (superadmin tutte; gli altri le proprie + quelle del locale se hanno Clienti › Posta; via connettore solo quelle con `q`): chi aggiunge una rotta o uno strumento che legge `email_posta` o `email_bozze` deve passare `solo=consentite(…)` a `elenco`/`leggi`/`stato`/`bozze` e chiamare `email_scrittura_service.verifica_accesso` prima di scrivere. `salva_casella(dati, di=username)` è il salvataggio di chi sistema la propria.

**Tipi, PEC, gestita** (2026-12-02, sistema 6.26, mig 262): `tipo_di(c)` = comune | personale | pec; `pec` è un campo esplicito del file delle caselle (se manca si riconosce da indirizzo/server). `consentite(…, pec=False)` toglie le PEC del locale a chi non ha `clienti/posta_pec`; `elenco(senza_pec=True)` le tiene fuori da «Tutte». `elimina_casella` solo per le mai lette. `segna_gestita(id, gestita, da)` scrive `email_posta_gestite` (casella + Message-ID): chi legge `email_posta` per decidere «da rispondere» deve tenerne conto (`elenco` e `leggi` lo fanno già).

**Allegati delle bozze** (2026-12-11, mig 268, sistema 6.33): `app/services/email_allegati_service.py` (tabelle `email_bozze_allegati`, `email_caricamenti`; file in `<upload>/email_bozze/<bozza>/`). `prepara()` controlla nome, tipo e peso senza scrivere, `salva()` scrive; `registra_fonte(nome, risolvi, descrizione, modulo=)` è il modo in cui un modulo dichiara i file che sa dare a una mail (oggi `utenza` e `pratica`): il mattone non importa dai moduli. Link di caricamento usa-e-getta: `crea_caricamento` / `leggi_caricamento` / `consuma_caricamento`. Limiti in `email_caselle.json`. Chi deve allegare a una mail usa questo, non scrive file a mano.

**Scrittura — bozze e invii** (2026-11-20, mig 241, sistema 6.7): `app/services/email_scrittura_service.py` (tabella `email_bozze`). `email_service.invia_email(..., account=)` e `costruisci_messaggio(...)` mandano o costruiscono da un'altra casella del locale. `ScrittoreImap` (sottoclasse di `CasellaImap`) fa solo APPEND (Bozze, Inviata) e toglie le bozze messe da TRGB per Message-ID. Bozza di norma, invio solo su «manda» di Marco, PEC solo bozza. Rotte `/email/bozze`, MCP `posta_bozza`/`posta_invia`/`posta_bozze`/`posta_bozza_annulla`. Dal 2026-11-21 `ScrittoreImap.cestina` sposta nel Cestino UNA mail scelta da Marco dalla pagina Posta (UID verificato con l'UIDVALIDITY, se no Message-ID; solo in arrivo/spam, mai PEC): rotta `POST /email/posta/{id}/cestina`, nessuno strumento MCP.

**Chi lo usa:**
| ID | Modulo | Email |
|----|--------|-------|
| 2.4 | Prenotazioni | Conferma/reminder prenotazione |
| 10.3 | Preventivi | Invio preventivo |
| 5.3 | CRM | Auguri compleanno |
| 5.1 | CRM | (Mailchimp gestisce il bulk, ma single email servono) |

---

### M.E — Calendar component (frontend) ✅

**Stato:** IMPLEMENTATO sessione 48 (2026-04-19)
**Cosa:** componente React calendario riutilizzabile (giorno/settimana/mese) con eventi colorati. Stateless, controllato — il chiamante gestisce `view`, `currentDate`, `events[]`.
**Frontend:** `frontend/src/components/calendar/CalendarView.jsx` (pubblico) + `MonthView.jsx`, `WeekView.jsx`, `DayView.jsx`, `calendarUtils.js`, `constants.js`
**Spec completa:** [`docs/mattone_calendar.md`](mattone_calendar.md)
**Demo:** `/calendario-demo` (admin/superadmin, non linkata da menu) → `frontend/src/pages/admin/CalendarDemo.jsx`
**Come usarlo:**
```jsx
import { CalendarView } from "../../components/calendar";

<CalendarView
  view={view} onViewChange={setView}
  currentDate={date} onDateChange={setDate}
  events={events}
  onSelectDate={(d) => ...}
  onSelectEvent={(ev) => ...}
/>
```
**Shape evento:** `{ id, start: Date, end?: Date, allDay?: bool, title, subtitle?, color?: "blue"|"red"|"green"|"amber"|"violet"|"slate", icon?: emoji, meta?: {...} }`
**Tastiera:** ←/→ nav, `T` oggi, `M`/`S`/`G` cambio vista.
**Escape hatches:** `renderEvent(ev, {view, compact})` per custom card, `renderDayCell(day, events, ctx)` per celle custom (caso turni dipendenti con linee colorate per ruolo).
**Limiti v1:** no drag&drop, no creazione inline (click restituisce callback), no fusi multipli.
**Effort reale:** 1 sessione (step 1→5 autonomi).

**Chi lo usa:**
| ID | Modulo | Vista |
|----|--------|-------|
| 3.7 | Flussi | Scadenziario: fatture, rate, stipendi, F24 |
| 6.4 | Dipendenti | Calendario turni settimanale/mensile |
| 6.5 | Dipendenti | Scadenze documenti |
| 2.1 | Prenotazioni | Mini-calendario nell'agenda (gia' previsto) |

---

### M.F — Alert engine (backend) ✅

**Stato:** IMPLEMENTATO sessione 40 (2026-04-16)
**Cosa:** motore che controlla soglie/scadenze e genera notifiche automatiche via M.A.
**Backend:** `app/services/alert_engine.py` → `run_all_checks()` / `run_check(name)`
**Router:** `app/routers/alerts_router.py` → `GET /alerts/check/` (dry-run), `POST /alerts/run/` (con notifiche)
**Logica:** registry di checker con decoratore `@register_checker(name)`. Anti-duplicato integrato (max 1 notifica ogni 12-24h per tipo).
**Trigger:** automatico da `GET /dashboard/home` (ogni apertura Home). Anche manuale da endpoint.
**Dipende da:** M.A (notifiche)
**Effort:** S (mezza sessione)
**Roadmap:** nuovo, trasversale

**Checker implementati:**
| Checker | Modulo | Cosa controlla | Anti-duplicato |
|---------|--------|----------------|----------------|
| `fatture_scadenza` | Acquisti | Fatture non pagate scadute o in scadenza 7gg | 12h |
| `dipendenti_scadenze` | Dipendenti | Documenti in scadenza entro alert_giorni (default 30) | 24h |
| `vini_sottoscorta` | Vini | Vini con qta < scorta_minima (resiliente se colonna manca) | 24h |

**Checker futuri (da aggiungere):**
| ID | Modulo | Check |
|----|--------|-------|
| 4.6 | FoodCost | Ricette sopra soglia % |
| 3.7 | Flussi | Rate in scadenza |

---

### M.G — Sistema permessi (backend + frontend)

**Chi lo usa:** TUTTI i moduli.

#### Fase 1 — guardie riutilizzabili ✅ FATTA (2026-09-01)

**File:** `app/services/permessi.py`. **Origine:** [audit permessi 2026-09-01](audit_permessi_2026-09-01.md) — 636 endpoint su 836 fermi a `Depends(get_current_user)` (= qualsiasi ruolo autenticato) e 8 helper di guardia diversi, uno per router.

```python
from app.services.permessi import richiede_ruoli, solo_admin, verifica_ruoli, ha_ruoli

# 1. Su un endpoint, senza bisogno dell'utente nel corpo
@router.delete("/{id}", dependencies=[Depends(solo_admin())])

# 2. Nella firma, quando l'utente serve
def crea(payload: X, user=Depends(richiede_ruoli("admin", "contabile"))):

# 3. Su tutto il router — il default diventa chiuso
router = APIRouter(prefix="/banca", dependencies=[Depends(solo_admin())])

# 4. Dentro il corpo, quando il permesso dipende da un dato a runtime
verifica_ruoli(user, "admin", cosa="i costi del personale")

# 5. Per decidere COSA restituire invece che SE (payload ridotto ai non-admin)
if not ha_ruoli(user, "admin"): righe = spoglia(righe)
```

Due scelte da conoscere:
- **`superadmin` è implicito ovunque compaia `admin`** — specchio di `is_admin()` e di `roleMatch()` nel frontend. Dimenticarlo taglierebbe fuori il superadmin.
- **I nomi ruolo sono validati all'import**, contro `VALID_ROLES`: `richiede_ruoli("sommellier")` fa fallire il boot con un messaggio chiaro. È il vantaggio pratico principale su un `if` scritto a mano, dove un typo diventa un permesso che non matcha mai — o, in un `not in` scritto male, una porta aperta silenziosa.

**Chi lo usa già:** `foodcost_router`, `menu_router`, e i 4 router del modulo Dipendenti (`dipendenti`, `turni_router`, `intermittenti_router`, `reparti`), che mantengono i loro `_require_admin()` come nomi parlanti ma delegano qui la logica del 403.

#### Fase 1.5 — il backend segue la matrice Moduli ✅ (2026-11-24, permessi 1.1)

Per le pagine che stanno in un **sotto-modulo** della matrice Moduli (Impostazioni Sistema › Moduli, `modules.json` + `modules.runtime.json`) il backend legge i ruoli **da lì**, gli stessi che il frontend usa con `canAccessSub`: chi li cambia dalla UI cambia anche le rotte, senza toccare codice.

```python
from app.services.permessi import richiede_sotto_modulo, ha_sotto_modulo, ruoli_sotto_modulo

_POSTA = richiede_sotto_modulo("clienti", "posta", cosa="la posta del locale")   # dependency, ritorna l'utente
router = APIRouter(prefix="/clienti/whatsapp", dependencies=[Depends(richiede_sotto_modulo("clienti", "whatsapp"))])
if ha_sotto_modulo(user, "clienti", "posta"): ...
```

- `admin` e `superadmin` passano sempre (la matrice non può chiudere fuori l'amministratore).
- Sub che non c'è → ruoli del modulo; modulo che non c'è → solo admin. Per questo una sub nata dopo il primo deploy va in `SUB_DA_AGGIUNGERE` di `modules_router.py`: senza, la protezione ricadrebbe sui ruoli larghi del modulo.
- Le azioni di configurazione (caselle, collegamenti) restano su `richiede_ruoli("admin")`: la matrice decide chi **usa** la pagina, non chi la configura.
- Primi a usarlo: Posta (`email_router`, sub `clienti/posta`) e WhatsApp (`clienti_whatsapp_router.pagina_router`, sub `clienti/whatsapp`), admin + capo sala dal 24/11/2026.

#### Fase 2 — matrice configurabile ⏳ DA FARE

**Cosa:** matrice ruolo × azione modificabile da UI, senza toccare il codice.
**Backend:** tabella/config matrice + `check_permission(azione)` che sostituisce l'implementazione della fase 1.
**Frontend:** hook `usePermissions()` + wrapper `<CanDo action="modulo.azione">`.
**Effort:** M (1 sessione). **Roadmap:** 8.7.

Le chiamate scritte in fase 1 non cambiano: cambia cosa c'è dentro `verifica_ruoli`.

---

### M.H — Import/diff engine (backend)

**Cosa:** pattern riutilizzabile per import dati esterni con coda di revisione differenze.
**Backend:** gia' implementato in `clienti_router.py` per TheFork. Da estrarre in servizio generico.
**Pattern:** upload file → parser → match con dati esistenti → coda diff → risolvi accept/reject
**Effort:** S (estrazione da codice esistente)
**Roadmap:** nuovo, trasversale

**Chi lo usa:**
| ID | Modulo | Import |
|----|--------|--------|
| 5.11 | CRM | Clienti da TheFork CSV |
| 7.5 | Cantina | Listino Excel con diff interattivo |
| 3.4 | Flussi | Movimenti carta di credito |
| 3.9 | Flussi | Movimenti banca CSV/PSD2 |

---

### M.I — UI primitives TRGB-02 (frontend) ✅

**Cosa:** set di componenti React riutilizzabili che applicano la palette TRGB-02 e uniformano il look&feel di ogni pagina. Sostituiscono decine di duplicazioni di classi Tailwind (bottoni, badge, header pagina, empty state).
**Dove:** `frontend/src/components/ui/`
**Stato:** pronti, opt-in. Le pagine esistenti continuano a funzionare, le nuove usano i mattoni.

**Componenti:**
| Nome | Props principali | Uso |
|------|------------------|-----|
| `<Btn>` | `variant` (primary/secondary/success/danger/warning/ghost/chip), `size` (sm/md/lg), `tone` (per chip), `loading`, `as` | Bottone unificato con focus ring brand-blue, touch target 44pt su `md/lg`, spinner inline su `loading` |
| `<PageLayout>` | `title`, `subtitle`, `actions`, `toolbar`, `nav`, `wide`, `background`, `padded` | Wrapper pagina: bg-brand-cream + container max-w-7xl + header standard (h1+subtitle+azioni) + slot opzionali sub-nav e toolbar |
| `<StatusBadge>` | `tone` (success/warning/danger/info/neutral/brand/violet), `size` (sm/md/lg), `dot` | Badge compatto di stato, sostituisce la scrittura ripetitiva `bg-xxx-100 text-xxx-700 border` |
| `<EmptyState>` | `icon` (emoji), `title`, `description`, `action`, `watermark`, `compact` | Stato vuoto con watermark gobbette R/G/B sfumate sullo sfondo (roadmap 8.1) |
| `<ModuleNav>` (2026-09-28) | `title`, `homePath`, `color` (amber/emerald/indigo/orange/purple/rose/sky/teal), `tabs` [{key,label,icon,path,badge?,soon?,mobile?}], `isActive(tab)` | Barra di sezione. Da `sm` in su la fila di tab (scorre se non ci sta); su telefono un pulsante «voce attuale ▾» che apre l'elenco dal basso. `mobile:false` = voce spostata sotto «Meglio dal computer» nel telefono. La usano tutte le *Nav.jsx di sezione tranne `tasks/Nav.jsx` (ha già la sua barra in basso) — ogni Nav resta padrona di QUALI tab e CHI le vede, ModuleNav fa solo la forma |

**Import:**
```jsx
import { Btn, PageLayout, StatusBadge, EmptyState } from "../../components/ui";
```

**Regola di migrazione:** quando si tocca una pagina per altro motivo, sostituire i pattern hardcoded con i mattoni se non aggiunge rischio. Niente refactor massivo one-shot (memoria "no blocchi accoppiati").

**Effort iniziale:** S (già fatto, sessione 2026-04-18)
**Effort migrazione pagine esistenti:** M, diluito sul tempo

**Chi li usa / userà:**
| Pagina | Priorità |
|--------|----------|
| Pagine nuove (roadmap) | SEMPRE |
| Pagine refactorate | opportunistico |
| Home, Login | già uniformi, no refactor |

---

### M.J — Pubblicazione web (backend + frontend) ✅

**Cosa:** carica un file generato dall'app su un server FTP esterno, tipicamente l'hosting del sito pubblico del locale.
**Dove:** `app/services/ftp_publish_service.py`, `app/routers/pubblicazione_router.py`, `frontend/src/components/PubblicaSulSito.jsx`
**Implementato:** 2026-08-03

**Perché esiste:** il sito di Tre Gobbi è un WordPress, ma i PDF che i clienti scaricano (menu del pranzo, carta vini) non stanno nel CMS: sono file statici in `/privata/` sull'hosting Aruba, caricati via FTP. Prima si scaricava il PDF dall'app e lo si ricaricava a mano col client FTP. Ora lo fa l'app.

**Come funziona:**
- **Nome remoto fisso** (`carta-vini.pdf`): il link su WordPress si mette una volta e non si tocca più. Override via `.env` (`FTP_FILE_CARTA_VINI`), passato per `basename` — un `../` in `.env` non scrive fuori da `FTP_DIR`.
- **Upload atomico**: si carica su `<nome>.<pid>.<random>.part` e si fa RENAME solo a trasferimento completo. Se la linea cade, sul sito resta il PDF vecchio integro, mai un file troncato. Il temporaneo è unico per tentativo: due pubblicazioni contemporanee (bottone premuto due volte) non si sovrascrivono a vicenda promuovendo un file misto.
- **Se il server rifiuta il RENAME su destinazione esistente** (comportamento comune) si entra nel ramo lento: si **scarica in memoria il file attualmente pubblicato**, poi si cancella e si promuove il nuovo; se la promozione fallisce si rimette su il vecchio con uno STOR. Un `.bak` sul server non basterebbe: se il RENAME è vietato per quel nome lo è anche il rename di ripristino, e il sito resterebbe a 404.
- **Storico** in `web_publish_log` (tabella platform in `notifiche.sqlite3`, creata una volta per processo, nessuna migrazione): alimenta il "Ultima pubblicazione: …" in UI.
- **Fallimento → notifica M.A** globale (non `dest_ruolo="admin"`: il match è per uguaglianza esatta e Marco è `superadmin` — stesso inciampo già visto in `turni_service.py`).
- **`POST /pubblicazione/test/` scrive davvero**: carica un file sonda da 4 byte e lo cancella. Login + listing da soli non dicono nulla — un utente FTP in sola lettura li supera e poi fallisce alla prima pubblicazione vera.
- **`stato()` di default è minimo** (`configurato`, `mancanti`). Host, utente e cartella solo con `completo=True`, riservato agli admin: un cameriere loggato non ha motivo di conoscere l'utenza FTP dell'hosting.

**Config (`.env` sul VPS, riletta a ogni chiamata):**
```
FTP_HOST=ftp.tregobbi.it
FTP_USER=...
FTP_PASS=...
FTP_PORT=21
FTP_DIR=/privata
FTP_TLS=auto          # auto = prova FTPS e ricade in chiaro | 1 = solo FTPS | 0 = mai
FTP_TIMEOUT=30
FTP_PASSIVE=1
FTP_BASE_URL=https://www.tregobbi.it/privata
```
`FTP_TLS=auto` con hosting senza FTPS significa **password in chiaro sulla rete**: scelta consapevole, non un bug. Se Aruba accetta FTPS, mettere `FTP_TLS=1`.

**Endpoint:**
| Endpoint | Cosa fa |
|---|---|
| `GET /pubblicazione/stato/` | config FTP completa (mai la password) + ultime pubblicazioni — **admin** |
| `POST /pubblicazione/test/` | login + listing + scrittura di una sonda, subito cancellata — **admin** |
| `GET /pubblicazione/storico/` | ultime N pubblicazioni (contiene gli errori grezzi del server) — **admin** |
| `POST /pranzo/menu/{settimana}/pubblica/` | menu pranzo cliente → sito (admin/chef) |
| `POST /vini/carta/pubblica/` | carta vini **cliente** → sito (admin/sommelier) |

**Regola:** ogni modulo pubblica dal proprio router chiamando il servizio platform — niente import tra router di moduli diversi (regola 2 architettura modulare).

**Mai pubblicare:** la carta vini **staff** (`/vini/carta/pdf-staff`) è interna. Non deve finire su un server pubblico. Nello stesso giro è stata chiusa una falla pre-esistente: sia la carta cliente sia la staff scrivevano il PDF in `static/`, che è servito **senza autenticazione** — `https://trgb.tregobbi.it/static/carta_vini_staff.pdf` era scaricabile da chiunque ne indovinasse l'URL (l'audit A4 del 2026-07-12 aveva protetto l'endpoint, non il file). Ora entrambe ritornano bytes in `Response`, niente file parcheggiati. **Da fare sul VPS:** cancellare i due residui `static/carta_vini.pdf` e `static/carta_vini_staff.pdf`.

**Non fa (per ora):** SFTP/SCP, sync di cartelle, cancellazione remota, invalidazione cache CDN, retry asincroni.

**Chi lo userà:** qualunque contenuto che oggi si carica a mano sul sito — menu carta, allergeni, PDF eventi, listino banchetti.

---

## Mappa dipendenze: chi dipende da chi

```
LAYER 0 — Mattoni fondazione (nessuna dipendenza tra loro)
═══════════════════════════════════════════════════════════
  M.A Notifiche          M.B PDF brand       M.C WA composer
  M.D Email service      M.G Permessi        M.H Import engine

LAYER 1 — Servizi composti (usano 1+ mattone di Layer 0)
═══════════════════════════════════════════════════════════
  M.E Calendar ─────────── standalone, ma si arricchisce con M.A
  M.F Alert engine ─────── dipende da M.A (genera notifiche)
  9.2 Bacheca staff ────── dipende da M.A (tipo speciale di notifica)

LAYER 2 — Moduli che usano i mattoni
═══════════════════════════════════════════════════════════
  (ogni modulo elenca i mattoni che usa)
```

---

## Cascata per modulo — chi usa cosa

### Prenotazioni (§2)
```
2.1 Agenda ─────────── M.E (calendar), M.G (permessi)
2.2 Mappa tavoli ───── nessun mattone
2.3 Widget pubblico ── nessun mattone (e' un form standalone)
2.4 Conferme ───────── M.C (WA), M.D (email)
2.5 Distacco TF ────── M.H (import engine)
2.6 No-show ────────── M.A (notifiche), M.F (alert)
2.7 Lista attesa ───── M.A (notifiche), M.C (WA)
2.8 Report coperti ─── nessun mattone
```

### Flussi di Cassa (§3)
```
3.1 Bug storni ─────── nessun mattone
3.2 Riconciliazione ── nessun mattone
3.3 Multi-conto ────── nessun mattone
3.4 Carta credito ──── M.H (import engine)
3.5 Contanti ───────── nessun mattone
3.6 Dashboard ──────── nessun mattone
3.7 Scadenziario ───── M.E (calendar), M.A (notifiche), M.F (alert)
3.8 Cash flow ──────── M.B (PDF per export)
3.9 Import banca ───── M.H (import engine)
```

### Controllo Gestione / FoodCost (§4)
```
4.1 Note credito ───── nessun mattone
4.2 PDF ricette ────── M.B (PDF brand)
4.3 Dashboard FC ───── nessun mattone
4.4 Storico costi ──── nessun mattone
4.5 P&L mensile ────── M.B (PDF per export)
4.6 Alert soglia ───── M.A (notifiche), M.F (alert engine)
4.7 Margine piatto ─── nessun mattone
```

### Clienti / CRM (§5)
```
5.1 Mailchimp ──────── nessun mattone (usa API Mailchimp)
5.2 WA link ────────── M.C (WA composer)
5.3 Compleanni ─────── M.C (WA), M.D (email)
5.4 Note rapide ────── nessun mattone
5.5 Merge preview ──── nessun mattone
5.6 Filtri campagne ── nessun mattone
5.7 Audit log ──────── nessun mattone
5.8 Google Contacts ── nessun mattone
5.9 RFM ────────────── nessun mattone
5.10 Timeline ──────── nessun mattone (componente UI, ma beneficia di dati da tutti i moduli)
5.11 Import TF ─────── M.H (import engine)
```

### Dipendenti (§6)
```
6.1 Template WA ────── M.C (WA composer — migrare codice esistente)
6.2 PDF cedolino ───── M.B (PDF brand)
6.3 Checklist turno ── nessun mattone
6.4 Calendario turni ─ M.E (calendar)
6.5 Scadenze alert ─── M.A (notifiche), M.F (alert engine)
6.6 Costo orario ───── nessun mattone
```

### Cantina / Vini (§7)
```
7.1 Discontinuato UI ─ nessun mattone
7.2 Carta pubblica ─── nessun mattone (pagina web)
7.3 PDF carta ──────── M.B (PDF brand)
7.4 iPratico test ──── nessun mattone
7.5 Import Excel ───── M.H (import engine)
7.6 Alert sottoscorta ─ M.A (notifiche), M.F (alert engine)
7.7 Storico prezzi ─── nessun mattone
7.8 Inventario iPad ── nessun mattone
```

### Preventivi (§10)
```
10.1 CRUD base ─────── nessun mattone
10.2 Template+righe ── nessun mattone
10.3 PDF + invio ───── M.B (PDF brand), M.C (WA), M.D (email)
10.4 Versioning ────── M.A (notifiche per staff)
```

---

## Ordine di sviluppo consigliato — 4 Wave

### Wave 0 — Mattoni fondazione (~2-3 sessioni)

Obiettivo: costruire i servizi condivisi. Nessun modulo nuovo, ma tutto quello che viene dopo va piu' veloce.

| Sessione | Cosa | Mattoni |
|----------|------|---------|
| S1 | Notifiche infrastruttura + Bacheca staff | M.A + 9.1 + 9.2 |
| S2 | PDF brand service + WA composer centralizzato | M.B + M.C + 8.5 |
| S3 (opz.) | Email service brand + Alert engine | M.D + M.F |

> M.G (permessi) e M.H (import engine) e M.E (calendar) si possono fare on-demand quando servono al primo modulo che li richiede. Non bloccano nulla.

### Wave 1 — Preventivi + CRM quick wins (~2-3 sessioni)

Primo modulo che sfrutta TUTTI i mattoni della Wave 0.

| Sessione | Cosa | Usa |
|----------|------|-----|
| S4 | Preventivi fase A+B (CRUD + template + righe) | 10.1 + 10.2 |
| S5 | Preventivi fase C+D (PDF + WA + versioning + notifiche) | 10.3 + 10.4 → M.B + M.C + M.A |
| S6 | CRM: WA links + compleanni + note rapide | 5.2 + 5.3 + 5.4 → M.C |

### Wave 2 — Prenotazioni (~4-5 sessioni)

Modulo piu' grande, ma i mattoni sono gia' pronti.

| Sessione | Cosa | Usa |
|----------|------|-----|
| S7-S8 | Agenda + mini-calendario | 2.1 → (M.E se serve) |
| S9-S10 | Mappa tavoli | 2.2 |
| S11 | Widget pubblico + conferme | 2.3 + 2.4 → M.C + M.D |

### Wave 3 — Moduli esistenti potenziati (ordine libero)

Ogni modulo ora puo' agganciare i mattoni senza lavoro extra.

| Cosa | Usa | Effort |
|------|-----|--------|
| 7.3 PDF carta vini | M.B | S |
| 4.2 PDF ricette | M.B | S |
| 6.2 PDF cedolini | M.B | S |
| 6.5 Scadenze alert | M.A + M.F | S |
| 7.6 Sottoscorta alert | M.A + M.F | S |
| 4.6 FoodCost alert | M.A + M.F | S |
| 3.7 Scadenziario | M.E + M.A + M.F | M |
| 6.4 Calendario turni | M.E | M |
| 5.10 Timeline unificata | aggrega dati da tutti | S |
| Hook notifiche 9.3-9.6 | M.A | S cad. |

> In Wave 3 ogni sessione produce 2-3 feature perche' i mattoni sono gia' li'. Una sessione che prima costava M ora costa S.

---

## Riepilogo benefici

**Senza mattoni:** ogni modulo reimplementa PDF, WA, notifiche, alert → 76 punti, ciascuno autonomo, effort totale alto, inconsistenze UI/UX.

**Con mattoni:** ~2-3 sessioni in piu' all'inizio, ma:
- Wave 3 dimezza i tempi (S invece di M su quasi tutto)
- Zero duplicazione codice
- UX coerente (stessi PDF, stesse notifiche, stesso WA ovunque)
- Ogni nuovo modulo futuro parte gia' con l'infrastruttura

---

## Note per Claude futuro

- Prima di sviluppare un punto della roadmap, controllare in questa mappa se usa mattoni
- Se il mattone non esiste ancora, valutare con Marco se costruirlo prima o fare inline e rifattorizzare dopo
- I mattoni hanno test isolati: ogni servizio ha i suoi unit test prima di essere usato dai moduli
- I mattoni vivono in `app/services/` (backend) e `components/shared/` + `utils/` (frontend)
