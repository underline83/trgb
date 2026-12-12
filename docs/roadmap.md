# TRGB Gestionale — Roadmap (riorganizzata 2026-05-07)

> **Tipo:** 📄 pagina wiki · **Stato:** attuale · **Ultima verifica:** —
> **Vedi anche:** [problemi.md](problemi.md), [changelog.md](changelog.md), [refactor_monorepo.md](refactor_monorepo.md), [index.md](index.md)

**Ultimo aggiornamento:** 2026-10-10 — nuove sezioni **MK — Altri strumenti nel connettore MCP** (dipendenti per primi) e **ML — Posta nel connettore MCP** (fase 1 PEC, fase 2 caselle @tregobbi.it), dentro PRT.

**Aggiornamento precedente:** 2026-10-02 — riallineata ai lavori da giugno a ottobre (prima ferma al 19/05): M.G, M.J Pubblicazione web, carta di credito, pagamenti parziali, Intermittenti, Scorte & Frigoriferi + Cucina da iPhone, Cantina mobile, Ordini fornitori, Menu multilingua, omaggi, utenze, formaggi. L'ID M.J era usato due volte: l'Housekeeping diventa **HK**.

**Aggiornamento precedente:** 2026-05-19 — aggiunta sezione "DH — Docs hardening" (post audit autonomo `docs/audit-2026-05-19/`, verdetto adversarial 87/100). Aggiornata V-H.I (non prima 15 giugno) + M.D (non prioritario) + segnati MORT-2 e `/menu/` rinviati. Decisioni PO Marco 2026-05-19.
**Legenda effort:** XS = ~30min · S = ~1h · M = 2-3h · L = 2+ sessioni
**Convenzioni:** ogni voce ha ID stabile `<lettera>.<numero>` raggruppato per modulo. ✅ FATTO + commit hash + data. ⏸ in pausa = decisione Marco.

> **Doc canonici di riferimento:**
> - [`architettura_mattoni.md`](architettura_mattoni.md) — mattoni M.A-M.I (servizi condivisi)
> - [`architettura_locale.md`](architettura_locale.md) — modello multi-tenant `core/` + `locali/<id>/`
> - [`architettura_pattern.md`](architettura_pattern.md) — registry pattern di codice (cookbook)
> - [`stack_tecnico.md`](stack_tecnico.md) — stack tecnico generale (ex `architettura.md`)
> - [`sicurezza_backup.md`](sicurezza_backup.md) — sistema backup post-incidente 4 maggio 2026
> - [`installazione_nuovo_server.md`](installazione_nuovo_server.md) — runbook nuovo cliente
> - [`refactor_monorepo.md`](refactor_monorepo.md) — piano R1-R8 completo (storico/canonico)

> **Sezioni roadmap (ordine):**
> 0. Refactor monorepo — CHIUSO (storico, ref [`refactor_monorepo.md`](refactor_monorepo.md) §6)
> M. Mattoni (M.A-M.I)
> V. Vini (cantina + carta vini + carta bevande)
> R. Ricette / FoodCost
> A. Acquisti (fatture XML + FIC + proforme)
> K. Cassa (chiusure turno + corrispettivi)
> B. Banca (flussi + riconciliazione)
> G. Controllo Gestione (uscite + scadenze + spese fisse)
> D. Dipendenti / Turni / Brigata
> C. Cucina (task + HACCP + pranzo + selezioni + lista spesa)
> MC. Menu Carta (cliente-facing)
> PR. Prenotazioni
> CL. Clienti / CRM / Preventivi
> PRT. Pratiche (+ MK. Altri strumenti connettore, ML. Posta nel connettore MCP)
> ST. Statistiche
> DH. Docs Hardening (post audit autonomo 2026-05-19)
> T. Tecnici / Platform
> S. Vendita prodotto / Commerciale
> U. UX / Brand

---

## 0 — Refactor monorepo (CHIUSO 2026-05-05)

R1-R8 + R6.5 push 1+2+3 + K-bis tutti completati. Vedere [`docs/refactor_monorepo.md`](refactor_monorepo.md) §6 per cronologia commit. Strascichi:
- **K-tris** (T.3) — refactor 3 path PDF cedolini in `dipendenti.py:2209` senza rompere `pdf_path` nei record DB. Listato in §T.

Bug noti chiusi: incidente 4 mag (S60-INC1 in [`problemi.md`](problemi.md)), R6.5 push 3 fix git VPS hook (0.1.1 chiuso 2026-05-07 commit `534c88a5`).

---

## M — MATTONI (servizi condivisi)

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| M.A | Notifiche infrastruttura + DB notifiche | M | ✅ FATTO (S31) | `app/services/notifiche_service.py`, usato da M.F, push.sh, backup_db.sh |
| M.A.2 | **Notifiche push sui dispositivi** — fase 1: dispositivi, chiavi, invio web push, attiva/spegni/prova dal campanello | M | ✅ fase 1 FATTA 2026-11-24 (85878008 backend, 60c38e44 frontend) — push di prova arrivata sull'iPhone di Marco. **Fase 2 🔨 2026-11-24 (da pushare)**: tipi accesi/spenti da Impostazioni › Notifiche, `crea_notifica` che suona, strumento `notifica_crea`; restano la riga nella procedura del giro, chi riceve il giro, l'inciampo admin/superadmin | [spec_notifiche_push.md](spec_notifiche_push.md). A canali: `webpush` oggi, `apns` con l'app nativa (obiettivo). Fase 2: interruttori per tipo e destinatari, aggancio a `crea_notifica`, strumento `notifica_crea` nel connettore |
| M.B | PDF brand service | M | ✅ FATTO (S34) | `app/services/pdf_brand.py`. Carta vini esclusa (motore separato) |
| M.C | WhatsApp composer | S | ✅ FATTO (S31) | `frontend/src/utils/whatsapp.js`, `app/utils/whatsapp.py`, `WA_TEMPLATES` |
| M.E | Calendar component | M | ✅ FATTO (S48 2026-04-19) | `components/calendar/CalendarView.jsx`, demo `/calendario-demo` |
| M.F | Alert engine | S | ✅ FATTO (S40) | `app/services/alert_engine.py` + 3 checker (fatture/dipendenti/vini), anti-duplicato 12-24h |
| M.I | UI primitives | S | ✅ FATTO (2026-04-18) | `components/ui/`: Btn, PageLayout, StatusBadge, EmptyState |
| **M.D** | **Email service brand** | **M** | **🟡 PARZIALE 2026-07-30/08-03** — strato SMTP in `app/services/email_service.py`, canale configurabile da Impostazioni (sistema 5.40). Manca il template HTML brand |  SMTP/Mailgun/Resend + template HTML. Sblocca conferme prenotazioni, invio preventivi, compleanni, busta paga email. Riprendere quando un workflow specifico lo richiede in modo bloccante. |
| **M.H** | **Import engine generico** | **S** | **DA FARE — media** | Estrazione pattern da `clienti_router.py` TheFork. Sblocca: import TF, Excel vini diff, carta credito, banca PSD2 |
| M.G | Sistema permessi centralizzato | M | ✅ FATTO 2026-09-01 (`9a9b9513` + `cc011a4c`) | `app/services/permessi.py`; endpoint con check di ruolo da 200/836 a 776/836 (92%, sistema 5.41). Vini e chiusura cassa esclusi per scelta. Vedi `audit_permessi_2026-09-01.md` | Sostituisce 30+ check `if (ruolo === ...)` sparsi |
| M.J | Pubblicazione web (FTP) | S | ✅ FATTO 2026-08-03 | `ftp_publish_service.py` + «Pubblica sul sito» su menu pranzo e carta vini (sistema 5.39). Vedi `architettura_mattoni.md` |
| M.K | Connettore MCP di claude.ai (`/mcp`, OAuth utente+PIN, solo admin) | M | ✅ FATTO 2026-10-08 | `app/connettore/`, sistema 5.46. Primi strumenti: pratiche. Vedi `connettore_mcp.md` |
| **HK** (era M.J) | **Housekeeping (guardiano del progetto)** | **L** | **DA FARE — media** | 3 livelli: (L1) hook pre-push in `push.sh` blocca pattern sospetti (`__pycache__`, `*.zip` root, `*_dryrun.csv`, `.DS_Store`, mockup in root, TODO fantasma, changelog non aggiornato) + flag `--skip-housekeeping`; (L2) skill `trgb:housekeeping` invocabile on-demand (`/audit`) che riproduce audit completo file-per-file; (L3) scheduled task mensile (primo lunedì 08:00) con report in Bacheca M.A. Razionale: l'audit S51 (20 apr) ha trovato 21.6 MB di rumore + paradoc fantasma; senza un meccanismo automatico il pattern si ripete (eseguito retroattivamente 2026-05-08). Spec dettagliata era in `AUDIT_2026-04-20/mattone_housekeeping.md` (cancellato). Scripts riusabili `scripts/housekeeping/scan_*` per BE/FE/docs/memoria/worktree. |

---

## V — VINI / CANTINA (include carta bevande)

**Aggiornato 2026-05-19:** post-cutover refactor anagrafiche (V.6+V.7+V.8 → CHIUSO con mig 133). Aggiunti task V.20/V.21/V.22 da rivedere insieme. Priorità V.5 da rivedere (parzialmente coperto).

**Ordine prioritari attuali:** V.1 → V.2 → V.3 → poi rivalutare V.5/V.20/V.21/V.22.

| ID | Cosa | Effort | Priorità | Note |
|----|------|--------|----------|------|
| V.1 | Flag DISCONTINUATO UI + filtro | S | **PRIORITARIO 1** | DB ready (consolidato in `STATO_RIORDINO='X'` post mig 124), serve solo UI/filtro nella Cantina v2 |
| V.2 | Alert sottoscorta (M.A + M.F) | S | **🟡 PARZIALE 2026-08-08** | La *logica* c'è: RD.1 ha sostituito "giacenza = 0" con la **copertura in giorni** (`vini_riordino_service.sql_da_riordinare()`, soglia `alert_carta_giorni_copertura`), visibile nel Monitor dashboard e nella pagina Ordini. Resta da fare la **notifica push** (checker M.F + `crea_notifica` M.A) per non dover aprire la dashboard. Vedi §RD sotto |
| V.3 | Storico prezzi fornitore — grafico Recharts | S | **PRIORITARIO 3** | Dati già in `vini_prezzi_storico` |
| **V.20** | **Import/Export Vini v3 — template strutturato 3 fogli (Produttori / Madri / Bottiglie)** | L | **DA RIPRIORITIZZARE** | Post-cutover: template attuale è ancora "piatto" legacy, va rifatto per riflettere nuove anagrafiche strutturate. Match FK per ID o nome con auto-creazione. Vedi task interno #2. |
| **V.21** | **Bulk delete da BulkActionBar Cantina v2 (selezione multipla)** | XS | **DA RIPRIORITIZZARE** | Backend già pronto (DELETE FROM vini_bottiglie WHERE id IN). Manca solo action UI. Task interno #3. |
| **V.22** | **Refactor UX Vista Sommelier (CartaStaff)** | M | **✅ FATTO 2026-07-20** | CartaStaff v2.0 "banco di servizio" (vini 3.72): Preparazione (checklist pre-turno) + Servizio (vendita one-tap con undo, toggle mescita, locazione in evidenza), mobile-first. Restano fuori gli abbinamenti dal madre (parte "strumento di vendita", da valutare come iterazione). Task interno #136. |
| V.5 | Più distributori/rappresentanti per vino | L | **DA RIPRIORITIZZARE** | Tabella `vino_distributori` strutturale. **Parzialmente coperto da refactor (`vini_fornitori` ha 1 rappresentante inline). Da valutare se serve davvero la M:N o 1:1 basta operativamente.** |
| V.4 | Note degustative cliente (AI-generate + edit + visibili in carta cliente) | M | BASSA | Marco S58. Campo `NOTE_DEGUSTAZIONE`. Declassato 2026-05-12 |
| V.O | Ordini ai fornitori (O1–O7) | L | ✅ FATTO 2026-08-02 → 09-27 | pagina /vini/ordini, invio WhatsApp, mig 158–160 (vini 3.75–3.78); riga alla pari della dashboard (3.91). Vedi `modulo_vini_ordini.md` |
| V.9 | Inventario rapido da iPad (mobile-first +/- giacenza) | M | **🟡 FASE 1 FATTA 2026-08-03** | Fase 1 «trova la bottiglia» (CantinaMobile.jsx, /vini/cantina-mobile, vini 3.80): ricerca + filtro per categoria (scaffali/frigo/matrice) + vista per scaffale + scheda mobile, **solo lettura**. Restano fase 2 (+/− giacenze da mobile — tocca i movimenti, con cura) e fase 3 (conta inventario). **Aggiornamento 2026-08-22 → 09-10:** fase 2 fatta — movimentazione dalla scheda (vini 3.86), filtro scaffali (3.85), matrice in ordine colonna/riga (3.88), invariante celle matrice (3.89, mig 176), tasto in Home (mig 175). Resta la fase 3. UI touch. |
| V.10 | Carichi automatici da Fatture XML | M | BASSA | Match iPratico → CARICO automatico. Lato vendite: IP.2 |
| V.11 | PDF carta con TOC cliccabile | S | BASSA | Motore `carta_vini_service.py` esistente |
| V.12 | Import Excel diff interattivo | M | BASSA | Richiede M.H. Probabilmente superato da V.20 quando arriva. |
| V.13 | Inventario fisico mobile con QR/barcode | L | IN CORSO | ✅ tag NFC su scaffali e file, stampa per fila o per scaffale (2026-11-24, vini 4.21, `CantinaMobile.jsx` «🏷️ Tag»). ✅ parte 1 etichette QR → scheda mobile (2026-10-06, `EtichetteVini.jsx`). ✅ scansione in Vendite (2026-10-06, `QrScanner.jsx`). Resta: conta a tappeto da scansione |
| V.14 | Carta vini multi-template (eventi, degustazioni) | M | DA VALUTARE | Motore esistente |
| V.15 | Audit log scheda vino | S | DA VALUTARE | Tabella audit |
| V.16 | Filtri lato server (per dataset > 5000) | M | DA VALUTARE | Solo se scala oltre 1 cliente |
| V.17 | iPratico test e2e completo | S | DA VALUTARE | Test manuale |
| V.18 | Widget alert WA lista spesa (punto 7) | M | DA VALUTARE | Bloccato da V.5 + M.B PDF |
| V.19 | Carta Bevande — TODO da `carta_bevande_todo.md` | M | DA VALUTARE | Cap. dedicato in [`modulo_vini.md`](modulo_vini.md) (consolidamento) |

**Voci CHIUSE dopo il cutover refactor** (storia, lasciate per tracking):
- ~~V.6~~ — Anagrafiche normalizzate → **FATTO 2026-05-19** (mig 125-131 + cutover mig 133)
- ~~V.7~~ — Famiglia vino raggruppa annate → **FATTO 2026-05-19** (concept `madre` raggruppa annate-bottiglie, vista "Madri" in Cantina v2)
- ~~V.8~~ — Vitigni con percentuali → **FATTO 2026-05-19** (mig 131, 5 slot strutturati sul madre + 5 sulla bottiglia per annata)

**Hardening tecnico modulo Vini (sessione 2026-05-12):**

| ID | Cosa | Effort | Stato |
|----|------|--------|-------|
| V-H.A | Fix bug FORMATO droppato dalla CRUD principale (Pydantic) | XS | FATTO 2026-05-12 |
| V-H.B | V-BUG1 admin guard FORCE import | XS | FALSO POSITIVO (endpoint inesistente, guard già presenti su tutti i massive endpoint) |
| V-H.C | Trailing slash uniformati su route Vini | S | FATTO 2026-05-12 (verificato conforme, no modifiche) |
| V-H.D | QTA_TOTALE read-only (opzione 1) + audit FE | S | FATTO 2026-05-12 (era già di fatto sicuro + cintura `data.pop` in `update_vino`) |
| V-H.E | Normalizzazione 4 flag SI/NO → INTEGER 0/1 (CARTA, IPRATICO, BIOLOGICO, VENDITA_CALICE) + rimozione DISCONTINUATO (consolidato in STATO_RIORDINO='X') | M | FATTO 2026-05-12 (mig 124, single shot atomico, backup esplicito) |
| V-H.I | Cleanup completo file legacy (`vini_model.py` con stub deprecati, DB `vini.sqlite3` se vuoto, `*_legacy.jsx` archiviati) | XS | DA FARE — **non prima del 15 giugno 2026** (decisione PO Marco 2026-05-19 post-audit). Niente data limite, ma non si tocca prima. |
| V-H.J | Import/Export Vini v2 (template + import + export, vecchio eliminato) | M | FATTO 2026-05-12 (3 endpoint nuovi, vecchi rimossi, UI Impostazioni rifatta) |

### V.6+V.7+V.8 — Refactor strutturale anagrafiche vini → **COMPLETATO 2026-05-19**

Vedi [`docs/refactor_anagrafiche_vini.md`](refactor_anagrafiche_vini.md) per il design completo. Strategia blue-green con tabelle `_v2` parallele → cutover atomico mig 133.

| Fase | Cosa | Stato |
|---|---|---|
| 1 | Mig 125 — setup impalcatura 6 tabelle `_v2` + copia 1287 bottiglie | ✅ FATTO 2026-05-13 |
| 2 | Backend service + 26 endpoint CRUD `/vini/anagrafiche/...` | ✅ FATTO 2026-05-13 |
| 3 | Seed denominazioni (1637 da eAmbrosia API + 505 italiane DOC/DOCG/IGT da PDF MASAF) | ✅ FATTO 2026-05-13 |
| 4 | Mig 127 — seed 60 vitigni canonici | ✅ FATTO 2026-05-13 |
| 5 | Migrazione dati clustering: 350 produttori + 40 fornitori + 995 madre + 1285 bottiglie linkate + 37 vitigni assegnati | ✅ FATTO 2026-05-13 |
| 6 | UI gestione anagrafiche tab dedicato | ✅ FATTO 2026-05-13 |
| 7 | Service sync runtime + endpoint rollback rapido | ✅ FATTO 2026-05-14 |
| 8 | Wizard nuovo inserimento vino 4-step (produttore → madre → annata → giacenze) — scrittura reale post M2.9-ter | ✅ FATTO 2026-05-18/19 (S1 cutover, vini 3.44) |
| 9 | Testing parallelo Cantina classica vs v2 + validazione | ✅ FATTO 2026-05-13→18 |
| 10 | Cutover atomico (mig 133): backup file + ALTER TABLE RENAME × 7 + sed `_v2→""` su 8 file backend | ✅ FATTO 2026-05-18 (S3 cutover, vini 3.46) |
| 10-bis | Hotfix post-cutover F11 (vini_repository, ipratico, vini_cantina_tools, vini_magazzino_db, vini_magazzino_router, vini_xlsx_v2, vini_settings) | ✅ FATTO 2026-05-19 (vini 3.47-3.53) |

**M2.9 — descrizione composta automatica** (sotto-feature del refactor):
- M2.9 — descrizione composta `{denom} {nome_etichetta} ({vitigni}) {grado}%` (mig 130, helper `componi_descrizione` py+js) — ✅ FATTO 2026-05-16
- M2.9-bis — promozione madri legacy a composto via modal Wizard Step 3 + filtro "📜 Solo legacy" — ✅ FATTO 2026-05-18 (vini 3.40)
- M2.9-bis 2 — vitigni strutturati sul madre (mig 131, 5+5 slot + backfill da prima bottiglia) — ✅ FATTO 2026-05-18 (vini 3.41)
- M2.9-ter — `MatricePicker` riusato in wizard Step 4 con modalità draft (vinoId=null + pendingCells) — ✅ FATTO 2026-05-18 (vini 3.43)
- M2.9-quater — fix annate future (max=anno corrente) + pseudo-locazione "📦 DA POSIZIONARE" per carico senza locazione — ✅ FATTO 2026-05-18

**Hardening tecnico chiuso anch'esso**:
- V-H.F | Rename STATO_VENDITA codici lettera → parlanti + CHECK constraint | M | ✅ FATTO 2026-05-15 (mig 128 TEXT→INTEGER 0..3)
- V-H.G | Soglie configurabili (vini_settings + UI Impostazioni Vini) | M | ✅ FATTO 2026-05-12 (mig 123, 12 soglie)
- V-H.H | Allineamento docs §3.5 + roadmap V | XS | ✅ FATTO 2026-05-12

### RD — Riordino vini (Monitor dashboard + pagina Ordini) — 2026-08-08

Doc canonico: [`modulo_vini_ordini.md`](modulo_vini_ordini.md) §RD.1, §2-bis, §2-ter.
Segue O1–O6 (2026-08-02): O6 aveva spostato il *lavoro* sulla pagina Ordini, RD dà
un ruolo al widget — **il Monitor è dove si decide, la pagina è dove si ordina**.

| ID | Cosa | Effort | Stato |
|----|------|--------|-------|
| **RD.1** | Copertura in giorni al posto della soglia bottiglie (`vini_riordino_service`, fonte unica per 4 query) + flag `Ordinato` → bozza fornitore + colori per stato + mig 165 sync settings | M | **✅ FATTO 2026-08-08** (vini 3.81, commit `f6f1cfcc`) |
| **RD.1.1** | Il Monitor è una coda: elenca solo i vini non decisi, `Da ordinare` mette in bozza come `Ordinato`, blocco «Sistemati adesso» con annullo (toglie anche la riga dal carrello) | S | **✅ FATTO 2026-08-08** (vini 3.82) |
| **RD.2** | Contesto annate: `annata_successiva` + `ultimo_acquisto` via `arricchisci_annate()`, chip «➡️ in cantina» cliccabile, contatore nel banner. Ha smascherato **10 falsi allarmi su 48** | S | **✅ FATTO 2026-08-08** (vini 3.83) |
| **RD.3** | **Allineare la pagina Ordini al filtro del Monitor** — il Monitor filtra `STATO_VENDITA >= 2`, `fornitori_con_lavoro`/`da_ordinare` no: 918 righe contro 39, **332 solo per «0,75 di Valentino Rossi»**. Disallineamento pre-esistente, ma **da RD.6 è l'unica lista per fornitore che resta**, quindi pesa il doppio. **Decisione PO da prendere:** allineare o tenere la lista larga? | XS | **DA DECIDERE con Marco — priorità alzata** |
| **RD.4** | ~~Copertura in giorni anche nel widget «Riordini per fornitore»~~ | XS | **DECADUTO 2026-08-08**: il widget non esiste più (RD.6). La copertura c'è nella pagina Ordini |
| **RD.6** | **Assorbimento del widget «Riordini per fornitore» nella pagina Ordini** — migrate listino inline con storico prezzi, duplica nuova annata (mette in bozza), ordinamenti (+ urgenza), tracciamento `A`/`X` («Messi da parte», nuovo `GET /vini/ordini/archivio/`). Rimosse 536 righe da `DashboardVini.jsx` e la query `riordini_per_fornitore` (~940 righe di payload, dashboard 25→19 ms). **Chiude B3 del piano O** | M | **✅ FATTO 2026-08-08** (vini 3.84) |
| **RD.5** | Notifica sottoscorta senza aprire la dashboard: checker M.F su `sql_da_riordinare()` + `crea_notifica` M.A. È la parte che resta di **V.2** | S | DA FARE |

### VMF — Vini multi-fornitore — 2026-11-02

Spec: [`spec_vini_multifornitore.md`](spec_vini_multifornitore.md). Decisioni Marco 02/11: si parte dai vini; costo = **ultimo pagato**; pagato da carico e fattura; fattura vs carico entro ±2% corregge da sola (soglia `vmf_soglia_fattura_pct`).

| ID | Cosa | Effort | Stato |
|----|------|--------|-------|
| **VMF.1** | Schema (mig 225) + dati di oggi + service + `/vini/multifornitore/*` + scheda vino › Prezzi › Fornitori | M | **✅ FATTO 2026-11-02** (vini 4.3, sistema 5.90 — da pushare) |
| **VMF.2** | Carico «Da chi arriva»: ordine aperto (lo chiude, prezzo dell'ordine) o tendina fornitori + aggiungi; `ricevi` registra il pagato | M | **✅ FATTO 2026-11-02** (vini 4.3 — da pushare) |
| **VMF.3** | Fatture → vini: emittenti (distributore / cantina = Diretto), abbinamento righe con memoria, confronto col carico con soglia 2%, «da verificare», pagina Vini › Fatture (mig 226) | L | **✅ FATTO 2026-11-03** (vini 4.5, sistema 5.92 — da pushare) |
| **VMF.4** | Import listino (PDF) come prezzi `listino` del fornitore: pagina Vini › Listini, proposte con memoria, conferma in blocco (mig 228) | M | **✅ FATTO 2026-11-04** (vini 4.9 — da pushare) |
| **VMF.5** | Estensione alla carta bevande | — | DA DECIDERE (Marco: pochi casi) |

**Bug/debt:**
- V-BUG1 — FALSO POSITIVO 2026-05-12: l'endpoint `POST /vini/magazzino/import` citato non esiste. Tutti gli endpoint massivi reali (`/reset-database`, `/import-excel`, `/bulk-update`, `/bulk-duplicate`, `/delete-vino/{id}`) hanno già admin guard. Voce da chiudere in [`problemi.md`](problemi.md).
- V-DEBT1 — `app/models/vini_db.py`: file già rimosso. Voce obsoleta, da rimuovere.
- V-DEBT2 — `app/models/vini_model.py` ridotto a `normalize_dataframe()`. Usato solo da `import_excel_to_cantina`. Valutare se inglobare in `vini_cantina_tools_router.py`.

---

## R — RICETTE / FOODCOST

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| R.1 | Alert food cost fuori soglia (M.A + M.F) | S | ALTA | Mattoni pronti |
| R.2 | Margine per piatto su menu (ranking top/bottom 5) | S | ALTA | Dati pronti, manca UI |
| R.3 | Conto economico mensile P&L | M | MEDIA | Cross-modulo (richiede vendite + costi + stipendi). Vedi anche §G |
| R.4 | Dashboard food cost per reparto (cucina/pasticceria/cocktail) | M | MEDIA | Aggregazione cross-categoria |
| R.5 | Storico variazione costi ricette | M | MEDIA | Snapshot periodici |
| R.6 | Export PDF ricette con costi | S | MEDIA | M.B |
| R.7 | Reportistica ricette mensile (porzioni × food cost reale) | M | MEDIA | Cross-modulo (vendite collegate via menu_carta) |
| R.8 | Export ricette format standard (PDF/web cuoco-friendly) | M | BASSA | |

**Bug/debt:**
- R-DEBT1 — Lista Spesa MVP fatto, 5 fasi successive in §C (Cucina) come C.10-C.14

---

## A — ACQUISTI / FATTURE / PROFORME

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| A.1 | Note di credito (TD04) | M | IN CORSO | **Fase 1 fatta 2026-10-02**: sync FIC scarica `passive_credit_note` → `tipo_documento='TD04'`, filtro unico `app/services/fatture_filtri.escludi_nc` su tutte le query di costo, badge NC in elenco/dettaglio, nessuna `cg_uscite`. Numeri invariati. **Fase 2 fatta 2026-10-02** (CG 2.25): NC col segno meno (`fatture_filtri.segno_nc`) nel CE alla data della NC (o `competenza_anno_mese`/spalmatura), categoria righe/fornitore, su imponibile, anche se non collegata; idem «Dove appare nel CE» e KPI acquisti dashboard CG. **Resta**: statistiche Acquisti (per fornitore/categoria/top prodotti) ancora con NC escluse. **Fase 3 fatta 2026-11-02 (manuale, mig 223)**: NC collegata alla fattura stornata dal dettaglio fattura (`fe_nc_collegamenti`, `note_credito_service.py`); la quota conta come pagata sull'uscita. **Resta**: collegamento automatico da `DatiFattureCollegate` (oggi il dato non viene salvato). NC non collegata = nessun effetto in CG (decisione Marco 2026-10-02) |
| A.2 | Anomalie acquisti dashboard + alert M.A | S | ALTA | Endpoint `/stats/anomalie` esiste, manca UI + alert |
| A.3 | Forecast acquisti mensile (proiezione + alert sforo) | M | MEDIA | Storico in DB |
| A.4 | Carichi automatici vini da fatture XML | M | MEDIA | Cross modulo (V.10) |
| **A.5** | **Proforme — implementazione 6 fasi (`spec_proforme.md` v0.1)** | **M-L** | **⏸ IN PAUSA** | Decisione Marco 2026-05-07. Spec pronta da apr 13 |
| A.6 | Auto-pagamento proforma (riconciliazione one-click) | S | ⏸ IN PAUSA | Dipende da A.5 |
| A.7 | Sconto merce fuori dal totale da pagare | S | ✅ FATTO 2026-12-11 (da pushare) | Caso Salvano 2167 (149,01 € pagati in più). Righe `SC` + `N1` dell'XML tolte da `totale_fattura` e `imponibile_totale`, `fe_fatture.sconto_merce` (mig 269), sync FIC + import XML, riga nel dettaglio fattura. Aperto: riga omaggio nelle statistiche per riga e nel costo unitario |

**Bug/debt:**
- A-DEBT1 — Campo `escluso` vs `escluso_acquisti` ambiguo (regola [CLAUDE.md](../CLAUDE.md) fragile)
- A-DEBT2 — FIC `is_detailed=false` richiede XML enrichment manuale

---

## K — CASSA (chiusure turno + corrispettivi)

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| K.1 | Coperti + scontrino medio in dashboard | S | ALTA | Dati pronti |
| K.2 | Alert chiusura turno non inserita entro N ore (M.A + M.F) | S | ALTA | Mattoni pronti |
| K.3 | Checklist fine turno (DB predisposto, serve seed + UI) | M | ALTA | `shift_checklist_*` predisposte |
| K.4 | Export PDF riepilogo giornaliero/settimanale (M.B) | S | MEDIA | |
| K.5 | Analisi pranzo vs cena | S | MEDIA | Dati pronti |
| K.6 | Cross-check chiusura turno vs daily_closures Excel | M | MEDIA | |
| K.7 | Vista "settimana lavorativa" rapida (lun-dom totali) | S | MEDIA | |
| K.8 | Dashboard previsione fine mese (proiezione) | S | MEDIA | |
| K.9 | Foto scontrino allegato a chiusura turno | M | MEDIA | BLOB/path |
| K.10 | Alert variazione drastica chiusura vs media (fraud detection) | M | BASSA | Richiede storico |
| K.11 | Importazione automatica RT (registratore cassa) | L | BASSA | "Se fattibile" — Marco |
| K.12 | **Unificare import Excel → `shift_closures` (dismettere `daily_closures`)** | L | 🔴 ALTA — deciso Marco 2026-05-21 | Doppia tabella che si incrocia male. Vedi dettaglio §K.12 |
| K.14 | Omaggi nell'imponibile IVA + annulli nel PDF commercialista | S | ✅ FATTO 2026-09-03 (`ada50c12`) | mig 170, corrispettivi 4.9 |
| K.13 | **Import XML corrispettivi telematici dal portale AdE come fonte aggiuntiva** | M | MEDIA — deciso Marco 2026-05-21 | Parser dei file XML 7.0 scaricati da "Fatture e Corrispettivi". Vedi dettaglio §K.13 |
| K.15 | **Conti iPratico Cloud riga per riga** (tavolo, coperti, orari, righe) — base per «cosa ha mangiato e speso il cliente» | M | ✅ FASI 1-3 FATTE 2026-10-18 (pushate) | Scarico notturno + storico da 09/2024, DB `cassa_conti.sqlite3`; abbinamento conto ↔ prenotazione alla Chiusura turno (idea di Marco) + da Impostazioni. Fase 3: scheda cliente «Cosa ha mangiato» (clienti 3.6). Vedi `analisi_ipratico_cloud.md` |

### K.12 — Unificazione corrispettivi: una tabella sola 🔴 ALTA (deciso 2026-05-21)

**Problema:** oggi i corrispettivi vivono in due tabelle che si sovrappongono male:
- `daily_closures` — la riempie l'import Excel, granularità giornaliera, ha lo split IVA 10/22, copre 2021→2026 (~1.400 giornate con dati).
- `shift_closures` — la riempie lo staff con le chiusure turno, granularità pranzo/cena, **niente colonne IVA**, copre da marzo 2026.

Tutti i lettori (dashboard, stats mensili/annuali, export Excel, PDF commercialista, `vendite_aggregator`) usano il cerotto `_merge_shift_and_daily`. Il bug del PDF Aprile-a-zero (2026-05-21) è stato il sintomo.

**Direzione concordata (Marco 2026-05-21):** l'import Excel deve scrivere in `shift_closures`. `daily_closures` viene **migrata interamente** (tutti i 6 anni) e poi dismessa.

**Nodi da sciogliere nella sessione dedicata:**
1. **Granularità** — l'Excel ha il totale giornaliero, `shift_closures` ragiona per turno. Convenzione: una giornata importata = una riga con `turno='giornaliero'` (nuovo valore accanto a pranzo/cena).
2. **IVA** — aggiungere `iva_10` / `iva_22` a `shift_closures` (ADD COLUMN idempotente) per non perdere lo split.
3. **Migrazione storico** — spostare ~1.400 giornate `daily_closures` → `shift_closures` come righe `turno='giornaliero'`.
4. **Lettori** — puntare dashboard, stats, export Excel, PDF commercialista, `vendite_aggregator` su `shift_closures`; semplificare/eliminare `_merge_shift_and_daily`.
5. **Dismissione** — `daily_closures` resta read-only durante la transizione, si elimina solo dopo verifica conteggi.

**Sessione "refactor" dedicata** — non mescolare a feature/bugfix (regola "una sessione = una direzione").

### K.13 — Import XML corrispettivi telematici AdE (fonte aggiuntiva) — MEDIA (deciso 2026-05-21)

**Idea:** il registratore telematico (RT) genera e trasmette già, a ogni chiusura, il file XML dei corrispettivi telematici (tracciato ufficiale "Tipi Dati per i corrispettivi" v7.0). Quei file sono scaricabili dal portale "Fatture e Corrispettivi" dell'Agenzia delle Entrate (sezione *Consultazione e download massivo*, accesso con delega del commercialista).

**Cosa fare:** un parser che importa quei file XML in TRGB come **fonte dati aggiuntiva** dei corrispettivi — più affidabile di Excel e chiusure turno perché è il dato fiscale ufficiale, con imponibile e imposta già ripartiti per aliquota.

**Note:**
- È una fonte *in più*, non sostituisce le chiusure turno operative (quelle servono per la quadratura di cassa serale).
- Non esiste un'API pubblica semplice per scaricare i corrispettivi: il flusso passa dal portale AdE (download massivo). L'import in TRGB sarebbe da file XML caricato a mano, almeno in prima battuta.
- Si lega a §K.12: una volta unificata la tabella corrispettivi, l'XML AdE diventa una delle sorgenti di alimentazione.
- NON va riprodotto il tracciato XML in uscita (è un formato di trasmissione macchina-a-macchina) — qui si parla solo di **leggerlo in ingresso**.

---

## IP — iPRATICO CLOUD (dati dalla cassa, riga per riga)

> Riscritta il 2026-10-20 (prima versione 2026-10-18, `analisi_ipratico_cloud.md` §5). Fonte: API interna del back office iPratico, non ufficiale — se iPratico la cambia, queste funzioni si fermano finché non si adegua lo scarico. I conti in «modalità test» restano fuori (decisione 2026-10-18). **Ordine e priorità = proposta di Claude, da decidere con Marco.**

**Già fatto (K.15)**
- Scarico dei conti chiusi riga per riga: tavolo, sala, coperti, orari, piatti, portata, prezzi, pagamenti. Ogni notte + storico dal 1/9/2024 (8.471 conti).
- Abbinamento conto ↔ prenotazione ↔ cliente alla Chiusura turno (automatico se sicuro, proposta da confermare, «Chi era?» per gli altri) e da Impostazioni › iPratico Cloud.
- Scheda cliente: spesa, media a visita e a coperto; scontrino di ogni visita diviso in Mangiato/Bevuto per tipo; «Prende di solito» per tipo; linguetta Acquisti (clienti 3.6–3.8).

**Prossimi — usano dati che abbiamo già**

| # | Cosa | A cosa serve | Effort | Priorità | Note |
|---|---|---|---|---|---|
| IP.1 | **Statistiche dai conti** — vendite per giorno, turno, fascia oraria, tavolo, cameriere, portata, piatto | Basta import `.xls` mensile; si vede *quando* e *cosa* si vende | M | 🟡 PARTI 1-2 FATTE: mesi dai conti da nov 2026 (statistiche 1.4, 28/10) + Cucina › Piatti che vanno (ricette 3.37) + Statistiche › Servizio: giorni/turni, arrivi, sale, tavoli, mesi (statistiche 1.5, 02/11) + Statistiche › Prodotti per periodi: mese, settimana del locale, settimana lun–dom, menù, ogni 100 coperti (statistiche 1.8, 30/11). Resta: cameriere (in cassa le righe sono battute da «SALA»/«Cassa», serve un utente per persona) | Sblocca ST.2 sui singoli prodotti e ST.3 YoY. Modulo `statistiche` (sola lettura) |
| IP.9 | **Clienti per valore** — la «M» di RFM dalla spesa vera | Sapere chi vale di più, chi spende meno di prima | S | MEDIA | È CL.10. Segmenti in Impostazioni Clienti |
| IP.7 | **Ritmo della cucina** — minuti tra antipasto, primo, secondo, dolce | Vedere dove il servizio rallenta, per giorno e coperti | S | BASSA | Da `portata` e `inviata_at` già salvati: niente scarico nuovo |

**Poi — collegano la cassa agli altri moduli**

| # | Cosa | A cosa serve | Effort | Priorità | Note |
|---|---|---|---|---|---|
| IP.2 | **Scarico cantina dai vini venduti** | Giacenza giusta senza scaricare a mano bottiglie e calici | M | ALTA | È V.10 lato vendite. Corrispondenza prodotto iPratico ↔ vino TRGB (lo SKU vini iPratico c'è). Prima «proposta da confermare», poi automatico |
| IP.4 | **Chiusura turno precompilata** dalla chiusura Z | Coperti, incasso, IVA e categorie già scritti; a mano solo contanti/POS | M | MEDIA | Insieme a K.12 (una tabella sola dei corrispettivi) |
| IP.3 | **Food cost reale** per piatto venduto e per conto | Margine vero per piatto, servizio, cliente | M | MEDIA | Corrispondenza prodotto iPratico ↔ ricetta TRGB |
| IP.5 | **Controllo cassa** — righe tolte, tavoli svuotati, cassetto aperto senza vendita, ristampe | Avviso settimanale (M.F), non un allarme per ogni riga | S | MEDIA | 236 righe tolte e 35 tavoli svuotati in 6 settimane (set–ott 2026). Soglie configurabili |

**Più avanti**

| # | Cosa | A cosa serve | Effort | Priorità | Note |
|---|---|---|---|---|---|
| IP.6 | **Sala in tempo reale** — tavoli aperti in cassa, coperti seduti, portata in corso, minuti dall'ultimo invio | Mappa della sera viva; prenotazione «seduta»/«al conto» da sola | L | MEDIA | Lettura ogni 1-2 minuti solo durante il servizio |
| IP.8 | **Allergeni** — prodotti iPratico ↔ carta TRGB | Segnala dove i due elenchi non coincidono | S | BASSA | `/products` → `allergenIds` |
| IP.10 | **Cliente scelto in cassa** come abbinamento sicuro | Meno conti da sistemare a mano | XS | BASSA | Oggi il cameriere lo fa quasi solo per le fatture |

## CO — COMANDA (comande in sala da TRGB) — poi Cassa e Fatture in uscita

> Deciso da Marco il 2026-11-24 dopo lo studio di fattibilità (Q #383, #385): tre moduli — **Comanda** (`comande`), **Cassa** (conto, scontrino sull'Epson RT, chiusura), **Fatture in uscita** (fatture elettroniche ai clienti) — e si parte dalla Comanda. **In prova** finché non c'è la Cassa: in servizio resta iPratico. Doc: [`modulo_comande.md`](modulo_comande.md).

| # | Cosa | Effort | Stato | Note |
|---|---|---|---|---|
| CO.1 | **Comanda 1.0 in prova** — tavoli per sala, conto con righe per uscita, catalogo da TRGB, prezzo a voce e fuori carta, invio ai reparti, via, storno, pagina Invii, Impostazioni | L | ✅ FATTO 2026-11-24 (da pushare, comande 1.0, sistema 6.8) | Servizi platform `catalogo_vendita` e `tavoli_sala_service`; `comande.sqlite3` al boot |
| CO.2 | **Mattone Ponte locale** — un computer nella rete dell'osteria che stampa gli invii sulle SOL801 (ESC/POS, 9100) e scrive `stampato_at` | M | ✅ FATTO 2026-11-24 (da pushare, sistema 6.10, comande 2.3) — mattone M.M: proposta sulle [tavole](https://claude.ai/artifact/9Qck2hjpJGCXwmi6PY6FuK), foglio B scelto da Marco, prova su carta superata. **Da provare in osteria**: ponte sul Mac, una comanda dal telefono che esce in cucina, e insieme a iPratico. Poi: avviso quando la stampa è ferma, Raspberry, cosa fare senza internet | Per le prove il ponte può girare sul Mac di Marco collegato alla rete dell'osteria (chiesto il 24/11), poi Raspberry Pi. Servirà anche alla Cassa per l'Epson RT (fpmate). Da provare: se le stampanti accettano il ponte mentre le usa iPratico |
| CO.3 | **Prova sul campo** a locale chiuso, poi un tavolo | S | DA FARE | Raccogliere le correzioni della sala |
| CO.4 | Pranzo: confermare come si batte | XS | DA DECIDERE | Oggi Menù Business N portate + piatti a 0 €; in iPratico «Piatto pranzo» con variante. I calici sono chiusi in CO.7 |
| CO.7 | **Comanda 1.1** — coperto in conto da solo (con omaggio), tasti rapidi a 0 € («Stuzzico», «Pane»), calici = bottiglie in mescita | S | ✅ FATTO 2026-11-24 (da pushare, comande 1.1) | Da [studio_ipratico_comanda.md](studio_ipratico_comanda.md) §2 e §6 punti 1-3; Marco: «sistema quello che già hai capito». Valori dell'osteria nel seme `locali/tregobbi/seeds/comande.json` `[mixed]` |
| CO.8 | **Comanda 2.0 — «vai e attendi», conto a elenco, mappa dei tavoli** — uscite libere che vanno o attendono (Invia comanda, Vai con la preparazione, Attendi, Sollecito), tasti rapidi con la loro uscita, conto a elenco, tavoli con lo stato delle uscite, «Miei», mappa della sala, «Sposta» | M | ✅ FATTO 2026-11-24 (280216c8, comande 2.0) | Da [studio_ipratico_comanda.md](studio_ipratico_comanda.md) §5 e §8 (83 screen e 5 scontrini) e dalle [schermate disegnate](https://claude.ai/artifact/BqLwPeqGhBusqkLEuxS3Y2): Marco ha scelto l'elenco e chiesto la mappa. `comande_uscite` al boot, nessuna migrazione numerata `[mixed]` |
| CO.5 | Varianti a gruppi (allergeni, cottura, divisa in piatti…) e nome corto per la cucina | S | DA DECIDERE con Marco | Il campo `varianti` c'è già, oggi solo nota libera. Studio §6 e §8.8 |
| CO.6 | **Schermo cucina** — foglietti (`/comande/schermo`), «pronta» sull'uscita vista da conto e Tavoli, nascondi e archivio; in prova | M | 🟡 IN PROVA (2.4 pushata 88b930b5; 2.5 del 2026-11-30 da pushare) | Da decidere: ruoli di cucina, ingresso senza login su iPad fisso, notifica alla sala, senza internet |
| CO.9 | Dal «⋮» del tavolo di iPratico: unisci ordine, cambio cameriere; preconto e acconti con la Cassa | S | DA DECIDERE con Marco | Screen del 24/11 (studio §8.4). «Sposta» e «Libera tavolo» ci sono già dalla 2.0 |
| CO.10 | **Comanda 2.1 — il tavolo si lega alla prenotazione**: tavoli prenotati in vista, chi è al tavolo all'apertura o dal conto, scheda con allergie e note | S | ✅ FATTO 2026-11-24 (ebcd0501, comande 2.1) | Marco: «sul tavolo posso linkare la persona che ha la prenotazione». Servizio platform nuovo `prenotazioni_giorno_service` (sola lettura). Lo stato della prenotazione lo cambia la 2.2 (CO.11); aperto: allergie sul foglio di cucina `[core]` |
| CO.11 | **Comanda 2.2 — tutto lo schermo su iPad e telefono; chi è al tavolo anche senza prenotazione; Prenotazioni segue il conto**: walk-in, cliente, cliente nuovo, altro prenotato; «Seduto» / «Completata» / tutto com'era con l'annullo; «⋯» al posto di «Batti qui» | M | ✅ FATTO 2026-11-24 (e01aa9f9, comande 2.2) | Marco: «ottimizza lo spazio sull'iPad e sull'iPhone», «se non c'è la prenotazione… walk-in… altro cliente… nuovo cliente… sistemare la cosa anche sulle prenotazioni». `prenotazioni_giorno_service` 1.1 scrive con le funzioni del Planning; interruttore `prenotazioni_aggiorna`. Scritture vere anche in prova. Da verificare: walk-in doppi con quelli di TheFork Manager `[core]` |
| CO.12 | **Comanda 2.6 — i tavoli aperti dalla Comanda e TheFork**: chi si siede senza prenotazione resta solo in TRGB finché non si accende «anche su TheFork» (Impostazioni, nasce spento); «Annulla conto» ritira da TheFork il walk-in che c'era arrivato | S | ✅ FATTO 2026-11-30 (codice in 6f8eec95; comande 2.6, prenotazioni 2.75: versioni e docs da pushare) | Dal 30/11 il Planning manda i walk-in a TheFork (2.72) e la Comanda usa le stesse funzioni: ci finivano anche i tavoli di prova, e l'annullo non li ritirava. **Quando la Comanda entra in servizio: accendere l'interruttore.** Non provato con TheFork vero |
| CA.1 | **Cassa** — preconto, alla romana, sconti e omaggi, pagamento, scontrino sull'Epson, reso/annullo, chiusura; i conti finiscono in `cassa_conti` come oggi da iPratico | L | DA FARE — dopo la Comanda | Da decidere: allargare il modulo `cassa` esistente o nuovo modulo |
| FU.1 | **Fatture in uscita** — fatture elettroniche ai clienti via intermediario (Fatture in Cloud già collegato o Openapi), copia al cliente, note di credito | M | DA FARE — dopo | Usabile anche da sola (eventi, preventivi); toglie i crediti iPratico |

## B — BANCA (flussi + riconciliazione)

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| B.1 | Bug storni Flussi Cassa (D1 [problemi.md](problemi.md)) | S | ALTA | Marco serve caso concreto |
| B.2 | Annullamento movimenti contanti (manca metà 3.5) | S | ALTA | DB pronto |
| B.3 | Dashboard grafici Recharts | S | ALTA | Sostituisce barre CSS |
| B.4 | Multi-conto corrente UI | M | MEDIA | DB ready |
| B.5 | Cash flow previsionale 30/60/90gg | M | MEDIA | M.B PDF |
| B.6 | Cross-ref banca più intelligente | M | MEDIA | |
| B.7 | Carta credito import + riconciliazione | M | ✅ FATTO giu 2026 (CC.1–CC.7) | Parser estratti, match livello A/B, riepilogo mensile. 2026-10-02: quota annua, storni, commissioni PagoPA (mig 178), «Cerca» riparato (cartaCredito 1.11) |
| B.8 | Import automatico movimenti banca (PSD2/CSV) | L | BASSA | Futuro |
| B.9 | Pagamenti parziali veri in Riconciliazione | M | ✅ FATTO 2026-09-08 (`1e48e6fd`) | mig 172, flussiCassa 1.21; fix quota zero mig 174; bonifica mig 173 |
| B.10 | Riconciliazione senza tetto dei 500 movimenti | XS | ✅ FATTO 2026-10-02 (`a20ee515`) | flussiCassa 1.22 |
| B.11 | Storico pre-estratti chiuso come PAGATO | S | ✅ FATTO 2026-10-02 (`c290f944`) | mig 179: 1.236 uscite PAGATO_MANUALE anteriori al primo movimento CC |

**Bug/debt:**
- ~~B-DEBT1 — Banca senza doc canonico~~ → risolto, [`modulo_banca.md`](modulo_banca.md) esiste ed è aggiornato

---

## G — CONTROLLO GESTIONE

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| G.1 | Spese Fisse — implementazione modulo (CRUD + frequenze) | L | ✅ FATTO | In produzione con 22 spese fisse + 274 rate (riassorbito da G.4-G.5: prestiti+rateizzazioni+tasse già operativi). Roadmap aggiornata 2026-05-08 |
| G.1.5 | **Import CSV piano rate (Abaco/AdE/PagoPA/F24)** | M | ✅ FATTO 2026-05-08 | mig 108 + endpoint `POST /spese-fisse/import-csv` + UI wizard CSV + DELETE warning rate riconciliate. Vedi [`modulo_controllo_gestione.md §3.5.1-3.5.2`](modulo_controllo_gestione.md) |
| G.2.A | Alert scadenze pagamenti (3 livelli) | S | ✅ FATTO 2026-05-09 | Checker `cg_scadenze_imminenti/avvicinamento/pianificazione` su M.F + seed alert_config + label UI. Vedi [`modulo_controllo_gestione.md §3.6`](modulo_controllo_gestione.md) |
| G.2.B | Calendario scadenze (M.E) + widget mini-timeline dashboard | M | ✅ FATTO 2026-05-09 | Endpoint `GET /controllo-gestione/scadenze` + pagina `ControlloGestioneCalendarioScadenze.jsx` + widget timeline in dashboard CG. Vedi [`modulo_controllo_gestione.md §3.7`](modulo_controllo_gestione.md) |
| G.5 | Unificazione stato pagamento fatture | L | ✅ FATTO 2026-05-10 | Mig 111+112: DROP `fe_fatture.pagato` + `.stato_pagamento` + CREATE VIEW `fe_fatture_with_stato`. Source of truth = `cg_uscite.stato`. Service refactored. Vedi [`stato_pagamento_unificato.md`](stato_pagamento_unificato.md) |
| G.6 | Rename stati al maschile + SPOSTATO + col data_scadenza_originale | M | ✅ FATTO 2026-05-10 | Mig 114: rename `DA_PAGARE`→`PROGRAMMATO`, `SCADUTA`→`SCADUTO`, `DA_VERIFICARE`→`VERIFICARE`, `RATEIZZATA`→`RATEIZZATO`, `PAGATA`→`PAGATO`, `PAGATA_MANUALE`→`PAGATO_MANUALE`. Nuovo stato `SPOSTATO`. Refactor ~370 occorrenze backend+frontend. UX "Sposta data" da implementare in G.7 |
| G.7 | UX "Sposta data" + completamento stato SPOSTATO | M | ✅ FATTO 2026-05-10 | Endpoint `PUT /uscite/{id}/scadenza` esteso (auto-setta SPOSTATO se data ≠ originale) + nuovo `PUT /uscite/{id}/ripristina-data`. FattureDettaglio: 2 sotto-celle "Scadenza iniziale" + "Programmata" + bottone Ripristina. Chip "Spostato" in FattureElenco e ControlloGestioneUscite. Vedi [`stato_pagamento_unificato.md §13`](stato_pagamento_unificato.md) |
| G.8 | Livello macro/sotto stato pagamento (CHIUSO/APERTO) | M | ✅ FATTO 2026-05-11 | Mig 116 ADD COLUMN `cg_uscite.stato_macro` GENERATED VIRTUAL + service `app/services/stati_pagamento.py` con costanti centralizzate + refactor `/uscite/import` con whitelist invariante per costruzione (STATI_DERIVATI_DA_DATA={PROGRAMMATO,SCADUTO}). Mig 115 ripara 138 VERIFICARE perse da bug import preesistente. Vedi [`stato_pagamento_unificato.md §14`](stato_pagamento_unificato.md) |
| G.3 | **Conto Economico Completo (P&L mensile con utile netto)** | L | 🔴 **TOP — PRIORITÀ MASSIMA Marco 2026-05-14** | Allineamento richiesto da Marco: oggi dashboard mostra solo margine LORDO (Vendite − Acquisti), manca aggregazione spese operative (stipendi/affitti/utenze/tasse/assicurazioni) → utile netto fuorviante. Vedi §G.3 dettaglio sotto |
| G.11 | Analisi Utenze (bollette luce+gas) U1–U4 | L | ✅ FATTO 2026-07-17 | mig 151, 4 forniture, multi-layout. Vedi `spec_utenze.md` |
| G.12 | Spese fisse: scadenza rata editabile dallo Storico + mesi senza rata nel piano | S | ✅ FATTO 2026-09-12 / 10-02 | controlloGestione 2.22–2.23 |
| G.9 | Tasse — sezione dedicata in Spese Fisse | M | MEDIA → riassorbito in G.3 | Già supportato come `tipo='TASSA'`, manca eventualmente template wizard dedicato (era G.8 pre-2026-05-11 rinumerato per evitare collisione con macro/sotto stato) |
| G.10 | Stipendi — sezione dedicata in Spese Fisse | M | MEDIA → riassorbito in G.3 | `tipo='STIPENDIO'` esistente (26 record). Cross §D: integrazione busta paga PDF → cg_uscite (era G.9, rinumerato) |

### G.3 — Piano dettagliato "Conto Economico Completo" 🔴 PRIORITÀ TOP 2026-05-14

**Contesto**: il dashboard CG mostra solo `margine_lordo = vendite - acquisti`. Le 22 spese fisse + 274 rate (affitti, stipendi, tasse, assicurazioni, prestiti) NON entrano nel KPI utile. Marco vede un margine 60% quando il vero utile potrebbe essere ~7%.

**Decisioni di prodotto prese (Marco 2026-05-14):**
1. Aggregare per **categorie fatture esistenti** (9 macro `fe_categorie` + sottocategorie già modellate). Vanno usate TUTTE nel conto economico.
2. **Fonte unica stipendi**: `cg_uscite tipo='STIPENDIO'` (deriva da `buste_paga.uscita_netto_id`, una riga per `periodo_riferimento`). `cg_spese_fisse tipo='STIPENDIO'` resta come template-proiezione e NON entra nel calcolo storico (anti-doppio-conteggio).
3. **Cassa + Competenza** entrambi disponibili come toggle. Default: competenza (data_fattura + periodo_riferimento).
4. **Affitti/Assicurazioni/Tasse**: gestite con categorizzazione di `cg_spese_fisse` (non sono in `fe_fatture` perché senza documento).

**Fase A — Schema (Mig 117)**:
- INSERT 3 nuove macro-cat in `fe_categorie`: `TASSE E IMPOSTE`, `ASSICURAZIONI`, `FINANZIARI`
- INSERT sottocat:
  - TASSE → F24, IRES/IRAP, IVA, IMU, TARI, INPS, RIFIUTI, ALTRO
  - ASSICURAZIONI → RC, INCENDIO, INFORTUNI, AUTO, ALTRO
  - FINANZIARI → MUTUI, PRESTITI, INTERESSI, RATEIZZAZIONI
- ALTER `cg_spese_fisse` ADD COLUMN `categoria_id INTEGER NULL`, `sottocategoria_id INTEGER NULL` (FK soft)
- Backfill auto da `tipo`: AFFITTO→AFFITTI, STIPENDIO→STAFF/STIPENDI, TASSA→TASSE, ASSICURAZIONE→ASSICURAZIONI, PRESTITO/RATEIZZAZIONE→FINANZIARI, ALTRO→ALTRO
- Idempotente, niente DROP

**Fase B — Backend**:
- `app/services/conto_economico.py` nuovo:
  - `compute_pl(anno, mese, modalita='competenza'|'cassa')` → dict
  - Aggrega `fe_fatture + fe_righe` per (categoria, sottocategoria) — usando `data_fattura` o `data_pagamento` a seconda della modalità
  - Aggrega `cg_spese_fisse` per (categoria, sottocategoria) — usando `periodo_riferimento` (mese di riferimento) o `data_pagamento` di `cg_uscite` collegata
  - Aggrega `cg_uscite tipo='STIPENDIO'` separatamente come fonte unica stipendi (filtro per `periodo_riferimento` competenza o `data_pagamento` cassa)
  - Calcola: `ricavi → costo_merce → margine_lordo → costi_operativi → utile_netto`
- Endpoint `GET /controllo-gestione/conto-economico?anno=YYYY&mese=MM&modalita=competenza|cassa`
- Output strutturato con waterfall + breakdown per categoria + sottocategoria

**Fase C — Frontend**:
- Nuova pagina `frontend/src/pages/controllo-gestione/ControlloGestioneContoEconomico.jsx`:
  - 3 KPI top: Ricavi / Margine lordo / **Utile Netto**
  - Waterfall chart: Ricavi → -Costo merce → Margine lordo → -Costi operativi (per categoria) → Utile Netto
  - Tabella espandibile categoria → sottocategoria → singole fatture/spese
  - Toggle **Competenza / Cassa**
  - Confronto YoY (stesso mese anno precedente)
- KPI "Utile netto" aggiunto anche in `ControlloGestioneDashboard.jsx` (margine lordo esistente preservato)
- Voce nav in `ControlloGestioneNav.jsx`: "Conto Economico"

**Fase D — Verifica con dati reali**:
- Test P&L su maggio 2026 dopo import buste paga
- Confronto col calcolo a mano (commercialista) per validare
- Aggiustamenti puntuali

**Effort**: L (1.5-2 sessioni dedicate). Fase A ~30min, B ~1.5h, C ~2h, D iterativa.

**Riassorbe**: G.9 (tasse), G.10 (stipendi). Una volta chiuso G.3, queste due voci sono coperte dal conto economico unificato.

#### Decisioni di prodotto prese (Marco 2026-05-14)
- **Imponibile** (no IVA — l'IVA è pass-through, non costo/ricavo).
- **V1 stipendi = solo netto** (da `cg_uscite.totale` dove `tipo_uscita='STIPENDIO'`). Costo personale completo (lordo+contributi+TFR) → v1.1.
- **Note credito (TD04)**: già escluse via WHERE clause esistenti — nessuna gestione extra.
- **Cassa + Competenza**: entrambi come toggle (default competenza).
- **Spalmatura mensile spese pluri-mensili** (es. assicurazione annuale → 1/12 mese): v2 futuro. V1 conteggia tutto nel mese di pagamento.

#### Estensioni post-G.3 (TODO futuri)

| ID | Cosa | Effort | Priorità | Note |
|----|------|--------|----------|------|
| G.3.1 | ~~Costo personale completo~~ → **Promosso a G.3 Fase E (PRIORITÀ ALTA)** | L | 🔴 ALTA → 2026-05-16 | Vedi sezione dedicata G.3 Fase E sotto. Pre-mortem 2026-05-16 con Marco: i campi di `buste_paga` non bastano (manca carico ditta + ratei + INAIL), serve importare ELAB.pdf mensile del commercialista |
| G.3.1b | **Override competenza fattura acquisti** | S | 🟡 ALTA → dopo Fase E | Marco 2026-05-16: capita che una fattura datata es. 2 febbraio sia in realtà di gennaio (fornitore non ha fatturato il 31, era festa). Serve campo opzionale `competenza_anno_mese TEXT` su `fe_fatture`: NULL=usa data_fattura come oggi, valorizzato=il CE la conta in quel mese. Pattern: stesso di `periodo_riferimento` su `cg_uscite`. Implementa: mig 134 ADD COLUMN + modifica WHERE in `_aggregate_fatture_per_categoria` con `COALESCE(competenza_anno_mese, strftime('%Y-%m', data_fattura)) = ?` + endpoint `PUT /acquisti/fattura/{id}/competenza` + bottone "Sposta competenza" in FattureDettaglio. La data_fattura resta inalterata (è il dato fiscale). |
| G.3.1c | **Auto-create dipendente da ELAB se manca in anagrafica** | S | 🟡 MEDIA → dopo Fase E | Marco 2026-05-16: oggi se l'ELAB cita una persona che NON esiste in `dipendenti` (es. PANICHI ELISA storica, mai inserita in anagrafica) il record resta orfano (`dipendente_id=NULL`). L'importo entra comunque nel CE ma manca il deep-link e l'ex dipendente non compare nelle viste anagrafica. Soluzione: durante `_import_elab_to_db`, se `_match_dipendente_consuntivo` ritorna None, **creare un placeholder** in `dipendenti` con cognome/nome dal PDF, `attivo=0`, `matricola` dall'ELAB, flag `auto_created_from_elab=1` (nuovo campo? o usare `note='auto-created from ELAB <fonte>'`). Vantaggio: continuità storica completa, niente record orfani. Rischio: creazione duplicati se il match fallisce per typo lieve. Mitigazione: usare la stessa funzione `_match_dipendente_consuntivo` per il check pre-create (impossibile lo crei se trovato). Edge case: chiedere conferma esplicita in UI prima di creare (tipo riepilogo "Sto per creare: X, Y, Z — confermi?"). |
| G.3.2 / **C1** | **Spalmatura mensile** spese pluri-mensili | M | 🟡 ALTA → IN CORSO 2026-05-16 | Campo `spalmatura_mesi` + `spalmatura_data_inizio` su `cg_spese_fisse` E `fe_fatture` (entrambi: 95% dei casi). Es. assicurazione annuale €1200 pagata in gennaio → competenza €100/mese × 12 mesi. UI: dropdown form Spese Fisse + bottone "Spalma" in FattureDettaglio (pattern come "Sposta competenza" G.3.1b / C0a). Service CE: la quota mensile viene inclusa solo se il mese richiesto è nel range coperto. **2026-10-16 (CG 2.28, mig 191)**: default per categoria/sottocategoria applicato per riga (es. VINO 3 mesi), con mese di validità. |
| G.3.3 / **C4** | **Food cost vero** (consumo, non acquisti) | L | MEDIA | Richiede inventario magazzino merce fresca (oggi c'è solo per vini). Acquisti = €5000 ma se magazzino cresce €1000, consumo reale = €4000 |
| G.3.4 / **C2** | **Vendite per tipo** (food vs beverage) | M | ✅ FATTO 2026-07-12 | Distinzione margine cibo vs vino vs bevande vs coperto. Fonte: `ipratico_prodotti` ha categoria per ogni vendita. Dati raw Aprile 2026: Secondi €11k / Primi €10.7k / Antipasti €9.4k / Bottiglie €6.4k vino / BATTUTA SINGOLA €6.4k (coperto?) / Calici €3.6k / Bevande €3.3k / etc. NOTA discrepanza RISOLTA 2026-07-12: era il confronto coi soli corrispettivi; formula corretta quadra (mar +68, giu +3). Restano apr −11.210/mag −5.917 = fatture emesse non riportate in chiusura (verifica Marco in corso, report claude/verifica_fatture_apr_mag.md). **8 DOMANDE PENDENTI per Marco**: (1) cos'è "BATTUTA SINGOLA"? (2) "Pranzo" categoria a sé o food generico? (3) "Degustazioni" sono food/beverage/misto? (4) "Speciali" piatti del giorno o altro? (5) "Vendita" cos'è? (6) "Servizio" omaggi? (7) Aggregare vino bt+calice o tenerli separati? (8) Caffè separato o dentro bevande? Design proposto: tabella `ipratico_categoria_tipo` + UI Impostazioni CG per mapping editabile + sezione "Ripartizione vendite" nel CE. |
| G.3.5 / **C3** | **Ammortamenti** beni strumentali (cucina, forno, lavastoviglie...) | M | BASSA | Per bilancio annuale commercialista. Tabella `cg_ammortamenti` + amm.to mensile auto |
| G.3.6 / **C5** | **Budget vs consuntivo** | M | BASSA | Tabella `cg_budget` (anno, mese, categoria, importo_atteso). Scostamento % in dashboard CE |
| G.3.7 / **C6** | **Vista trimestrale + annuale + export PDF** | S | BASSA | V1 è solo mensile. Estendere endpoint con `periodo=mese|trimestre|anno` + export PDF via M.B. Vista trim/anno = G.3.7a (FATTO). Export PDF = G.3.7b ✅ FATTO 2026-07-12. |

> **Nuova nomenclatura task (Marco 2026-05-16)**: per dialogo più rapido useremo `C1, C2, C3…` per i task del modulo Controllo Gestione (CG). Codici legacy `G.3.x` restano come alias storico in roadmap/changelog. Altri moduli avranno la loro lettera quando arriva il momento (es. V per Vini, D per Dipendenti, F per Flussi Cassa). Vedi tabella alias sopra.

---

### G.3 Fase E — Costo personale completo (PRIORITÀ ALTA, 2026-05-16)

**Contesto (Marco 2026-05-16):** chiusa Fase D di G.3 (verifica con dati reali), abbiamo scoperto che il "costo personale" mostrato nel CE è solo la somma dei netti bonificati (`cg_uscite tipo='STIPENDIO'`). Manca tutto il "costo aziendale vero": carico ditta INPS, ratei 13ª/14ª/ferie/permessi, TFR maturato, INAIL.

**Esempio Aprile 2026 (numeri reali da ELAB.pdf):**
- Netti bonificati (oggi nel CE): **€ 12.140**
- Costo aziendale vero (consuntivo ELAB): **€ 20.489**
- Differenza nascosta: **€ 8.349/mese** (+69%)
- Effetto sul P&L Aprile: Utile passa da **+€ 6.797 (+13,9%)** a **−€ 1.551 (−3,2%)** → perdita reale ad Aprile.

**Decisioni di prodotto (Marco 2026-05-16):**
1. Carichiamo **tre PDF mensili** dal commercialista: `LUL` (già esistente, buste paga PDF), `ELAB` (riepilogo costi consuntivo — NUOVO), `F24` (versamenti — NUOVO).
2. ELAB pagina 8 "COSTO CONSUNTIVO" è la single source of truth del costo personale. F24 serve per riconciliazione cassa.
3. Storico da importare: solo 2026 (gen-apr). Anni precedenti li abbiamo ma non interessano.
4. Mai inseriti F24 stipendi in `cg_spese_fisse` finora → nessun rischio di doppio conteggio da rompere.

**Pre-push immediato (sessione 2026-05-16):**
- Warning banner nel CE "Costo personale parziale" già in produzione.
- Drill-down + % sui ricavi + RATEIZZAZIONE_TASSE pushati in commit dedicato.

**Tasks Fase E (sessione dedicata, ~6h):**

| Step | Cosa | Note |
|------|------|------|
| E.1 | Mig 132: nuove tabelle `dipendenti_costo_consuntivo` + `f24_versamenti` | schema in §G.3.E sotto |
| E.2 | Parser pdfplumber: `app/services/elab_parser.py` (legge pagina 8) | tabella per dipendente: ore, lordo, contributi, ratei, ctr_ratei, tfr, totale_costo |
| E.3 | Parser pdfplumber: `app/services/f24_parser.py` (legge tutte le sezioni) | codici tributo: 1001/1040 erario, DM10/EBTU/EST1 INPS, 3802/3847/3848 add, INAIL 13100 |
| E.4 | UI Dipendenti > "Carica buste paga del mese": dropzone 3 file (LUL+ELAB+F24) | feedback strutturato: cosa è stato parsato, cosa manca, conferma prima del commit DB |
| E.5 | Refactor `_aggregate_stipendi` in `conto_economico.py`: legge da `dipendenti_costo_consuntivo` se record presente, fallback netti + warning | Anti-regressione su mesi senza ELAB |
| E.6 | Nuovo tipo `F24_STIPENDI` su `cg_spese_fisse`: escluso in competenza (già nel costo aziendale), incluso in cassa | ✅ FATTO 2026-10-16 (mig 190): rate F24 paghe create dall'import (una per pagina con saldo > 0), PDF collegato; in cassa solo se pagato |
| E.7 | Mig 133 retro: import ELAB+F24 gen-apr 2026 da PDF già archiviati | Marco fornisce 8 PDF (4 ELAB + 4 F24) |
| E.8 | Tab "Costi mensili" sotto modulo Dipendenti: vista lista import + dettaglio per dipendente per mese | UI di trasparenza, non solo CE |
| E.9 | Rimuovere warning banner CE "costo personale parziale" | Solo dopo verifica Marco su dati corretti |

**Schema DB (G.3 Fase E):**
```
CREATE TABLE dipendenti_costo_consuntivo (
  id INTEGER PRIMARY KEY,
  anno INTEGER NOT NULL, mese INTEGER NOT NULL,
  dipendente_id INTEGER NOT NULL,  -- FK dipendenti.id
  ore_lavorate REAL,
  retribuzione_lorda REAL,
  contributi_lordo REAL,           -- carico ditta su lordo
  ore_straord REAL, retribuzione_straord REAL, contributi_straord REAL,
  ratei_importo REAL,              -- 13a+14a+ferie+permessi
  contributi_su_ratei REAL,
  tfr_maturato REAL,
  costo_totale REAL,               -- costo aziendale VERO del mese
  fonte_pdf TEXT,                  -- nome file ELAB
  importato_il TEXT,
  UNIQUE(anno, mese, dipendente_id)
);

CREATE TABLE f24_versamenti (
  id INTEGER PRIMARY KEY,
  anno_competenza INTEGER, mese_competenza INTEGER,
  data_scadenza TEXT,                -- normalmente 16 del mese successivo
  sezione TEXT NOT NULL,             -- 'erario'|'inps'|'regioni'|'comuni'|'inail'|'altri'
  codice_tributo TEXT,               -- 1001, 1040, DM10, 3802, ...
  periodo_rif_tributo TEXT,          -- MM/AAAA del singolo codice
  importo_debito REAL,
  importo_credito REAL,
  fonte_pdf TEXT, importato_il TEXT,
  raggruppamento_id TEXT,            -- ID che lega tutti i tributi del medesimo F24
  banca_movimento_id INTEGER         -- match con estratto conto (cassa)
);
```

**Anti-doppio per F24 stipendi:**
- Nuovo `tipo='F24_STIPENDI'` su `cg_spese_fisse` (se Marco vuole continuare a inserirli a mano nella scadenze view).
- `conto_economico.py` `_aggregate_spese_fisse_per_categoria`: escludere `F24_STIPENDI` in competenza (già dentro `costo_totale`), includere in cassa.
- Banca CrossRef: link automatico tra movimento di pagamento F24 e `f24_versamenti.raggruppamento_id`.

---

### G.7 — Piano dettagliato "Sposta data" (UX completamento SPOSTATO) ✅ FATTO 2026-05-10

**Contesto:** G.6 ha aggiunto lo stato `SPOSTATO` come valore valido in `cg_uscite.stato` e la colonna `cg_uscite.data_scadenza_originale` (TEXT NULL). G.7 ha aggiunto la UX dedicata. Implementato:
- Endpoint `PUT /uscite/{id}/scadenza` esteso (set automatico SPOSTATO + preserva originale alla prima rinegoziazione)
- Endpoint `PUT /uscite/{id}/ripristina-data` (reset data + ricalcolo stato)
- `FattureDettaglio.jsx`: card scadenza ora 2 sotto-celle ("Scadenza iniziale" read-only + "Programmata" editabile con bottoni Sposta data / Ripristina originale)
- `FattureElenco.jsx`: chip "Spostato" in drill-down filtro pagamento riga 2
- `ControlloGestioneUscite.jsx`: chip "Spostato" + palette fuchsia in STATO_STYLE

Sezione storica/piano qui sotto preservata per riferimento.

**Concetto:**
- `fe_fatture.data_scadenza` = **Scadenza iniziale** (dall'XML/FIC, read-only normalmente, modificabile solo per "errori di import")
- `cg_uscite.data_scadenza` = **Scadenza programmata** (editabile via UX "Sposta data")
- Quando la programmata viene modificata rispetto all'originale → stato diventa `SPOSTATO`
- `cg_uscite.data_scadenza_originale` salva la prima scadenza programmata prima del primo spostamento

**Distinzione semantica:**
- `RATEIZZATO`: N nuove date in un piano rate (gestito da `cg_spese_fisse` + `cg_piano_rate`)
- `SPOSTATO`: 1 sola nuova data concordata (rinegoziazione singola)

**Task da fare:**

1. **Backend — endpoint `PUT /controllo-gestione/uscite/{id}/sposta-data`**
   - Body: `{ nuova_data_scadenza: "YYYY-MM-DD", motivo?: str }`
   - Logica:
     - Se `data_scadenza_originale IS NULL`: salva la `data_scadenza` corrente come originale (prima rinegoziazione)
     - Aggiorna `data_scadenza` con la nuova
     - Setta `stato = 'SPOSTATO'`
     - Aggiunge nota tipo `[sposto_data 2026-05-10: motivo X]`
   - Auth: admin only

2. **Backend — endpoint `PUT /controllo-gestione/uscite/{id}/ripristina-data`**
   - Riporta `data_scadenza` a `data_scadenza_originale`
   - Setta `stato` derivato (SCADUTO se data passata, PROGRAMMATO altrimenti)
   - Cancella `data_scadenza_originale` (torna a NULL)
   - Usato per "ho sbagliato a spostare, ripristina"

3. **Frontend — modifiche `FattureDettaglio.jsx`**
   - Aggiungere 2 celle in pannello scadenza:
     - **"Scadenza iniziale"**: read-only, mostra `fattura.data_scadenza` (da fe_fatture). Bottone "Modifica" piccolo (solo correzione import).
     - **"Scadenza programmata"**: mostra `uscita.data_scadenza`. Bottone "Sposta data" prominente.
   - Modal "Sposta data":
     - Date picker per nuova data
     - Campo note/motivo (opzionale)
     - Mostra anche "Scadenza originale prima: GG/MM/YYYY" se già spostata in precedenza
     - Bottoni: "Sposta" + "Annulla"
     - Se attuale è già SPOSTATO: aggiungi bottone secondario "Ripristina originale"

4. **Frontend — chip "Spostato" nel modulo Acquisti**
   - Aggiungere a `FattureElenco.jsx` un 5° chip nella riga 2 sotto "Da pagare":
     - `Programmato | Scaduto | Verificare | Rateizzato | Spostato`
   - Filtro frontend: `f.cg_uscite_stato === "SPOSTATO"`
   - Colore: tono violet-ambra (a metà tra rateizzato e amber)

5. **Frontend — chip "Spostato" anche in `ControlloGestioneUscite.jsx`**
   - Aggiungere alla griglia chip stati in sidebar
   - Mapping label: `SPOSTATO → "Spostato"`, colore amber-violet
   - Default filtro: includere SPOSTATO insieme a PROGRAMMATO+SCADUTO

6. **Mig 115** (opzionale, se serve backfill)
   - Per fatture che hanno `cg_uscite.data_scadenza ≠ fe_fatture.data_scadenza`:
     - Verifica se la differenza è "spostamento concordato" o "errore import": probabilmente impossibile distinguere senza intervento utente
     - Lasciamo come sono — solo nuovi spostamenti saranno SPOSTATO

7. **Test integrazione**
   - Sposta data di una fattura → verifica stato passa a SPOSTATO
   - Ripristina → torna a PROGRAMMATO/SCADUTO
   - Re-spostamento: data_scadenza_originale resta la prima

8. **Documentazione**
   - Aggiorna [`docs/stato_pagamento_unificato.md`](stato_pagamento_unificato.md) con SPOSTATO + nuovo workflow
   - Sezione in [`docs/modulo_controllo_gestione.md`](modulo_controllo_gestione.md) sul "Sposta data"

**Effort stimato:** 3-4 ore (2 endpoint backend + 1 modal + 2 chip + test + docs).

**Bug/debt:**
- ~~G-DEBT1~~ — Risolto: Spese Fisse implementate da marzo (la roadmap riportava "mai implementate", era falso). Rimosso 2026-05-08.

---

## D — DIPENDENTI / TURNI / BRIGATA

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| D.1 | Scadenze documenti con alert (HACCP/sicurezza/visite/permessi) (M.A + M.F + 30/15/7gg) | M | ALTA | Mattoni esistono |
| D.2 | Calendario turni drag&drop (M.E) | M | ALTA | Mattone M.E esistente |
| D.3 | Template WA personalizzabile buste paga (migrare a M.C) | S | MEDIA | |
| D.4 | Allegato PDF reale via URL firmato (M.B) | M | MEDIA | |
| D.5 | Presenze griglia mensile + totali (v2.3) | M | ✅ FATTO 2026-12-04 (da pushare) come «Ore del mese» | Turni › Ore del mese: correzioni in bozza, export PDF/Excel per lo studio paghe che rende il mese ufficiale. Mig 264, dipendenti 2.48. Vedi `modulo_dipendenti_turni.md` §8 |
| D.6 | Dashboard costi + incidenza % ricavi (v2.4) | M | MEDIA | Cross-modulo K (vendite) |
| D.7 | Costo orario + analisi produttività (€/ora) | S | MEDIA | Dati pronti |
| D.8 | Calendario richieste ferie (dipendente → admin approva) | M | MEDIA | Cross D.5 |
| D.9 | Contratti CRUD base + alert scadenza determinati (v2.5) | M | BASSA | |
| D.10 | Allegati PDF generici per dipendente (v2.6) | S | BASSA | Schema esiste |
| D.11 | Comunicazione UNI-Intermittenti dai turni | M | ✅ FATTO 2026-07-30 → 09-18 | mig 156+161, in produzione dal 17/09; tab «Riepilogo mese» (dipendenti 2.33). Vedi `modulo_intermittenti.md` |
| D.12 | Permessi modulo Dipendenti (buste paga, IBAN, CF non più visibili a tutti) | M | ✅ FATTO 2026-09-01 (`c9a962c7`) | 59 guardie di ruolo, dipendenti 2.32 |
| D.13 | Candidati: CV ricevuti, stati, «Assumi → Anagrafica», strumenti MCP, import dal second brain | M | ✅ FATTO 2026-10-16 (da pushare) | mig 188, dipendenti 2.35, sistema 5.52. Vedi `modulo_dipendenti.md` §5.9 |
| D.14 | Accesso dei dimessi: utente aperto N mesi solo per le proprie buste paga, poi spento; data di dimissione in anagrafica | S | ✅ FATTO 2026-12-11 (`52f9148c`; 2.51 da pushare) | mig 267, dipendenti 2.50, sistema 6.32. Vedi `modulo_dipendenti.md` §5.1. «Vedi come» un dimesso applica lo stesso blocco (2.51) |

**Bug/debt:**
- D-DEBT1 — Consolidamento 4 docs → 2 (Fase 5)
- D-DEBT2 — `dipendenti_allegati` schema esiste senza endpoint
- (T.3 K-tris cedolini in §T)

---

## C — CUCINA (gestione cucina: task + HACCP + pranzo + selezioni + lista spesa)

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| C.1 | Integrazione M.F Alert engine (checklist pending) | S | ALTA | Mattoni pronti |
| C.2 | Frequenze settimanale/mensile (oggi solo giornaliera) | S | ALTA | |
| C.3 | Dashboard Cucina unificata (KPI HACCP+task+spesa+pranzo) | M | MEDIA | Esiste DashboardCucina.jsx, da potenziare |
| C.4 | Foto + firma su item HACCP | M | MEDIA | Compliance Asl (non urgente per Marco) |
| C.5 | Corrective action automatico FAIL temperatura → task chef | S | MEDIA | |
| C.6 | Dropdown assegnato_user da dipendenti (oggi stringa libera) | S | MEDIA | |
| C.7 | Notifiche push / WA su checklist in scadenza (M.C + M.A) | S | MEDIA | |
| C.8 | Export PDF registro mensile HACCP firmabile | S | MEDIA | M.B |
| C.9 | Scorte & Frigoriferi a ripiani + Cucina da iPhone (/cucina/mobile) | L | ✅ FATTO 2026-09-07 → 10-02 | mig 171, congelatori con lotti FIFO, correzioni dal telefono, temperature dal gate (cucinaScorte 1.7). Vedi `modulo_scorte_cucina.md` |
| C.10 | Tag NFC sulle porte: un tag per ripiano apre quel ripiano (`?r=`), modo «🏷️ Tag» con Copia link ed etichette Brother 90×29 | S | 🔨 2026-11-23 (da pushare) | cucinaScorte 1.24, solo frontend. Restano: comprare i tag anti-metal, scriverli con NFC Tools, attaccarli. Vedi `modulo_scorte_cucina.md` § Tag NFC |
| C.15 | **Produzioni e codice lotto**: pagina «Produzioni e lotti», codice di 6 caratteri che solo TRGB rilegge (data, persona, numero produzione), etichetta Brother 90×29, «Leggi un codice» | M | ✅ FATTO 2026-11-26 (da pushare, mig 248, sistema 6.13, cucinaProduzioni 1.0) | Logica e schermate decise da Marco il 26/11 (Q #426). Da provare in osteria: pagina su iPhone, stampa sulla Brother. Aperto: legame con Scorte e ricette. Vedi `modulo_produzioni_lotto.md` `[core]` |
| **Linea cucina** (spec [`spec_linea_cucina.md`](spec_linea_cucina.md)) ||||
| C.LN1 | **Compositore della linea**: una schermata sola per comporre la linea di un piatto (componenti, dotazione pezzo per pezzo — pentolino, GN 1/9 di scorta… — numeri, minimi frigo/gelo, riordino) invece della scheda Linea ricetta per ricetta | M | DA FARE (Marco 2026-10-23) | Oggi si fa da Ricette › piatto › Linea, testo con «+» |
| C.LN2 | Accendere le linee «dal menu» di primi, secondi, contorni e spegnere le vecchie a mano | XS | DA FARE | In prova solo «Linea antipasti NEW» (template 15-16). Spegnere a mano: `attiva()` abbina per nome |
| C.LN3 | Completare le composizioni: uova (battuta), giardiniera (salame), salumi del tagliere (da creare come ingredienti), formaggi | S | DA FARE | Oggi non compaiono in checklist |
| C.LN4 | L3 — esiti → lavoro: rosso e scorte sotto il minimo → task «Produrre» o spesa «da confermare»; giallo scaduto → «Rifornire»; avvisi; chiusura da sola | M | 🔨 2026-10-23 (mig 209, da pushare) | spec §6 |
| C.LN5 | Dolci nella linea | S | RINVIATO | Prima le considerazioni di Marco |
| C.LN6 | Piatti del pranzo nella linea | M | RINVIATO | Cambiano ogni settimana |
| C.LN7 | Scheda «Linea» anche nell'articolo della Cucina iPhone | S | DA FARE | Ora solo dalla ricetta (desktop) |
| C.LN8 | **Controllo menu**: porzioni realizzabili per piatto (subito / con il gelo), collo di bottiglia, dati mancanti, porzioni per pezzo | M | 🔨 2026-11-13 (mig 233, da pushare) | spec §10. Restano: compilare le porzioni per pezzo, riassunto in «Oggi», pranzo del giorno, soglia «poche» in una schermata |
| **Pranzo settimanale** ||||
| C.P1 | Aggancio food cost / margine al menu (recipe_id già in DB) | S | MEDIA | Dati pronti |
| C.P2 | Note allergeni stampate sul PDF | S | MEDIA | |
| C.P3 | Multi-edizione (menu speciali eventi) | M | BASSA | Schema change |
| **Selezioni del giorno** (4 scelte + piatti del giorno) ||||
| ~~C.S1~~ | ~~Doc [`modulo_selezioni.md`](modulo_selezioni.md)~~ | XS | ✅ FATTO 2026-05-19 | Stub [`docs/modulo_selezioni_giorno.md`](modulo_selezioni_giorno.md) creato (DH.1). Da estendere endpoint-by-endpoint in sessione docs futura |
| C.S2 | Note allergeni per scelta del giorno | S | BASSA | |
| C.S3 | Foto plate-up per scelta del giorno | S | BASSA | |
| C.S4 | Formaggi: ordine di servizio, alternative, link ingrediente | S | ✅ FATTO 2026-10-01 (`8d6642b2`) | mig 177, selezioni 1.2. Resta: collegare gli ingredienti all'arrivo della fattura Real Group |
| **Lista spesa Fase 2** (sotto-modulo Cucina, era §R.9-13) ||||
| C.L1 | Link ingrediente + storico prezzi | S | ALTA | |
| C.L2 | Vista per fornitore + WhatsApp veloce (M.C) | S | ALTA | |
| C.L3 | Generazione automatica da menu pranzo | M | MEDIA | Cross-modulo |
| C.L4 | Template ricorrenti (skill schedule) | S | MEDIA | |
| C.L5 | Workflow ordinato/in_arrivo/ricevuto | M | MEDIA | |
| C.L6 | Notifiche WA arrivo materiale (M.C + M.A) | S | BASSA | |

**Bug/debt:**
- ~~C-DEBT1 — `modulo_cucina.md` obsoleto~~ → risolto con la verifica docs del 2026-08-03
- C-DEBT2 — `cucina.sqlite3` referenziato in mig 084/087 (verifica self-heal)
- C-DEBT3 — `pranzo.recipe_id` schema mai agganciato food cost (= C.P1)

---

## MC — MENU CARTA (cliente-facing)

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| MC.1 | PDF carta con TOC cliccabile (era 7.3) | S | ALTA | Motore esistente |
| MC.2 | QR menu cliente (URL pubblico /menu/edition/{id}) | M | ALTA | Cliente touchpoint |
| MC.3 | Workflow editorial multi-utente (lock edizione) | M | MEDIA | |
| MC.4 | Versioning visuale carta (diff X vs Y) | M | MEDIA | |
| MC.5 | Preview cliente in tempo reale durante editing | M | MEDIA | |
| MC.6 | Menu carta multilingua (it/en/fr/es/de/uk) | M | ✅ FATTO 2026-08-07 | mig 163 (motore) + 164 (testi Tre Gobbi), `?lang=` sulla pagina pubblica, menuCarta 1.3 |

---

## PR — PRENOTAZIONI

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| PR.1 | Widget pubblico /prenota (sostituisce TheFork Booking) — Fase 3 | L | ALTA | CAPTCHA Turnstile. ROI commissioni TheFork |
| PR.2 | Conferme automatiche email + WA — Fase 4 (M.C + M.D) | M | ALTA | M.D blocca la parte email. **WhatsApp (decisione di Marco 24/11/2026): conferme e riconferme con modelli di servizio («utility») via YCloud**, ~€0,025 a messaggio in Italia, modelli creati in YCloud e approvati da Meta, dati compilati da TRGB (nome, giorno, ora, coperti). Prima: portare l'invio YCloud da `clienti_whatsapp_service` a un servizio platform (M.C), così Prenotazioni non importa da Clienti. Niente righe promozionali nei modelli (diventerebbero marketing, ~€0,057) |
| PR.3 | No-show tracking + alert scheda CRM (M.A + M.F) | S | 🟡 PARZIALE 2026-10-16 | Badge «N no-show» + affidabilità nel Planning (prenotazioni 2.8). Resta: scheda CRM e alert M.F |
| PR.4 | Dashboard "stasera" (coperti + tavoli + cancellazioni) | S | ALTA | Dati pronti |
| PR.5 | Distacco TheFork Manager — Fase 5 (M.H) | M-L | MEDIA | M.H blocca |
| PR.6 | Lista d'attesa con notifica WA (M.C + M.A) | S | 🟡 PARZIALE 2026-11-13 | Stato «🕰️ Lista d'attesa» (non occupa tavoli) + avviso nel campanello quando nel turno si libera un posto (prenotazioni 2.34, mig 232). Resta: messaggio WhatsApp al cliente in attesa e avviso dalle cancellazioni della sync TheFork |
| PR.7 | Report coperti previsti (prenotati + stima walk-in) | S | MEDIA | Dati pronti |
| PR.8 | Allergie/preferenze cliente in planning (display) | S | MEDIA | Campo esiste in CRM |
| PR.9 | Reminder cliente automatico 24h prima (M.C + scheduler) | S | 🟡 PARZIALE 2026-10-16 | Riconferma WhatsApp manuale dal Planning con «inviata» e contatore (prenotazioni 2.8). Resta l'invio automatico: col modello di servizio YCloud di PR.2 (decisione 24/11/2026), dal numero dell'osteria, risposte del cliente nella pagina 💬 WhatsApp |
| PR.10 | Prenotazioni TheFork in tempo reale (webhook B2B API) | M | 🟡 CODICE PRONTO 2026-10-16 | mig 189, prenotazioni 2.3, sistema 5.53. Attivo quando sul VPS ci sono `THEFORK_WEBHOOK_TOKEN` + credenziali (in arrivo da TheFork). Vedi `modulo_prenotazioni.md` §12. Avvicina PR.5 |
| PR.11 | Pre-prenotazioni: stato «⏳ In opzione» (tavolo tenuto fino al…, coperti a parte, avviso alla scadenza, segue il preventivo collegato) + stati e passaggi in tabella | M | ✅ FATTO 2026-11-13 | prenotazioni 2.34, mig 232, sistema 5.98 — da pushare. Prossimo passo possibile: editor degli stati in Impostazioni (etichette, passaggi) |
| PR.12 | Provenienza delle prenotazioni dal widget (instagram, google, sito…) + Statistiche › Canali (noi, walk-in, TheFork, sito; coperti, annullate, no-show contro l'anno prima) | M | ✅ FATTO 2026-11-30 (da pushare) | Prenotazioni 2.73, Statistiche 1.7, mig 261. Marco 29/11: «registriamo cosa arriva da instagram». Widget TRGB sul sito dal 1° gennaio 2027 (Q #444) |

**Bug/debt:**
- PR-DEBT1 — [`modulo_prenotazioni.md`](modulo_prenotazioni.md) "In progettazione" ma codice impl (Fase 1+2 fatte). Da consolidare Fase 5.
- PR-DEBT2 — `prenotazioni_todo.md` da assorbire in modulo principale

---

## CL — CLIENTI / CRM / PREVENTIVI

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| CL.1 | Mailchimp sync MVP | M | ✅ FATTO | Endpoint /clienti/mailchimp/status + /sync. Vedi `ClientiMailchimp.jsx` v1.1 |
| CL.2 | Mailchimp v2 (sync bidirezionale + webhook + filtri pre-sync + log audit) | M-L | MEDIA | Da valutare se serve davvero |
| CL.3 | Compleanni WA/email automatici (M.C + M.D) | S | ALTA | M.D blocca |
| CL.4 | Preventivi Fase C — invio email + WA (M.C + M.D) | M | ✅ FATTO 2026-10-19 (da pushare) | «📨 Invia al cliente»: WhatsApp testo completo + PDF (condivisione o chat + PDF), email col PDF allegato via M.D, registro invii e bozza → inviato (mig 200, clienti 3.9) |
| CL.15 | Preventivi: prezzo «a corpo» per menu (doppio vino escluso/incluso), menu scelto + totale «da X a Y», stagione e caricamento multiplo dei menu template | M | ✅ FATTO 2026-10-16 | Mig 187, clienti 3.2, sistema 5.51, commit 680eb06c. Fix libreria template (403 + 500) |
| CL.5 | Preventivi Fase D — versioning + collegamento prenotazione | S | ALTA | M.A |
| CL.6 | WA link rapido scheda cliente (migrare a M.C) | S | MEDIA | |
| CL.7 | Note rapide inline da lista clienti | S | MEDIA | Popup |
| CL.8 | Preview merge side-by-side | M | MEDIA | UX upgrade |
| CL.9 | Audit log modifiche CRM | S | MEDIA | Tabella nuova |
| CL.10 | Segmentazione RFM automatica → **stelle e segmenti TRGB** | M | ✅ FATTO 2026-11-16 (da pushare, mig 236, clienti 3.36) | ★ nere (visite, eventi, no-show), ★ argento (scontrino medio a coperto), ★ oro solo superadmin; 8 segmenti ritarati; `clienti_profilo` ricalcolato ogni notte. Rank TheFork solo informazione. `modulo_clienti_crm.md` §6 |
| CL.11 | Timeline cliente unificata (prenotazioni + note + email + no-show) | S | MEDIA | Marco: tienilo, da rivedere |
| CL.12 | Import clienti da TheFork (M.H) | S | MEDIA | M.H blocca |
| CL.13 | Filtri combinati avanzati per campagne | M | BASSA | Dipende CL.1 |
| CL.14 | Rubrica dei clienti sul telefono (riconoscere chi chiama, nomi su WhatsApp Business) | M | ✅ FATTO 2026-11-16 (da pushare, mig 238, clienti 3.39) | Rubrica in abbonamento da TRGB (CardDAV, sola lettura, `/rubrica/`) invece di Google Contacts (tetto 25.000); entrano i clienti con telefono e almeno una stella (~4.660); nome «TG Nome Cognome ★★»; un accesso per telefono, revocabile. 24/11 (clienti 3.46, da pushare): link «TRGB» nel contatto alla scheda del cliente, le correzioni si fanno in TRGB e non dal telefono (scelta di Marco). Da decidere: anche sul telefono fisso. `modulo_clienti_crm.md` §18 |
| CL.15 | Gift Card — emissione, codici, scarico a uso unico, annullo, PDF, alert scadenza | M | ✅ FATTO | 2026-08-08, clienti 3.1. Sostituisce l'Excel. Vedi `modulo_clienti_crm.md` §16 |
| CL.16 | Storico gift card dall'Excel — travaso one-shot | S | ✅ FATTO | 2026-08-08, mig 167 (TRGB_SPECIFIC). 90 card su 174 (74 attive, 12.825 €). **Niente funzione di import nel prodotto**: scelta di Marco, era un travaso. Regole in `modulo_clienti_crm.md` §16.9 |
| CL.19 | WhatsApp del locale in sola lettura per il giro (coexistence, webhook, chat da rispondere, strumenti MCP) | M | ✅ FATTO 2026-11-24 (05b161a7, clienti 3.45): numero in coexistence su YCloud (23/11), webhook YCloud → TRGB attivo dal 24/11 14:04 (prima risposta 204); chat «chiuse dal cliente» | Doc `modulo_clienti_crm.md` §17, guida `guida_whatsapp_meta.md` § Y. Strada diretta Meta scartata: serve Tech Provider |
| CL.20 | Pagina «💬 WhatsApp» come la Posta: chat da rispondere / chiuse dal cliente / tutte, «✓ Gestita», «Apri in WhatsApp»; Posta e WhatsApp per admin + capo sala dalla matrice Moduli | M | ✅ FATTO 2026-11-24 (09b80c7e, mig 244, clienti 3.47, sistema 6.8) | Doc `modulo_clienti_crm.md` §17 (C-CL-W09/W10), M.G fase 1.5 in `architettura_mattoni.md`. Da valutare: filtro per casella nella Posta se una casella non deve vederla il capo sala |
| CL.21 | Rispondere su WhatsApp dalla pagina di TRGB (via YCloud, entro 24 ore dall'ultimo messaggio del cliente), con autore e spunte di consegna | M | ✅ FATTO 2026-11-24 (da pushare, mig 245, clienti 3.49, sistema 6.9) | Doc `modulo_clienti_crm.md` §17 (C-CL-W11). Serve `YCLOUD_API_KEY` nel `.env` (guida § Y punto 5). Fuori dalle 24 ore niente modelli Meta: si risponde dal telefono |
| CL.22 | **Template di risposta ai clienti** coi blocchi vivi (menù e prezzo dalla libreria, c'è posto / pieni dai tavoli, link) — mail, poi WhatsApp | M | 🟡 FATTO 2026-11-26 (da pushare), clienti 3.50, mig 246 | Restano: link di prenotazione, menù di Natale in libreria, uso dalla pagina WhatsApp, bozza preparata da sola nel giro (strada C). `docs/modulo_clienti_crm.md` §19 |
| CL.23 | **Comunicazioni col cliente**: nella scheda lo storico di mail, WhatsApp, prenotazioni, preventivi, recensioni, coi tag e «aspetta noi / lui»; recapiti collegati; tre letture API per Q e il giro | L | 🟡 PRIMO PASSO FATTO 2026-12-11 (da pushare), clienti 3.61, mig 266: registro, recapiti, letture, linguetta. `modulo_clienti_crm.md` §20. **Secondo passo da fare**: «Storico» dentro Posta e WhatsApp con «Collega / Crea scheda», strumento del connettore per argomento e frase, righe dalle notifiche TheFork (modificata, riconfermata, richiesta di gruppo), proposte «Forse è lui» |
| CL.17 | Tab Gift Card nella scheda cliente | S | BASSA | Oggi si filtra dalla pagina Gift Card |
| CL.18 | Gift card: etichetta QR sul buono stampato + pagina /regalo (cliente vede il regalo, staff scarica) | S | ✅ FATTO | 2026-10-25, clienti 3.16, mig 213. `modulo_clienti_crm.md` §16.6b |

**Bug/debt:**
- C-DEBT4 — `clienti_router.py` 2404 righe — refactor opportunistico in moduli (non urgente)

---

## PRT — PRATICHE (enti, fornitori, studi, creditori)

Doc: [`modulo_pratiche.md`](modulo_pratiche.md). Modello deciso con Marco il 2026-10-08.

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| PRT.1 | Modulo Pratiche: tre stati, termine, passi solo aggiunte, allegati, collegamenti, avviso `pratiche_termini`, card Home | L | ✅ FATTO | 2026-10-08, `d5db69d6`, pratiche 1.0, sistema 5.45 |
| PRT.2 | Le 6 pratiche aperte di sb inserite a mano dalla UI (Col d'Orcia, Comune di Milano, Fondo Est, Metro/Cerved, TIM, Cordnet) | S | DA FARE | Marco, dopo il push. Dati `[locale:tregobbi]`, niente seed |
| PRT.3 | Skill sb: una pratica va in TRGB, in sb resta una riga di diario | XS | DA FARE | `pratiche-aperte.md` diventa un rimando |
| PRT.4 | Connettore MCP di TRGB: `pratiche_elenco`, `pratica_leggi`, `pratica_passo`, `pratica_crea` sopra `pratiche_service` | M | ✅ FATTO | 2026-10-08, mattone M.K (sistema 5.46). Da provare da claude.ai dopo il push. Doc `connettore_mcp.md` |
| PRT.5 | Selettore per tipo nei collegamenti (cerca un'uscita o un dipendente) | S | BASSA | Solo se il collegamento a mano non basta |
| PRT.6 | Passo che punta a una PEC dell'archivio invece di tenerne una copia | S | → ML.2 | Assorbito da ML.2 (`pec_collega_pratica`), vedi sotto |
| PRT.7 | Sezioni (scelte da Marco), campi del debito con la scala degli atti, «in attesa di mezzi» con revisione, rate della rateizzazione collegata; MCP `pratiche_riepilogo` e `pratica_correggi` | M | ✅ FATTO | 2026-11-02, pratiche 1.2, sistema 5.91, connettore 1.9. Backend andato su dentro d7530b53 (push di un'altra sessione), scheda e docs nel push dopo. `modulo_pratiche.md` §8 |
| PRT.8 | Sezione delle 15 pratiche esistenti + collegamento Fondo Est → spesa fissa 32 (piano 572) | XS | DA FARE | Dati, via MCP `pratica_correggi` dopo il sì di Marco |
| PRT.9 | Chiudere da sola la pratica quando TRGB vede il pagamento riconciliato (preferenza di Marco del 01/11) | S | DA FARE | Serve il collegamento pratica → uscita/rata; ora c'è per le rateizzazioni |

### MK — Altri strumenti nel connettore MCP (chiesto da Marco 2026-10-10)

Oggi il connettore (M.K) espone solo le pratiche: per tutto il resto Claude deve «navigare» la UI di TRGB nel browser (lento, fragile). Estendere il connettore con strumenti mirati sopra i service esistenti, stesse regole di M.K (OAuth+PIN, solo admin, conferma di Marco prima di creare/modificare dati importanti, log).

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| **MK.1** | **Dipendenti**: `dipendenti_elenco`, `dipendente_leggi`, `dipendente_aggiorna` (anagrafica, contatti, indirizzo, contratto/date), `dipendente_crea` | M | DA FARE — **prima** | Caso d'uso 2026-10-10: assunzione Giulia Spuri fatta navigando. Niente numeri di documenti d'identità via connettore; allegati restano dalla UI |
| MK.2 | Scadenze / Controllo Gestione: elenco scadenze e rate, segna pagata, crea spesa una tantum | M | 🟡 PARZIALE 2026-10-16 (da pushare) | Fatti `scadenziario` (lettura) e `uscita_segna_pagata`; restano spesa una tantum, spese fisse e piani rate. Allinea sb e TRGB (rate Fondo Est, Cerved, ecc.) |
| MK.6 | Scadenze documenti dipendenti: `scadenze_dipendenti_elenco`, `scadenza_dipendente_crea`, `scadenza_dipendente_aggiorna` | S | ✅ FATTO 2026-10-16 (da pushare) | Server 1.3. Niente cancellazione. `connettore_mcp.md` §4 |
| MK.7 | Prenotazioni: `prenotazioni_giorno`, `prenotazioni_periodo`, `prenotazione_crea`, `prenotazione_aggiorna` (non mandano niente al cliente) | S | ✅ FATTO 2026-10-16; modifica ✅ FATTO 2026-11-13 (da pushare) | Server 1.12: `prenotazione_aggiorna` chiama il `PUT /prenotazioni/{id}` del «✏️ Modifica» del Planning (avviso tavoli e avviso TheFork). Resta la cancellazione (il cambio stato si fa da `prenotazione_aggiorna`, senza il controllo delle transizioni). `connettore_mcp.md` §4, `modulo_prenotazioni.md` C-P-MCP3 |
| MK.3 | Preventivi / eventi: elenco, leggi, crea bozza preventivo, segna caparra | M | 🟡 PARZIALE — ✅ 2026-11-24 crea, modifica, menù (libreria, copia, a mano, prezzi), invio email/WhatsApp in due tempi, stato, proroga, libera tavolo, elimina (connettore 1.22, codice in 09b80c7e); la caparra nel modulo non esiste ancora | Cene di gruppo (Tenaris, lauree…). Esporre anche i campi a corpo del menu (`pricing_mode`, `prezzo_corpo`, `prezzo_corpo_vino`, `doppio_prezzo`, `prezzo_corpo_scelta`), `menu_scelto_id`, stagione dei template e `testo_cliente()` (mig 187, già nel service) |
| MK.4 | Fornitori e fatture: cerca fornitore, fatture aperte/non pagate | S | DA FARE | Solo lettura all'inizio |
| MK.5 | Turni / chiamate intermittenti: leggi turni, registra chiamata | M | DA VALUTARE | |
| MK.8 | Ricette e ingredienti: `ricette_cerca`, `ricetta_leggi`, `ricetta_aggiorna`, `ricetta_importa` (anteprima + override, blocco doppioni), `ingredienti_cerca`, `ingrediente_prezzo_aggiungi`, `ingrediente_aggiorna`, `ingrediente_unisci` | M | ✅ FATTO 2026-10-25 (da pushare) | Server 1.7, ricette 3.34. Con fix allergeni che risalgono ai piatti e voci «qb» salvabili. `connettore_mcp.md` §4, `modulo_ricette_foodcost.md` §3.3 |
| MK.9 | **Accessi esterni e registro**: un servizio che non è Claude entra con un accesso (nome, livello, aree, indirizzo di ritorno, scadenza, revoca); registro di ogni chiamata | L | 🟡 PARZIALE 2026-12-11 (da pushare) | Server 1.32: sola lettura, strumenti `accessi_esterni_*` e `connettore_registro`, script, pannello in Impostazioni › Connettore. Restano livelli di scrittura e coda di approvazione. `connettore_accessi_esterni.md` |

### ML — Posta nel connettore MCP (deciso con Marco 2026-10-10)

Obiettivo: Claude legge la posta dell'osteria dal connettore di TRGB (M.K) senza passare da Mail sul Mac, e la collega alle pratiche. **Solo caselle dell'osteria**: la posta personale di Marco resta fuori da TRGB (separazione osteria/vita privata).
Regole valide per tutte le fasi: password in `.env` sul VPS (password per app, mai quelle principali), nessuna cancellazione sul server, log senza contenuti; il testo delle mail è **non fidato** (possibile prompt injection) → nessun invio senza conferma esplicita di Marco; allegati salvati in TRGB, al connettore passano solo metadati e link.
Ordine dentro ogni fase: prima sola lettura → poi bozze (finiscono nelle Bozze della casella, invia Marco) → invio diretto solo eventuale e sempre con conferma.

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| **ML.1** | **Fase 1 — PEC.** Archivio PEC sul VPS (IMAP Aruba, `pec_messaggi`, indice) secondo [`pec_archivio_spec.md`](pec_archivio_spec.md) | M | DA FARE — **fase 1** | Prerequisito di ML.2. Dry-run 1 settimana a confronto con la regola Mail, poi attivazione |
| **ML.2** | Fase 1 — strumenti MCP PEC in sola lettura: `pec_cerca`, `pec_leggi` (testo, mittente, daticert, elenco allegati), `pec_collega_pratica` (crea un passo che punta alla PEC = PRT.6) | M | DA FARE — fase 1 | Ricerca sull'indice locale, non via IMAP SEARCH. Assorbe PRT.6 |
| **ML.3** | Fase 1 — `pec_bozza`: risposta/nuova PEC salvata nelle Bozze della casella Aruba, la invia Marco | S | DA FARE — fase 1 | Invio diretto PEC da connettore: **no** per ora (valore legale) |
| **ML.4** | **Fase 2 — caselle @tregobbi.it.** Motore IMAP generalizzato multi-casella (stesso motore della PEC, `[core]`; elenco caselle `[locale:tregobbi]`), indice + allegati in TRGB | M | PARZIALE 2026-11-19 (da pushare, mig 239): lettura di più caselle in sola lettura (`email_caselle_service`, anche la PEC con postacert), caselle da Impostazioni › Email; mancano allegati salvati e indice di ricerca | Dopo rodaggio fase 1. Quali caselle: da definire con Marco |
| **ML.5** | Fase 2 — strumenti MCP: `mail_cerca`, `mail_leggi`, `mail_collega_pratica`, `mail_bozza` (Bozze via IMAP APPEND) | M | PARZIALE 2026-11-20: `posta_elenco`/`posta_leggi` (19/11), `posta_bozza` (APPEND nelle Bozze) + `posta_bozze`/`posta_bozza_annulla` (20/11, da pushare, mig 241); resta collega_pratica. **Allegati sulle bozze** 2026-12-11 (da pushare, mig 268): link di caricamento usa-e-getta + file di TRGB per riferimento (`posta_bozza(allegati, carica_file)`, `posta_bozza_allega`); restano: trascinamento dalla pagina Posta, altre fonti (fatture, preventivi PDF, allegati di mail ricevute), modulo dei limiti nella pagina | Stesse regole della fase 1 |
| **ML.0** | Casella del gestionale (trgb@) in sola lettura: IMAP ogni 5 min con le credenziali SMTP di M.D, `email.sqlite3` › `email_in`, abbinamento ai preventivi, `GET /email/in`, MCP `posta_trgb_elenco` / `posta_trgb_leggi` / `posta_trgb_segna_gestita` + `preventivi_senza_risposta` | M | ✅ FATTO 2026-11-13 (da pushare, mig 230) | Anticipa un pezzo di ML.4 su una casella sola; il motore `email_in_service.CasellaImap` è riusabile per la PEC (ML.1) e per le altre caselle |
| ML.6 | Fase 2 — `mail_invia` con conferma esplicita + eventuale whitelist destinatari, via SMTP di M.D | S | ✅ FATTO 2026-11-20 (da pushare) | `posta_invia`: solo su «manda» di Marco per una bozza vista, SMTP della casella + copia nell'Inviata; PEC no. Whitelist non fatta |
| ML.7 | **Caselle personali**: una casella legata a un utente (`proprietario`), vista da lui, dal superadmin e da Q (`q` = la legge l'AI); «✉️ La mia casella» in Clienti › Posta, sub `clienti/posta_mia`, «Di chi è» in Impostazioni › Email; connettore filtrato | M | ✅ FATTO 2026-12-02 (19bc4f88) — Clienti 3.55, sistema 6.25, connettore 1.27 | Nessuna migrazione (campi in `email_caselle.json`). Unico punto che decide: `email_caselle_service.consentite`. Da provare dal vivo con marco@ |
| ML.8 | **Posta: tre tipi di casella (comune, personale, PEC), PEC a parte, «Elimina» per le mai lette, «✓ Gestita» sulle altre caselle** | M | ✅ FATTO 2026-12-02 (da pushare) — Clienti 3.56, sistema 6.26 (mig 262), connettore 1.28 | PEC su pulsante suo, fuori da «Tutte», sub `clienti/posta_pec` (admin). `posta_segna_gestita` nel connettore. Da provare dal vivo; resta ML.1–ML.3 (archivio PEC e collegamento alle pratiche) |
| ML.9 | **Posta: stato degli scambi** (da guardare / tocca a me / aspetto loro / chiusa, nota, «riguarda il»), mail raggruppate per scambio, memoria del giro al posto di STATO_APERTI.md | M | ✅ FATTO 2026-12-03 (da pushare) — Clienti 3.58, sistema 6.27 (mig 263), connettore 1.29 | Da fare dopo: PEC mai «newsletter», classe «transazionali», segnaposto TheFork, stato sulle righe di trgb@ |
| MQ.1 | **Q come modulo di TRGB** (idea di Marco, 2/12/2026): una pagina dove si governa l'assistente — cosa legge (caselle, WhatsApp, moduli, con interruttori), cosa può fare (da solo / col mio sì / mai), il giro (ogni quanto, giro completo, silenzio in servizio), dove avvisa (Telegram, push, campanello), registro. Nel codice modulo `assistente` `[core]`; «Q» è il nome che ha da Marco `[locale:tregobbi]` | L | 🧭 ARCHITETTURA 2026-12-02 — bozza della pagina vista da Marco; tre strade per il motore, valutata la B (MQ.2). **In attesa del sì di Marco sulla strada** | Tre strade: **A plancia** (il giro resta in claude.ai, la pagina tiene permessi e registro; la cadenza non comanda niente) · **B motore in TRGB** (MQ.2) · **C ponte** (TRGB sveglia il servizio Q che fa il giro; due codici, TRGB e `~/q`). Oggi è sparso: interruttore per casella in Impostazioni › Email, tipi di notifica in Impostazioni › Notifiche, cadenza nell'attività pianificata di claude.ai (ogni 4 ore), chiave di Q nel `.env`. Q #466 |
| MQ.2 | **Strada B — il motore dentro TRGB: valutazione del 2/12/2026.** TRGB raccoglie i dati coi service che ha già, fa UNA chiamata al modello per verdetto e riepilogo, avvisa. Volumi misurati su `email.sqlite3` e `clienti.sqlite3`: ~5 mail vere al giorno (162 a novembre, 1.850 caratteri di media), ~30 newsletter (solo intestazione), 5–35 WhatsApp in arrivo; posta nuova per finestra di 4 ore: mediana 1.500 caratteri, massimo 15.000 in 14 giorni. Stima per giro ~15.000 token in ingresso e ~1.200 in uscita, 180 giri al mese: **Haiku 5.5 ~0,4 $ · Sonnet 5.5 ~8 $ · Opus 5.5 ~15 $ al mese**; con un agente che usa gli strumenti da solo ~2 / ~40 / ~80 $ (listino Anthropic del 2/12/2026; token stimati, non contati) | — | 📊 VALUTATA 2026-12-02 — regge: la spesa non è un ostacolo, il rischio è riscrivere la procedura del giro. Consiglio di Claude: B nella forma «una chiamata». **Da decidere** | **C'è già**: lettura posta («da rispondere»), WhatsApp, prenotazioni, scadenze, pratiche (service del connettore); bozze e template; campanello e push; lavori periodici (giro caselle). **Manca**: mattone «modello» (chiave cifrata, contatore di spesa, tetto mensile; `httpx` già in requirements), il giro come codice, mattone Telegram in uscita, la pagina. **Punti deboli**: la procedura del giro oggi è un testo affinato in settimane (clienti in attesa ripetuti, 🔴/🟡, «scartate», controllo incrociato) e all'inizio sarà peggiore; non è Q (niente memoria di Q, agenda, brain, gruppi WhatsApp da Chrome): sostituisce il giro dell'osteria, Q resta sopra e ne legge l'esito; rispondere su Telegram («manda la 12») lo fa già Q, resta fuori. **Solo con B**: cadenza e permessi comandano davvero («mai» = blocco nel codice), modulo vendibile (spento sull'istanza pulita, vetrina sulla demo), niente coreografia fra due codici. Per la vendita: le mail dei clienti vanno al modello in automatico → informativa e contratto da far vedere a chi se ne occupa |
| MQ.3 | B fase 1 — mattone «modello» (chiamata, chiave cifrata, spesa e tetto) + pagina con «Cosa legge», «Cosa può fare», registro. Questi tre pezzi sono uguali in A, B e C | M | PROPOSTA — dopo il sì su MQ.1; prima la spec con le schermate | 1 sessione. La tabella dei poteri era già la tappa 6 dell'obiettivo «Q sa tutto e può fare tutto» (Q #317), mai fatta |
| MQ.4 | B fase 2 — il giro: raccolta, una chiamata, verdetto e riepilogo, registro, notifica e push; cadenza e orari dalla pagina (niente valori nel codice) | M | PROPOSTA | 1–2 sessioni + 1–2 settimane col giro nuovo accanto a quello di claude.ai, a confronto, prima di spegnere il vecchio. Qui si misura la spesa vera |
| MQ.5 | B fase 3 — mattone Telegram in uscita: bot del locale, collegamento per utente, a chi va cosa | S | PROPOSTA | ½–1 sessione. Solo invio: le risposte su Telegram restano a Q |
| MQ.6 | B fase 4 — bozze preparate dal giro coi template di risposta (la «strada C» dei template, Clienti §19.2 punto 4) | M | PROPOSTA | 1 sessione. Sempre bozza: l'invio resta al «manda» di Marco |


---

## ST — STATISTICHE (vendite iPratico)

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| ST.1 | Doc obiettivo: scope chiarito — modulo = aggregatore cross-modulo READ-ONLY | XS | ✅ FATTO 2026-07-02 | v1.2: legge admin_finance in mode=ro (eccezione modulare prevista) |
| ST.2 | Drill-down: vendite per giorno della settimana | S | ✅ FATTO 2026-07-02 | v1.2 tab Storico: su incassi/coperti (iPratico è aggregato mensile, weekday sui prodotti impossibile) |
| ST.3 | Confronto YoY su top prodotti | S | PARZIALE 2026-07-02 | v1.2: YoY incassi 2021→oggi + movimenti prodotti mese su mese. YoY sui singoli prodotti richiede 2 anni di import iPratico (dal 2027) |
| ST.4 | Export PDF/Excel report mensile (M.B) | S | BASSA | |
| ST.5 | Spesa per coperto per categoria (iPratico × chiusure turno) | S | ✅ FATTO 2026-07-02 | v1.2 sezione "Cosa consuma un coperto" in Coperti & Incassi |
| ST.6 | Post-K.12: rimuovere ramo daily_closures dalla cucitura storico | XS | dopo K.12 | Cutover dinamico = MIN(date) shift_closures: il codice sopravvive da solo |
| ST.7 | Visite del sito: modulo `sito` + linguetta «Sito» (clic su Prenota accanto alle prenotazioni dal sito) + MCP `visite_sito_riepilogo` | M | ✅ FATTO 2026-10-23 (da pushare) | mig 210, sistema 5.75. Dopo il push: snippet nel sito (sessione Underline Studio). [modulo_sito.md](modulo_sito.md) |

---

## DH — DOCS HARDENING (post audit autonomo 2026-05-19)

**Fonte:** [`docs/audit-2026-05-19/02_GAP_REPORT.md`](audit-2026-05-19/02_GAP_REPORT.md) (5 CRIT + 20 MED + 10 MIN + 5 anomalie strutturali).
**Verdetto adversarial:** 87/100 ([`docs/audit-2026-05-19/VERIFICA_PLAUSIBILITA.md`](audit-2026-05-19/VERIFICA_PLAUSIBILITA.md)).
**Stato:** alcune voci chiuse in commit 2026-05-19 docs hardening, altre rinviate.

> CRIT-3 e CRIT-4 sono stati **declassati a MED** in base alla verifica adversarial (vedi [`VERIFICA_PLAUSIBILITA.md`](audit-2026-05-19/VERIFICA_PLAUSIBILITA.md) §Test 3): CRIT-3 perché [`modulo_vendite.md`](modulo_vendite.md) §9 copre già il flusso operativo, CRIT-4 perché tasks/HACCP sono documentati in [`modulo_cucina.md`](modulo_cucina.md) ed è solo uno split di file da fare.

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| **DH.1** | NOMEN-1: rinomina [`modulo_selezioni.md`](modulo_selezioni.md) → [`modulo_vendite.md`](modulo_vendite.md) + stub [`modulo_selezioni_giorno.md`](modulo_selezioni_giorno.md) per i 5 router `scelta_*` | S | ✅ FATTO 2026-05-19 | Commit `[mixed]` docs hardening |
| **DH.2** | CRIT-1: stub [`modulo_fatture_in_cloud.md`](modulo_fatture_in_cloud.md) con 17 endpoint reali | XS | ✅ FATTO 2026-05-19 | Commit `[mixed]` docs hardening. Stub strutturato, da estendere endpoint-by-endpoint |
| **DH.3** | Disciplina docs in [`CLAUDE.md`](../CLAUDE.md) (raccomandazione 4 executive summary) | XS | ✅ FATTO 2026-05-19 | Commit `[mixed]` docs hardening |
| DH.4 | CRIT-3 (declassato a MED): estensione [`modulo_vendite.md`](modulo_vendite.md) §9 con mapping endpoint:linea per i 11 endpoint chiusure turno | S | DA FARE — bassa | Sessione docs dedicata |
| DH.5 | CRIT-4 (declassato a MED): split [`modulo_cucina.md`](modulo_cucina.md) → [`modulo_cucina.md`](modulo_cucina.md) (lista_spesa) + `modulo_task_manager.md` (checklist + tasks + HACCP) | S | DA FARE — media | Sessione docs dedicata, ~1-2h. Non creare da zero: lo split valorizza ciò che già c'è |
| DH.6 | Tabella Capability standardizzata in cima a ogni `modulo_*.md` (~15 file) | L | DA FARE — bassa | Sessione docs L, distribuibile. Riferimento granulare: [`docs/audit-2026-05-19/01_AUDIT_PER_MODULO.md`](audit-2026-05-19/01_AUDIT_PER_MODULO.md) (416 capability già mappate file:linea) |
| DH.7 | Estensione `push.sh` (guardiano L1) con warning non-bloccante se diff tocca un router ma non `modulo_*.md` corrispondente | XS | DA FARE — bassa | Sessione tecnica L1 |
| DH.8 | Verifica spot dei 3 claim del manuale utente: PIN anti-bruteforce 60s (`auth_service.py`), durata JWT (`app/core/security.py`), comportamento `moduli_attivi.json` (hot reload vs restart) | XS | DA FARE — alta | Prima di dare il manuale ([`docs/audit-2026-05-19/04_MANUALE_UTENTE.md`](audit-2026-05-19/04_MANUALE_UTENTE.md)) allo staff |
| DH.9 | Refactor strutturale `docs/{moduli, specs, adr}/` ([`docs/audit-2026-05-19/03_DOCS_REFACTORING_PLAN.md`](audit-2026-05-19/03_DOCS_REFACTORING_PLAN.md)) | L | DA VALUTARE | Investimento ~2 giorni distribuiti. Non urgente, ma più si rinvia più costa |
| DH.10 | Coprire i 20 gap MED del gap report (FIC sync flow, allergeni, foodcost per ricetta, Mailchimp, ecc.) | M | DA FARE — bassa | Una sessione mirata o opportunistica quando si tocca il modulo |
| DH.11 | Coprire i 10 gap MIN del gap report (reset-database cantina, recovery import fatture, ecc.) | XS | DA VALUTARE | Opportunistico |

### Decisioni PO Marco 2026-05-19 (post-audit, riferimento)
1. **NOMEN-1** → DISAMBIGUIAMO (DH.1 fatto).
2. **V-H.I cleanup `*_legacy.jsx` vini** → "non prima del 15 giugno 2026" (vedi §V).
3. **Endpoint `/menu/`** → "nel cassetto, poi lo faremo" (vedi [`inventario_pulizia.md`](inventario_pulizia.md)).
4. **MORT-2 turni vecchio + v2** → "lo vediamo quando sistemiamo meglio il modulo Dipendenti" (vedi [`controllo_design.md`](controllo_design.md)).
5. **Mattone email M.D** → "non prioritario" (vedi §M aggiornato).

---

## T — TECNICI / PLATFORM

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| T.1 | Health check endpoint /health + UptimeRobot | S | ALTA | Monitor esterno |
| T.2 | K-tris: 3 path PDF cedolini → tenant_dir() (residuo K-bis) | M | ALTA | Da R6.5 |
| T.2b | ✅ **Frontend statico (Vite dev → build) in produzione** — FATTO il 2026-12-02 (build statica servita da nginx in `/var/www/trgb-app`) e CHIUSO il 2026-12-08 (Vite spento e disattivato sul VPS: `systemctl disable --now trgb-frontend`). Vedi `piano_frontend_statico.md`. | M | **FATTO** | Vedi [`analisi_hardening_vps.md §3.A`](analisi_hardening_vps.md) + memoria `project_frontend_statico_pianificato`. Sourcemap chiusi, perf migliore, no SPF Vite crash. Pianificato primo mercoledì libero, ~3-4h con fallback Vite per 24h. Pre-requisito Capacitor (Scenario B App Store). **2026-12-02: primo della fila (Marco) — piano in [`piano_frontend_statico.md`](piano_frontend_statico.md).** |
| T.3 | Banner "nuova versione disponibile" FE (polling BUILD_VERSION) | S | MEDIA | |
| T.4 | WAL mode coverage 6 DB rimanenti (batch cleanup) | S | MEDIA | |
| T.5 | Migrazioni unificate ai 9 DB non-foodcost | M | MEDIA | |
| T.6 | Endpoint /system/maintenance + banner FE | M | MEDIA | |
| T.7 | Restore test settimanale automatico (sicurezza_backup TODO) | M | ✅ FATTO 2026-11-24 (da pushare) | `scripts/restore_test.py`, lanciato da `backup_db.sh` 2.4 dopo il daily delle 03:00; check 7 del watchdog, riquadro nella card Backup. [sicurezza_backup.md](sicurezza_backup.md) §2.6, [ripristino_backup.md](ripristino_backup.md) |
| T.8 | Pulizia backup forensi vini_magazzino (S52-1 chiuso) | XS | BASSA | |
| T.9 | Cleanup file morti (run_server.py, update_vps.sh orfano) | XS | BASSA | |
| T.10 | Aruba snapshot manuale settimanale | XS | BASSA | "Da ricordare" — Marco gestisce manuale dal pannello |
| T.11 | Status page pubblica status.tregobbi.it | M | BASSA | |
| T.12 | API documentation Swagger UI | S | BASSA | |
| T.13 | **Sezioni aperte e bozze** — passare da un modulo all'altro lasciando un lavoro a metà («Aperte ora» nel menu su telefono, schede sotto la testata su tablet; bozze automatiche da Prenotazioni, poi Comanda e Cucina) | L | 📝 SPEC 2026-12-08, nessun codice | [`spec_sezioni_aperte.md`](spec_sezioni_aperte.md). Chiesto da Marco l'8/12; 8 punti aperti suoi (P1–P8). `[core]` platform |

---

## S — VENDITA PRODOTTO / COMMERCIALE

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| S.1 | Demo trgb.it online (seconda istanza prodotto) | M | BASSA | "Lista, non urgente" — Marco |
| S.2 | Test runbook installazione_nuovo_server (su trgb.it) | S | BASSA | |
| S.3 | Pricing + landing trgb.it | M | BASSA | |
| S.4 | Pitch deck + materiali sales | M | BASSA | |
| S.5 | Onboarding cliente standard (workflow guidato) | M | BASSA | |

---

## U — UX / BRAND

| ID | Cosa | Effort | Stato | Note |
|----|------|--------|-------|------|
| U.1 | Pattern testa+tab — 2 schede pendenti (controllo_design §1) | S+S | MEDIA | |
| U.2 | Tool config stampe M.B (era 8.14) | M | MEDIA | UI per personalizzare PDF |
| U.3 | Home widget per ruolo (controllo_design §4) | M | MEDIA | |
| U.4 | Search globale Cmd+K (era 8.12) | M | MEDIA | |
| U.5 | Dropdown Header M2 — deep search globale (era 8.12) | M | MEDIA | Endpoint `/search/global` |
| U.6 | Dropdown Header M3 — preview panel 2 colonne | M | BASSA | Futuro |
| U.7 | Dark mode (controllo_design §2) | L | BASSA | Futuro |
| U.8 | Pattern gobbette in empty state (era 8.1) | S | BASSA | Watermark decorativo |
| U.9 | About/version panel con logo (era 8.3) | S | BASSA | |
| U.10 | Shortcut tastiera + Command Palette (era 8.8) | M | BASSA | |
| U.11 | Onboarding guidato nuovo utente (era 8.9) | S | BASSA | Wizard primo login |
| U.12 | Tema stagionale / branding eventi (era 8.11) | S | BASSA | Cosmetico |

---

## 📈 Priorità complessiva — Top picks

**5 ALTA che muovono il sistema (senza prerequisiti):**
1. **R.1 + V.2** — Alert food cost + sottoscorta (M.A+M.F mattoni pronti)
2. **PR.4** — Dashboard "stasera" (sostituisce check TheFork)
3. **K.1 + K.2** — Coperti/scontrino medio + alert chiusura non inserita
4. **CL.5** — Preventivi Fase D (versioning + collegamento prenotazione)
5. **B.3** — Dashboard banca Recharts

**Bottleneck — costruire prima per sbloccare gruppi:**
- **M.D Email** sblocca: PR.2 conferme prenotazioni, CL.3 compleanni, CL.4 preventivi invio
- **M.H Import** sblocca: PR.5 distacco TheFork, V.12 import vini, CL.12 import TF, B.7 carta credito

**In pausa (decisione Marco):**
- A.5+A.6 — Proforme intero
- (S.1-S.5) — Vendita prodotto, "lista bassa"

---

## Storico (riferimenti)

- **0.1.1** Fix git VPS hook + /system/info commit — ✅ FATTO 2026-05-07 (commit `534c88a5`)
- **0.1.2** K-bis 4 cartelle uploads — ✅ FATTO 2026-05-04 (`ce9629c`)
- **0.1.5** Splash iOS PWA — ✅ FATTO 2026-05-07 (14 link tag device-specific)
- **1.1** PWA Fase 0 (sw + manifest + splash) — ✅ FATTO 2026-05-07
- **1.2** Test PWA iPad reale — ✅ FATTO 2026-05-07
- **1.12** push.sh debounce — ✅ FATTO 2026-04-25
- **1.14.a** push.sh probe + accessi nginx — ✅ FATTO 2026-04-25
- **1.15** Pulire import morti — ✅ FATTO
- **1.16+17** Modulo guardiano L2+L3 — ✅ FATTO 2026-04-25
- **1.20** PIN admin random — ✅ FATTO 2026-04-25
- **3.10+3.11** Flusso contanti + Flusso spese — ✅ FATTO 2026-04-22
- **CL.1** Mailchimp sync MVP — ✅ FATTO

Per cronologia completa refactor R1-R8 vedi [`docs/refactor_monorepo.md`](refactor_monorepo.md) §6.
Per incidenti chiusi vedi [`docs/problemi.md`](problemi.md) sezione "Risolti".
