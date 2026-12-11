# TRGB Docs — Indice

> **Tipo:** ⚙ schema · **Stato:** attuale · **Ultima verifica:** 2026-07-24
> **Vedi anche:** [convenzioni_wiki.md](convenzioni_wiki.md) (le regole di questo wiki)

Home del wiki di progetto. Ogni pagina di `docs/` è elencata qui, per argomento, con una riga di descrizione. Legenda tipi: 📓 log append-only · 📄 pagina wiki (stato attuale) · ⚙ schema/regole. Pagina nuova → riga nuova qui, stesso commit ([regola 1](convenzioni_wiki.md)).

---

## 🚀 Partenza sessione (leggere SEMPRE, in quest'ordine)

- ⚙ [`../CLAUDE.md`](../CLAUDE.md) — istruzioni Marco → Claude: divieti git, palette, mattoni, discipline `[core]`/`[locale]`, regole capability.
- 📓 [sessione.md](sessione.md) — diario sessioni; header "Ultimo aggiornamento" con stato push/pending. Storico vecchio in [archive/sessione_archivio_39.md](archive/sessione_archivio_39.md).
- 📄 [roadmap.md](roadmap.md) — punti aperti per sezione, ID stabili (es. `2.1`, `V.22`); stati DA FARE / FATTO / BLOCCATO / FUTURO / IN OSSERVAZIONE.
- 📓 [problemi.md](problemi.md) — bug segnalati da Marco: aperti in alto, risolti in fondo con data e commit.

## 📓 Log (append-only)

- 📓 [changelog.md](changelog.md) — storico rilasci, formato Keep a Changelog, recenti in alto. Vivi gli ultimi ~3 mesi; il resto in [archive/changelog_archivio_2026-08.md](archive/changelog_archivio_2026-08.md), [archive/changelog_archivio_2026-06.md](archive/changelog_archivio_2026-06.md) e [archive/changelog_archivio_2026-04.md](archive/changelog_archivio_2026-04.md).
- 📓 [sessione.md](sessione.md) e [problemi.md](problemi.md) — vedi sopra. Sessioni vecchie in [archive/sessione_archivio_2026-08.md](archive/sessione_archivio_2026-08.md), [archive/sessione_archivio_2026-06.md](archive/sessione_archivio_2026-06.md), [archive/sessione_archivio_59.md](archive/sessione_archivio_59.md) e [archive/sessione_archivio_39.md](archive/sessione_archivio_39.md).
- Il lint del wiki (`scripts/docs_lint.py`, warning-only in push.sh) tiene puliti link e index — v. [convenzioni_wiki.md](convenzioni_wiki.md) §Lint.

## 🏛 Architettura & convenzioni tecniche

- 📄 [stack_tecnico.md](stack_tecnico.md) — architettura tecnica completa (backend, frontend, deploy).
- 📄 [architettura_locale.md](architettura_locale.md) — architettura locale post-R6.5, path canonico `locali/<id>/data/`.
- 📄 [architettura_mattoni.md](architettura_mattoni.md) — mattoni condivisi M.A–M.I: cosa esiste, dipendenze, ordine sviluppo a Wave.
- 📄 [architettura_pattern.md](architettura_pattern.md) — pattern ricorrenti: WAL, trailing slash, §9-bis visione d'insieme, ecc.
- 📄 [refactor_monorepo.md](refactor_monorepo.md) — piano refactor R1–R8 (doc canonico; stato sessioni in §6).
- 📄 [database.md](database.md) — schema di tutti i DB SQLite.
- 📄 [stato_pagamento_unificato.md](stato_pagamento_unificato.md) — semantica stati pagamento fatture, 3 dimensioni D1/D2/D3 (§15 canonico).
- 📄 [mattone_calendar.md](mattone_calendar.md) — spec del mattone M.E Calendar.
- 📄 [connettore_mcp.md](connettore_mcp.md) — mattone M.K: TRGB come connettore MCP di claude.ai (`/mcp`, OAuth con utente e PIN, strumenti delle pratiche).
- 📄 [connettore_accessi_esterni.md](connettore_accessi_esterni.md) — accessi esterni al connettore (un servizio che non è Claude: nome, livello, aree, revoca) e registro di ogni chiamata.
- 📄 `../MIGRATIONS_TRGB.md` (root) — registro migrazioni `TRGB_SPECIFIC` (seed/dati tenant Tre Gobbi).

## ⚙ Regole trasversali (schema)

- ⚙ [convenzioni_wiki.md](convenzioni_wiki.md) — le 4 regole di questo wiki: home, un fatto una pagina, link relativi, header di stato.
- ⚙ [checklist_visione_insieme.md](checklist_visione_insieme.md) — checklist punti obbligatori per ogni modifica (usata dal guardiano, Step 4-bis).
- ⚙ [controllo_design.md](controllo_design.md) — regole UI/UX trasversali (modulo guardiano).
- 📄 [styleguide.md](styleguide.md) — design system: palette TRGB-02, tipografia, componenti brand.
- 📄 [inventario_pulizia.md](inventario_pulizia.md) — tech debt e cleanup batch (worktree orfano, file morti, WAL TODO).

## 🧩 Moduli (una pagina per modulo — mappa canonica in `CLAUDE.md` §capability)

- 📄 [modulo_vini.md](modulo_vini.md) — Cantina & Vini: magazzino, carta, carta bevande, vista sommelier. Widget dashboard: [modulo_vini_widget_dashboard.md](modulo_vini_widget_dashboard.md).
- 📄 [modulo_vini_ordini.md](modulo_vini_ordini.md) — Ordini ai fornitori vini: piano a fasi O1–O7, modello dati ordini, invio WhatsApp al rappresentante.
- 📄 [modulo_ricette_foodcost.md](modulo_ricette_foodcost.md) — Ricette & Food Cost: ingredienti, matching fatture, conversioni. Selezioni del giorno: [modulo_selezioni_giorno.md](modulo_selezioni_giorno.md).
- 📄 [modulo_acquisti.md](modulo_acquisti.md) — Acquisti: fornitori, categorie, dashboard. Import SDI: [modulo_fatture_xml.md](modulo_fatture_xml.md) · sync FIC: [modulo_fatture_in_cloud.md](modulo_fatture_in_cloud.md).
- 📄 [modulo_controllo_gestione.md](modulo_controllo_gestione.md) — Controllo Gestione: dashboard, scadenzario, uscite, spese fisse.
- 📄 [modulo_banca.md](modulo_banca.md) — Banca + Flussi di Cassa: estratti conto, riconciliazione, contanti, mance.
- 📄 [modulo_dipendenti.md](modulo_dipendenti.md) — Dipendenti: anagrafica. Turni v2: [modulo_dipendenti_turni.md](modulo_dipendenti_turni.md). Chiamate intermittenti: [modulo_intermittenti.md](modulo_intermittenti.md).
- 📄 [modulo_prenotazioni.md](modulo_prenotazioni.md) — Prenotazioni: planning, vista settimanale, mappa tavoli. Preventivi: [modulo_preventivi.md](modulo_preventivi.md).
- 📄 [modulo_clienti_crm.md](modulo_clienti_crm.md) — Clienti / CRM: anagrafica, tag, segmenti, sync Mailchimp, WhatsApp del locale in sola lettura (§17).
- 📄 [guida_whatsapp_meta.md](guida_whatsapp_meta.md) — guida passo-passo per collegare WhatsApp (coexistence Meta) a TRGB.
- 📄 [modulo_vendite.md](modulo_vendite.md) — Vendite / Cassa (ex "Selezioni", NOMEN-1): corrispettivi, chiusure turno, preconti.
- 📄 [modulo_menu_carta.md](modulo_menu_carta.md) — Menu Carta: edizioni, sezioni, QR pubblico, generatore MEP. Pranzo: [modulo_pranzo.md](modulo_pranzo.md).
- 📄 [modulo_cucina.md](modulo_cucina.md) — Cucina: checklist HACCP, task manager (split task_manager previsto, DH.5), MEP.
- 📄 [modulo_pratiche.md](modulo_pratiche.md) — Pratiche: scambi formali con enti, fornitori e creditori in attesa di esito (stati, termine, passi, allegati, avviso). Pratiche 1.0, dal 2026-10-08.
- 📄 [modulo_comande.md](modulo_comande.md) — Comanda: tavoli aperti e comande in sala da TRGB (uscite, invio ai reparti, via, storni), in prova finché non c'è la Cassa. Comande 1.0, dal 2026-11-24.
- 📄 [studio_ipratico_comanda.md](studio_ipratico_comanda.md) — Studio per la Comanda: come l'osteria usa iPratico (dai conti), cosa fanno i concorrenti (Passepartout, Lightspeed, Square, Toast, Cassa in Cloud), cosa copiare e le scelte aperte (come escono i piatti). Studio del 2026-11-24, in corso.
- 📄 [modulo_produzioni_lotto.md](modulo_produzioni_lotto.md) — Produzioni e codice lotto: registro delle produzioni, codice di 6 caratteri leggibile solo da TRGB (data, persona, numero), etichetta Brother 90×29, «Leggi un codice». cucinaProduzioni 1.0, dal 2026-11-26.
- 📄 [modulo_scorte_cucina.md](modulo_scorte_cucina.md) — Scorte & Frigoriferi cucina: **schema proposto, non implementato**. Mockup dei flussi in [`mockups/cucina_mobile_scorte_frigo.html`](mockups/cucina_mobile_scorte_frigo.html).
- 📄 [modulo_statistiche.md](modulo_statistiche.md) — Statistiche: import iPratico, KPI, top prodotti.
- 📄 [modulo_sito.md](modulo_sito.md) — Visite del sito: viste e clic dal sito pubblico senza cookie, Statistiche › Sito, snippet `snippet/sito_visite.js`. Sito 1.0, dal 2026-10-23.
- 📄 [modulo_selezioni.md](modulo_selezioni.md) — stub storico (rinominato in Vendite, NOMEN-1 2026-05-19).

**Spec puntuali:** 📄 [spec_home_per_ruolo.md](spec_home_per_ruolo.md) (home differenziata per ruolo) · 📄 [spec_riconciliazione.md](spec_riconciliazione.md) (riconciliazione bancaria) · 📄 [spec_utenze.md](spec_utenze.md) (utenze multi-layout) · 📄 [spec_notifiche_push.md](spec_notifiche_push.md) (notifiche push sui dispositivi: PWA adesso, app nativa come obiettivo — fase 1) · 📄 [spec_vini_multifornitore.md](spec_vini_multifornitore.md) (vini da più fornitori, costo = ultimo pagato) · 📄 [spec_linea_cucina.md](spec_linea_cucina.md) (linea cucina: dal menu alla checklist agli ordini — proposta) · 📄 [refactor_anagrafiche_vini.md](refactor_anagrafiche_vini.md) (refactor anagrafiche vini). · 📄 [pec_archivio_spec.md](pec_archivio_spec.md) (archivio PEC automatico via IMAP — proposta, da sviluppare) · 📄 [spec_app_attivazione_licenze.md](spec_app_attivazione_licenze.md) (app unica, attivazione col QR del locale, licenza a dispositivi — bozza, nessun codice) · 📄 [spec_console_centrale.md](spec_console_centrale.md) (console centrale TRGB: istanze, utenze, moduli, licenze e QR — disegno chiuso, nessun codice) · 📄 [spec_sezioni_aperte.md](spec_sezioni_aperte.md) (sezioni aperte e bozze: lasciare un lavoro a metà e ritrovarlo — bozza, nessun codice)

## 🚢 Deploy & infrastruttura

- 📄 [deploy.md](deploy.md) — procedura push, post-receive hook VPS, recovery SQLite, §6 anti-conflitto.
- 📄 [ripristino_mac.md](ripristino_mac.md) — rimettere in piedi un Mac nuovo: SSH verso il VPS, clone repo, Claude/Cowork (audit 2026-10-29).
- 📄 [GUIDA-RAPIDA.md](GUIDA-RAPIDA.md) — comandi operativi rapidi: ssh, backup, log, restart, setup nuovo PC.
- 📄 [installazione_nuovo_server.md](installazione_nuovo_server.md) — runbook setup server per nuovo cliente.
- 📄 [sicurezza_backup.md](sicurezza_backup.md) — architettura backup post-incidente S60-INC1.
- 📄 [ripristino_backup.md](ripristino_backup.md) — come si ripristina un DB, un file caricato o tutto il VPS dai backup.
- 📄 [analisi_hardening_vps.md](analisi_hardening_vps.md) — analisi hardening del VPS Aruba.
- 📄 [piano_frontend_statico.md](piano_frontend_statico.md) — frontend di produzione su build statica nginx (T.2b): piano, passaggio del 2026-12-02, Vite di riserva fino al 9/12.

## 🔍 Audit & analisi

- 📄 [audit_permessi_2026-09-01.md](audit_permessi_2026-09-01.md) — permessi di tutti i 56 router: 636 endpoint su 836 aperti a qualsiasi ruolo autenticato, buchi critici ordinati per danno, piano in 7 passi.
- 📄 [audit-2026-06-12/](audit-2026-06-12/00_EXECUTIVE_SUMMARY.md) — audit completo (sicurezza, dati, backend, frontend, infra, performance, prodotto) + piano azione + delta 2026-07-10.
- 📄 [audit-2026-05-19/](audit-2026-05-19/05_EXECUTIVE_SUMMARY.md) — audit capability per modulo, gap report (~40 capability non documentate), manuale utente.
- 📄 [analisi_app_apple.md](analisi_app_apple.md) — analisi per l'app mobile (Capacitor / App Store).
- 📄 [analisi_ipratico_cloud.md](analisi_ipratico_cloud.md) — API interna del back office iPratico: conti per tavolo con righe, collegamento ai clienti, idee per TRGB (2026-10-18).
- 📄 [redesign_clienti_prenotazioni.md](redesign_clienti_prenotazioni.md) — redesign grafico di Clienti e Prenotazioni: audit, organizzazione, bozzetti scelti, avanzamento (dal 2026-10-19).
- 📄 [revisione_home_2026-11-04.md](revisione_home_2026-11-04.md) — revisione dei widget della Home: analisi e decisioni di Marco (proposta B, card unica «Il turno», home 4.0–4.1; dal 2026-11-04).

## 📦 Materiali & varie

- 📄 [readme.md](readme.md) — panoramica progetto (onboarding umano: struttura cartelle, env, avvio locale).
- `mockups/` — mockup HTML pre-implementazione (cucina, scorte/frigo, turni, menu QR, riconciliazione, KPI bar).
- `operativo/` — output operativi cucina (checklist stampabili docx/pdf).
- [operativo/rete.md](operativo/rete.md) — la rete dell'osteria: indirizzi, stampanti, Wi-Fi, linea (leggere prima di toccare qualsiasi cosa). Dal second brain, 2026-10-16.
- [operativo/rete-questioni-aperte.md](operativo/rete-questioni-aperte.md) — cosa resta da capire e verificare sulla rete.
- `commerciale_brochure_v5.docx` — brochure commerciale prodotto.
- `query_cg_uscite_aggregatore.sql` — query di riferimento aggregatore CG uscite.

## 🗄 Archivio

- [archive/](archive/README.md) — materiale storico non più mantenuto: sessioni ≤39 e 40–59, changelog fino ad aprile 2026, piani v2.0, analisi 2026-03, prompt. Non linkare da pagine attive se non come riferimento storico.
