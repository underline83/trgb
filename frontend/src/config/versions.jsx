// Mappa versioni moduli TRGB Gestionale
// Aggiornare qui ad ogni rilascio significativo

const MODULE_VERSIONS = {
  vini: {
    // 4.22 (2026-12-05): Vendite › «🏆 Classifica» — per utente, nel periodo (oggi, settimana, mese, date),
    //   bottiglie vendute intere e bottiglie aperte al calice: due numeri separati, mai sommati; GET /vini/magazzino/vendite-per-utente
    //   (ViniVendite 2.7). Nessuna migrazione.
    // 4.21 (2026-11-24): tag NFC sugli scaffali della cantina, come i ripiani dei frigo in cucina —
    //   /vini/cantina-mobile?posto=…&fila=… apre solo quella fila, ?posto=… lo scaffale, ?matrice=1 la matrice
    //   (la scheda torna lì); modo «🏷️ Tag» (admin, sommelier, capo sala) con Copia link ed etichette Brother
    //   90×29 per fila o per scaffale (CantinaMobile 1.4, utils/etichetteTag 1.0 condiviso con CucinaMobile 1.15).
    // 4.20 (2026-11-23): anche formato e BIO escono dalla descrizione: carta, calici, pagina cliente e
    //   carta bevande scrivono «… 15,5% · BIO · Magnum 1,5 L» (nome del formato dalla tabella Formati, niente
    //   per la Bottiglia); iPratico, etichette (collo compreso) e inventari con BIO. Wizard: annata nuova di un
    //   vino già in cantina → formato e BIO proposti come l'ultima annata. Mig 243 pulisce i testi.
    // 4.19 (2026-11-23): il grado alcolico esce dalla descrizione e vive solo nel campo dell'annata
    //   (GRADO_ALCOLICO): carta, calici, pagina cliente, carta bevande, nomi iPratico, etichette con QR e
    //   inventari PDF lo aggiungono in fondo («14,5%»). Descrizione automatica senza grado (py + js);
    //   mig 242 toglie il grado scritto a mano da annate e madri (backup .pre-mig242).
    // 4.18 (2026-11-20): riordino — click sul chip «➡️ 2025 in cantina» (dashboard e Ordini) segna
    //   l'annata vecchia «Annata esaurita» e la toglie dalla lista (prima apriva solo la bottiglia nuova).
    // 4.17 (2026-11-13): iPratico Sync — «Genera Export» porta anche i menu template dei preventivi
    //   (SKU M0012 / M0012V «con vino», chip «Menu preventivi»; mig 231).
    // 4.16 (2026-11-08): Vendite — la ricerca vino mostra fino a 20 risultati (prima 8); vale anche per «Vendi o apri» in Home.
    // 4.15 (2026-11-07): etichetta collo bottiglia — descrizione fino a 3 righe (11 pt), senza vitigni
    //   tra parentesi né gradazione (solo in stampa, descrizioneCorta).
    // 4.14 (2026-11-07): nuova «Etichetta collo bottiglia» 29×47 senza QR (denominazione, descrizione, produttore, annata, #id; margini 2,5 sx / 4,5 dx: la Brother taglia a destra),
    //   predefinita; pagina rinominata «Etichette vini», bottone in scheda «🏷️ Etichetta». pdfEtichetta v1.5: senza QR.
    // 4.13 (2026-11-07): Etichette QR v1.2 — DK-22211 a 47 mm: QR al minimo leggibile (14 mm, correzione L),
    //   testi molto più grandi (nome 10 pt su 2 righe, annata 15 pt, #id a destra). pdfEtichetta v1.4: `ecc`, `destra`.
    // 4.12 (2026-11-07): «🏷️ Etichetta QR» nel piede della scheda vino (SchedaVino), quindi anche
    //   nella scheda aperta dentro Cantina; tolto il doppione dal wrapper SchedaVinoV2.
    //   Etichette QR v1.1: rotolo DK-22211 (29 mm continuo, 40 mm, layout compatto) predefinito; stampa in PDF della
    //   misura esatta (utils/pdfEtichetta) al posto di window.print, come le gift card.
    // 4.11 (2026-11-06): fix Vini › Vendite — «Registra» passava l'evento del click come modalità:
    //   pagina in errore, vendita al calice senza modale prezzo né apertura mescita.
    // 4.10 (2026-11-05): Home del sommelier (HomeSommelier) con «🍾 Vendi o apri»: la registrazione
    //   vendita di Vini › Vendite spostata in useRegistraVenditaVino + MatriceCelleVendita e usata
    //   in tutti e due i posti; GET /vini/multifornitore/fatture/conteggi/; calici con ricarica.
    // 4.9 (2026-11-04): VMF.4 Listini dei fornitori — pagina Vini › Listini: carichi il PDF, TRGB propone
    //   il vino per ogni riga, confermi e diventano prezzi di listino del fornitore (mig 228).
    // 4.8 (2026-11-03): Fatture vini — «Cerca un altro vino» cerca mentre scrivi, come in Vendite;
    //   devono comparire tutte le parole, include le annate a 0 bt, niente più limite a 15.
    // 4.7 (2026-11-03): Fatture vini — abbinando (o togliendo) una riga, le righe uguali
    //   dello stesso fornitore seguono subito (prima solo ricaricando la pagina).
    // 4.6 (2026-11-03): fatture vini — una riga «CT» senza numero di bottiglie si legge
    //   come 1 bottiglia se è più vicina al prezzo registrato (Le Cerrate Balan: 1,90 → 11,39).
    // 4.5 (2026-11-03): VMF.3 — pagina Vini › Fatture: le righe vino delle fatture
    //   elettroniche (dal 2026) diventano prezzi pagati; chi emette decide il fornitore
    //   (cantina = Diretto), entro ±2% dal carico vale la fattura, oltre «da verificare»;
    //   abbinamenti ricordati. I «pagato» sono NETTI (listino − sconto della scheda).
    // 4.4 (2026-11-02): Fornitori e «Da chi arriva» con lo stile della scheda (tabelle,
    //   pill, campi del form Movimenti, Btn); «Ultimo pagato» come origine nello storico prezzi.
    //   Wizard Nuovo Vino: iPratico acceso di default.
    // 4.3 (2026-11-02): VMF.1+VMF.2 multi-fornitore — scheda vino › Prezzi › Fornitori
    //   (più fornitori per vino, ⭐ preferito = quello degli ordini, prezzo pagato/listino
    //   per fornitore e storico); carico con «Da chi arriva» (ordine aperto che il carico
    //   chiude, oppure tendina fornitori + aggiungi). Costo = ultimo pagato (mig 225).
    // 4.2 (2026-10-30): il sommelier ha tutto il modulo Vini — Anagrafiche, Impostazioni
    //   e iPratico Sync. In Impostazioni le sezioni che chiamano endpoint admin
    //   (Import/Export, Markup, Locazioni, Manutenzione) si vedono solo da admin.
    // 4.1 (2026-10-20): tolta la pagina «Sommelier» (/vini/carta-staff, CartaStaff)
    //   — non usata. Tab, voce di menu e bottone in Carta rimossi; la route
    //   redirige alla Carta. Endpoint GET /vini/magazzino/carta-staff/ lasciato.
    // 4.0 (2026-10-10): iPratico — anche i vini hanno il codice nello SKU (0123),
    //   oltre che in testa al nome; si riconoscono prima dallo SKU (dopo 3.99).
    // 3.99 (2026-10-10): bevande su iPratico — codice B0123 nella colonna SKU,
    //   nome senza codice; riconosce anche i nomi «B0123 …» della 3.98 e li ripulisce.
    // 3.98 (2026-10-10): Carta Bevande su iPratico — voci con codice B0123,
    //   categorie per sezione/tipologia, stesso export dei vini (mig 186).
    // 3.97 (2026-10-10): calcolo prezzo bevande — IVA di default 10%
    //   (somministrazione), era 22% per errore.
    // 3.96 (2026-10-10): calcolo prezzo attivo anche su «Amari & Liquori» (mig 185);
    //   «🧮 Parametri prezzo» su tutte le sezioni, il calcolo si accende da UI.
    // 3.95 (2026-10-10): Carta Bevande — campo «Accisa €» nel calcolo prezzo,
    //   sommato al costo bottiglia (in fattura è su una riga a parte). Mig 184.
    // 3.94 (2026-10-10): Carta Bevande — calcolo prezzo a dose dal costo
    //   bottiglia (Distillati): riquadro nel form voce, colonna costo/incidenza,
    //   filtro «sopra obiettivo», parametri per sezione. Mig 183.
    // 3.93 (2026-10-06): Vendite — «📷 Scansiona QR» legge l'etichetta e
    //   seleziona il vino (components/QrScanner.jsx, jsQR vendorizzato).
    // 3.92 (2026-10-06): Etichette QR bottiglie (/vini/etichette) per Brother
    //   QL-820NWB — 29×62 e 62 continuo, QR verso la scheda mobile.
    // 3.91 (2026-09-27): Ordini fornitori — la riga «Da ordinare» ha le
    //   stesse informazioni del widget alert della dashboard: giacenza +
    //   copertura in evidenza, ritmo per esteso con «venduto/finito Xgg fa»,
    //   «comprato X mesi fa» su qualunque annata. Badge estratti in
    //   pages/vini/RiordinoBadges.jsx e usati da entrambe le pagine. Flag
    //   ⛔ Non ricomprare / 🗓️ Annata esaurita sulla riga (tolgono il vino
    //   anche dal carrello) e ↩︎ ripristina in «Messi da parte».
    // 3.90 (2026-09-20): Vendite — pulsante ↻ «rigenera tempo di apertura»
    //   nella card Calici disponibili. POST /vini/magazzino/{id}/
    //   bottiglia-aperta/rigenera riporta DATA_APERTURA ad adesso (il
    //   contatore «aperta da» riparte da zero) e traccia un MODIFICA
    //   [CALICI-RESET] nello storico. Riservato ad admin/superadmin
    //   (richiede_ruoli("admin") + isViniTimerAdminRole lato FE): sala e
    //   sommelier aprono/chiudono la bottiglia ma non riscrivono il dato su
    //   cui si basa l'alert «aperta da troppo». Solo in /vini/vendite
    //   (prop showResetTimer), non in Dashboard Sala.
    // 3.89 (2026-09-10): invariante Matrice — QTA_LOC3 ≡ celle in griglia.
    //   Nato dal #607 Toscana 50 e 50: 1 bt in matrice con zero celle
    //   (residuo della mig 134 del cutover di maggio, che saltava i vini in
    //   matrice), posti tutti a 0 e totale 1, impossibile da togliere.
    //   Backend: i movimenti su loc3 passano SOLO dalle celle (CARICO =
    //   celle libere, SCARICO/VENDITA = celle del vino, una per bottiglia;
    //   unica eccezione lo scarico di un residuo senza celle); delete di un
    //   movimento, PATCH, creazione vino e import Excel non scrivono più
    //   QTA_LOC3 a mano. Nuovi GET /{id}/coerenza-giacenza e POST
    //   /{id}/riallinea-giacenza (RETTIFICA nello storico) + checker M.F
    //   `vini_giacenze_incoerenti` (mig 176). Frontend: Movimenti in scheda
    //   con scelta celle, banner «Giacenza da sistemare» con Riallinea in
    //   Giacenze, ViniVendite guidata dalle celle vere (non dal testo).
    // 3.88 (2026-09-10): Cantina mobile, «Per scaffale» → Matrice: le
    //   etichette seguono la posizione (colonna, poi riga — la prima cella
    //   del vino) invece dell'ordine alfabetico, e ogni riga mostra le celle
    //   «(3,6) (3,7)». Senza celle leggibili in fondo. Solo frontend.
    // 3.87 (2026-09-01): la mescita torna reversibile. Aprire una bottiglia
    //   per i calici accendeva anche VENDITA_CALICE=1 (flag di ANAGRAFICA,
    //   permanente) in due flussi: ViniVendite → DecidiPrezzoCalice e
    //   SchedaVino.toggleBottigliaAperta. Chiudendo la mescita si spegneva
    //   solo BOTTIGLIA_APERTA → il vino perdeva il tag «in mescita» ma
    //   restava nella sezione Al calice della carta finche' aveva giacenza
    //   (21 bottiglie in questo stato al momento del fix). Il set era anche
    //   inutile: load_vini_calici include gia' `VENDITA_CALICE = 1 OR
    //   BOTTIGLIA_APERTA = 1`, quindi l'apertura entra in carta da sola.
    //   Ora tutti i flussi di mescita scrivono SOLO BOTTIGLIA_APERTA;
    //   VENDITA_CALICE resta la scelta esplicita «sempre al calice» e si
    //   cambia solo in anagrafica. DecidiPrezzoCalice: nuova prop opzionale
    //   `prezzoIniziale` (precompila il PREZZO_CALICE gia' deciso in
    //   un'apertura precedente, senza spostare le soglie di nota
    //   obbligatoria, che restano su PREZZO_CARTA/5). Testi di conferma
    //   allineati. Nessuna modifica backend, nessuna migrazione.
    // 3.86 (2026-08-21): Cantina mobile v1.2 — la scheda del vino smette di
    //   essere sola lettura. Barra azioni fissa in fondo (venduta −1 / carico /
    //   conta) con toast «Annulla» 8s (DELETE del movimento, stesso pattern di
    //   CartaStaff), righe di «Dove si trova» toccabili → sheet azioni sul
    //   singolo posto (vendita, scarico, carico, conta), timeline movimenti
    //   aperta e raggruppata per giorno con chi/origine/giacenza risultante e
    //   annulla sull'ultimo, toggle mescita in scheda. Scrittura riservata a
    //   admin/superadmin/sommelier (nuovo `isViniManagerRole` in authHelpers,
    //   specchio di is_vini_manager); la sala mantiene il toggle mescita.
    //   La conta corregge per DELTA sul posto (CARICO/SCARICO con nota
    //   [CONTA]), MAI con RETTIFICA: quella è assoluta e globale e non tocca
    //   le QTA per locazione → sfaserebbe totale e somma dei posti. Matrice
    //   (loc3) resta read-only da mobile: senza griglia celle si sfaserebbero
    //   QTA_LOC3 e matrice_celle. Tipografia e contrasto alzati per l'uso su
    //   iPhone in cantina. Nessuna modifica backend.
    // 3.85 (2026-08-21): Cantina mobile, modo «Per scaffale» — filtro per
    //   trovare la locazione da guardare: searchbar sul nome locazione (cerca
    //   anche dentro le etichette contenute) + chip categoria Scaffali/Frigo/
    //   Matrice/Altro + accordion (una locazione aperta per volta, apertura
    //   automatica se ne resta una sola). Prima srotolava tutta la cantina.
    // 3.84 (2026-08-08, RD.6): il widget «Riordini per fornitore» e' stato
    //   ASSORBITO dalla pagina /vini/ordini (chiude il buco B3 del piano O).
    //   Migrate di la': listino inline editabile con storico prezzi, duplica
    //   nuova annata (che mette la bottiglia nuova in bozza), ordinamenti
    //   (urgenza/ritmo/giacenza/listino/date), tracciamento A/X nella sezione
    //   "Messi da parte" (nuovo GET /vini/ordini/archivio/).
    //   Rimossi: 536 righe da DashboardVini.jsx (2233→1697) e la query
    //   riordini_per_fornitore da get_dashboard_stats (~940 righe di payload,
    //   dashboard 25→19 ms). `includi_giacenza_positiva` deprecato/ignorato.
    //   In dashboard il blocco "📦 Ordini" mostra i fornitori con lavoro.
    // 3.83 (2026-08-08, RD.2): contesto annate nel Monitor riordino. Marco:
    //   "se un vino ha un'annata nuova dovresti aiutarmi a capirlo per decidere".
    //   10 righe su 48 erano falsi allarmi: annata finita ma vendemmia dopo gia'
    //   in cantina. Ogni riga porta ora il chip "➡️ 2023 in cantina · 30 bt"
    //   (cliccabile) e "📥 comprato ~N mesi fa". Restano in lista per scelta di
    //   Marco: sparisce quando marca lui "Annata esaurita".
    //   vini_riordino_service.arricchisci_annate(), 1 query per tutte le righe.
    // 3.82 (2026-08-08, RD.1.1): il flag "Da ordinare" ora fa quello che dice.
    //   Marco: "ho flaggato, ma restano li". Il widget elenca SOLO i vini su cui
    //   non hai ancora deciso: 'D' e 'Ordinato' mettono il vino nella bozza del
    //   fornitore e lo tolgono dalla lista (prima 'D' era solo un colore e il
    //   vino restava). Chi decidi resta a schermo come riga verde "Sistemati
    //   adesso" fino al refresh, con chip "in bozza · fornitore · N bt"; se
    //   ri-clicchi il flag la riga viene tolta anche dal carrello.
    // 3.81 (2026-08-08, RD.1): il widget dashboard diventa il primo selettore
    //   del riordino. Chi entra non e' piu' "giacenza = 0" ma la COPERTURA in
    //   giorni (giacenza / consumo recente < N gg, default 21): 1 bt di un vino
    //   che gira e' un alert, 1 bt di un vino fermo no. Logica unica in
    //   app/services/vini_riordino_service.py, condivisa con /vini/ordini.
    //   Flag "Ordinato" mette il vino nella bozza del suo fornitore. Righe
    //   colorate per stato riordino su widget fornitori e pagina Ordini.
    //   Mig 165: sync chiavi vini_widget_settings (soglia + 4 chiavi O5 che
    //   erano nel service ma non in tabella, quindi non editabili da UI).
    // 3.80 (2026-08-03, V.9 fase 1): "Cantina da iPhone" — nuova pagina
    //   mobile-first /vini/cantina-mobile (CantinaMobile.jsx): finder
    //   «trova la bottiglia» (ricerca + filtro per categoria (scaffali/frigo/matrice) + vista per
    //   scaffale) e scheda mobile read-only. Solo consultazione, zero
    //   modifiche backend (riusa /vini/v2/bottiglie/).
    // 3.79 (2026-08-03): "Pubblica la carta sul sito" in Impostazioni > Carta
    //   (mattone M.J): la carta CLIENTE va da sola sull'FTP dell'hosting, con
    //   nome fisso. La versione staff resta interna e non e' pubblicabile.
    // 3.78 (2026-08-02): bottone "⛔ Annulla" sugli ordini in viaggio.
    //   Endpoint e modello c'erano dalla 3.75, mancava il modo di premerli:
    //   gli ordini si potevano solo ricevere, mai disdire.
    // 3.77 (2026-08-02): rinominare un distributore ora propaga anche alle
    //   bottiglie orfane (senza madre agganciata) e agli ordini ANCORA APERTI.
    //   Gli ordini chiusi tengono il nome storico: sono documenti.
    // 3.76 (2026-08-02): flag `attivo` sui distributori (mig 160). Interruttore
    //   in Anagrafiche > Distributori; i non attivi spariscono dalla pagina
    //   Ordini (ma restano se hanno un ordine aperto, altrimenti diventerebbe
    //   irraggiungibile). I loro vini restano in cantina e nello storico.
    // 3.75 (2026-08-02): Ordini ai fornitori (O3-O6). Migrazioni 158 (tabelle
    //   vini_ordini + vini_ordini_righe) e 159 (travaso dei pending residui).
    //   Nuova pagina /vini/ordini master-detail fornitore-centrica: da
    //   ordinare con qta suggerita e ritmo, carrello con totali, invio
    //   WhatsApp col template configurabile, ricezione anche parziale,
    //   storico ordini con lead time. La dashboard diventa un riepilogo che
    //   linka alla pagina. Doc: docs/modulo_vini_ordini.md.
    // 3.74 (2026-08-02): Anagrafiche > Distributori — modalita' contatti
    //   (O1): edit inline di rappresentante/telefono/email in tabella,
    //   Invio scende alla riga sotto, barra di completezza, filtro "solo
    //   senza telefono". Prerequisito dell'invio ordini via WhatsApp
    //   (v. docs/modulo_vini_ordini.md). Backend: il PATCH fornitore non
    //   fa piu' il cascade sync se tocca solo campi non denormalizzati.
    // 3.73 (2026-08-02): Carta Bevande — flag `analcolica` sulle voci (mig 157):
    //   badge "0.0" brand-blue accanto al nome + legenda, su HTML web, HTML
    //   preview e DOCX/PDF. Gemello del flag gluten_free (mig 106).
    // 3.72 (2026-07-20): CartaStaff v2.0 "banco di servizio" (V.22) — vista
    //   sommelier operativa: Preparazione + Servizio, vendita one-tap con
    //   undo, toggle mescita. Endpoint carta-staff: locazioni con `slot`.
    version: "4.22",
    label: "Cantina & Vini",
    status: "stabile",     // stabile | beta | alpha | dev
    color: "green",
  },
  ricette: {
    // 3.34 (2026-10-25): connettore MCP ricette/ingredienti (server 1.7); voci «qb» salvabili
    //   dalla modifica; allergeni ricalcolati anche nei piatti che usano la base e dopo
    //   modifica/unione di un ingrediente; n_voci nell'elenco ricette.
    // 3.35 (2026-10-25): food cost dei piatti del pranzo di lavoro senza prezzo sul valore
    //   di Impostazioni → Menu Pranzo (mig 212, foodcost_prezzo_service), etichetta «pranzo»
    //   in archivio, dashboard e scheda; FC pranzo in più nella scheda se il piatto ha un prezzo suo.
    // 3.36 (2026-10-25): voci «qb» nella modifica e nella creazione ricetta (VoceQuantita.jsx),
    //   righe senza quantità non spariscono più in silenzio, qb fuori dal costo anche senza prezzo.
    // 3.37 (2026-10-28): Cucina › «Piatti che vanno» — porzioni per tipo dai conti di cassa,
    //   confronto col periodo prima, in crescita/in calo/non usciti più, andamento giorno per giorno
    //   (GET /cucina/vendite/piatti/, servizio vendite_conti_service). Admin, chef, sous chef.
    // 3.38 (2026-11-15): costo di riga unico (servizio costo_ricette) per totale, scheda, ricette
    //   per ingrediente, storico FC e costi menu pranzo; unità non convertibile = riga senza costo
    //   (prima 1 ml = 1 kg: risotto Kissabel a 241 €); motivo sulla riga e totale «parziale».
    version: "3.38",
    label: "Ricette & Food Cost",
    status: "beta",
    color: "blue",
  },
  cucinaDashboard: {
    version: "1.0",
    label: "Dashboard Cucina chef",
    status: "alpha",
    color: "orange",
  },
  listaSpesa: {
    // 1.1 (2026-11-08): 🖨️ Stampa (solo da fare, per fornitore, urgenti in cima).
    version: "1.1",
    label: "Lista Spesa Cucina",
    status: "alpha",
    color: "orange",
  },
  cucinaProduzioni: {
    // 1.1 (2026-11-26): fix — l'elenco prende le produzioni prodotte O registrate negli ultimi 7 giorni: una
    //   produzione salvata oggi con la data di settimane fa non compariva (la prima di Marco, N27CKT del 1/11).
    // 1.0 (2026-11-26): pagina «Produzioni e lotti» (/cucina/produzioni, mig 248) — registra una produzione
    //   (cosa, chi, data, scadenza, etichette), TRGB assegna il numero del giorno e un codice lotto di 6 caratteri
    //   che solo TRGB sa rileggere; etichetta Brother 90×29 in due varianti; «Leggi un codice».
    //   Doc: docs/modulo_produzioni_lotto.md
    version: "1.1",
    label: "Produzioni e lotti",
    status: "alpha",
    color: "orange",
  },
  cucinaScorte: {
    // 1.26 (2026-11-24): il «Registro» dentro al frigo mostra TUTTI i movimenti del posto (carichi, scarichi,
    //   correzioni, controlli di linea, spostamenti con da/verso, scarti, finiti) per giorno, con chi e quando;
    //   prima solo i «finiti» del regime conta. GET /cucina/scorte/movimenti/ ora dà anche l'altro capo
    //   di uno spostamento. Nessuna migrazione.
    // 1.25 (2026-11-24): fix — il «contenuto del pezzo» (contenuto_um) si salva anche da POST/PATCH articoli:
    //   la valida() generica lo metteva in maiuscolo («ml» → «ML») e lo rifiutava sempre; ora passa da
    //   controllo_menu.normalizza_um_contenuto (controllo_menu 1.5). Test: tests/test_contenuto_um.py.
    // 1.24 (2026-11-23): tag NFC sulle porte di frigo e congelatori — /cucina/mobile/frigo/{posto}?r={ripiano}
    //   apre solo quel ripiano (correggi, ＋ Aggiungi, scheda, «Vedi tutto il frigo»; ripiano tolto → avviso e frigo
    //   intero); nel frigo il modo «🏷️ Tag» (admin, chef, sous chef) con «Copia link» per NFC Tools ed etichette
    //   Brother 90×29 (variante A: QR, nome, cerchio tratteggiato da 25 mm col posto del tag — pdfEtichetta 1.7
//   `bersaglio`). Solo frontend (CucinaMobile 1.14).
    // 1.23 (2026-11-16): Controllo menu — un piatto che è già un articolo pronto (purè, lasagnetta)
    //   conta solo quello: niente più patate, burro, panna e sale della ricetta che lo produce.
    // 1.22 (2026-11-13): Controllo menu come libro mastro — dalla riga dell'elemento si correggono
    //   grammatura (PUT …/controllo-menu/grammatura, servizio ricette_righe), nome, unità, minimi,
    //   riordino e dotazione di linea dell'articolo; «+ Crea in Scorte» per gli elementi senza articolo;
    //   link a ricetta, prezzi dell'ingrediente e articolo.
    // 1.21 (2026-11-13): Controllo menu solo admin e tutto correggibile — giacenze ripiano per ripiano
    //   (POST /cucina/scorte/controllo-menu/conta: RETTIFICA per ripiano, lotti, ripiano di casa,
    //   pallino, esiti di linea), anche su un ripiano nuovo.
    // 1.20 (2026-11-13): Controllo menu — spunta «dal gelo diretto» sull'elemento (mig 234): per ciò
    //   che va dal congelatore alla pentola (casoncelli) il gelo conta già nel numero «subito».
    //   Le porzioni per pezzo si salvano sull'articolo come contenuto del pezzo
    //   (cucina_articoli.contenuto_qta/um): scritte su un piatto valgono per tutti i piatti.
    // 1.19 (2026-11-13): «✅ Controllo menu» (mig 233) — per ogni piatto in carta le porzioni che si
    //   fanno con le scorte: «subito» (frigo e dispensa) e «con il gelo», collo di bottiglia, dati
    //   mancanti, semaforo di linea di oggi; «porzioni per pezzo» per piatto e «non limita»
    //   (GET /cucina/scorte/controllo-menu, PUT …/elemento, servizio controllo_menu). Admin, chef, sous chef.
    // 1.18 (2026-11-08): «🔗 Collega i prodotti» in Scorte (admin/chef) — abbinamento guidato
    //   (GET /collega/proposte, POST /collega/conferma, soglie collega_soglia_sicuri/min in config);
    //   Collega: ingredienti prima, ricerca per parole; CollegaSheet condiviso; non-food = natura NON_FOOD.
    // 1.17 (2026-11-08): scheda articolo — riga «È: …» (ricetta o ingrediente collegato, con link)
    //   e «Collega» (GET /cucina/scorte/collega/cerca, via ricette_lookup), 🗑 Elimina prodotto
    //   (admin/chef, disattiva); Spesa iPhone: 🗑 Non serve su ogni riga.
    // 1.16 (2026-11-08): 🖨️ Stampa del frigo (ripiano per ripiano, «In TRGB» + «Contato»
    //   a penna) e della lista spesa (utils/stampaLista.js); via la chip «movimenti».
    // 1.15 (2026-11-08): tutto a movimenti (mig 229) — il tap sul pallino scrive il numero
    //   (rosso 0, giallo al minimo, verde conferma; «Quanti?» quando non basta), flag
    //   «da riordinare» (no = niente spesa), via la scelta del regime.
    // 1.14 (2026-11-08): ↔️ Sposta per tutti i regimi (POST /cucina/scorte/sposta/):
    //   semaforo e conta cambiano posto con una riga di traccia (cambio_posto),
    //   a movimenti resta il trasferimento di una quantità; la casa segue.
    // 1.13 (2026-10-29): scorta di dispensa nella linea (mig 220, voce SCORTA_DISPENSA,
    //   «Minimo dispensa» nella scheda Linea); il «+» fra parentesi non spezza la voce
    //   («6 porzionati (+ 1 intero in cella)» resta una riga, numero 6).
    // 1.12 (2026-10-23): linea L3 (services/linea_esiti.py) — rosso o scorta sotto
    //   il minimo: preparazione → task «Produrre» (rosso = ALTA + avviso a chef e
    //   sous chef), componente → Lista spesa «da confermare» (conferma admin/chef/
    //   sous chef); giallo scaduto → «Rifornire la linea». Chiusura da sola.
    // 1.11 (2026-10-23): dotazione di linea come numero (mig 208, campo «dotazione n°»
    //   nella scheda Linea); giallo/rosso in Oggi chiedono quante ce ne sono →
    //   «ne hai 2, mancano 4»; il verde conferma la dotazione piena.
    // 1.10 (2026-10-22): linea cucina L2 (mig 207) — checklist di linea scritte
    //   dal menu in carta (services/linea_checklist.py); in Oggi semaforo
    //   verde/giallo/rosso e scorta frigo/gelo proposta e confermata: la
    //   conferma scrive una rettifica per ripiano (endpoint /linea/scorte/…).
    //   Riga di linea «in Generale» nella scheda Linea della ricetta.
    // 1.9 (2026-10-20): linea cucina fase L1 (mig 202, spec_linea_cucina.md) —
    //   articolo con ricetta collegata, minimo frigo/gelo, qta riordino;
    //   dotazione in linea per partita (cucina_linea_elementi) e voci extra;
    //   scheda «Linea» nella ricetta (RicetteDettaglio › LineaTab).
    // 1.8 (2026-10-03): la sotto-app diventa «Gestione Frigoriferi e scorte»
    //   (barra: Frigo, Scorte); Oggi e Spesa pagine a sé dalla Home cucina.
    // 1.7 (2026-10-02): scheda articolo su una pagina a scorrimento — quantità,
    //   gesti, dove si trova, lotti, DETTAGLI modificabili in linea (sparisce
    //   ✏️ Modifica; «Salva modifiche» compare solo se cambia qualcosa), movimenti.
    // 1.6 (2026-10-02): gate temperature — chi apre per primo la Cucina iPhone
    //   inserisce le temperature di oggi (voci TEMPERATURA agganciate ai frigo
    //   via checklist_item.ubicazione_id, scritte nel registro HACCP del Task
    //   Manager); «Ignora per oggi» solo admin/superadmin/chef, tracciato come
    //   SALTATA. Congelatori col «−» già messo. Tasks: ubicazione_id negli item.
    // 1.5 (2026-10-02): sugli articoli a MOVIMENTI il pallino segue la quantità
    //   (0 → rosso + spesa se il totale è zero, ≤ scorta minima → giallo, sopra
    //   → verde), riallineato dopo ogni movimento/spostamento/annulla/conta/
    //   modifica. Tocco sul pallino = «Quanti ce ne sono?»; PATCH semaforo
    //   rifiutato (409) su questi articoli. Scorta minima da ✏️ Modifica.
    // 1.4 (2026-10-01): congelatori. ↔ Sposta fra ripiani e fra frigo (due
    //   movimenti TRASFERIMENTO legati, undo insieme, i lotti viaggiano con la
    //   roba); il Carico chiede «congelato il / scade il» e crea un lotto
    //   (scadenza proposta da config scadenza_congelato_gg = 180); scarichi e
    //   rettifiche in meno consumano i lotti FIFO; ＋ Aggiungi su ogni ripiano
    //   del giro (cerca prima fra gli esistenti); scadenza più vicina nel giro.
    //   Famiglia freschezza CONGELATO (60 gg). Alert scadenze: soglia da config.
    // 1.3 (2026-09-28): si corregge dal telefono. Scheda articolo → ✏️ Modifica
    //   (nome, unità, confezione, regime, natura) e tap su una riga di «Dove si
    //   trova» → «quanti ce ne sono?» = RETTIFICA tracciata con qta_precedente.
    //   PATCH articolo aperto a tutta la brigata (decisione Marco); disattivare
    //   resta admin/chef. Dalla scheda aperta da un frigo si torna al frigo.
    // 1.2 (2026-09-08): pannello di SETUP in Impostazioni Cucina → Frigoriferi.
    //   Finalmente si possono creare i posti, i loro ripiani (codice locale +
    //   destinazione d'uso) e popolare la dotazione incollando una lista, con
    //   anteprima obbligatoria ESISTE/NUOVO/SIMILE. Prima l'unico modo era lo
    //   script di seed sul VPS.
    //   Fix layout: la pagina mobile scorre nel documento invece di essere un
    //   overlay fixed che finiva sotto l'Header globale; i tab stanno anche in
    //   alto in flusso (sotto i 768px resta la barra in fondo, per il pollice).
    // 1.1 (2026-09-07): «Cucina da iPhone» — la sotto-app mobile a 4 tab
    //   (Oggi / Scorte / Frigo / Spesa) su /cucina/mobile. Oggi e Spesa girano
    //   su /tasks e /lista-spesa che esistevano già; Scorte e Frigo sulla 171.
    //   Il gesto principale è il giro del frigo: pallino ciclico verde→giallo→
    //   rosso, undo 8s, e sul rosso nasce la riga di spesa.
    // 1.0 (2026-09-07): infrastruttura a ripiani (mig 171). 11 tabelle
    //   cucina_*, 40 endpoint, nessuna UI.
    //   Doc: docs/modulo_scorte_cucina.md
    //   Mockup: docs/mockups/cucina_mobile_scorte_frigo.html
    version: "1.26",
    label: "Scorte & Frigoriferi",
    status: "alpha",
    color: "orange",
  },
  pranzo: {
    // 1.12 (2026-11-15): costi medi del menu dal conto unico delle ricette (costo_ricette):
    //   quantità convertite e prezzo corrente come in scheda (prima 70 g su ingrediente a kg = 70 kg).
    // 1.11 (2026-11-08): tolto «Pubblica il menu sul sito» (FTP, mai configurato):
    //   il sito legge il menu da GET /pranzo/public/settimana/ (1.9).
    // 1.10 (2026-10-25): «Valore vendita piatto (food cost)» nelle impostazioni Menu Pranzo
    //   (mig 212, default 10 €).
    // 1.9 (2026-10-24): GET /pranzo/public/settimana/ pubblico (CORS *) per la
    //   sezione Pranzo del sito tregobbi.it/menu/ (QR): menu della settimana,
    //   prezzi Menù Business e note di servizio, letti dal browser del cliente.
    // 1.8 (2026-08-03): "Pubblica il menu sul sito" nel compositore (mattone
    //   M.J): il PDF cliente della settimana finisce da solo sull'FTP
    //   dell'hosting, nome remoto fisso -> link su WordPress invariato.
    version: "1.12",
    label: "Menu Pranzo del Giorno",
    status: "beta",
    color: "blue",
  },
  menuCarta: {
    // 1.3 (2026-08-07): multilingua it/en/fr/es/de/uk [core]. Tabella
    //   `menu_translations` (mig 163), servizio `menu_i18n_service.py`,
    //   `?lang=` su /menu-carta/public/today (retrocompatibile), selettore
    //   lingua sulla pagina pubblica, tab Traduzioni nel backoffice.
    //   Incluso fix: la sezione 'dolci' non era in SEZIONI_ORDINE della
    //   pagina pubblica — 5 dolci invisibili al QR da 1.2 (2026-07-19).
    // 1.2 (2026-07-19): sezione 'dolci' [core] (router+FE+PDF+MEP) +
    //   edizione Estate 2026 in carta via mig 154 [locale:tregobbi].
    //   Nel push b8c96816 il bump era stato sovrascritto da una sessione
    //   parallela — riapplicato.
    version: "1.3",
    label: "Menu Carta",
    status: "beta",
    color: "blue",
  },
  corrispettivi: {
    // 4.16 (2026-11-30): conti iPratico — doppio turno sullo stesso tavolo: tanti conti quante
    //   prenotazioni possibili → abbinati in ordine di orario e dati per sicuri (prima restavano
    //   «da confermare»). abbinamento_conti_service._doppi_turni_in_ordine. Nessuna migrazione.
    // 4.15 (2026-11-19): Calendario chiusure — aperture straordinarie: clic su un giorno del giorno fisso
    //   lo apre (verde, giorni_aperti), lista con ×; Turni e Prenotazioni lo trattano come giorno normale.
    // 4.14 (2026-11-06): chiusure turno — lo storico (elenco, statistiche, giorni vecchi) solo ad
    //   admin, contabile e capo sala; sala e sommelier aprono e salvano solo gli ultimi N giorni
    //   (Impostazioni › 🔒 Chiusura turno, default 1). Mance da /mance/ senza incassi. Tabella
    //   shift_impostazioni al boot, nessuna migrazione numerata.
    // 4.13 (2026-11-03): conti iPratico — si salvano anche le varianti delle righe (in sala il
    //   «Piatto pranzo» dice quale piatto è con la variante) e le note; Cucina › Piatti che vanno
    //   e la scheda cliente le usano. GET /cassa/ipratico/grezzo/ per vedere le righe come arrivano.
    // 4.12 (2026-10-27): Chiusura turno — un preconto con importo ma senza tavolo non sparisce
    //   più in silenzio: si salva col tavolo «—» (FE + backend). Nessuna migrazione.
    // 4.11 (2026-10-19): Conti del servizio — «🚶 Walk-in, senza nome» sui conti collegati a un
    //   walk-in TheFork (chiude il «Dai un nome»); le prenotazioni mai segnate arrivate (RECORDED)
    //   si collegano a mano dal «Scegli» e diventano «andati» (LEFT). Nessuna migrazione.
    // 4.10 (2026-10-18): Impostazioni › 🧾 iPratico Cloud — scarico notturno e storico dei
    //   conti chiusi dalla cassa (tavolo, coperti, orari, righe), controllo per giorno.
    //   Chiusura turno › 🧾 Conti del servizio: abbinamento conti ↔ prenotazioni/clienti.
    //   DB cassa_conti.sqlite3, router /cassa/ipratico. Doc: docs/analisi_ipratico_cloud.md.
    // 4.9 (2026-09-03): OMAGGI nell'imponibile (mig 170). Campo `omaggi` in
    //   chiusura turno = voce "TOTALE GIORNO OMAGGI" della chiusura RT.
    //   Il corrispettivo fiscale diventa una derivata (preconto − annulli +
    //   omaggi) e il PDF commercialista scorpora su quella, con colonna
    //   "di cui omaggi". Prima scorporava sull'incassato: sul 28/08/2026
    //   dichiarava imponibile 2.252,73 invece dei 2.260,00 risultanti all'AdE
    //   (il <NonRiscossoOmaggio> è incluso nell'ammontare imponibile: la
    //   cessione gratuita è operazione imponibile, l'IVA la versa l'esercente).
    //   Omaggi e annulli si comportano in modo opposto: entrambi fuori dalla
    //   cassa, ma gli annulli si sottraggono dall'imponibile e gli omaggi si
    //   sommano. Quadratura di cassa invariata. Fix collaterale: il PDF ora
    //   sottrae gli annulli/resi, che ignorava (admin_finance.py li toglieva
    //   già, corrispettivi_export.py no). Vedi docs/modulo_vendite.md §9.5.1.
    // 4.8 (2026-07-17, V.1): fix semantica "giorno chiuso" in
    //   `_is_effectively_closed()`. Prima: giorno con corr=0 era "aperto
    //   con €0" se non in config giorni_chiusi/giorno_chiusura_settimanale.
    //   Ora: nessun dato → chiuso di fatto. Fixa YoY sgonfio: Q2 2025 va da
    //   78gg "aperti" a 62-64gg reali, media €/gg passa da €1.325 a €1.667,
    //   YoY €/gg da +51% gonfiato a +17% reale. Config resta per altri
    //   consumer (CalendarView shading). Nessuna migrazione DB.
    version: "4.16",
    label: "Gestione Vendite",
    status: "stabile",
    color: "green",
  },
  fatture: {
    // v3.2 (2026-10-02): note di credito (TD04) importate da FIC (A.1 fase 1) —
    //   visibili in Elenco/Dettaglio con badge NC, escluse da totali, filtri
    //   pagamento, scadenzario, dashboard, statistiche, matching e alert.
    // v3.3 (2026-10-16): spalmatura di default per categoria/sottocategoria
    //   (Impostazioni › Categorie, chip 📆) e badge «📆 N mesi» nel
    //   dettaglio fattura (mig 191).
    // v3.4 (2026-11-02): note di credito collegate alla fattura che stornano
    //   (A.1 fase 3, mig 223) — la cifra della NC conta come pagata; pannello
    //   «Note di credito» nel Riepilogo del dettaglio.
    // v3.5 (2026-11-26): FIC — GET /fic/da-registrare (fatture ferme in «Da registrare», sola lettura) + fix /fic/sync/count.
    // v3.6 (2026-11-26): la sync FIC importa anche le fatture ferme in «Da registrare» (dall'XML, senza aspettare la registrazione su FIC).
    // v3.7 (2026-12-11): sconto merce — le righe di merce a titolo di sconto (SC + N1, art. 15 c.1 n.2) non entrano più nel
    //   totale da pagare né nell'imponibile; il dettaglio fattura lo dice («🎁 Sconto merce») col totale del documento.
    //   Caso Salvano 2167: 975,44 in scadenzario, dovuti 826,43. Sync FIC (fase «sconto merce») e import XML. Mig 269 (sistema 6.34).
    version: "3.7",
    label: "Gestione Acquisti",
    status: "stabile",
    color: "green",
  },
  flussiCassa: {
    // v1.22 (2026-10-02): Riconciliazione mostrava solo i 500 movimenti più recenti (default limit backend) — ora tutti.
    // v1.23 (2026-10-23): uscite dirette (stipendi, affitti, rate) pagate in più bonifici — tranche in banca_uscite_link (mig 211).
    // v1.24 (2026-11-26): import CSV banca — le righe gemelle (stessa data, importo, inizio descrizione) non vengono più scartate come doppioni.
    // v1.25 (2026-11-26): «possibili duplicati» non propone più di eliminare bonifici/commissioni gemelli con riferimento diverso.
    version: "1.25",
    label: "Flussi di Cassa",
    status: "beta",
    color: "blue",
  },
  dipendenti: {
    // 2.52 (2026-12-12): Buste Paga — via dalla testata «Re-match dipendenti» e «Crea mancanti» (servono solo quando
    //   l'ELAB lascia fuori qualcuno): un'azione sola, «Abbina o crea i mancanti» (AbbinaMancantiElab.jsx 1.0), che
    //   compare nel riepilogo dell'import ELAB se ci sono non abbinati e in Impostazioni › Stato import paghe se
    //   restano righe orfane di mesi vecchi (stato-import-mensile risponde anche elab_non_abbinati). Nessuna migrazione.
    // 2.51 (2026-12-11): «Vedi come» una persona dimessa mostra quello che vede lei (solo le sue buste paga, stesso blocco
    //   del backend, con la striscia «Torna a me»); se la persona non entra più, «Vedi come» lo dice invece di aprire
    //   tutto. auth_service (_accesso_o_fuori), vedi_come.py, vediCome.js 1.1, App.jsx. Nessuna migrazione.
    //   Import cedolini PDF: l'abbinamento guarda anche i dipendenti NON attivi (prima gli attivi): l'ultimo cedolino
    //   di un dimesso non viene più proposto come «nuovo dipendente» (doppione in anagrafica); chip «non attivo» in anteprima.
    //   Buste Paga: i non attivi compaiono nel filtro e nella busta manuale (in fondo, «(non attivo)»).
    // 2.50 (2026-12-11): Dimessi — quando un dipendente viene disattivato prende la data «Dimesso il» (oggi, correggibile
    //   in Anagrafica) e il suo utente resta aperto SOLO per le sue buste paga, per i mesi di Impostazioni › Dimessi (6);
    //   tutto il resto è 403 dal backend, poi non entra più e la tile del login sparisce. Non retroattivo: chi era già
    //   disattivato senza data non entra. Admin e superadmin mai toccati. accesso_dimessi.py 1.0 (platform),
    //   auth_service (login, get_current_user, tile), MieBustePaga 1.2, Anagrafica 2.11. Mig 267 (sistema 6.32).
    // 2.49 (2026-12-04): Anagrafica — la scheda di chi ha un ruolo scritto fuori elenco (Uddin: «lavapiatti») non si
    //   poteva salvare («Seleziona un elemento nell'elenco»): il ruolo salvato resta fra le scelte; aggiunto
    //   «Cucina - Lavapiatti». Reparto «Lavapiatti» creato da Impostazioni (dato, non codice). Nessuna migrazione.
    // 2.48 (2026-12-04): Turni › «Ore del mese» — griglia dipendenti × giorni con le ore nette, correzione di ogni
    //   cella (orari, turno non fatto, turno in più, assenza, nota) in bozza; export PDF (A4 orizzontale) ed Excel
    //   (Riepilogo, Calendario, Dettaglio) per lo studio paghe. L'export rende il mese ufficiale e porta le correzioni
    //   sui turni veri; dopo, ogni correzione va subito sul turno. «Torna al programmato» cella per cella. Solo admin.
    //   turni_ore_mese_service/export/router 1.0, OreDelMese.jsx 1.0. Mig 264 (sistema 6.28).
    // 2.47 (2026-11-20): Turni — accanto a ogni giorno del foglio settimana i coperti previsti a pranzo e a cena
    //   (☀️ ~12 · 🌙 ~19, forbice e prenotati passando sopra; giorni passati = coperti fatti), totale settimana sotto il
    //   reparto. Solo chi scrive i turni. GET /turni/previsione-coperti, servizio platform previsione_coperti.py.
    // 2.46 (2026-11-19): Turni — i servizi chiusi da soli (solo pranzo / solo cena, Vendite › Chiusure)
    //   arrivano al foglio settimana, al telefono, alla vista mensile e al PDF: celle grigie, niente turni nuovi
    //   (bloccato anche dal backend), copia settimana e template li saltano. Prima vedeva solo i giorni interi.
    // 2.45 (2026-11-16): giorno di paga dei nuovi dipendenti = default di Impostazioni (15). Prima la
    //   creazione da Anagrafica non passava il campo e la colonna metteva il suo DEFAULT 27: stipendi
    //   di Nicoli e Spuri al 27/11, fuori distinta. Mig 235 sistema i dati (sistema 6.1).
    // 2.44 (2026-11-06): Anagrafica — campo Paese dell'indirizzo letto, mostrato e salvato; il PUT
    //   tiene il paese salvato se il client non manda il campo (bug del 16/10: si cancellava a ogni salvataggio).
    // 2.30 (2026-07-30): sotto-area Intermittenti — comunicazione preventiva
    //   UNI-Intermittenti generata dai turni, invio email, registro con prova,
    //   annullamento, checker M.F a 48h. Migrazione 156.
    // 2.31 (2026-08-03): multi-reparto — chi lavora in piu' reparti compare in
    //   ogni foglio, e ogni turno finisce nel foglio del reparto del suo tipo.
    // 2.32 (2026-09-01): permessi. 59 guardie di ruolo sui 4 router del modulo
    //   (prima: qualsiasi ruolo autenticato leggeva buste paga, IBAN e codici
    //   fiscali), sub= sulle route, tab filtrati, Foglio Settimana in sola
    //   lettura per chi non e' admin. Vedi modulo_dipendenti.md §9.
    // 2.33 (2026-09-18): Intermittenti -> tab "Riepilogo mese": giornate
    //   lavorate per dipendente incrociate col registro invii (lavorato vs
    //   comunicato), export CSV per il consulente. Solo lettura, nessuna
    //   migrazione. Vedi modulo_intermittenti.md C-D-210.
    // 2.34 (2026-10-09): un dipendente INATTIVO libera il colore anche quando
    //   lo si disattiva dalla scheda (salva), non solo col tasto Disattiva; la
    //   palette non conta piu' come "gia' usati" i colori degli inattivi.
    // 2.35 (2026-10-16): sezione Candidati — CV ricevuti, stati Nuovo → Da
    //   sentire → Colloquio → In prova → Assunto/Scartato, «Assumi → Anagrafica»
    //   (crea il dipendente e copia il CV negli allegati), CV di 12 mesi
    //   segnalato. Mig 188. Vedi modulo_dipendenti.md §5.9.
    // 2.36 (2026-10-16): import ELAB / F24 — parser F24 v1.1 (debito/credito per
    //   colonna, saldo finale dal riquadro EURO), PDF conservato, rate F24 paghe
    //   nello Scadenzario CG (una per pagina con saldo > 0). Mig 190.
    // 2.37 (2026-10-18): «📄 Le mie buste paga» (/mie-buste-paga) — il dipendente
    //   collegato vede e scarica solo le sue; il primo download la segna letta,
    //   chip «✓ letta / non letta» in Buste Paga admin. Mig 198.
    // 2.38 (2026-10-18): blocco PIN — entrando in Dipendenti (e Le mie buste paga)
    //   si ridigita il PIN dell'utente loggato; si richiude uscendo o dopo N minuti
    //   (Impostazioni › 🔒 Blocco PIN, default 5). Mig 199.
    // 2.39 (2026-10-19): tab «🗓️ I miei turni» e «📄 Le mie buste paga» nella nav
    //   della sezione per ogni ruolo (un dipendente vedeva solo «Turni»).
    // 2.40 (2026-10-20): per i ruoli non admin/contabile la sezione si chiama
    //   «Area personale» (Home, menu, nav, blocco PIN). Route invariate.
    // 2.41 (2026-10-20): «📅 Calendario» in I miei turni — abbonamento iPhone
    //   (webcal) / Google Calendar e file .ics; link personale rigenerabile. Mig 203.
    // 2.42 (2026-11-01): calendario .ics — i turni che finiscono alle 24:00 (Sala
    //   Cena) uscivano come eventi «tutto il giorno»; ora hanno l'orario giusto.
    // 2.43 (2026-11-05): calendario .ics — chi lavora in più reparti (Marco:
    //   cucina e sala) ha un abbonamento per reparto (?reparto=CUCINA/SALA), così
    //   sul telefono sono due calendari di due colori. Ferie/permessi nel principale.
    version: "2.52",
    label: "Dipendenti",
    status: "stabile",
    color: "green",
  },
  auth: {
    // 2.4 (2026-11-24): dopo il PIN si continua verso il link aperto da fuori (QR, NFC, rubrica, notifica),
    //   anche col pass scaduto (401 → /login); dopo «Esci» o sessione scaduta mentre si lavora → Home come prima
    //   (utils/dopoLogin.js, LoginForm, apiFetch, App handleLogout; tests/test_dopo_login.mjs).
    // 2.3 (2026-10-20): Q nel browser — POST /auth/accesso-q (link usa-e-getta del
    //   connettore, strumento accesso_browser), pagina /accesso-q, Q senza PIN di sezione.
    // 2.2 (2026-07-10): lockout brute-force login (A1-04, backoff progressivo,
    // soglie in auth_settings.json) + PIN minimo 6 cifre per admin/contabile.
    version: "2.4",
    label: "Login & Ruoli",
    status: "stabile",
    color: "green",
  },
  statistiche: {
    // 1.2 (2026-07-02): modulo potenziato — tab Storico (YoY 2021→oggi da
    //   daily_closures+shift_closures con cutover dinamico, media per giorno
    //   settimana con split pranzo/cena), "Cosa consuma un coperto" in
    //   Coperti & Incassi (€/coperto per categoria iPratico), movimenti
    //   prodotti in Dashboard (crescita/calo vs mese precedente), trend
    //   mensile per prodotto cliccabile in Prodotti. Endpoint 8-11 nel router.
    // 1.2.1 (2026-07-02): fix semantica cumulativa shift_closures — la riga
    //   cena contiene la Z DI GIORNATA (include il pranzo): fatturato giorno
    //   = cena.preconto + fatture, non pranzo+cena (raddoppiava). Esclusi
    //   shift_preconti per omogeneità con daily-era. Marzo 104k→71.6k
    //   (iPratico 71.5k). + fallback pre-cutover in Coperti & Incassi
    //   (gen/feb da registro corrispettivi, endpoint 12 /storico/giorni).
    // 1.3 (2026-10-23): linguetta «Sito» — visite del sito (modulo sito, mig 210)
    //   accanto alle prenotazioni dal sito, endpoint 13 /statistiche/sito.
    // 1.4 (2026-10-28): da novembre 2026 i mesi si calcolano dai conti di cassa iPratico Cloud
    //   (niente più import .xls); un .xls caricato a mano vince. POST /statistiche/conti/aggiorna/.
    // 1.5 (2026-11-02): linguetta «Servizio» dai conti di cassa — giorni e turni, arrivi per
    //   mezz'ora, sale, tavoli per persone, durata, mese per mese (GET /statistiche/servizio/).
    // 1.6 (2026-11-03): negli arrivi anche le prenotazioni venute (ora del pasto, clienti.sqlite3 in
    //   sola lettura) accanto all'apertura del conto, e i minuti fra ora prenotata e conto.
    // 1.7 (2026-11-30): linguetta CANALI — da dove arrivano le prenotazioni: noi (telefono, WhatsApp, email, TheFork Manager),
    //   walk-in, TheFork e portali, sito (widget TheFork / widget TRGB per provenienza); coperti, quota, annullate e no-show
    //   contro lo stesso periodo dell'anno prima; il sito per provenienza (visitatori → aprono Prenota → prenotano).
    //   Il modulo sito conta da oggi l'ingresso di ogni visitatore (primo evento del giorno), solo come totale.
    // 1.8 (2026-11-30): PRODOTTI rifatta dai conti di cassa — una colonna per periodo (mese, settimana del locale dal giorno
    //   dopo la chiusura fissa, settimana lun–dom, menù = edizioni della carta), ogni 100 coperti / porzioni / incasso, turno,
    //   categoria, ordinamento per colonna; i «del giorno» una riga sola col dettaglio per prezzo. GET /statistiche/prodotti/periodi/.
    version: "1.8",
    label: "Statistiche",
    status: "beta",
    color: "blue",
  },
  controlloGestione: {
    // 2.21 (2026-07-17, U3+U4): pagina Analisi Utenze (upload bollette A2A,
    //   KPI, grafici fasce/gas/potenza) + 2 checker M.F (rinegoziazione
    //   condizioni, autolettura gas). Spec docs/spec_utenze.md.
    // 2.18 (2026-06-30, BP.1-4): nuova pagina "Batch pagamenti".
    // 2.19 (2026-06-30, RC.1+RC.3): auto-close rateizzazioni completate.
    //   Endpoint POST /rateizzazioni/{sf_id}/auto-close + POST /auto-close-all
    //   che chiude spese fisse RATEIZZAZIONE con tutte rate pagate, aggiorna
    //   uscita origine + fe_fatture (via set_stato force=True) applicando la
    //   Regola A (Marco): forza minima delle rate → PAGATO se tutte le rate
    //   riconciliate banca, PAGATO_MANUALE se almeno una manuale.
    //   UI: bottone "✓ Auto-chiudi rateizzazioni completate" in header
    //   ControlloGestioneSpeseFisse. Sul VPS Tre Gobbi: 7 rateizzazioni
    //   completate al 100% da chiudere (4 Ristoteam + Ambrogio + Philarmonica
    //   + Marenzi). RC.2 (hook post-pagamento strutturale) rimandato.
    // 2.20 (2026-07-02, RC.1.fix): fix SELECT su cg_uscite — non esiste
    //   la colonna `numero_rata` (è di cg_piano_rate). Rimosso dalla query
    //   raccogli-date-rate; usiamo solo periodo_riferimento come identificatore.
    // 2.22 (2026-09-12, M.4b): la data di scadenza di una rata e' editabile
    //   anche dal modale "Storico addebiti" delle spese fisse (prima solo dal
    //   modale "Piano"). Per affitti/utenze lo Storico e' il modale naturale e
    //   dallo Scadenzario le uscite SPESA_FISSA rimbalzano su questa pagina:
    //   spostare una rata arretrata era un vicolo cieco. Riusa
    //   PUT /uscite/{id}/scadenza (G.7 SPOSTATO, periodo_riferimento
    //   invariato). Aggiunta colonna Stato nello Storico e i badge mancanti
    //   SPOSTATO/VERIFICARE/RATEIZZATO.
    // v2.23 (2026-10-02): proiettore spese fisse rispetta il piano rate — rate "YYYY-MM-rN" generate, mesi senza rata dentro il piano non generati (e residui rimossi); CE competenza su substr(periodo,1,7).
    // v2.24 (2026-10-02): wizard «Rateizza fatture» invia fatture_ids → fattura origine agganciata + RATEIZZATO; POST /spese-fisse/{id}/collega-fatture (+auto-close).
    // v2.25 (2026-10-02): note di credito (TD04) nel Conto Economico col segno meno, nel mese della loro data (A.1 fase 2); stesso criterio in «Dove appare nel CE» del dettaglio fattura e nei KPI acquisti della dashboard CG.
    // v2.26 (2026-10-02): Scadenzario mostra di default anche i PARZIALE (residuo da pagare, es. saldo stipendio); residuo nei KPI «Da pagare»/«Scaduto» in base alla scadenza.
    // v2.27 (2026-10-16): F24 paghe nello Scadenzario — spesa fissa «F24 paghe» (F24_STIPENDI) con rate scritte dall'import F24, nota delega + 📄 PDF (cg_uscite.allegato_url, mig 190); CE cassa conta l'F24 paghe solo quando è pagato (data_pagamento).
    // v2.28 (2026-10-16): Conto Economico — regole di spalmatura per (sotto)categoria applicate per RIGA (es. VINO 3 mesi): quote «(quota k/N)» dal mese di competenza, solo fatture dal mese di validità; spalmatura manuale della fattura vince (mig 191).
    // v2.29 (2026-10-17): le regole di spalmatura per (sotto)categoria valgono anche per le spese fisse NON mensili (una tantum/trimestrali/annuali, es. spese condominiali): ogni pagamento in N quote dal mese di riferimento; esclusi mensili, prestiti, rateizzazioni, stipendi, F24; spalmatura manuale della spesa fissa vince.
    version: "2.32",
    label: "Controllo Gestione",
    status: "beta",
    color: "blue",
  },
  clienti: {
    // 3.62 (2026-12-11): Posta — ALLEGATI sulle bozze preparate da Q (Marco 11/12: 8 bollette da trascinare a mano in Mail).
    //   La bozza si apre in Mail coi file dentro; posta_invia li manda e la copia in Inviata li ha. I file arrivano col
    //   link di caricamento usa-e-getta (dal Mac, via terminale) o per riferimento a file che TRGB ha già (bollette di
    //   Utenze, allegati delle pratiche, un'altra bozza). Pagina Posta: elenco «📎 nome · peso» sulla bozza; da trgb@ la
    //   risposta parte coi file della bozza. Limiti in email_caselle.json. email_allegati_service 1.0,
    //   email_scrittura_service 1.4, email_router 1.11, connettore 1.33, ClientiPosta 1.12. Mig 268 (sistema 6.33).
    // 3.61 (2026-12-11): COMUNICAZIONI col cliente, primo passo (Marco 8-10/12, Q #496) — scheda cliente › linguetta «Comunicazioni»:
    //   lo storico in ordine di data di mail (tutte le caselle, ricevute e mandate), chat WhatsApp, prenotazioni (fatta, cambiata,
    //   cancellata, no-show, visita), preventivi, recensioni TheFork. Entra tutto, anche l'automatico, con quattro tag a valori fissi
    //   (canale, verso, natura, argomento) e i filtri; «aspetta noi / aspetta lui» dagli stati di Posta e di WhatsApp; il tocco apre
    //   la mail, la chat o la prenotazione. Recapiti collegati a mano alla scheda (altre mail, altri numeri). Registro
    //   clienti_comunicazioni allineato alle fonti (mig 266), tre letture: /clienti/{id}/comunicazioni, /clienti/comunicazioni/recapito,
    //   /clienti/comunicazioni/cerca. ComunicazioniCliente 1.0, ClientiScheda 3.4, clienti_comunicazioni_service 1.0.
    //   Secondo passo (da fare): «Storico» dentro Posta e WhatsApp, strumento del connettore, righe dalle notifiche TheFork.
    // 3.60 (2026-12-03): Posta — nomi degli stati scelti da Marco: Nuova / Da rispondere / Risposta / Gestita (prima Da guardare /
    //   Tocca a me / Aspetto loro / Chiusa). Solo etichette: i valori salvati non cambiano. Il filtro «Da rispondere» di prima
    //   (mail senza risposta) si chiama «Senza risposta». ClientiPosta 1.11, email_stati_service 1.2, connettore 1.30.
    // 3.59 (2026-12-03): Posta — una mail AUTOMATICA (newsletter/notifica, o marcata spam) con uno stato messo a mano sale fra le
    //   mail vere dell'elenco (`automatica`), filtri per stato e «da riguardare» compresi: prima lo stato si salvava ma la riga
    //   restava fra le «notifiche automatiche», invisibile alla pagina e al giro (bollette, ricevute, avvisi INPS). Solo backend:
    //   email_caselle_service 1.11, email_stati_service 1.1. Nessuna migrazione.
    // 3.58 (2026-12-03): Posta — STATO DEGLI SCAMBI (Marco: «degli stati per le singole email», raggruppate per scambio):
    //   da guardare / tocca a me / aspetto loro (con «riguarda il») / chiusa, più una nota; vale per tutte le mail legate
    //   fra loro (anche fra caselle); TRGB lo aggiorna da solo quando parte una risposta o il cliente riscrive. Filtro per
    //   stato, «Per scambio» (una riga per scambio), elenco delle mail dello scambio nella mail aperta. È la memoria del giro
    //   al posto di STATO_APERTI.md. email_stati_service 1.0 (nuovo), email_caselle_service 1.10, email_router 1.10,
    //   ClientiPosta 1.10, connettore 1.29 (posta_stato). Mig 263 (sistema 6.27).
    // 3.57 (2026-12-03): Impostazioni › Email — «Elimina» su tutte le caselle (non più solo le mai lette): esce dall'elenco,
    //   le mail già lette restano in archivio nascoste e tornano se si ricollega. email_caselle_service 1.9. Nessuna migrazione.
    // 3.56 (2026-12-02): Posta — tre tipi di casella scelti alla creazione (comune, personale, PEC); PEC a parte (pulsante suo,
    //   fuori da «Tutte», solo chi ha la sub nuova clienti/posta_pec: nasce per admin); «Elimina» per le caselle mai lette;
    //   «✓ Gestita» anche sulle mail delle altre caselle (mig 262 email_posta_gestite), come trgb@ e WhatsApp.
    //   email_caselle_service 1.8, email_router 1.8, ClientiPosta 1.9, connettore 1.28 (posta_segna_gestita).
    // 3.55 (2026-12-02): caselle di posta PERSONALI (Marco 2/12): una casella legata a un utente (marco@…) la vedono in
    //   Posta lui e il superadmin, e la legge Q se «la legge l'AI» è acceso. «✉️ La mia casella» in Clienti › Posta
    //   (MiaCasella 1.0, GET/POST /email/mie/, sub nuova clienti/posta_mia: nasce per admin); in Impostazioni › Email
    //   «Di chi è» e «La legge anche Q». email_caselle_service 1.7 (consentite), email_scrittura_service 1.3
    //   (verifica_accesso), email_router 1.7, ClientiPosta 1.8, ClientiNav 1.7, connettore 1.27. Nessuna migrazione.
    // 3.54 (2026-11-30): connettore 1.26 — whatsapp_invia: Q scrive al cliente su WhatsApp dal numero del locale (YCloud,
    //   clienti_whatsapp_service.invia_testo come la pagina), anteprima + codice, poi il «manda» di Marco; admin con
    //   «WhatsApp · scrivere»; solo entro 24 ore dall'ultimo messaggio del cliente (Marco 30/11).
    // 3.53 (2026-11-29): rubrica del telefono — entra anche chi ha una prenotazione non cancellata, fino a N giorni dopo
    //   la data (rubrica_giorni_prenotazione, default 3, mig 260; Marco 29/11). ClientiRubrica: campo dei giorni.
    // 3.52 (2026-11-29): pagina 💬 WhatsApp (ClientiWhatsAppChat 1.2) — «Ordina per»: stato, ultimo messaggio, ultimo
    //   ricevuto, ultimo inviato; l'ora accanto alla chat segue l'ordine (Marco 29/11). Solo frontend.
    // 3.51 (2026-11-26): «Persone della scheda» (PersoneScheda 1.0): i parenti stretti che prenotano con lo stesso numero stanno
    //   nella stessa scheda; clienti_riconosci_service (riconoscimento da telefono/email coi numeri normalizzati). Mig 247.
    // 3.50 (2026-11-26): template di risposta ai clienti coi blocchi vivi (Marco 25-26/11, strada B) — Impostazioni ›
    //   «Template di risposta» (ClientiRisposteTemplate 1.0): testo mail + versione corta WhatsApp, occasione (giorno, turno,
    //   «c'è posto se entra un tavolo da N»), menù dalla libreria; blocchi {nome} {data} {menu} {prezzo} {disponibilita}
    //   {link_prenotazione} riempiti da TRGB quando si risponde; anteprima di oggi. In Posta 1.7 «Rispondi con un template»
    //   (bozza nelle Bozze della casella; in trgb@ riempie il «Rispondi»). mig 246 clienti_risposte_template, service
    //   clienti_risposte_service + prenotazioni_posto_service (platform), /clienti/risposte-template, connettore 1.25.
    // 3.49 (2026-11-24): si scrive dalla pagina «💬 WhatsApp» — casella sotto la chat, testo via API YCloud (sendDirectly,
    //   YCLOUD_API_KEY) dal numero dell'osteria, solo entro 24 ore dall'ultimo messaggio del cliente (regola di WhatsApp;
    //   fuori: «rispondi dal telefono»); mig 245 clienti_wa_invii (chi, testo, esito, stato), messaggio con fonte «trgb»,
    //   spunte ✓/✓✓ dal webhook whatsapp.message.updated, invii non partiti in rosso. Chi può: sub clienti/whatsapp_scrivere
    //   («WhatsApp · scrivere», admin + capo sala). clienti_whatsapp_service 1.3, router 1.3, ClientiWhatsAppChat 1.1,
    //   ClientiWhatsApp 1.2, connettore (istruzioni: Q non scrive su WhatsApp).
    // 3.48 (2026-11-24): preventivi da Claude/Q (connettore 1.22): menu_libreria, preventivo_crea (libreria, duplica,
    //   menù da altri preventivi), preventivo_aggiorna, preventivo_menu, preventivo_invia (anteprima + codice, poi il
    //   «manda» di Marco), preventivo_stato/proroga/libera_tavolo/elimina, link alla pagina; preventivi_service:
    //   duplica_menu(verso_preventivo_id=) copia un menù in un altro preventivo. Codice in 09b80c7e, libreria e test dopo.
    // 3.47 (2026-11-24): pagina «💬 WhatsApp» (Clienti › WhatsApp) come la Posta — chat del numero dell'osteria in sola
    //   lettura: Da rispondere · Chiuse dal cliente · Tutte, periodo, ricerca (nome, numero, parole); chat a fumetti con
    //   «✓ Gestita» (mig 244 clienti_wa_gestite: fuori da «da rispondere», ci torna se il cliente riscrive; vale anche per
    //   il giro), «💬 Apri in WhatsApp» (wa.me, TRGB non manda niente), «👤 Scheda cliente». Posta e WhatsApp per admin +
    //   capo sala dalla matrice Moduli (sub clienti/posta e clienti/whatsapp, backend con permessi.richiede_sotto_modulo;
    //   configurare le caselle resta solo admin). clienti_whatsapp_service 1.2, router 1.2, email_router 1.6, ClientiNav 1.6,
    //   connettore 1.21.
    // 3.46 (2026-11-24): rubrica del telefono — ogni contatto ha il link «TRGB» alla scheda del cliente
    //   (<app>/clienti/<id>, item1.URL + X-ABLabel): dal telefono non si scrive, si corregge in TRGB dietro al login
    //   (clienti_rubrica_service, tests/test_rubrica_vcard.py; nessuna migrazione).
    // 3.45 (2026-11-23): WhatsApp tramite YCloud — POST /clienti/whatsapp/ycloud firmato (YCloud-Signature, YCLOUD_WEBHOOK_SECRET):
    //   messaggi, eco dall'app, storico, risposte dalla casella YCloud (contano come risposta), rubrica, avvisi account
    //   nelle tabelle di sempre; chat «chiuse dal cliente» (solo grazie/ok/emoji dopo la nostra risposta, parole e lunghezza
    //   in impostazione, PUT /clienti/whatsapp/chiusura); pagina WhatsApp con indirizzo/eventi/segreto per YCloud
    //   (clienti_whatsapp_service 1.1, router 1.1, ClientiWhatsApp 1.1, connettore 1.20).
    // 3.44 (2026-11-21): Posta — «🗑 Cestina» sulle mail delle altre caselle (in arrivo/spam, mai PEC né inviata), con conferma:
    //   la sposta nel Cestino della casella, quindi anche in Mail sul Mac/iPhone (IMAP); segnata letta, giro della casella subito dopo
    //   (POST /email/posta/{id}/cestina, email_scrittura_service 1.2, email_router 1.5). Q dal connettore non cestina.
    // 3.43 (2026-11-20): Posta — le risposte mandate da TRGB si agganciano alla conversazione anche coi Message-ID lunghi di Exchange
    //   (email_service 1.4: In-Reply-To/References mai codificati, maiuscole originali); la bozza inviata sparisce dalle Bozze
    //   (capacità IMAP lette dopo il login, MOVE nel Cestino se manca UIDPLUS), \Answered sull'originale, «risposto» anche dalla
    //   bozza inviata; a ogni giro si tolgono le bozze di TRGB rimaste (email_scrittura_service 1.1, email_caselle_service 1.6).
    // 3.42 (2026-11-20): Posta — bozze preparate da Q: chip «📝 bozza di Q», trgb@ col «Rispondi» già compilato, altre caselle col riquadro
    //   della bozza («Invia da qui» con conferma, «Annulla bozza»; la PEC no).
    // 3.41 (2026-11-20): Posta — la mail aperta resta in vista (riquadro che scorre con la pagina; su telefono si torna in cima);
    //   mail messe da parte da Marco (cancellate/archiviate da Mail, lette nel cestino) fuori da «Da rispondere»; spam di Aruba con le newsletter.
    // 3.40 (2026-11-19): Posta — tutte le caselle del locale insieme con un selettore per casella (Tutte · trgb@ · info@ · …): le altre caselle
    //   in sola lettura (letta/risposto dal server, spam e cestino, PEC, newsletter a parte), trgb@ com'era (Da gestire, preventivi, Rispondi).
    //   Impostazioni › Email: un riquadro solo «Caselle lette dal gestionale».
    // 3.39 (2026-11-16): rubrica dei clienti sul telefono — CardDAV in sola lettura (/rubrica/), clienti con telefono e almeno una stella,
    //   nome «TG Nome Cognome ★★», nota con stelle/segmento/visite/allergie; un accesso per telefono, revocabile, da Impostazioni › Rubrica telefono (mig 238).
    // 3.38 (2026-11-16): fix — il ricalcolo completo di stelle e segmenti partiva solo se clienti_profilo era vuota: i calcoli al volo della lista lo bloccavano (412 clienti su 26.000). Ora si segna la fine del giro completo.
    // 3.37 (2026-11-16): stella oro automatica per i VIP di TheFork (toglibile a mano, resta tolta); scheda dice da dove viene (mig 237).
    // 3.36 (2026-11-16): stelle TRGB (★ nere da visite/eventi/no-show, ★ argento da scontrino medio a coperto,
    //   ★ oro solo superadmin) e segmenti nuovi a colori (Di casa, Affezionato, Nuovo, Una volta, In calo,
    //   Dormiente, Perso, Mai venuto) in lista, scheda («Stelle e segmento» col perché) e Impostazioni
    //   («Segmenti e stelle», soglie e Ricalcola). Rank TheFork solo informazione in scheda (mig 236).
    // 3.35 (2026-11-16): badge «Impostazioni» aggiornato da solo dopo riordino e Applica/Ignora (restava
    //   il numero vecchio finché non si cambiava pagina: dentro Impostazioni la Nav non sentiva la coda).
    // 3.34 (2026-11-14): differenze con TheFork con regole — maiuscole/accenti non contano, nome/cognome/
    //   titolo restano del CRM, lingua di TheFork solo sopra quella di partenza, prefissi invertiti e alias
    //   Apple sistemati da soli, «Ignora» ricordato; «Riordina la coda con le regole» (anteprima + Procedi)
    //   in Impostazioni › Import; riquadro «TheFork dice» nella scheda cliente (admin).
    // 3.33 (2026-11-13): menu su iPratico — Family e reparti copiati da un articolo già in
    //   Degustazioni (prima uscivano «beverage», i default dei vini). ipratico_menu_service 1.1.
    // 3.32 (2026-11-13): preventivo inviato (o collegato a una prenotazione quando è già inviato) →
    //   la prenotazione va «In opzione»; rifiutato/scaduto → liberata se era in opzione; confermato →
    //   «Confermata». Ogni passaggio scritto nello storico del preventivo.
    // 3.31 (2026-11-13): menu template — interruttore «Va su iPratico» (default acceso) e
    //   «Categoria iPratico» (Degustazioni) in Clienti › Impostazioni › Menu Template (mig 231).
    // 3.30 (2026-11-13): lista Preventivi, colonna «Inviato» — canale e data dell'ultimo invio riuscito
    //   al cliente (e quanti invii, se più d'uno), dal registro invii.
    // 3.29 (2026-11-13): pagina «📥 Posta» (/clienti/posta, solo admin): tutta la posta della casella
    //   del gestionale, anche quella non collegata a un preventivo; filtri, mail aperta, «Segna gestita»,
    //   «Leggi adesso»; tab col numero da gestire. Lettere accentate storte riparate in lettura.
    // 3.28 (2026-11-13): preventivi — «📨 Invii di questo preventivo» e «📥 Risposte ricevute»
    //   nella scheda (mail dei clienti lette dalla casella del gestionale, abbinate al preventivo,
    //   «Segna gestita»); contatore «Risposte da gestire» e badge 📥 nella lista Preventivi.
    // 3.27 (2026-11-08): preventivo ↔ prenotazione — al salvataggio il preventivo si aggancia da solo
    //   alla prenotazione del cliente in quel giorno (se nessun altro preventivo la tiene); nella scheda
    //   «🔗 Collega prenotazione» / Cambia / Scollega tra le prenotazioni del giorno. Storico.
    // 3.26 (2026-11-05): widget Preventivi in attesa — Proroga e Libera tavolo si confermano
    //   dentro la card (niente prompt/confirm/alert del browser), esiti ed errori in toast.
    // 3.25 (2026-11-03): widget Home «⏳ Preventivi in attesa» (scadenza più vicina, Proroga e
    //   Libera tavolo per admin), per i ruoli avvisati di Impostazioni › Preventivi.
    // 3.24 (2026-11-03): preventivi, scadenza della conferma (proposta da Impostazioni, avvisi
    //   allo staff prima e il giorno stesso, «Proroga», «Libera tavolo», storico) + email al
    //   cliente con lo staff in CC visibile e Rispondi a (una sola email allo staff).
    // 3.23 (2026-11-02): Impostazioni › WhatsApp — collegamento del numero del locale (Embedded Signup,
    //   coexistence con l'app Business), archivio in sola lettura, chat «da rispondere», conservazione.
    // 3.22 (2026-10-29): gift card «in bianco» — lotto di codici con scadenza fissa (scatoline di Natale),
    //   etichette del lotto in un PDF solo, «Vendi» al banco o dal dettaglio scrive il prezzo e la attiva.
    // 3.21 (2026-10-28): conferma del preventivo che non resta muta (menù riletti, scelta del menù dopo l'errore, «✅ Confermato» su telefono/iPad, «✅ Conferma l'evento» accanto al menù scelto).
    // 3.20 (2026-10-27): Gift Card › «📷 Scansiona» al banco legge il QR dell'etichetta; /regalo solo vista cliente.
    // 3.19 (2026-10-26): pagina /regalo, «Buono non riconosciuto» ed errori ora leggibili (testo avorio su avorio).
    // 3.18 (2026-10-26): etichetta gift card sul rotolo 29×90 montato nella Brother: 90×29 orizzontale,
    //   QR e testo centrati, PDF in piedi nel verso del rotolo (provata in stampa).
    // 3.17 (2026-10-25): etichetta gift card come PDF 62×29 (Safari ignorava la misura e stampava A4
    //   sulla stampante predefinita); «Prenota il tavolo» nella pagina /regalo (widget TRGB con nota
    //   «Gift card <codice>», TheFork da locale.json → prenota_esterno se il widget è spento).
    // 3.16 (2026-10-25): gift card, etichetta QR 62×29 (Brother QL-820NWB, DK-11209) da incollare
    //   sul buono stampato; il QR apre /regalo/<chiave>: il cliente vede cosa gli hanno regalato
    //   (mai l'importo), lo staff loggato la card con Scarica a due tocchi. Mig 213.
    // 3.15 (2026-10-22): preventivo inviato al cliente → copia col PDF a prenotazioni@ (configurabile) + messaggio per i gruppi WhatsApp.
    // 3.14 (2026-10-20): «Confermato» su un preventivo: menù scelto sulla prenotazione (trovata o
    //   creata), campanello a sala e cucina, messaggio pronto per i gruppi WhatsApp; poi «prenotato».
    // 3.13 (2026-10-20): nuovo preventivo da una prenotazione (cliente, data, ora, coperti,
    //   note già compilati), collegato con prenotazione_id; se c'è già, si apre quello.
    // 3.12 (2026-10-20): preventivi, WhatsApp in due passi — 1) apri la chat del numero col
    //   messaggio, 2) allega il PDF (il cliente nuovo non compariva tra le chat della condivisione).
    // 3.11 (2026-10-19): preventivi, messaggio WhatsApp asciutto (menù e prezzi, il resto nel PDF)
    //   e modificabile nel pannello d'invio; il testo completo resta con /testo?tipo=completo.
    // 3.10 (2026-10-19): PDF del preventivo nello stile del menù gruppi stampato (A5, Bodoni Moda +
    //   Courier Prime, copertina col logo, una pagina per menù, riepilogo, pagine di testo da
    //   condizioni/note con mini-markup); vecchio foglio A4 con ?stile=scheda.
    // 3.9 (2026-10-19): preventivi «📨 Invia al cliente» — WhatsApp con testo completo + PDF
    //   (condivisione), email col PDF allegato (M.D), registro invii; il primo invio porta
    //   bozza → inviato (mig 200).
    // 3.8 (2026-10-19): lista clienti rifatta (bozzetto A del redesign): ricerca grande, filtri
    //   rapidi a bottoni (Abituali, VIP, Nuovi, In calo, Persi) con i numeri, «Altri filtri» chiusi,
    //   righe compatte, anteprima della scheda a destra su iPad/Mac (su iPhone apre la scheda);
    //   azioni di massa in «Esporta e contatta». Nascoste le voci senza nome. Clienti si apre sulla
    //   lista; menu: «Anagrafica» → «Clienti», «Dashboard» → «Statistiche», via «Prenotazioni»
    //   (ora Prenotazioni › Archivio). Rank Gold/Silver/Bronze e frequenza come pillole colorate;
    //   ordine toccando Cliente/Visite/Ultima. Scheda: scontrino delle visite diviso in Mangiato
    //   (antipasti, primi…) e Bevuto (vini, birre, acqua e caffè) con i prezzi; «Prende di solito»
    //   per tipo, bottiglie prima dei calici. Linguetta Altro uniformata (card, campi, etichette a pillola).
    // 3.7 (2026-10-19): scheda cliente rifatta (bozzetto A del redesign): fascia verde petrolio con
    //   iniziali e 3 numeri, Chiama/WhatsApp/Prenota, «Da sapere in sala», linea del tempo delle
    //   visite con il conto, linguette Visite/Note/Preventivi/Altro. «Ultima visita» non conta più
    //   le prenotazioni future. Piatti preferiti senza le righe «no_name».
    // 3.6 (2026-10-18): tab «Cosa ha mangiato» nella scheda (conti di cassa iPratico abbinati:
    //   visite, spesa media, piatti che prende, da bere); il merge sposta anche i conti.
    // 3.5 (2026-10-17): tab Recensioni TheFork nella scheda; il merge sposta anche le recensioni.
    // 3.4 (2026-10-16): ricerca clienti per parole (nome + cognome insieme).
    // 3.3 (2026-10-16): lista Preventivi — filtri visibili anche su iPad/telefono,
    //   periodo «Prossimi» (eventi da oggi + senza data) al posto dell'anno corrente.
    //   Bozze automatiche con titolo vero visibili col badge «non salvata».
    // 3.2 (2026-10-16): Preventivi — prezzo «a corpo» per menu (anche doppio vino
    //   escluso/incluso), portate al posto dei prezzi dei piatti, menu scelto dal
    //   cliente e totale «da X a Y» finche' non sceglie, template con stagione e
    //   caricamento di piu' template come alternative, testo per WhatsApp/email.
    //   Fix: libreria menu template (403 a tutti + 500 su service_types.code).
    // 3.1 (2026-08-08): Gift Card — emissione (a valore o esperienza), codice
    //   univoco leggibile, verifica al banco per codice, scarico a uso unico,
    //   annullo/riattiva con storico movimenti, PDF buono A5 con identita'
    //   del locale, alert M.F sulle card in scadenza. Nessun impatto su
    //   corrispettivi/chiusure: registro informativo separato dalla cassa.
    version: "3.62",
    label: "Gestione Clienti",
    status: "beta",
    color: "blue",
  },
  prenotazioni: {
    // 2.87 (2026-12-12): il menù messo a mano esce con la grafica del «Menù dell'evento» (riquadro verde, «Menù Nome — prezzo a persona», piatti col pallino).
    //   In Servizio, sulle prenotazioni con un menù, tastino «messaggio WhatsApp per lo staff»: giorno, ora, tavolo, nome, persone, occasione,
    //   allergie, menù, note. WhatsApp si apre senza destinatario (M.C openWhatsAppShare), la chat si sceglie lì.
    // 2.86 (2026-12-12): nel form «Menù» negli altri dettagli — da un menù della libreria dei preventivi o scritto nuovo (nome, prezzo a persona,
    //   piatti; sulla prenotazione resta una copia, mig 270, GET /prenotazioni/menu-libreria/, campo `menu` su POST e PUT); riquadro del menù in
    //   Servizio ed Elenco. Sul cliente scelto «✏️ Scheda»: apre la scheda cliente sopra il form (aggiunte e correzioni), con l'email in vista.
    // 2.52 (2026-11-26): la riga in alto è identica in Servizio, Elenco e Mappa — a destra sempre «Servizio / Elenco / Mappa»
    //   e «+ Nuova prenotazione» (tasto unico TastoNuova, c'è anche in Mappa), gli attrezzi della Mappa nella riga sotto;
    //   sul telefono gli orari della scheda Mappa sono un elenco a tendina.
    //   Stato in Servizio rifatto (Marco: «non mi convincono»): quattro caselle in una riga, Prenotato · Confermato · Seduto ·
    //   Libero; si tocca quella dove deve andare (avanti o indietro, anche di più passi); le altre azioni sotto, piccole.
    //   Schede delle sale (Servizio e Mappa): pallino verde = aperta in quel servizio, cerchio vuoto + nome barrato + «chiusa».
    // 2.51 (2026-11-26): il giro della prenotazione in sala (Marco) — in Servizio un tasto solo che avanza: Prenotato →
    //   Confermato → Seduto → libera il tavolo, «↩» per tornare indietro, gli altri cambi in «Altro». «Confermato» è un segno
    //   sulla prenotata (mig 250 clienti_prenotazioni.riconfermata_at, PATCH /{id}/riconfermata), non uno stato nuovo;
    //   RECORDED ora si chiama «Prenotato» (era «Confermata»); passi indietro fra gli stati. Planning e Mappa Tavoli escono
    //   dalla barra: sono viste di Servizio (scelta Servizio / Elenco / Mappa nella testata). Loghetto TRGB (tre gobbette)
    //   sulle prenotazioni inserite da TRGB. Archivio: colonna «Inserita» (quando e da chi). Form: orari e seggioloni a posto.
    // 2.50 (2026-11-26): grafica del modulo uniforme, passo 2 (Marco: «prosegui con tutto il modulo») — angoli rounded-lg
    //   ovunque (prima un misto di rounded e rounded-lg su bottoni e campi), sfondo brand-cream e larghezza max-w-7xl anche
    //   su Recensioni, Editor Tavoli, Impostazioni e Archivio, titoli di pagina in Playfair, tasti della barra della Mappa
    //   Tavoli da 44 px; in Servizio il riepilogo del turno sta sopra la sala e la testata resta su una riga. Solo classi.
    // 2.49 (2026-11-26): ritocchi dopo la prima prova nel browser — Mese: «Pranzo» e «Cena» scritti per intero; Servizio:
    //   toccando un orario la sala non si sposta più (riga dell'avviso sempre presente), pannello dell'ingranaggio non più
    //   tagliato in alto; «Editor Tavoli» tolto dalla barra dei tab, si apre da Impostazioni. Nell'elenco di Servizio le
    //   stesse etichette del Planning (components/EtichetteCliente.jsx, ora condiviso) e il nome che apre la scheda cliente
    //   (anche «👤 Scheda cliente» fra le azioni); tutti i cambi di stato del Planning (azioneStato ora in statiPrenotazioni.js)
    //   e la riconferma WhatsApp. Primo passo per uniformare la grafica del modulo: components/Testata.jsx (frecce, titolo
    //   Playfair, Oggi, pranzo/cena, tasti 44 px) usata da Servizio, Planning, Mappa Tavoli e Mese; «+ Nuova prenotazione»
    //   uguale ovunque; Mappa Tavoli su sfondo brand-cream.
    // 2.48 (2026-11-26): vista «Mese» al posto di «Settimana» (Marco: «serve a poco») — calendario del mese con coperti di
    //   pranzo e cena sulla capienza, opzioni e chiusure; un tocco sul turno apre «Servizio», sul giorno il Planning.
    //   GET /prenotazioni/mese/{anno}/{mese}. I vecchi indirizzi /settimana aprono il mese; PrenotazioniSettimana.jsx non è più usato.
    //   Servizio, Planning, Mappa e Mese hanno la stessa larghezza di pagina (max-w-7xl, come la barra dei tab): passando da
    //   un tab all'altro su iPad niente si allarga o si stringe. In «Servizio», accanto alle sale, la matita apre la Mappa
    //   Tavoli di quel giorno e turno, sulla stessa sala e già in «Sposta» (modifiche valide solo per quel servizio).
    //   Ingranaggio «Modifica servizio» accanto a giorno e turno (come TheFork Manager): sale aperte per quel servizio,
    //   fasce orarie e online (pannello FasceTurno che c'era già), tavoli del turno. Niente di nuovo sul backend.
    //   Nell'ingranaggio anche i due bottoni rapidi: «Blocca le prenotazioni online» (tutte le fasce del turno, PUT /fasce,
    //   scritto su TheFork) e «Chiudi servizio» (turno chiuso nel calendario chiusure, solo admin), con conferma e riapertura.
    // 2.47 (2026-11-26): «Servizio» è la pagina d'arrivo di Prenotazioni (Marco) — /prenotazioni, l'azione rapida della Home,
    //   il primo tab e la prima voce del menu portano lì. Il Planning resta, un tab più in là.
    // 2.46 (2026-11-26): vista «Servizio» (tab nuovo, non sostituisce Planning né Mappa): elenco del turno a sinistra e sala
    //   a destra, la selezione passa dall'uno all'altra; striscia degli orari (coperti e tavoli) per vedere la sala a un'altra
    //   ora; un tocco su un tavolo libero apre «Nuova prenotazione» con tavolo e ora; sul telefono due schede. Idea da TheFork
    //   Manager (Marco: «il mix tra prenotazioni e tavoli è una visual molto utile»). Backend: /carico dà anche gli intervalli.
    // 2.45 (2026-11-26): invio a TheFork — scheda con il solo cognome (o il solo nome): a TheFork va un trattino nel campo
    //   che manca, non più lo stesso nome due volte (Marco, opzione A). Se TheFork rifiuta il trattino si riprova una volta
    //   col nome ripetuto. Al ritorno, trattino e nome ripetuto non diventano il nome del cliente in TRGB.
    // 2.44 (2026-11-26): form — «Crea nuovo cliente» porta nei campi quello che era scritto nella ricerca (numero → telefono,
    //   email → email, nome → nome e cognome). Marco: «il numero dovrebbe copiarlo da solo». «Esterno» non va più a capo.
    //   Invio a TheFork: se alla scheda manca telefono o email la prenotazione non resta più «solo TRGB» per sempre ma
    //   «da mandare», e parte da sola al giro dopo che la scheda è completa (anche quelle già rimaste ferme). Avviso nel form.
    // 2.43 (2026-11-26): form in ordine (Marco: «le ore con grandezze diverse, brutte», «migliora la selezione del tavolo») —
    //   orari in griglia a caselle uguali con «Altro orario» a parte; tavolo a caselle divise per sala (libero, occupato,
    //   bloccato, suggerito in verde; toccandone due si uniscono) al posto della tendina. Solo frontend.
    // 2.42 (2026-11-26): dal form di TheFork Manager (Marco: «vai con le prime 4») — su ogni orario del form quanti arrivano e
    //   quanti sono in sala (GET /prenotazioni/carico/{data}/{turno}); durata sulla singola prenotazione (mig 249
    //   clienti_prenotazioni.durata_min: vince sulla regola del turno in motore tavoli e timeline); titolo e lingua del cliente
    //   nuovo; «Apri WhatsApp con la conferma» al salvataggio. Il consenso alle comunicazioni NON c'è: da decidere con Marco.
    // 2.41 (2026-11-26): TRGB è la fonte (Marco: «non inseriremo più da TheFork») — il form riconosce la scheda da telefono o
    //   email mentre scrivi, prefisso per paese, «chi sta prenotando» (persone della scheda); thefork_invio_service manda a TheFork
    //   le prenotazioni prese a mano (coda «da mandare» se l'orario è chiuso online, modifiche e cancellazioni riportate, niente
    //   doppioni con la sincronizzazione); segno in Planning; interruttore in Impostazioni › TheFork (nasce spento). Mig 247.
    // 2.40 (2026-11-26): sincronizzazione TheFork — il tavolo arrivato da TheFork segue TheFork (prima TRGB
    //   teneva il primo ricevuto e scartava i cambi fatti su TheFork); resta quello di TRGB solo se è stato
    //   messo a mano in TRGB. Colonna clienti_prenotazioni.tavolo_thefork al boot, nessuna migrazione numerata.
    //   Stesso giorno: Impostazioni › TheFork › «Prova a creare una prenotazione» (POST /prenotazioni/thefork/prova-creazione,
    //   thefork_prenota_service: crea su TheFork una prenotazione finta e la cancella subito, per verificare il permesso).
    // 2.39 (2026-11-24): formato iPhone — Planning a schede sotto i 640 px (ora e coperti, nome e stato, tavolo ed
    //   etichette, nota; dettaglio a tutta larghezza con «Scheda cliente»), form a tutto schermo con «Salva» a vista
    //   e campi a 16 px, Settimana un giorno per riga, Archivio con ricerca/filtri (prima assenti sotto i 1024 px) e
    //   schede, Mappa coi riquadri sotto, Fasce e mini-calendario da pollice, «Editor Tavoli» sotto «Meglio dal
    //   computer». iPad: tutto come prima, più le etichette che vanno a capo (a 820 px «Stato» usciva dalla tabella).
    //   Hook platform nuovo hooks/useTelefono.js.
    // 2.38 (2026-11-20): Planning — ?apri=<id> apre la prenotazione e scorre fino alla riga (link dall'orario nella Home).
    // 2.37 (2026-11-19): turni chiusi dal calendario chiusure (Vendite › Chiusure) — Planning con banner
    //   «Turno chiuso», Settimana e mini-calendario li segnano, prenotazioni a mano BLOCCATE sul turno chiuso
    //   (crea e sposta), fasce del turno chiuse e online chiuso anche su TheFork (si chiude solo in TRGB);
    //   riaperto il turno, fasce e TheFork tornano aperti. Il motore online non riapre più un turno chiuso.
    // 2.36 (2026-11-16): Planning — stelle TRGB e pallino del segmento accanto al nome (al posto della ⭐ VIP TheFork).
    // 2.35 (2026-11-13): sincronizzazione TheFork con priorità a TRGB sul descrittivo (nota staff,
    //   occasione, tavolo, allergie, seggioloni, stato In opzione/Lista d'attesa/arrivato…andato contro
    //   un «prenotata» di TheFork); In opzione e Lista d'attesa anche sulle prenotazioni TheFork.
    // 2.34 (2026-11-13): stati in tabella (prenotazioni_stati, mig 232) + «⏳ In opzione» (tavolo tenuto
    //   fino al…, proroga, coperti a parte «+N in opzione» in Planning/Home/Lavagna/Settimana, avviso alla
    //   scadenza senza liberare da solo, segue il preventivo collegato) e «🕰️ Lista d'attesa» (non occupa,
    //   avviso quando si libera un posto). Pulsanti di stato dai passaggi permessi (via «Seduto» su
    //   «Da confermare», che dava errore); stato di partenza nel form; impostazioni giorni/ruoli.
    // 2.33 (2026-11-09): anche il Capo Sala (capo_sala) apre/chiude le fasce orarie e i limiti (PUT /prenotazioni/fasce).
    // 2.30 (2026-11-03): Planning, ⏳ prenotazione in attesa di conferma preventivo con scadenza,
    //   «Libera tavolo», motivo della cancellazione.
    // 2.32 (2026-10-31): «4» con poche persone = la metà «4» (il 4C resta libero per il motore); «✂️ Dividi» anche da tavolo occupato se chi c'è sta in metà.
    // 2.31 (2026-10-29): tavoli trascinabili in mappa per il turno (in assegnazione o «✋ Sposta»), «↺ Sala com'era». Più tavoli da TheFork = unione del turno senza prolunghe (staccabile, non torna).
    // 2.30 (2026-10-29): tavolate in mappa per lungo (come la sala): ogni tavolo girato col lato lungo nella fila, piazzata dove stanno i suoi tavoli senza coprirne altri.
    // 2.29 (2026-10-29): unioni di tavoli dalla mappa — «🔗 Unisci» (anche assegnando), rettangolo unico per il turno, «non ci sta», «Stacca»; uniti anche i tavoli di una stessa prenotazione; il motore usa l'unione intera.
    // 2.28 (2026-10-29): prolunga facoltativa — il motore usa una combinazione anche con meno prolunghe (posti_prolunga in meno per ognuna).
    // 2.27 (2026-10-29): motore per tavoli in uso — tavolo suggerito nel Planning (clic = assegna, «Assegna i suggeriti», «non entra», tavoli doppi), «entra / non entra» nel form, sito venduto per tavoli, online automatico per fascia (prova/attivo, anche su TheFork), metà dei tavoli dividibili coi loro nomi (4 e 4C) e nelle combinazioni.
    // 2.26 (2026-10-29): motore per tavoli (backend) — tavolo suggerito e «entra o no», GET /prenotazioni/motore/piano e /motore/verifica.
    // 2.25 (2026-10-29): prolunghe nelle combinazioni (anche un tavolo solo o una coppia + prolunga), prolunghe disponibili in Impostazioni.
    // 2.24 (2026-10-28): sale aperte per giorno/turno, capienza dai tavoli, combinazioni nell'Editor, durata tavolo (pranzo lungo weekend, gruppi tutto il turno).
    // 2.23 (2026-10-28): «✏️ Modifica» della prenotazione nel Planning (stesso form, PUT con permesso sala/sommelier/admin).
    // 2.22 (2026-10-25): PrenotaIncorporata — il widget dentro la pagina della gift card (/regalo), con la nota precompilata.
    // 2.21 (2026-10-20): indirizzo dedicato prenota.tregobbi.it per le prenotazioni dal sito.
    // 2.20 (2026-10-20): prenotazioni dal sito — pagina pubblica /prenota (anche in iframe), email al cliente, richieste per i gruppi.
    // 2.19 (2026-10-20): nome cliente mostrato anche quando c'è solo il cognome (prima «—»).
    // 2.18 (2026-10-20): Planning, menù dell'evento confermato (🍽️ nella riga, menù nella riga aperta).
    // 2.17 (2026-10-20): Planning, tasto «📋 Preventivo» nella riga aperta (solo per chi può
    //   creare preventivi): apre il preventivo nuovo già impostato, o quello già fatto.
    // 2.16 (2026-10-19): Prenotazioni › Archivio (tutte le prenotazioni con filtri), spostato da
    //   Clienti; API nuova GET /prenotazioni/archivio/ (+ /riepilogo/). /clienti/prenotazioni rimanda qui.
    // 2.15 (2026-10-19): PrenotazioniForm accetta defaultCliente (bottone «Prenota» della scheda cliente).
    // 2.53 (2026-11-26): «Al conto» tolto (Marco: non si usa, né qui né su TheFork). Se arriva da TheFork vale come
    //   libero: si scrive «Completata» e il tavolo non è occupato.
    //   Il giorno nel titolo (Servizio, Elenco, Mappa) si tocca e apre un mese piccolo per saltare a un altro giorno.
    //   Servizio: tasto «tavolo +» sulla prenotazione scelta → si toccano i tavoli sulla mappa (anche più d'uno) e si assegnano.
    // 2.54 (2026-11-26): Servizio, le azioni della prenotazione su una riga sola: tasti quadrati col disegno
    //   (matita = modifica, tavolo + = assegna i tavoli, persona = scheda cliente, fumetto = WhatsApp, ⋯ = altro).
    // 2.55 (2026-11-26): riconferma WhatsApp verificata: la spunta verde solo se l'archivio WhatsApp vede uscire un
    //   messaggio verso quel numero dopo il tocco; altrimenti «?» ambra (aperta, non mandata). Servizio, Elenco, etichette.
    // 2.56 (2026-11-26): colori del modulo, ogni colore un mestiere: blu del marchio = il bottone che scrive, indaco scuro
    //   = scelto / dove sono, bianco col bordo = gli altri bottoni, rosso = ciò che toglie, colori degli stati solo per gli
    //   stati. Le quattro caselle dello stato anche in Elenco (components/GiroStato). Mese: 👥 chi è di turno quel giorno
    //   (capo sala, chef, admin), da GET /turni/giorno.
    //   Riconferma WhatsApp: segnaposto {quando} («stasera», «oggi a pranzo», «domani sera», «sabato 5 dicembre») al posto
    //   di «domani» scritto fisso (mig 253).
    // 2.57 (2026-11-27): Servizio, senza un orario toccato la mappa mostra tutto il turno (tutti i tavoli assegnati),
    //   non più la sala «adesso»: prima del servizio sembrava vuota. Toccando un orario si vede la sala a quell'ora.
    //   Un tavolo con più prenotazioni nel turno ha un bollino nero col numero; ogni tocco passa alla successiva.
    // 2.58 (2026-11-27): prenotazione senza telefono né email mandata comunque a TheFork (email di servizio col codice
    //   della scheda). «Tavolo +» su un tavolo occupato: chiede se sovrapporre o invertire le due prenotazioni.
    //   Archivio: ordinamento per data e ora del pasto o per inserimento, nei due versi.
    //   Lo stato cambiato in sala (tavolo liberato, passo indietro) non viene più rimesso da TheFork (mig 254).
    //   «Tavolo +» su un altro tavolo quando ne ha già uno: chiede «Sposta» o «Unisci»; i tavoli scelti si tolgono uno a uno.
    // 2.62 (2026-11-28): i tavoli assegnati su TheFork Manager arrivano in TRGB: il recupero periodico rilegge anche le
    //   prenotazioni di oggi e domani per data del pasto (TheFork non le dà tra le «modificate»).
    // 2.61 (2026-11-28): cliente cercato su TheFork per telefono (Régis: QUERY /v1/restaurants/{id}/customers/phone).
    //   Form: un numero che non è nelle schede ma TheFork conosce porta nome, email e prossime prenotazioni («Usa questi dati»).
    //   Invio: prima dell'email di servizio si chiede a TheFork; se ha l'email vera si manda quella e si salva sulla scheda
    //   (TheFork aggancia la scheda dal numero e sovrascriveva l'email). Email di servizio {numero}@tregobbi.it (mig 255),
    //   la vecchia prenotazioni+{numero}@ resta riconosciuta (thefork_email_servizio_precedenti).
    // 2.60 (2026-11-27): PERCORSO UNICO — form, sito, walk-in e Q inseriscono con gli stessi passi
    //   (app/services/prenotazioni_inserimento_service.py): chiusure, posto, stato, cliente, riga, dopo.
    //   Cambia solo chi dice sì quando un controllo dice no (REGOLE): l'operatore vede l'avviso e salva,
    //   il cliente dal sito no. Sito: niente anticipo minimo/massimo, orari non liberi in lista d'attesa,
    //   prenotazioni anche a TheFork (richiesta e lista d'attesa «sospese» fino alla conferma), annullamento
    //   dal link anche su TheFork, numero che vince sull'email di un'altra scheda, «a nome di».
    // 2.59 (2026-11-27): il bollino sui tavoli con più prenotazioni non conta più chi è già andato via.
    //   Spostando col «tavolo +» una prenotazione che divide il tavolo con un'altra (doppio turno) propone di spostarle
    //   tutte e due; chi è già andato via resta sul suo tavolo, per lo storico e la consumazione.
    //   Avviso (non bloccante) in Servizio se su TheFork le fasce non sono prenotabili online mentre in TRGB sono aperte,
    //   con «Vuoi bloccare le stesse fasce anche su TRGB?» (Sì chiude l'online solo in TRGB, a TheFork non manda niente).
    // 2.63 (2026-11-28): in Servizio i tavoli uniti per una prenotazione restano separati finché non arriva lei, se
    //   prima sono di altri (1+2+0 delle 21:30 nascondeva chi alle 19:30 era all'1 e al 2): uniti da quell'ora in poi.
    //   Una prenotazione segnata a orario già passato (chi è già a tavola) parte per TheFork col primo quarto d'ora
    //   utile invece di essere rifiutata (INVALID_MEALDATE); in TRGB resta l'ora vera (mig 256).
    //   Canale «Walk-in»: il nome non si chiede più, la prenotazione va sulla scheda comune «Walk-in».
    // 2.64 (2026-11-28): form «Nuova prenotazione» a tre zone su iPad e Mac (prenotazione · altri dettagli · sala col
    //   tavolo da toccare, libero/occupato all'ora scelta), persone e canale a pastiglie, Pranzo/Cena accanto agli orari,
    //   stato e riepilogo in fondo; sul telefono resta in colonna. Servizio: filtri rapidi sull'elenco
    //   (Tutte · Imminenti · Al tavolo · Senza tavolo).
    // 2.65 (2026-11-28): tetto online di una fascia = solo chi ha prenotato da solo online (portale TheFork,
    //   TripAdvisor, Booking Module, sito). Prima contava ogni codice TheFork: anche «Offline», walk-in e telefonate
    //   mandate da TRGB. Il tetto dei coperti conta tutti: con due numeri diversi resta un margine per il telefono.
    // 2.66 (2026-11-28): Servizio — sulla mappa ogni tavolo porta persone e ora della prenotazione e, sotto, l'etichetta
    //   di chi viene dopo sullo stesso tavolo (come su TheFork Manager). La vista «Mappa» è la stessa pagina di Servizio
    //   con la sala grande: toccando un tavolo si apre accanto la stessa scheda (stato a caselle e azioni).
    //   Persone, giorno e ora cambiati in TRGB su una prenotazione nata su TheFork partono anche per TheFork; se
    //   TheFork ripete il vecchio numero di persone resta quello di TRGB (mig 257). Form: «+ Nuovo» accanto al campo
    //   del cliente, cliente nuovo anche col solo nome. «Durata»: Nessuna limitazione · Primo turno, libera entro le
    //   21:30 · Secondo turno, dalle 21:30 (ora in Impostazioni, mig 258).
    // 2.67 (2026-11-28): widget del sito, fase 3 (proposta A scelta da Marco): veste del sito (EB Garamond + Courier Prime
    //   serviti da TRGB in public/fonts/prenota, niente Google; carta, inchiostro, ottone), 6 lingue (it en fr de es uk,
    //   ?lang= dal sito), solo orari liberi + «Vuoi un altro orario? Mettiti in lista d'attesa», giorni pieni apribili per la
    //   lista, titolo facoltativo, tre finali (confermata, richiesta, lista d'attesa). Email al cliente nelle 6 lingue.
    // 2.68 (2026-11-29): orari prenotabili per giorno della settimana — oltre agli slot di tutti i giorni, «orari in più»
    //   per un giorno (slot_pranzo_giorni / slot_cena_giorni, 0=dom … 6=sab), in Impostazioni › Slot Orari. Valgono
    //   ovunque (fasce: sito, motore, vendita online, Servizio; form; timeline). Marco: sera dalle 19:30, sabato anche 19:15.
    // 2.69 (2026-11-29): stress test del form (claude/stress_prenotazioni.py su copia dei dati): dalla pagina pubblica
    //   0 o meno persone davano errore 500, ora 400; ogni rifiuto del percorso unico è un 4xx.
    // 2.70 (2026-11-29): MENÙ PARTICOLARI (mig 259) — in Impostazioni una data e un turno con un menù della libreria dei
    //   preventivi: «solo questo menù» (sul sito si vede tutto col prezzo e si conferma) o «menù o carta» (si sceglie).
    //   Stesso controllo nel form (avviso, l'operatore può salvare alla carta). La prenotazione porta il menù (etichetta
    //   🍽️ in Servizio e Planning, nota a TheFork, riga nell'email nelle 6 lingue). Portate in italiano (Marco: proposta A).
    // 2.71 (2026-11-29): prenotazione e preventivo collegati si aggiornano a vicenda: persone, giorno e ora cambiati su
    //   uno passano all'altro (e a TheFork); prenotazione confermata con preventivo da confermare → si conferma da solo
    //   se il menù è scelto, altrimenti avviso; prenotazione cancellata → avviso. Etichetta «Preventivo · Jolly» e
    //   menù dell'evento nel suo riquadro in Servizio e in «Modifica».
    // 2.72 (2026-11-30): walk-in e prenotazioni inserite già «al tavolo» partono per TheFork solo per occupare il posto
    //   (email di servizio sul codice della scheda, niente telefono: TheFork non scrive a chi è seduto). Se TheFork non ha
    //   posto restano solo in TRGB. Marco 30/11, dopo il tavolo da 3 venduto da TheFork la sera del 29 a sala piena.
    // 2.73 (2026-11-30): PROVENIENZA (mig 261) — il widget del sito registra da dove arriva chi prenota: ?da= o utm_source
    //   del link (es. prenota.tregobbi.it/?da=instagram), ?ref= del sito che lo incorpora, altrimenti il sito da cui arriva il
    //   browser. Instagram, Facebook, Google, altri motori, assistenti AI, sito, WhatsApp, email e newsletter, QR, altro.
    //   Colonna clienti_prenotazioni.provenienza; le prenotazioni di TheFork e dello staff non l'hanno. Le statistiche in
    //   Statistiche › Canali.
    // 2.74 (2026-11-30): stress test sul 12/01 — i walk-in hanno l'email di servizio sulla prenotazione e non sulla scheda
    //   (TheFork rifiutava il secondo walk-in della sera: DOUBLE_BOOKING); il ritorno da TheFork di una prenotazione mandata
    //   da TRGB non crea più una scheda cliente vuota; Q: «prenotazione_aggiorna» non dà più errore dopo aver cambiato ora o persone.
    // 2.75 (2026-11-30): «solo in TRGB» alla creazione — PrenotazioneCreate.solo_trgb (il perché): la prenotazione prende
    //   il segno «solo TRGB» e non parte per TheFork né subito, né dalla coda, né a una modifica
    //   (thefork_invio_service.resta_in_trgb; resta il «Riprova» a mano). Solo per l'operatore, il sito lo ignora. Lo usa la
    //   Comanda 2.6 per i tavoli aperti senza prenotazione. Il form non cambia. tests/test_prenotazioni_solo_trgb.py.
    // 2.76 (2026-11-30): vendita online automatica a «misure» — l'orario si chiude su TheFork se TheFork vende una misura
    //   (1, 2, 3… persone) che nei tavoli liberi di TRGB non entra; niente più numero fisso. La soglia resta come riserva
    //   se TheFork non risponde. Marco 30/11: «preferisco non vendere un 2 su TheFork che non averlo libero».
    // 2.77 (2026-12-03): «tavolo +» in Servizio/Mappa — «Sposta al N» e «Sovrapponi» (se non si sta unendo) salvano subito,
    //   senza il secondo tocco su «Assegna» (Marco: «perché devo confermare con assegna?»). «Unisci» e la scelta di più
    //   tavoli passano ancora da «Assegna». Se sul tavolo lasciato c'è un'abbinata, la domanda «sposto anche lei?» resta.
    // 2.78 (2026-12-04): l'occasione (compleanno, laurea, anniversario…) è un'etichetta rosa piena col simbolo, subito dopo il
    //   nome, in Servizio, Elenco e Mappa (EtichetteCliente 1.3). Prima era testo grigio dopo il tavolo / nella colonna Note.
    // 2.79 (2026-12-04): TheFork — giro veloce ogni 2 minuti (THEFORK_RECUPERO_VELOCE_MINUTI) fra un recupero completo e
    //   l'altro: legge solo le prenotazioni nuove o appena toccate. Marco: «sono rischiosi 15 minuti» (gli avvisi diretti
    //   non arrivano dal 16/10). Impostazioni › TheFork mostra la riga «Giro veloce».
    // 2.80 (2026-12-05): dopo l'overbooking di domenica 6/12 (TheFork ha venduto 6 tavoli a sala piena) — avviso urgente
    //   «🚨 Senza posto» (campanello + push) quando da TheFork o dal sito arriva una prenotazione che nei tavoli non entra;
    //   «Cancellata» messa in TRGB su una prenotazione nata da TheFork ora la cancella anche su TheFork
    //   (interruttore thefork_cancella_native). Solo backend. Online automatico passato ad «attivo», 30 giorni (impostazioni).
    // 2.81 (2026-12-08): Servizio e Mappa — nella scheda aperta della prenotazione «Arrivata oggi alle 10:32 · da TheFork»
    //   (quando è stata presa e da chi). Solo frontend, il dato c'era già (`data_prenotazione`, `creato_da`).
    //   Form: il prefisso scritto nel numero (+44, 0044, anche +0044) sposta da solo la tendina del paese e la lingua;
    //   `telefono.normalizza` digerisce «+00…».
    // 2.82 (2026-12-08): «Gourmantico» tra le occasioni del form, con etichetta 🎁 in Servizio, Elenco e Mappa.
    //   Archivio: la ricerca guarda anche l'occasione. Mig 265: occasione «Gourmantico» sulle vecchie che l'avevano in nota.
    // 2.83 (2026-12-08): Elenco sul telefono — il nome non sparisce più dietro le etichette e a scheda aperta si legge intero.
    // 2.84 (2026-12-08): Elenco — a riga aperta, in «Dettagli», la stessa riga «Arrivata oggi alle 10:32 · da TheFork» di Servizio.
    // 2.85 (2026-12-11): la sala nel form «Nuova prenotazione» è quella di Servizio — una tavolata (unita dalla mappa del turno,
    //   o da una prenotazione presente a quell'ora) è un pezzo solo e si sceglie intera; prima i suoi tavoli finivano sotto quelli spostati.
    version: "2.87",
    label: "Prenotazioni",
    status: "beta",
    color: "blue",
  },
  selezioni: {
    version: "1.2",
    label: "Selezioni del Giorno",
    status: "beta",
    color: "blue",
  },
  tasks: {
    // 1.10 (2026-10-23): dotazione di linea con «+» = una voce per pezzo; spunta
    //   condivisa delle voci LINEA solo a parità di titolo. Secondo livello:
    //   dentro il piatto le voci dello stesso articolo stanno sotto il suo nome.
    // 1.9 (2026-10-23): semaforo di linea come lo usa la cucina — verde = OK,
    //   giallo = voce aperta «da riprendere», rosso = FAIL «manca merce».
    // 1.8 (2026-10-22): voci LINEA / SCORTA_FRIGO / SCORTA_GELO e checklist
    //   generate (generato_da, mig 207): voci in sola lettura nel TemplateEditor,
    //   badge «dal menu», spunta condivisa per articolo, voci uscite dal menu
    //   restano solo nello storico (disattivo_at).
    // 1.7 (2026-10-19): voce di checklist collegata a una ricetta (mig 201,
    //   campo «Ricetta collegata» nel TemplateEditor). Stessa ricetta nello
    //   stesso giorno e turno = spunta condivisa tra checklist (es. gremolada
    //   ossobuco/rognone). 📖 sulla voce apre /ricette/{id}. Nome via
    //   services/ricette_lookup.py (platform, read-only).
    // 1.6 (2026-10-18): Registro attività (/tasks/registro) — chi ha fatto cosa
    //   e quando: voci spuntate, checklist chiuse, task completati. Sola lettura,
    //   nessuna migrazione. Ruoli come Report HACCP.
    // 1.5 (2026-10-04): voci padre con sotto-voci (mig 182, campo «Voce padre»
    //   nel TemplateEditor); il padre si spunta da solo, toccarlo spunta tutte.
    //   Oggi (Cucina iPhone): scadute non più spuntabili (prima HTTP 400 muto),
    //   errori col messaggio del backend. Duplica copia anche ubicazione_id.
    version: "1.10",
    label: "Task Manager",
    status: "beta",
    color: "blue",
  },
  pratiche: {
    // 1.3 (2026-11-06): il pagamento delle uscite collegate (rate comprese) chiude la pratica —
    //   controllo ogni N minuti (pratiche_config.controllo_pagamenti_minuti, 10), riapertura se
    //   annullato, notifica se era chiusa a mano. Tabella pratiche_pagamenti_visti al boot.
    // 1.2 (2026-11-02): SEZIONI scelte da Marco (chip con conteggi, filtro,
    //   modale «Sezioni e atti»), campi del debito (tipo d'atto col gradino,
    //   riferimento, periodo, dovuto, residuo; ogni cambio resta nella storia),
    //   «in attesa di mezzi» con data di revisione e «Rivista», rate della
    //   rateizzazione collegata nella scheda. Schema al boot con backup.
    // 1.1 (2026-10-08): strumenti per il connettore MCP (M.K); messaggio
    //   «Per chiudere serve l'esito» al posto di quello ridondante.
    // 1.0 (2026-10-08): nascita. Elenco Scadute / Tocca a me / Tocca a loro,
    //   scheda con storia dei passi, nuovo passo (stato, termine, allegato),
    //   collegamenti manuali ad altri moduli, avviso pratiche_termini.
    version: "1.3",
    label: "Pratiche",
    status: "beta",
    color: "blue",
  },
  comande: {
    // 2.6 (2026-11-30): Comanda → TheFork. Dal 30/11 il Planning manda a TheFork anche i walk-in (Prenotazioni 2.72): un tavolo
    //   aperto qui con «Walk-in», un cliente o un cliente nuovo ci finiva pure lui, anche di prova, e «Annulla conto» non lo
    //   ritirava più (riprodotto sul banco col codice vero e TheFork finto). Ora in Impostazioni c'è «Chi si siede senza
    //   prenotazione occupa il posto anche su TheFork» (comande_config.prenotazioni_thefork, NASCE SPENTO: la Comanda è in
    //   prova): spento la prenotazione nasce «solo TRGB», acceso va come dal Planning. «Annulla conto» / «Nessuno al tavolo»:
    //   il walk-in mai arrivato a TheFork sparisce, quello arrivato viene cancellato anche là (in TRGB resta fra le
    //   cancellate); se TheFork non risponde, avviso sul conto. prenotazioni_giorno_service 1.2 (anche: ricontrollo della
    //   vendita online dopo ogni scrittura). Nessuna migrazione. Non provato con TheFork vero.
    // 2.5 (2026-11-30): schermo cucina — la cucina segna PRONTA l'uscita intera (tasto verde sul foglietto, «non è pronta»
    //   per ripensarci); la sala lo vede sul conto («PRONTA 21:03» sull'uscita) e sui Tavoli («Uscita 2 di 3 · PRONTA»);
    //   «Attendi» lo azzera. «Nascondi» toglie un foglietto dallo schermo, «Archivio (n)» lo ripesca; un foglietto nascosto
    //   torna da solo se alla cucina arriva altro (comanda, vai, sollecito, annulla). Decisioni di Marco del 30/11.
    //   Colonne comande_uscite.pronta_at/da e tabella comande_schermo_nascosti al boot (nessuna migrazione numerata).
    // 2.4 (2026-11-24): SCHERMO CUCINA in prova (/comande/schermo, voce «🖥️ Schermo cucina»): pagina a tutto schermo
    //   per un iPad in cucina, un foglietto per tavolo aperto scritto come il foglio stampato (tavolo, coperti, allergie,
    //   «VA ADESSO», «attende», sollecito, ANNULLA), scelta di Marco fra tre prove («deve ricordare molto il foglietto»).
    //   Sola lettura: niente «pronta» (da decidere). Rilegge ogni 10 s, «NUOVO»/«CAMBIATO» finché non si tocca.
    //   Servizio comande_schermo, GET /comande/schermo/. Nessuna tabella nuova.
    // 2.3 (2026-11-24): le comande ESCONO SULLE STAMPANTI (ponte di stampa, mattone M.M). Foglio di cucina scelto da Marco
    //   sulle tavole (ossatura di iPratico + «PROVA - NON PREPARARE», coperti in testa, allergie del tavolo, fascia nera
    //   sull'uscita che va, nome tagliato alla virgola; sulle chiamate «ANNULLA» al posto di «STORNO»), provato su carta.
    //   Un invio nasce «in stampa» se il suo reparto ha una stampante accesa; Invii dice com'è andata e ha «Ristampa»;
    //   Tavoli e Invii avvisano se la stampa è ferma. Impostazioni › Stampa: token del ponte, stampanti (nascono spente),
    //   tempi, foglio di prova, stampante di ogni reparto. Colonne comande_invii.stampa_* e comande_reparti.stampante al
    //   boot (solo ADD COLUMN), nessuna migrazione numerata.
    // 2.2 (2026-11-24): tutto lo schermo su iPad e telefono (Marco: «ottimizza lo spazio»): Tavoli senza titolo, griglia
    //   fitta (31 tavoli in una schermata di iPad, 3 colonne su telefono), conto con testata su una riga e pannelli alti
    //   fino in fondo (useAltezzaRestante misura la pagina vera), «Invia comanda» sempre a vista. «Batti qui» → «⋯» su ogni
    //   uscita con «＋ Aggiungi qui». Chi è al tavolo anche senza prenotazione: walk-in, cliente (ricerca), cliente nuovo,
    //   altro prenotato; e Prenotazioni SEGUE il conto (anche in prova): «Seduto» sul tavolo del conto, prenotazione
    //   «Walk-in» di oggi, «Completata» alla chiusura, tutto com'era con «Annulla conto» / «Nessuno al tavolo». Scritture
    //   fatte con le funzioni del Planning (prenotazioni_giorno_service 1.1); interruttore «Aggiorna Prenotazioni» in
    //   Impostazioni. Tre colonne comande_conti.pren_* al boot (solo ADD COLUMN), nessuna migrazione numerata.
    // 2.1 (2026-11-24): il tavolo si lega alla prenotazione (Marco: «sul tavolo posso linkare la persona che ha la
    //   prenotazione»). Tavoli: quelli prenotati nel turno dicono ora, nome e coperti (elenco e mappa); all'apertura
    //   si sceglie chi è al tavolo (una sola prenotazione possibile = già proposta, coi suoi coperti). Conto: scheda
    //   con nome, ora, allergie in evidenza e note; «Cambia» / «Togli il collegamento». Le prenotazioni si leggono dal
    //   servizio platform nuovo prenotazioni_giorno_service: in Prenotazioni NON si scrive niente (stato invariato).
    //   Colonna comande_conti.ospite al boot (solo ADD COLUMN), nessuna migrazione numerata.
    // 2.0 (2026-11-24): «vai e attendi», come lavora l'osteria su iPratico (studio §5 e §8, screen e scontrini mandati
    //   da Marco): uscite libere numerate da 1; «Invia comanda» manda tutto, la prima uscita va e le altre attendono;
    //   «Vai con la preparazione», «Attendi» e «Invia sollecito» per uscita (tabella comande_uscite, comande_invii.azione);
    //   tasti rapidi con la loro uscita (stuzzico 1, pane 2). Conto a ELENCO, scelto da Marco fra le due schermate
    //   disegnate («la tessera ha senso quando ci sono le foto dei piatti»): catalogo a sinistra, comanda per uscite a
    //   destra, su telefono si alternano. Tavoli: a che uscita è ogni tavolo e da quanto, «Miei», MAPPA della sala con le
    //   forme della piantina di Prenotazioni («su iPratico non c'è una mappa, è un limite»), «Sposta» su un altro tavolo.
    //   Tabella e colonne al boot (solo ADD COLUMN), nessuna migrazione numerata.
    // 1.1 (2026-11-24): come si lavora oggi in cassa (studio docs/studio_ipratico_comanda.md, «sistema quello che
    //   hai già capito» di Marco): il coperto entra in conto da solo all'apertura e segue i coperti, con l'omaggio;
    //   tasti rapidi a 0 € in cima al conto («Stuzzico», «Pane») che avvisano la cucina; i Calici sono le bottiglie
    //   in mescita di TRGB (BOTTIGLIA_APERTA), non più i soli vini con VENDITA_CALICE. Tabella comande_tasti_rapidi
    //   al boot, nessuna migrazione numerata; valori dell'osteria in locali/tregobbi/seeds/comande.json.
    // 1.0 (2026-11-24): nascita, IN PROVA finché non c'è la Cassa (Marco). Tavoli per sala con apertura e
    //   coperti, conto del tavolo con righe per uscita (Subito, 1ª…), catalogo letto da TRGB (carta del momento,
    //   degustazioni, piatti del giorno, Menù Business, vini a bottiglia e calice, Carta Bevande, menu template),
    //   prezzo libero e fuori carta, invio ai reparti (cucina, sala), «Via la Nª», storno con motivo, pagina Invii
    //   (quello che il ponte stamperà), Impostazioni (uscite, reparti, gruppo → reparto). DB comande.sqlite3 al boot.
    version: "2.6",
    label: "Comanda",
    status: "alpha",
    color: "orange",
  },
  haccp: {
    version: "1.0",
    label: "Report HACCP",
    status: "alpha",
    color: "orange",
  },
  home: {
    // 4.4 (2026-11-20): «Il turno» — nome del cliente → scheda cliente, orario → la prenotazione nel Planning,
    //   «📅 Prenotazioni» → Planning del giorno. Link solo a chi vede la pagina (clienti › lista, modulo prenotazioni).
    // 4.3 (2026-11-06): «I miei turni» diventa widget condiviso (MieiTurniCard) ed entra in tutte
    //   le Home (admin/capo sala, sala, sommelier, cucina); sparisce se l'utente non è collegato a un dipendente.
    // 4.2 (2026-11-05): il ruolo sommelier atterra su HomeSommelier (come sala → DashboardSala);
    //   tasti di default del sommelier: Cantina mobile, Cantina Vini, Ordini, Fatture, Carta, Vendite.
    // 4.1 (2026-11-05): Incasso ieri e Coperti del mese solo ad admin e capo sala (flag
    //   mostra_numeri_cassa da /dashboard/home); Home per ruolo protetta con M.G solo_admin();
    //   SelezioniCard/MacellaioCard/SalumiCard/FormaggiCard archiviate come _legacy.
    // 4.0 (2026-11-04): proposta B (docs/revisione_home_2026-11-04.md) — card unica
    //   «Il turno» (TurnoCard: prenotazioni + Lavagna + selezioni + eventi, tab sul
    //   turno in corso), striscia in testa con azioni rapide e incasso/coperti, a
    //   destra Preventivi e To-do. Stessa card in DashboardSala (+ Calici). Ricarica
    //   automatica ogni 3 minuti (useAutoRefresh, /dashboard/home?lieve=1).
    // 3.8 (2026-10-23): griglia a 3 colonne con minmax(0,…) — su iPad in
    //   orizzontale (1024px) la colonna centrale si allargava col contenuto
    //   e spingeva fuori schermo le azioni rapide. Stesso fix in DashboardSala.
    // 3.7 (2026-07-27): widget Bacheca sostituito da "La Lavagna" — briefing
    // di servizio auto-composto (coperti, tavoli da segnalare, selezioni,
    // turni, task) + nota del turno a frizione zero + strato eventi che
    // assorbe la vecchia card Alert. Stesso widget anche in DashboardSala,
    // dove il ruolo sala lo vede in sola lettura.
    version: "4.4",
    label: "Home",
    status: "beta",
    color: "blue",
  },
  cartaCredito: {
    // Sub-modulo banca — sub-modulo COMPLETO end-to-end con CC.5.b
    // (2026-06-02 notte): vista riepilogo mensile spese carta per categoria.
    // Endpoint GET /banca/carta/riepilogo con mappa MCC→categoria hardcoded
    // (ALIMENTARI/TRASPORTI/SOFTWARE/ALBERGHI/RISTORANTI/FINANZIARI/SERVIZI/VARIE).
    // Nuova pagina CartaRiepilogoPage.jsx con filtri carta+range, 4 stat
    // card, bar chart stacked per categoria (recharts), tabella mesi×cat
    // con riga totali. Bottone "📊 Riepilogo mensile" in CartaCreditoPage.
    //
    // CC.6 (2026-06-13): fix coerenza carta vs CC bancario. 4 endpoint
    // banca escludono pseudo-mov carta dal saldo (filtro EXCLUDE_CARTA_SQL).
    // /banca/cross-ref include is_carta + match_uscita_id (LEFT JOIN
    // cg_uscite). BancaCrossRef: toggle "💳 Mostra movimenti carta", badge
    // "💳 carta" sulle righe carta, chip "🔗 Già su CG #N" se matchato A.
    //
    // CC.6.fix (2026-06-13 notte): hotfix LEFT JOIN duplicava i movimenti
    // multi-link (es. mov #1416 con 6 uscite CG appariva 6 volte). Sostituito
    // con subquery scalari LIMIT 1 + GROUP_CONCAT/COUNT per portare aggregato.
    // Aggiunto badge "CC *XXXX" (multi-conto ready) accanto al badge carta.
    // Chip "Già su CG" mostra "+M altre" se count > 1.
    //
    // CC.7 (2026-06-13 notte): "Chiudi senza fattura" — bottone nei tab
    // "senza"/"parcheggiati" che crea cg_uscite (tipo_uscita='SPESA_NON_FATTURATA',
    // stato='PAGATO') + marca riconciliazione_chiusa. Reversibile via riapri.
    // 2 endpoint POST/DELETE /cross-ref/chiudi-senza-fattura/{id}.
    // v1.9 (2026-10-02): parser PDF accetta righe senza MCC (QUOTA ANNUA) e storni "16,44-" (importo positivo, esclusi da automatch).
    // v1.10 (2026-10-02): ricerca manuale nel modale Cerca senza vincolo metodo=CARTA/tolleranze, anche per importo.
    // v1.11 (2026-10-02): fix TextInput ricerca Cerca (onChange riceve il valore); candidati anche uscite NULL non pagate scadute; tolleranza commissione (mig 178) + nota al link.
    version: "1.11",
    label: "Carta di Credito",
    status: "beta",
    color: "blue",
  },
  sistema: {
    // 6.35 (2026-12-12): mig 270 — clienti_prenotazioni.menu_testo / menu_prezzo: il menù messo a mano su una prenotazione (prenotazioni 2.86).
    // 6.34 (2026-12-11): mig 269 — fe_fatture.sconto_merce: la merce a titolo di sconto (righe SC + N1 dell'XML) esce dal totale da pagare e dall'imponibile (fatture 3.7).
    // 6.33 (2026-12-11): mig 268 — allegati delle bozze di posta: tabelle email_bozze_allegati e email_caricamenti (email.sqlite3), email_allegati_service (M.D), connettore 1.33
    // 6.32 (2026-12-11): mig 267 — dipendenti.data_dimissione + dimessi_mesi_buste_paga: l'utente di un dipendente dimesso vede solo le sue buste paga per N mesi, poi non entra (accesso_dimessi.py, in get_current_user).
    // 6.31 (2026-12-11): connettore 1.31 — accessi esterni (un servizio che non è Claude: nome, livello, aree, revoca) e registro di ogni chiamata; tabelle connettore_accessi e connettore_registro al boot, nessuna migrazione. Impostazioni › 🔌 Connettore (solo superadmin): chi è collegato, nuovo accesso, revoca, registro.
    // 6.30 (2026-12-11): mig 266 — clienti_comunicazioni, clienti_comunicazioni_chi, clienti_recapiti (registro delle comunicazioni col cliente).
    // 6.28 (2026-12-04): mig 264 — turni_ore_mese + turni_ore_mese_correzioni («Ore del mese» per lo studio paghe) e festivi in dipendenti_settings.
    // 6.29 (2026-12-08): mig 265 — occasione «Gourmantico» sulle prenotazioni vecchie che l'avevano solo in nota.
    // 6.27 (2026-12-03): mig 263 — email_posta_stati (stato degli scambi di posta: da guardare / tocca a me / aspetto loro / chiusa).
    // 6.26 (2026-12-02): mig 262 — email_posta_gestite («✓ Gestita» sulle mail delle altre caselle); sotto-modulo nuovo clienti/posta_pec.
    // 6.25 (2026-12-02): sotto-modulo nuovo clienti/posta_mia («Posta · casella personale») — caselle di posta legate a un utente. Nessuna migrazione.
    // 6.24 (2026-11-30): mig 261 — clienti_prenotazioni.provenienza (da dove arriva chi prenota dal widget).
    // 6.23 (2026-11-29): mig 260 — clienti_impostazioni.rubrica_giorni_prenotazione (in rubrica anche chi ha una prenotazione).
    // 6.22 (2026-11-29): mig 259 — prenotazioni_menu_giorni + clienti_prenotazioni.menu_template_id / menu_nome (menù particolari).
    // 6.21 (2026-11-28): mig 257 — clienti_prenotazioni.pax_thefork (ultime persone dette da TheFork); mig 258 — prenotazioni_config.secondo_turno_cena.
    // 6.20 (2026-11-28): mig 256 — clienti_prenotazioni.ora_thefork (ora mandata a TheFork se quella vera è già passata); mig 255 (email di servizio col numero).
    // 6.19 (2026-11-27): mig 254 — clienti_prenotazioni.stato_thefork (ultimo stato detto da TheFork).
    // 6.18 (2026-11-27): mig 253 — template_wa_reminder: «per domani» → «per {quando}».
    // 6.17 (2026-11-26): mig 252 — clienti_prenotazioni.reminder_at (ora del tocco su «Riconferma su WhatsApp»).
    // 6.16 (2026-11-26): mig 251 — tolto il passaggio Seduto → Al conto; le prenotazioni rimaste «Al conto» → «Completata».
    // 6.15 (2026-11-26): mig 250 — clienti_prenotazioni.riconfermata_at («Confermato»), etichetta «Prenotato» per RECORDED,
    //   passi all'indietro in prenotazioni_stati_transizioni.
    // 6.14 (2026-11-26): mig 249 — clienti_prenotazioni.durata_min (durata propria di una prenotazione, NULL = regola del turno).
    // 6.13 (2026-11-26): mig 248 — cucina_produzioni e cucina_produzioni_persone: registro delle produzioni e codice
    //   lotto a 6 caratteri (data, persona, numero produzione, leggibili solo da TRGB). Sotto-modulo nuovo
    //   ricette/produzioni nella matrice Moduli. Chiave dei codici fra i dati del locale (lotto_chiave.json).
    // 6.12 (2026-11-26): mig 247 — il form «Nuova prenotazione» è la fonte: clienti_persone (persone della scheda),
    //   clienti_prenotazioni.persona_nome/thefork_invio*, config dell'invio a TheFork (nasce spento). Platform: app/utils/telefono.py
    //   (numeri col prefisso internazionale, elenco prefissi per paese).
    // 6.11 (2026-11-26): mig 246 — clienti_risposte_template (template di risposta ai clienti coi blocchi vivi) +
    //   servizio platform prenotazioni_posto_service («c'è posto in quel turno?» per gli altri moduli).
    // 6.10 (2026-11-24): M.A notifiche — push sui dispositivi, fase 1 (docs/spec_notifiche_push.md): notifiche_push.py
    //   (dispositivi, chiavi del locale, web push a canali), /notifiche/push/*, tabelle notifiche_dispositivi e
    //   notifiche_push_config al boot, service worker (push + tocco), riquadro «Notifiche su questo dispositivo» nel
    //   campanello. Nessuna migrazione numerata, stesso 6.10 del ponte (backend uscito nel push 85878008).
    // 6.10 (2026-11-24): mattone nuovo M.M «ponte di stampa» — ponte.sqlite3 creato al boot (stampanti, tempi, token),
    //   /ponte per il programma ponte/ponte.py che gira nella rete del locale, servizio stampa_escpos (righe → byte ESC/POS).
    //   Primo a usarlo: la Comanda (comande 2.3). Nessuna migrazione numerata.
    // 6.9 (2026-11-24): mig 245 clienti_wa_invii — messaggi WhatsApp scritti dalla pagina via YCloud (clienti 3.49).
    // 6.8 (2026-11-24): mig 244 clienti_wa_gestite («✓ Gestita» nella pagina 💬 WhatsApp) + M.G permessi 1.1:
    //   richiede_sotto_modulo / ha_sotto_modulo / ruoli_sotto_modulo, il backend segue la matrice Moduli (Posta e WhatsApp
    //   di Clienti per admin + capo sala). Stesso push del modulo comande qui sotto (un solo bump).
    // 6.8 (2026-11-24): modulo nuovo «comande» (Comanda, in prova) — comande.sqlite3 creato al boot, servizi platform
    //   catalogo_vendita (tutto ciò che si batte in sala) e tavoli_sala_service (tavoli per chi non è Prenotazioni).
    // 6.7 (2026-11-20): mig 241 — email_bozze: TRGB scrive le mail delle caselle del locale (email_scrittura_service): bozze
    //   nelle Bozze della casella o nella pagina Posta per trgb@, invio solo dopo il «manda» di Marco (SMTP della casella,
    //   copia nell'Inviata); PEC solo bozza. Connettore 1.19: posta_bozza, posta_invia, posta_bozze, posta_bozza_annulla.
    // 6.6 (2026-11-20): mig 240 — email_posta.data_origine: le mail senza intestazione Date prendono la data dal server
    //   (INTERNALDATE), quelle già lette si riparano al giro; le copie mandate da una nostra casella non sono «da rispondere».
    //   email_service 1.2: le mail in uscita da TRGB hanno ora l'intestazione Date (mancava).
    // 6.5 (2026-11-19): mig 239 — email_posta, email_posta_cursore, email_posta_giri: TRGB legge in sola lettura
    //   le altre caselle del locale (info@, prenotazioni@, la PEC…), Impostazioni › Email «📬 Altre caselle»,
    //   /email/caselle/ e /email/posta, connettore 1.17 (posta_elenco, posta_leggi).
    //   Nello stesso push, mattone nuovo: calendario chiusure unico (app/services/calendario_chiusure.py) —
    //   Turni, Prenotazioni e sito leggono le chiusure da un posto solo; chiudere un turno in TRGB lo chiude
    //   anche su TheFork (dipendenti 2.46, prenotazioni 2.37).
    // 6.4 (2026-11-16): mig 238 — clienti_rubrica_accessi + impostazioni rubrica_prefisso/rubrica_stelle_min: rubrica dei clienti sul telefono via CardDAV (clienti 3.39).
    // 6.3 (2026-11-16): mig 237 — clienti.stella_oro_tolta: i VIP di TheFork hanno la stella oro in automatico, Marco può toglierla (clienti 3.37).
    // 6.2 (2026-11-16): mig 236 — stelle e segmenti dei clienti calcolati da TRGB (clienti.stella_oro,
    //   tabella clienti_profilo, soglie in clienti_impostazioni); servizio clienti_profilo_service con
    //   ricalcolo notturno (clienti 3.36, prenotazioni 2.36).
    // 6.1 (2026-11-16): mig 235 — giorno di paga 27 → default di Impostazioni (15) per i dipendenti
    //   creati dopo la mig 118 (Nicoli, Spuri, Verderio) e i loro stipendi non pagati al 27; i nuovi
    //   dipendenti prendono il default di Impostazioni (dipendenti 2.45).
    // 6.0 (2026-11-13): mig 234 — cucina_articoli.contenuto_qta/um (contenuto del pezzo) e
    //   cucina_menu_elementi.gelo_diretto (Controllo menu, cucinaScorte 1.20).
    // 5.99 (2026-11-13): mig 233 — cucina_menu_elementi (porzioni per pezzo per piatto, «non limita»)
    //   per la pagina Cucina › Controllo menu (cucinaScorte 1.19).
    // 5.98 (2026-11-13): mig 232 — prenotazioni_stati + prenotazioni_stati_transizioni (stati e
    //   passaggi in tabella, servizio prenotazioni_stati), stati OPTION/WAITLIST, colonne
    //   tenuto_fino_al/opzione_avvisata, config opzione_giorni_default/avvisi_prenotazioni_ruoli
    //   (prenotazioni 2.34, clienti 3.32, connettore 1.14).
    // 5.97 (2026-11-13): mig 231 — menu template dei preventivi come articoli iPratico
    //   (clienti_menu_template.ipratico, clienti_impostazioni.ipratico_categoria_menu) (clienti 3.31, vini 4.17).
    // 5.96 (2026-11-13): mig 230 — posta in arrivo (M.D lettura): IMAP in sola lettura della
    //   casella del gestionale ogni 5 minuti, email.sqlite3 (email_in), abbinamento ai preventivi,
    //   /email/in, connettore 1.13 (posta_trgb_*, preventivi_senza_risposta) (clienti 3.28).
    // 5.95 (2026-11-08): mig 229 — scorte cucina tutto a movimenti + flag da_riordinare
    //   (cucinaScorte 1.15).
    // 5.94 (2026-11-06): «Vedi come» del superadmin — app/services/vedi_come.py, registro in
    //   accessi.sqlite3 (creato al boot del primo uso, nessuna migrazione numerata), durata
    //   vedi_come_minuti in auth_settings.json. vini_router/vini_cantina_tools passano da get_current_user.
    // 5.93 (2026-11-03): mig 227 — storico dei preventivi, cc/reply-to nel registro invii,
    //   motivo_cancellazione delle prenotazioni; controllo orario delle scadenze (clienti 3.24).
    // 5.92 (2026-11-03): mig 226 — vini_fe_emittenti, vini_fe_righe, vini_fe_mappa,
    //   vini_prezzi_fornitore.confronto_id; pagati portati al netto; setting vmf_fatture_dal (vini 4.5).
    // 5.91 (2026-11-02): pratiche.sqlite3 v1.1 al boot (con backup) — pratiche_sezioni,
    //   pratiche_tipi_atto, pratiche_config + colonne del debito e «in attesa di mezzi»
    //   (pratiche 1.2, connettore 1.9).
    // 5.90 (2026-11-02): mig 225 — vini_madre_fornitori + vini_prezzi_fornitore, vini
    //   multi-fornitore (vini 4.3) + soglia vmf_soglia_fattura_pct nelle impostazioni Vini.
    // 5.89 (2026-11-02): mig 224 — clienti_wa_messaggi/contatti/eventi, WhatsApp del locale in
    //   sola lettura (coexistence Meta) + strumenti MCP whatsapp_* e preventivi_inviati (server 1.8).
    //   Riallineato VERSION (era rimasto 5.87 al push 5.88).
    // 5.88 (2026-11-02): mig 223 — fe_nc_collegamenti, note di credito collegate
    //   alle fatture (Gestione Acquisti 3.4).
    // 5.87 (2026-10-30): mig 222 — ruoli capo_sala/sommelier scritti nei modules.json VERI del locale (seed + runtime in locali/<id>/data); app/data/modules.json non è letto da nessuno. Riallineato anche il campo version (era rimasto 5.85 al push 5.86).
    // 5.86 (2026-10-30): mig 221 — ruolo capo_sala (= permessi di oggi del sommelier), home_actions copiate. VERSION riallineato (era 5.78).
    // 5.85 (2026-10-29): mig 220 — cucina_articoli.scorta_min_dispensa (cucinaScorte 1.13).
    // 5.84 (2026-10-29): mig 219 — tavoli_posizioni_turno (prenotazioni 2.31).
    // 5.83 (2026-10-29): mig 218 — tavoli_unioni (prenotazioni 2.29).
    // 5.82 (2026-10-29): mig 217 — prenotazioni_config.posti_prolunga (prenotazioni 2.28).
    // 5.81 (2026-10-29): mig 216 — prenotazioni_fasce.online_modo, prenotazioni_fasce_auto, online_automatico/_giorni, tavoli.nomi_meta (prenotazioni 2.27).
    // 5.80 (2026-10-29): mig 215 — tavoli_combinazioni.prolunghe, config prolunghe_disponibili (prenotazioni 2.25).
    // 5.79 (2026-10-28): mig 214 — sale_config, sale_aperture, combinazioni posti_min/zona, regole durata (prenotazioni 2.24).
    // 5.78 (2026-10-25): mig 213 — clienti_giftcard.token_pubblico, QR sull'etichetta del
    //   buono → pagina pubblica /regalo/<chiave> (clienti 3.16).
    // 5.77 (2026-10-25): mig 212 — pranzo_settings.valore_piatto_fc, valore di vendita dei
    //   piatti del pranzo per il food cost (ricette 3.35, pranzo 1.10).
    // 5.76 (2026-10-23): mig 211 — banca_uscite_link, tranche delle uscite dirette
    //   pagate in più bonifici (Flussi di Cassa 1.23).
    // 5.75 (2026-10-23): mig 210 — modulo nuovo «sito» (visite del sito): sito.sqlite3, POST /public/sito/evento, Statistiche › Sito (statistiche 1.3), strumento MCP visite_sito_riepilogo.
    // 5.74 (2026-10-23): mig 209 — lista_spesa_items articolo_id/origine/da_confermare/confermato_* (linea L3).
    // 5.73 (2026-10-23): mig 208 — cucina_linea_elementi.linea_qta_num (dotazione di linea come numero).
    // 5.72 (2026-10-22): mig 207 — linea cucina L2: checklist generate dal menu (cucinaScorte 1.10, tasks 1.8).
    // 5.71 (2026-10-22): mig 206 — clienti_impostazioni.preventivi_email_copia (clienti 3.15).
    // 5.70 (2026-10-20): mig 205 — config prenotazioni dal sito, router pubblico /public/prenota (prenotazioni 2.20).
    // 5.69 (2026-10-20): mig 204 clienti_prenotazioni.menu_evento/preventivo_id — conferma dei
    //   preventivi con prenotazione aggiornata e avvisi a sala e cucina (clienti 3.14, prenotazioni 2.18).
    // 5.68 (2026-10-20): mig 203 — dipendenti_calendario_feed: calendario personale
    //   dei turni (.ics) per iPhone/Android, abbonamento con link segreto + file.
    // 5.67 (2026-10-20): mig 202 — linea cucina L1: cucina_articoli + recipe_id,
    //   scorta_min_frigo/gelo, qta_riordino; cucina_linea_elementi e voci extra.
    // 5.66 (2026-10-19): mig 201 — checklist_item.recipe_id: voci di checklist
    //   collegate alle ricette, spunta condivisa (Task Manager 1.7).
    // 5.65 (2026-10-19): mig 200 clienti_preventivi_invii — invio preventivi al cliente
    //   (WhatsApp testo + PDF, email col PDF) e registro invii (clienti 3.9).
    // 5.64 (2026-10-18): DB nuovo cassa_conti.sqlite3 (schema al boot, nessuna migrazione
    //   numerata) — conti chiusi da iPratico Cloud riga per riga, scarico notturno
    //   (corrispettivi 4.10).
    // 5.63 (2026-10-18): mig 199 — dipendenti_settings.pin_sezione_minuti: blocco PIN
    //   della sezione Dipendenti (SezionePinGate + POST /auth/verifica-pin + PinPad
    //   condiviso con il login). dipendenti 2.38.
    // 5.62 (2026-10-18): mig 198 — buste_paga.letta_il/letta_da: «Le mie buste paga»
    //   self-service, primo download del dipendente = letta (dipendenti 2.37).
    //   NB: VERSION era rimasto a 5.57 mentre qui si era a 5.61 → riallineati entrambi a 5.62.
    // 5.61 (2026-10-17): mig 197 — thefork_recensioni: recensioni TheFork in TRGB con
    //   risposta pubblica (prenotazioni 2.14).
    // 5.60 (2026-10-16): mig 196 — tavoli.dividibile + tavoli_divisioni: tavolo spezzato in
    //   A/B per un turno dalla mappa (prenotazioni 2.12).
    // 5.59 (2026-10-16): mig 195 — prenotazioni_fasce (+ _log): fasce orarie del servizio
    //   per giorno, vendita online scritta su TheFork (prenotazioni 2.11).
    // 5.58 (2026-10-16): mig 194 — tavoli_blocchi: «Blocca questo tavolo» per giorno e
    //   turno dalla mappa serale (prenotazioni 2.10).
    // 5.57 (2026-10-16): mig 193 — tavoli_elementi: piantina per sale (Osteria/Dehor/
    //   Veranda) copiata da TheFork Manager, rombo, elementi non prenotabili, import (prenotazioni 2.7).
    // 5.56 (2026-10-16): mig 192 — prenotazioni_config.cliente_frequente_visite: bollino
    //   cliente nel Planning, timeline sala, doppioni TheFork/a mano, clienti TheFork
    //   collegati a quelli inseriti a mano (prenotazioni 2.5).
    // 5.42 (2026-10-02): riallineamento versione di sistema, ferma a 5.41 dal
    //   01/09 nonostante mig 170→179 e una ventina di rilasci: omaggi
    //   nell'imponibile (170), Scorte & Frigoriferi + Cucina da iPhone (171),
    //   pagamenti parziali e bonifica riconciliazione (172-174), Cantina
    //   mobile in Home e invariante matrice (175-176), formaggi (177),
    //   commissioni carta (178), storico pre-estratti chiuso (179).
    //   Nessun codice nuovo in questo bump: solo VERSION + docs.
    // 5.41 (2026-09-01): M.G fase 1 + APPLICAZIONE a 37 router. Endpoint con un
    //   check di ruolo: da 200/836 (24%) a 776/836 (92%); aperti a qualsiasi
    //   ruolo autenticato da 636 a 60, e tutti e 60 sono voluti (letture di
    //   servizio, QR pubblico, chiusura cassa sala, notifiche di tutti).
    //   M.G ha ora anche `richiede_ruoli_con(getter, *ruoli)`: serve dove il
    //   token arriva in query e non nell'header (stampe con window.open,
    //   iframe carta cantina). Senza, la guardia di router mandava in 401
    //   le stampe inventario per TUTTI, admin compreso.
    //   Chiusi: banca, banca carta, CG, utenze, admin_finance, fe_import,
    //   fe_categorie, fe_proforme, FIC, statistiche, alerts, iPratico, clienti,
    //   gift card, preventivi, prenotazioni, lista spesa, ingredienti, HACCP,
    //   menu carta, le 4 scelta_* + piatti del giorno.
    //   NON toccati per decisione di Marco: modulo Vini (sala e sommelier
    //   scrivono davvero) e chiusure_turno (la chiusura di cassa serale la fa
    //   la sala — sta in un router SEPARATO da admin_finance nonostante il
    //   prefisso quasi identico /admin/finance/shift-closures).
    //   Selezioni: lettura + toggle venduto a sala/sommelier, scritture alla
    //   cucina; ZonaPanel nasconde i bottoni (nuovo isCucinaWriterRole).
    //   M.G fase 1 — app/services/permessi.py, guardie di
    //   ruolo riutilizzabili (richiede_ruoli/solo_admin/verifica_ruoli/
    //   ha_ruoli). superadmin implicito dove c'e' admin, nomi ruolo validati
    //   all'import (un typo fa fallire il boot, non apre una porta).
    //   Chiusi i 3 endpoint PUBBLICI trovati dall'audit: /foodcost/ingredienti
    //   e /foodcost/ingredient/{id} (listino costi fornitori, senza token) +
    //   /menu/ legacy, ora admin e deprecated. Vedi docs/audit_permessi_2026-09-01.md.
    //   NB: il file VERSION era rimasto a 5.39 mentre qui c'era 5.40 — riallineati.
    // 5.40 (2026-08-03): canale email configurabile dal gestionale
    //   (Impostazioni Sistema → Email), password cifrata, .env come fallback.
    // 5.46 (2026-10-08): mattone M.K — connettore MCP di claude.ai su /mcp
    //   (OAuth 2.1 con utente e PIN TRGB, solo admin), strumenti pratiche,
    //   connettore.sqlite3 (schema al boot). Doc: docs/connettore_mcp.md.
    // 5.55 (2026-10-16): mig 191 — fe_categorie/fe_sottocategorie.spalmatura_mesi_default
    //   + spalmatura_valida_dal: spalmatura di default per categoria nel CE
    //   (fatture 3.3, controlloGestione 2.28).
    // 5.54 (2026-10-16): mig 190 — f24_deleghe + cg_uscite.allegato_url: F24 paghe
    //   nello Scadenzario (rate dall'import ELAB / F24), parser F24 v1.1
    //   (controlloGestione 2.27, dipendenti 2.36).
    // 5.53 (2026-10-16): mig 189 — prenotazioni_thefork_eventi, integrazione TheFork
    //   B2B API: webhook pubblico /prenotazioni/thefork/webhook?token=…, registro
    //   eventi, sezione TheFork in Impostazioni Prenotazioni (prenotazioni 2.3).
    // 5.52 (2026-10-16): mig 188 — dipendenti_candidati, sotto-modulo Candidati
    //   (/dipendenti/candidati, solo admin), strumenti MCP candidati (dipendenti 2.35).
    // 5.51 (2026-10-16): mig 187 — preventivi: prezzo «a corpo» per menu (doppio vino
    //   escluso/incluso), menu scelto dal cliente, stagione sui menu template (clienti 3.2).
    // 5.50 (2026-10-10): mig 186 — bevande_sezioni.ipratico, Carta Bevande su iPratico (vini 3.98).
    // 5.49 (2026-10-10): mig 185 — calcolo prezzo su amari_liquori (vini 3.96).
    // 5.48 (2026-10-10): mig 184 — bevande_voci.accisa_bottiglia (vini 3.95).
    // 5.47 (2026-10-10): mig 183 — carta bevande: costo_bottiglia/bottiglia_cl/
    //   dose_cl sulle voci e calcolo_prezzo sulle sezioni (vini 3.94).
    // 5.45 (2026-10-08): modulo nuovo «pratiche» — pratiche.sqlite3 (schema al
    //   boot, niente migrazione numerata), router /pratiche (solo admin),
    //   checker M.F pratiche_termini, card Home. Doc: docs/modulo_pratiche.md.
    // 5.44 (2026-10-04): mig 182 — checklist_item.gruppo: voce padre con
    //   sotto-voci nelle checklist (Task Manager 1.5, Linea Antipasti).
    // 5.43 (2026-10-04): mig 180 — edizione Menu Carta «Autunno 2026» (ott-nov-dic)
    //   [locale:tregobbi], seed da PDF, traduzioni copiate per le voci invariate;
    //   mig 181 — traduzioni EN/FR/ES/DE/UK delle voci nuove.
    version: "6.35",
    label: "Sistema",
    status: "stabile",
    color: "green",
  },
};

export default MODULE_VERSIONS;

// Componente badge versione riutilizzabile
export function VersionBadge({ modulo, className = "" }) {
  const m = MODULE_VERSIONS[modulo];
  if (!m) return null;

  const statusColors = {
    stabile: "bg-green-100 text-green-700 border-green-300",
    beta: "bg-blue-100 text-blue-700 border-blue-300",
    alpha: "bg-yellow-100 text-yellow-700 border-yellow-300",
    dev: "bg-red-100 text-red-700 border-red-300",
  };

  return (
    <span className={`inline-flex items-center gap-1.5 text-xs font-mono border rounded-full px-2 py-0.5 ${statusColors[m.status] || statusColors.dev} ${className}`}>
      v{m.version}
      {m.status !== "stabile" && (
        <span className="font-sans font-semibold uppercase tracking-wider" style={{ fontSize: "0.6rem" }}>
          {m.status}
        </span>
      )}
    </span>
  );
}
