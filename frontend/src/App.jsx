// @version: v5.3 — striscia «Vedi come» + logout che la chiude (2026-11-06)
// v5.2-lazy-routes — code-splitting per modulo via React.lazy + Suspense
// App principale — Routing TRGB Gestionale Web

import React, { useState, lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route, Navigate, useParams } from "react-router-dom";

// Eager: necessari al primo paint (login, header, guardie, error/toast, auto-update)
import Login from "./pages/Login";
import Home from "./pages/Home";
import Header from "./components/Header";
import ProtectedRoute from "./components/ProtectedRoute";
import ModuleRedirect from "./components/ModuleRedirect";
import ErrorBoundary from "./components/ErrorBoundary";
import SezionePinGate from "./components/SezionePinGate";
import { dimenticaDestinazione } from "./utils/dopoLogin";
import AccessoQ from "./pages/AccessoQ";
import TrgbLoader from "./components/TrgbLoader";
import { ToastProvider } from "./components/Toast";
import { VediComeStriscia } from "./components/VediCome";
import { chiudiPerLogout } from "./utils/vediCome";
import useUpdateChecker from "./hooks/useUpdateChecker";

// --- Lazy: pagine modulo (chunk on-demand, raggruppati per cartella in vite.config) ---

// GESTIONE VINI
// Nota: CartaVini e CartaSezioneEditor sono importati staticamente da CartaBevande
// (sono pannelli interni della shell), quindi non servono lazy qui.
const CartaBevande = lazy(() => import("./pages/vini/CartaBevande"));
const CartaAnteprima = lazy(() => import("./pages/vini/CartaAnteprima"));
// PUBBLICA: pagina cliente accessibile da QR — sessione 58 fase 2
const CartaClienti = lazy(() => import("./pages/public/CartaClienti"));
const CartaMenuPubblica = lazy(() => import("./pages/public/CartaMenuPubblica"));
const Prenota = lazy(() => import("./pages/public/Prenota"));
// PUBBLICA: pagina del QR sull'etichetta della gift card (2026-10-25)
const Regalo = lazy(() => import("./pages/public/Regalo"));
// STAFF: vista sommelier (loggata) — sessione 58 fase 2 iter 5
// 2026-10-20: CartaStaff (vista sommelier) tolta dal modulo Vini — file archiviato, route → Carta.
// V.9 fase 1 (2026-08-03): "Cantina da iPhone" — finder mobile + scheda mobile read-only.
const CantinaMobile = lazy(() => import("./pages/vini/CantinaMobile"));
// Etichette QR bottiglie per Brother QL-820NWB (2026-10-06)
const EtichetteVini = lazy(() => import("./pages/vini/EtichetteVini"));
const ViniVendite = lazy(() => import("./pages/vini/ViniVendite"));
const ViniImpostazioni = lazy(() => import("./pages/vini/ViniImpostazioni"));
// S2 cutover (2026-05-18): Cantina classica deprecata. Le route legacy
// /vini/magazzino/* vengono redirette a /vini/v2/*. I file restano nel repo
// con suffisso _legacy come archivio (cancellati post-cutover stabile).
const DashboardVini = lazy(() => import("./pages/vini/DashboardVini"));
const OrdiniVini = lazy(() => import("./pages/vini/OrdiniVini"));
const FattureVini = lazy(() => import("./pages/vini/FattureVini"));
const ListiniVini = lazy(() => import("./pages/vini/ListiniVini"));
// V.6+V.7+V.8 — Modulo "Cantina 2" (test parallelo read-only sulle tabelle _v2)
const GestioneVino2 = lazy(() => import("./pages/vini/v2/GestioneVino2"));
// M2.5-arch — Hub Anagrafiche Vini (produttori, distributori, denominazioni, vitigni, madre)
const AnagraficheHub = lazy(() => import("./pages/vini/anagrafiche/AnagraficheHub"));

// RICETTE & FOOD COST
const RicetteNuova = lazy(() => import("./pages/ricette/RicetteNuova"));
const RicetteArchivio = lazy(() => import("./pages/ricette/RicetteArchivio"));
const RicetteDettaglio = lazy(() => import("./pages/ricette/RicetteDettaglio"));
const RicetteModifica = lazy(() => import("./pages/ricette/RicetteModifica"));
const RicetteIngredienti = lazy(() => import("./pages/ricette/RicetteIngredienti"));
const RicetteIngredientiPrezzi = lazy(() => import("./pages/ricette/RicetteIngredientiPrezzi"));
const RicetteMatching = lazy(() => import("./pages/ricette/RicetteMatching"));
const RicetteDashboard = lazy(() => import("./pages/ricette/RicetteDashboard"));
const DashboardCucina = lazy(() => import("./pages/cucina/DashboardCucina"));
const ListaSpesa = lazy(() => import("./pages/cucina/ListaSpesa"));
const CucinaPiatti = lazy(() => import("./pages/cucina/CucinaPiatti"));
// Produzioni e codice lotto (2026-11-26, mig 248)
const CucinaProduzioni = lazy(() => import("./pages/cucina/CucinaProduzioni"));
const CucinaControlloMenu = lazy(() => import("./pages/cucina/CucinaControlloMenu"));
// «Cucina da iPhone» — 4 tab Oggi/Scorte/Frigo/Spesa (2026-09-07, gemella di CantinaMobile)
const CucinaMobile = lazy(() => import("./pages/cucina/CucinaMobile"));
const RicetteSettings = lazy(() => import("./pages/ricette/RicetteSettings"));
const RicetteImport = lazy(() => import("./pages/ricette/RicetteImport"));
const MenuCartaElenco = lazy(() => import("./pages/cucina/MenuCartaElenco"));
const MenuCartaDettaglio = lazy(() => import("./pages/cucina/MenuCartaDettaglio"));
const PranzoMenu = lazy(() => import("./pages/pranzo/PranzoMenu"));
const PranzoVista = lazy(() => import("./pages/pranzo/PranzoVista"));

// VENDITE
const ChiusuraTurno = lazy(() => import("./pages/admin/ChiusuraTurno"));
const ChiusureTurnoLista = lazy(() => import("./pages/admin/ChiusureTurnoLista"));
const CorrispettiviImport = lazy(() => import("./pages/admin/CorrispettiviImport"));
const CorrispettiviGestione = lazy(() => import("./pages/admin/CorrispettiviGestione"));
const CorrispettiviDashboard = lazy(() => import("./pages/admin/CorrispettiviDashboard"));
const CorrispettiviRiepilogo = lazy(() => import("./pages/admin/CorrispettiviRiepilogo"));

// ACQUISTI / FATTURE
const FattureImport = lazy(() => import("./pages/admin/FattureImport"));
const FattureDashboard = lazy(() => import("./pages/admin/FattureDashboard"));
const FattureFornitoreDettaglio = lazy(() => import("./pages/admin/FattureFornitoreDettaglio"));
const FattureElenco = lazy(() => import("./pages/admin/FattureElenco"));
const FattureDettaglio = lazy(() => import("./pages/admin/FattureDettaglio"));
const FattureFornitoriElenco = lazy(() => import("./pages/admin/FattureFornitoriElenco"));
const FattureInCloud = lazy(() => import("./pages/admin/FattureInCloud"));
const FattureImpostazioni = lazy(() => import("./pages/admin/FattureImpostazioni"));
const FattureProformeElenco = lazy(() => import("./pages/admin/FattureProformeElenco"));

// DIPENDENTI
const DipendentiAnagrafica = lazy(() => import("./pages/dipendenti/DipendentiAnagrafica"));
const DipendentiTurni = lazy(() => import("./pages/dipendenti/DipendentiTurni"));
const FoglioSettimana = lazy(() => import("./pages/dipendenti/FoglioSettimana"));
const VistaMensile = lazy(() => import("./pages/dipendenti/VistaMensile"));
const OreDelMese = lazy(() => import("./pages/dipendenti/OreDelMese"));
const PerDipendente = lazy(() => import("./pages/dipendenti/PerDipendente"));
const MieiTurni = lazy(() => import("./pages/dipendenti/MieiTurni"));
const MieBustePaga = lazy(() => import("./pages/dipendenti/MieBustePaga"));
const TodoBoard = lazy(() => import("./pages/TodoBoard"));
// PRATICHE — modulo pratiche (2026-10-08), solo admin/superadmin
const PraticheElenco = lazy(() => import("./pages/pratiche/PraticheElenco"));
const PraticaScheda = lazy(() => import("./pages/pratiche/PraticaScheda"));
// COMANDA — modulo comande (2026-11-24), in prova finché non c'è la Cassa
const ComandeTavoli = lazy(() => import("./pages/comande/ComandeTavoli"));
const ComandeConto = lazy(() => import("./pages/comande/ComandeConto"));
const ComandeInvii = lazy(() => import("./pages/comande/ComandeInvii"));
const ComandeSchermo = lazy(() => import("./pages/comande/ComandeSchermo"));
const ComandeImpostazioni = lazy(() => import("./pages/comande/ComandeImpostazioni"));
const GestioneReparti = lazy(() => import("./pages/dipendenti/GestioneReparti"));
const DipendentiImpostazioni = lazy(() => import("./pages/dipendenti/DipendentiImpostazioni"));
const DipendentiCosti = lazy(() => import("./pages/dipendenti/DipendentiCosti"));
const DipendentiBustePaga = lazy(() => import("./pages/dipendenti/DipendentiBustePaga"));
const DipendentiScadenze = lazy(() => import("./pages/dipendenti/DipendentiScadenze"));
const DipendentiCandidati = lazy(() => import("./pages/dipendenti/DipendentiCandidati"));
const DashboardDipendenti = lazy(() => import("./pages/dipendenti/DashboardDipendenti"));
const Intermittenti = lazy(() => import("./pages/dipendenti/Intermittenti"));

// CLIENTI / CRM
const ClientiLista = lazy(() => import("./pages/clienti/ClientiLista"));
const ClientiScheda = lazy(() => import("./pages/clienti/ClientiScheda"));
const ClientiDashboard = lazy(() => import("./pages/clienti/ClientiDashboard"));
const ClientiPreventivi = lazy(() => import("./pages/clienti/ClientiPreventivi"));
const ClientiPreventivoScheda = lazy(() => import("./pages/clienti/ClientiPreventivoScheda"));
const ClientiGiftCard = lazy(() => import("./pages/clienti/ClientiGiftCard"));
const ClientiPosta = lazy(() => import("./pages/clienti/ClientiPosta"));
const ClientiWhatsAppChat = lazy(() => import("./pages/clienti/ClientiWhatsAppChat"));
const ClientiImport = lazy(() => import("./pages/clienti/ClientiImport"));
const ClientiDuplicati = lazy(() => import("./pages/clienti/ClientiDuplicati"));
const ClientiMailchimp = lazy(() => import("./pages/clienti/ClientiMailchimp"));
const ClientiImpostazioni = lazy(() => import("./pages/clienti/ClientiImpostazioni"));

// PRENOTAZIONI
const PrenotazioniPlanning = lazy(() => import("./pages/prenotazioni/PrenotazioniPlanning"));
const PrenotazioniSettimana = lazy(() => import("./pages/prenotazioni/PrenotazioniSettimana"));
const PrenotazioniImpostazioni = lazy(() => import("./pages/prenotazioni/PrenotazioniImpostazioni"));
const PrenotazioniArchivio = lazy(() => import("./pages/prenotazioni/PrenotazioniArchivio"));
const PrenotazioniRecensioni = lazy(() => import("./pages/prenotazioni/PrenotazioniRecensioni"));
const TavoliEditor = lazy(() => import("./pages/prenotazioni/TavoliEditor"));
const TavoliMappa = lazy(() => import("./pages/prenotazioni/TavoliMappa"));
const PrenotazioniMese = lazy(() => import("./pages/prenotazioni/PrenotazioniMese"));
const PrenotazioniServizio = lazy(() => import("./pages/prenotazioni/PrenotazioniServizio"));

// CUCINA (MVP checklist + task)
// SceltaMacellaio appartiene semanticamente al modulo "ricette" ma il file
// vive ancora in pages/tasks/ per retrocompatibilita' (era in pages/cucina/).
// Spostarlo in pages/ricette/ e' un follow-up cosmetico di Phase C.
const SceltaMacellaio = lazy(() => import("./pages/tasks/SceltaMacellaio"));
const SceltaSalumi = lazy(() => import("./pages/tasks/SceltaSalumi"));
const SceltaFormaggi = lazy(() => import("./pages/tasks/SceltaFormaggi"));

// SELEZIONI DEL GIORNO (modulo unico — macellaio/pescato/salumi/formaggi via :zona)
const SelezioniDelGiorno = lazy(() => import("./pages/selezioni/SelezioniDelGiorno"));
// Task Manager (ex-Cucina, rinominato Phase B sessione 46)
const TasksHome = lazy(() => import("./pages/tasks/TasksHome"));
const TasksAgendaGiornaliera = lazy(() => import("./pages/tasks/AgendaGiornaliera"));
const TasksReportHACCP = lazy(() => import("./pages/tasks/ReportHACCP"));
const TasksRegistro = lazy(() => import("./pages/tasks/RegistroAttivita"));
const TasksAgendaSettimana = lazy(() => import("./pages/tasks/AgendaSettimana"));
const TasksInstanceDetail = lazy(() => import("./pages/tasks/InstanceDetail"));
const TasksTemplateList = lazy(() => import("./pages/tasks/TemplateList"));
const TasksTemplateEditor = lazy(() => import("./pages/tasks/TemplateEditor"));
const TasksTaskList = lazy(() => import("./pages/tasks/TaskList"));

// COMUNICAZIONI + CAMBIO PIN + IMPOSTAZIONI SISTEMA
const Comunicazioni = lazy(() => import("./pages/Comunicazioni"));
const CambioPIN = lazy(() => import("./pages/CambioPIN"));
const ImpostazioniSistema = lazy(() => import("./pages/admin/ImpostazioniSistema"));

// DEMO / VETRINA MATTONI (admin only, non linkata da menu)
const CalendarDemo = lazy(() => import("./pages/admin/CalendarDemo"));

// FLUSSI DI CASSA (ex Banca)
const BancaDashboard = lazy(() => import("./pages/banca/BancaDashboard"));
const BancaMovimenti = lazy(() => import("./pages/banca/BancaMovimenti"));
const BancaImport = lazy(() => import("./pages/banca/BancaImport"));
const BancaCategorie = lazy(() => import("./pages/banca/BancaCategorie"));
const BancaCrossRef = lazy(() => import("./pages/banca/BancaCrossRef"));
const BancaImpostazioni = lazy(() => import("./pages/banca/BancaImpostazioni"));
const CartaCreditoPage = lazy(() => import("./pages/banca/CartaCreditoPage"));
const CartaRiepilogoPage = lazy(() => import("./pages/banca/CartaRiepilogoPage"));
const FlussiCassaContanti = lazy(() => import("./pages/banca/FlussiCassaContanti"));
const FlussiCassaMance = lazy(() => import("./pages/banca/FlussiCassaMance"));

// CONTROLLO DI GESTIONE
const ControlloGestioneDashboard = lazy(() => import("./pages/controllo-gestione/ControlloGestioneDashboard"));
const ControlloGestioneContoEconomico = lazy(() => import("./pages/controllo-gestione/ControlloGestioneContoEconomico"));
// Audit 2026-05-16: ControlloGestioneConfronto rimosso (placeholder mai sviluppato).
// File mantenuto in fs ma non più importato. Route /controllo-gestione/confronto → redirect Dashboard.
const ControlloGestioneUscite = lazy(() => import("./pages/controllo-gestione/ControlloGestioneUscite"));
const ControlloGestioneCalendarioScadenze = lazy(() => import("./pages/controllo-gestione/ControlloGestioneCalendarioScadenze"));
const ControlloGestioneSpeseFisse = lazy(() => import("./pages/controllo-gestione/ControlloGestioneSpeseFisse"));
const ControlloGestioneBatchPagamenti = lazy(() => import("./pages/controllo-gestione/ControlloGestioneBatchPagamenti"));
const ControlloGestioneRiconciliazione = lazy(() => import("./pages/controllo-gestione/ControlloGestioneRiconciliazione"));
const ControlloGestioneUtenze = lazy(() => import("./pages/controllo-gestione/ControlloGestioneUtenze"));
// Audit 2026-05-16: ControlloGestioneLiquidita rimosso (overlap Flussi Cassa + CE cassa).
// File mantenuto in fs ma non più importato. Route /controllo-gestione/liquidita → redirect Flussi Cassa.

// STATISTICHE
const StatisticheDashboard = lazy(() => import("./pages/statistiche/StatisticheDashboard"));
const StatisticheProdotti = lazy(() => import("./pages/statistiche/StatisticheProdotti"));
const StatisticheImport = lazy(() => import("./pages/statistiche/StatisticheImport"));
const StatisticheCoperti = lazy(() => import("./pages/statistiche/StatisticheCoperti"));
const StatisticheStorico = lazy(() => import("./pages/statistiche/StatisticheStorico"));
const StatisticheSito = lazy(() => import("./pages/statistiche/StatisticheSito"));
const StatisticheServizio = lazy(() => import("./pages/statistiche/StatisticheServizio"));
const StatisticheCanali = lazy(() => import("./pages/statistiche/StatisticheCanali"));

// Fallback per Suspense: TrgbLoader centrato nello spazio tra Header e il banner update
function RouteFallback() {
  return (
    <div className="flex items-center justify-center min-h-[calc(100dvh-97px)] bg-brand-cream">
      <TrgbLoader size={64} label="Caricamento modulo…" />
    </div>
  );
}

// Redirect legacy /vini/carta/sezione/:key → /vini/carta/:key
function RedirectLegacySezione() {
  const { key } = useParams();
  return <Navigate to={`/vini/carta/${key || "vini"}`} replace />;
}

// S2 cutover (2026-05-18): redirect dei vecchi link /vini/magazzino/:id
// alle nuove schede bottiglia in Cantina 2.
function RedirectMagazzinoToV2() {
  const { id } = useParams();
  return <Navigate to={`/vini/v2/bottiglia/${id}`} replace />;
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [role, setRole] = useState(localStorage.getItem("role"));

  // useAppHeight() disabilitato sessione 26+ — causava crash su Cantina/RicetteNuova.
  // Da reinvestigare prima di rimettere.

  const { updateAvailable, reload } = useUpdateChecker();

  // Sessione 58 (2026-04-25) — Pagina pubblica /carta accessibile via QR sul
  // tavolo, senza login. Gestita PRIMA del check token per non forzare il
  // redirect al login. Usa BrowserRouter dedicato cosi' non monta Header,
  // ToastProvider, useUpdateChecker (cose interne al gestionale).
  const path = typeof window !== "undefined" ? window.location.pathname : "";
  const isPublicCarta = path === "/carta" || path.startsWith("/carta?") || path.startsWith("/carta/");
  // Prenotazioni dal sito (2026-10-20): pagina pubblica, anche in iframe nel sito.
  // Sull'indirizzo dedicato (prenota.<dominio>) c'è SOLO questa pagina: niente login,
  // niente gestionale, qualsiasi percorso apre la prenotazione.
  const hostPrenota = typeof window !== "undefined" && window.location.hostname.startsWith("prenota.");
  const isPublicPrenota = hostPrenota || path === "/prenota" || path.startsWith("/prenota/");
  // Gift card (2026-10-25): /regalo/<chiave> dal QR sull'etichetta del buono.
  // Pubblica (il cliente vede cosa gli hanno regalato); se nel browser c'è il
  // login TRGB la pagina stessa mostra la vista staff con Scarica.
  if (path.startsWith("/regalo/")) {
    return (
      <BrowserRouter>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            <Route path="/regalo/:token" element={<Regalo />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    );
  }
  if (isPublicPrenota) {
    return (
      <BrowserRouter>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            <Route path="/prenota" element={<Prenota />} />
            <Route path="/prenota/annulla/:token" element={<Prenota annulla />} />
            <Route path="/prenota/*" element={<Prenota />} />
            <Route path="/annulla/:token" element={<Prenota annulla />} />
            <Route path="*" element={<Prenota />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    );
  }
  if (isPublicCarta) {
    return (
      <BrowserRouter>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            {/* Modulo G.1 (2026-04-27): carta del menu cucina pubblica via QR */}
            <Route path="/carta/menu" element={<CartaMenuPubblica />} />
            <Route path="/carta" element={<CartaClienti />} />
            <Route path="/carta/*" element={<CartaClienti />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    );
  }

  // Q nel browser (2026-10-20): link usa-e-getta del connettore. Prima del check
  // token, così sostituisce anche una sessione già aperta.
  if (path === "/accesso-q") {
    return <AccessoQ setToken={setToken} setRole={setRole} />;
  }

  if (!token) {
    return <Login setToken={setToken} setRole={setRole} />;
  }

  function handleLogout() {
    // «Vedi come» aperto: si chiude nel registro prima di uscire (2026-11-06)
    if (localStorage.getItem("vedi_come")) chiudiPerLogout();
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    localStorage.removeItem("username");
    localStorage.removeItem("pin_len");
    localStorage.removeItem("accesso");
    localStorage.removeItem("accesso_fino");
    // Dopo «Esci» il prossimo login riparte dalla Home (utils/dopoLogin)
    dimenticaDestinazione();
    window.history.replaceState(null, "", "/");
    setToken(null);
    setRole(null);
  }

  // Dimessi (mig 267, 2026-12-11): l'utente di un dipendente dimesso vede SOLO le sue
  // buste paga. Niente Header, niente menu, niente Home: il backend gli risponde 403
  // su tutto il resto (app/services/accesso_dimessi.py), qui gli si dà una pagina sola.
  if (localStorage.getItem("accesso") === "solo_buste") {
    return (
      <ToastProvider>
      <BrowserRouter>
        {/* «Vedi come» una persona dimessa: la striscia con «Torna a me» resta */}
        <VediComeStriscia />
        <ErrorBoundary>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            <Route path="/mie-buste-paga" element={
              <MieBustePaga soloBuste fino={localStorage.getItem("accesso_fino")} onLogout={handleLogout} />
            } />
            <Route path="*" element={<Navigate to="/mie-buste-paga" replace />} />
          </Routes>
        </Suspense>
        </ErrorBoundary>
      </BrowserRouter>
      </ToastProvider>
    );
  }

  return (
    <ToastProvider>
    <BrowserRouter>
      <VediComeStriscia />
      <Header onLogout={handleLogout} />
      <ErrorBoundary>
      <Suspense fallback={<RouteFallback />}>
      {/* Blocco PIN di sezione (Dipendenti, Le mie buste paga): un solo gate attorno
          alle Routes, così dentro la sezione non si richiede il PIN a ogni pagina */}
      <SezionePinGate>
      <Routes>
        {/* HOME */}
        <Route path="/" element={<Home />} />

        {/* --- GESTIONE VINI --- */}
        <Route path="/vini" element={
          <ModuleRedirect module="vini" targets={[
            { sub: "dashboard", path: "/vini/dashboard" },
            { sub: "magazzino", path: "/vini/magazzino" },
            { sub: "carta",     path: "/vini/carta" },
            { sub: "vendite",   path: "/vini/vendite" },
            { sub: "settings",  path: "/vini/settings" },
          ]} />
        } />
        {/* Carta Bevande — shell unica con sidebar 8 sezioni */}
        <Route path="/vini/carta" element={<Navigate to="/vini/carta/vini" replace />} />
        <Route path="/vini/carta/anteprima" element={<ProtectedRoute module="vini" sub="carta"><CartaAnteprima /></ProtectedRoute>} />
        <Route path="/vini/ordini" element={<ProtectedRoute module="vini" sub="magazzino"><OrdiniVini /></ProtectedRoute>} />
        <Route path="/vini/fatture" element={<ProtectedRoute module="vini" sub="magazzino"><FattureVini /></ProtectedRoute>} />
        <Route path="/vini/listini" element={<ProtectedRoute module="vini" sub="magazzino"><ListiniVini /></ProtectedRoute>} />
        <Route path="/vini/carta-staff" element={<Navigate to="/vini/carta/vini" replace />} />
        {/* V.9 fase 1: Cantina da iPhone — finder mobile-first + scheda mobile (read-only) */}
        <Route path="/vini/cantina-mobile" element={<ProtectedRoute module="vini" sub="magazzino"><CantinaMobile /></ProtectedRoute>} />
        <Route path="/vini/cantina-mobile/:id" element={<ProtectedRoute module="vini" sub="magazzino"><CantinaMobile /></ProtectedRoute>} />
        <Route path="/vini/etichette" element={<ProtectedRoute module="vini" sub="magazzino"><EtichetteVini /></ProtectedRoute>} />
        {/* Redirect legacy: /vini/carta/sezione/:key → /vini/carta/:key */}
        <Route path="/vini/carta/sezione/:key" element={<RedirectLegacySezione />} />
        {/* Shell con :sezione (vini / aperitivi / birre / amari_casa / amari_liquori / distillati / tisane / te) */}
        <Route path="/vini/carta/:sezione" element={<ProtectedRoute module="vini" sub="carta"><CartaBevande /></ProtectedRoute>} />
        <Route path="/vini/vendite" element={<ProtectedRoute module="vini" sub="vendite"><ViniVendite /></ProtectedRoute>} />
        <Route path="/vini/settings" element={<ProtectedRoute module="vini" sub="settings"><ViniImpostazioni /></ProtectedRoute>} />
        {/* S2 cutover (2026-05-18): Cantina classica deprecata. Redirect a v2. */}
        <Route path="/vini/magazzino" element={<Navigate to="/vini/v2/cantina" replace />} />
        <Route path="/vini/magazzino/nuovo" element={<Navigate to="/vini/v2/nuovo" replace />} />
        <Route path="/vini/magazzino/admin" element={<Navigate to="/vini/v2/cantina" replace />} />
        <Route path="/vini/magazzino/registro" element={<Navigate to="/vini/v2/cantina" replace />} />
        <Route path="/vini/magazzino/tools" element={<Navigate to="/vini/settings" replace />} />
        <Route path="/vini/magazzino/:id" element={<RedirectMagazzinoToV2 />} />
        <Route path="/vini/dashboard" element={<ProtectedRoute module="vini" sub="dashboard"><DashboardVini /></ProtectedRoute>} />
        {/* V.6+V.7+V.8 — Modulo Gestione Vino 2 (test parallelo). Cattura tutte le subroute via splat */}
        <Route path="/vini/v2/*" element={<ProtectedRoute module="vini" sub="magazzino"><GestioneVino2 /></ProtectedRoute>} />
        {/* M2.5-arch (2026-05-16): Hub Anagrafiche promosso da sotto-pagina Impostazioni a tab di primo livello.
            sub="settings" perché eredita il livello di permessi che aveva sotto Impostazioni Vini. */}
        <Route path="/vini/anagrafiche" element={<ProtectedRoute module="vini" sub="settings"><AnagraficheHub /></ProtectedRoute>} />
        {/* /vini/ipratico ora è una sezione di ViniImpostazioni (sessione 39) — redirect per link legacy */}
        <Route path="/vini/ipratico" element={<Navigate to="/vini/settings" replace />} />

        {/* --- GESTIONE RICETTE & FOOD COST --- */}
        <Route path="/ricette" element={
          <ModuleRedirect module="ricette" targets={[
            { sub: "dashboard",   path: "/ricette/dashboard" },
            { sub: "archivio",    path: "/ricette/archivio" },
            { sub: "ingredienti", path: "/ricette/ingredienti" },
            { sub: "matching",    path: "/ricette/matching" },
            { sub: "settings",    path: "/ricette/settings" },
          ]} />
        } />
        <Route path="/ricette/nuova" element={<ProtectedRoute module="ricette" sub="archivio"><RicetteNuova /></ProtectedRoute>} />
        <Route path="/ricette/archivio" element={<ProtectedRoute module="ricette" sub="archivio"><RicetteArchivio /></ProtectedRoute>} />
        <Route path="/ricette/:id" element={<ProtectedRoute module="ricette" sub="archivio"><RicetteDettaglio /></ProtectedRoute>} />
        <Route path="/ricette/modifica/:id" element={<ProtectedRoute module="ricette" sub="archivio"><RicetteModifica /></ProtectedRoute>} />
        <Route path="/ricette/ingredienti" element={<ProtectedRoute module="ricette" sub="ingredienti"><RicetteIngredienti /></ProtectedRoute>} />
        <Route path="/ricette/ingredienti/:id/prezzi" element={<ProtectedRoute module="ricette" sub="ingredienti"><RicetteIngredientiPrezzi /></ProtectedRoute>} />
        <Route path="/ricette/matching" element={<ProtectedRoute module="ricette" sub="matching"><RicetteMatching /></ProtectedRoute>} />
        <Route path="/ricette/dashboard" element={<ProtectedRoute module="ricette" sub="dashboard"><RicetteDashboard /></ProtectedRoute>} />
        <Route path="/ricette/settings" element={<ProtectedRoute module="ricette" sub="settings"><RicetteSettings /></ProtectedRoute>} />
        <Route path="/ricette/import" element={<ProtectedRoute module="ricette" sub="archivio"><RicetteImport /></ProtectedRoute>} />

        {/* --- MENU CARTA (sotto Gestione Cucina, mig 098-100, sessione 57) --- */}
        <Route path="/menu-carta" element={<ProtectedRoute module="ricette" sub="archivio" roles={["admin", "chef", "sous_chef"]}><MenuCartaElenco /></ProtectedRoute>} />
        <Route path="/menu-carta/:id" element={<ProtectedRoute module="ricette" sub="archivio" roles={["admin", "chef", "sous_chef"]}><MenuCartaDettaglio /></ProtectedRoute>} />

        {/* --- MENU PRANZO DEL GIORNO (sotto Gestione Cucina, mig 102, sessione 58) --- */}
        <Route path="/pranzo/vista" element={<ProtectedRoute module="ricette"><PranzoVista /></ProtectedRoute>} />
        <Route path="/pranzo" element={<ProtectedRoute module="ricette" sub="pranzo"><PranzoMenu /></ProtectedRoute>} />

        {/* --- DASHBOARD CUCINA chef (sotto Gestione Cucina, sessione 59 — Modulo H) --- */}
        <Route path="/cucina/dashboard" element={<ProtectedRoute module="ricette" sub="cucina_dashboard"><DashboardCucina /></ProtectedRoute>} />

        {/* --- LISTA SPESA Cucina (sotto Gestione Cucina, sessione 59 cont. c — Modulo J Fase 1) --- */}
        <Route path="/cucina/produzioni" element={<ProtectedRoute module="ricette" sub="produzioni"><CucinaProduzioni /></ProtectedRoute>} />
        <Route path="/cucina/piatti" element={<ProtectedRoute module="ricette" roles={["admin", "chef", "sous_chef"]}><CucinaPiatti /></ProtectedRoute>} />
        <Route path="/cucina/controllo-menu" element={<ProtectedRoute module="ricette" roles={["admin"]}><CucinaControlloMenu /></ProtectedRoute>} />
        <Route path="/cucina/spesa" element={<ProtectedRoute module="ricette" sub="spesa"><ListaSpesa /></ProtectedRoute>} />

        {/* --- CUCINA DA IPHONE (2026-09-07) — 4 tab: Oggi / Scorte / Frigo / Spesa.
             Le rotte con :tab e :tab/:id servono i deep link (un frigo, un articolo)
             e fanno funzionare il tasto Indietro del telefono come ci si aspetta. --- */}
        <Route path="/cucina/mobile" element={<ProtectedRoute module="ricette" sub="cucina_dashboard"><CucinaMobile /></ProtectedRoute>} />
        <Route path="/cucina/mobile/:tab" element={<ProtectedRoute module="ricette" sub="cucina_dashboard"><CucinaMobile /></ProtectedRoute>} />
        <Route path="/cucina/mobile/:tab/:id" element={<ProtectedRoute module="ricette" sub="cucina_dashboard"><CucinaMobile /></ProtectedRoute>} />

        {/* --- AREA AMMINISTRAZIONE (redirect legacy) --- */}
        <Route path="/admin" element={<Navigate to="/impostazioni" replace />} />

        {/* --- GESTIONE VENDITE --- */}
        <Route path="/vendite" element={
          <ModuleRedirect module="vendite" targets={[
            { sub: "dashboard",    path: "/vendite/dashboard" },
            { sub: "fine-turno",   path: "/vendite/fine-turno" },
            { sub: "chiusure",     path: "/vendite/chiusure" },
            { sub: "riepilogo",    path: "/vendite/riepilogo" },
            { sub: "impostazioni", path: "/vendite/impostazioni" },
          ]} />
        } />
        <Route path="/vendite/riepilogo" element={<ProtectedRoute module="vendite" sub="riepilogo"><CorrispettiviRiepilogo /></ProtectedRoute>} />
        <Route path="/vendite/chiusure" element={<ProtectedRoute module="vendite" sub="chiusure"><ChiusureTurnoLista /></ProtectedRoute>} />
        <Route path="/vendite/mance" element={<Navigate to="/flussi-cassa/mance" replace />} />
        <Route path="/vendite/contanti" element={<Navigate to="/flussi-cassa/contanti" replace />} />
        <Route path="/vendite/preconti" element={<Navigate to="/flussi-cassa/contanti" replace />} />
        <Route path="/vendite/chiusure-old" element={<ProtectedRoute module="vendite"><CorrispettiviGestione /></ProtectedRoute>} />
        <Route path="/vendite/dashboard" element={<ProtectedRoute module="vendite" sub="dashboard"><CorrispettiviDashboard /></ProtectedRoute>} />
        <Route path="/vendite/annual" element={<Navigate to="/vendite/dashboard?mode=annuale" replace />} />
        <Route path="/vendite/fine-turno" element={<ProtectedRoute module="vendite" sub="fine-turno"><ChiusuraTurno /></ProtectedRoute>} />
        <Route path="/vendite/impostazioni" element={<ProtectedRoute module="vendite" sub="impostazioni"><CorrispettiviImport /></ProtectedRoute>} />
        <Route path="/vendite/import" element={<Navigate to="/vendite/impostazioni" replace />} />

        {/* --- GESTIONE ACQUISTI --- */}
        <Route path="/acquisti" element={<ProtectedRoute module="acquisti"><Navigate to="/acquisti/dashboard" replace /></ProtectedRoute>} />
        <Route path="/acquisti/dashboard" element={<ProtectedRoute module="acquisti" sub="dashboard"><FattureDashboard /></ProtectedRoute>} />
        <Route path="/acquisti/fatture" element={<ProtectedRoute module="acquisti" sub="fatture"><FattureElenco /></ProtectedRoute>} />
        <Route path="/acquisti/dettaglio/:id" element={<ProtectedRoute module="acquisti" sub="fatture"><FattureDettaglio /></ProtectedRoute>} />
        <Route path="/acquisti/fornitori" element={<ProtectedRoute module="acquisti" sub="fornitori"><FattureFornitoriElenco /></ProtectedRoute>} />
        <Route path="/acquisti/categorie" element={<Navigate to="/acquisti/impostazioni" replace />} />
        <Route path="/acquisti/proforme" element={<ProtectedRoute module="acquisti"><FattureProformeElenco /></ProtectedRoute>} />
        <Route path="/acquisti/impostazioni" element={<ProtectedRoute module="acquisti" sub="impostazioni"><FattureImpostazioni /></ProtectedRoute>} />
        <Route path="/acquisti/fornitore/:piva" element={<ProtectedRoute module="acquisti" sub="fornitori"><FattureFornitoreDettaglio /></ProtectedRoute>} />
        <Route path="/acquisti/elenco" element={<Navigate to="/acquisti/fatture" replace />} />
        <Route path="/acquisti/import" element={<Navigate to="/acquisti/impostazioni" replace />} />
        <Route path="/acquisti/fic" element={<Navigate to="/acquisti/impostazioni" replace />} />

        {/* --- FLUSSI DI CASSA (ex Banca) --- */}
        <Route path="/flussi-cassa" element={
          <ModuleRedirect module="flussi-cassa" targets={[
            { sub: "dashboard",    path: "/flussi-cassa/dashboard" },
            { sub: "cc",           path: "/flussi-cassa/cc" },
            { sub: "carta",        path: "/flussi-cassa/carta" },
            { sub: "contanti",     path: "/flussi-cassa/contanti" },
            { sub: "mance",        path: "/flussi-cassa/mance" },
            { sub: "impostazioni", path: "/flussi-cassa/impostazioni" },
          ]} />
        } />
        <Route path="/flussi-cassa/dashboard" element={<ProtectedRoute module="flussi-cassa" sub="dashboard"><BancaDashboard /></ProtectedRoute>} />
        <Route path="/flussi-cassa/cc" element={<ProtectedRoute module="flussi-cassa" sub="cc"><BancaMovimenti /></ProtectedRoute>} />
        <Route path="/flussi-cassa/cc/crossref" element={<ProtectedRoute module="flussi-cassa" sub="cc"><BancaCrossRef /></ProtectedRoute>} />
        <Route path="/flussi-cassa/carta" element={<ProtectedRoute module="flussi-cassa" sub="carta"><CartaCreditoPage /></ProtectedRoute>} />
        <Route path="/flussi-cassa/carta/riepilogo" element={<ProtectedRoute module="flussi-cassa" sub="carta"><CartaRiepilogoPage /></ProtectedRoute>} />
        <Route path="/flussi-cassa/contanti" element={<ProtectedRoute module="flussi-cassa" sub="contanti"><FlussiCassaContanti /></ProtectedRoute>} />
        <Route path="/flussi-cassa/mance" element={<ProtectedRoute module="flussi-cassa" sub="mance"><FlussiCassaMance /></ProtectedRoute>} />
        <Route path="/flussi-cassa/impostazioni" element={<ProtectedRoute module="flussi-cassa" sub="impostazioni"><BancaImpostazioni /></ProtectedRoute>} />
        {/* Redirect vecchie rotte /banca */}
        <Route path="/banca" element={<Navigate to="/flussi-cassa" replace />} />
        <Route path="/banca/dashboard" element={<Navigate to="/flussi-cassa/dashboard" replace />} />
        <Route path="/banca/movimenti" element={<Navigate to="/flussi-cassa/cc" replace />} />
        <Route path="/banca/crossref" element={<Navigate to="/flussi-cassa/cc/crossref" replace />} />
        <Route path="/banca/impostazioni" element={<Navigate to="/flussi-cassa/impostazioni" replace />} />
        <Route path="/banca/import" element={<Navigate to="/flussi-cassa/impostazioni" replace />} />
        <Route path="/banca/categorie" element={<Navigate to="/flussi-cassa/impostazioni" replace />} />

        {/* --- CONTROLLO DI GESTIONE --- */}
        {/* Audit 2026-05-16: ridotti i target dell'auto-redirect alle pagine attive.
            Niente più Confronto/Liquidita. Aggiunto Conto Economico. */}
        <Route path="/controllo-gestione" element={
          <ModuleRedirect module="controllo-gestione" targets={[
            { path: "/controllo-gestione/dashboard" },
            { path: "/controllo-gestione/conto-economico" },
            { path: "/controllo-gestione/uscite" },
            { path: "/controllo-gestione/spese-fisse" },
          ]} />
        } />
        <Route path="/controllo-gestione/dashboard" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneDashboard /></ProtectedRoute>} />
        <Route path="/controllo-gestione/conto-economico" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneContoEconomico /></ProtectedRoute>} />
        {/* Audit 2026-05-16: link legacy → redirect (no 404 per chi ha vecchi bookmark) */}
        <Route path="/controllo-gestione/liquidita" element={<Navigate to="/flussi-cassa/dashboard" replace />} />
        <Route path="/controllo-gestione/confronto" element={<Navigate to="/controllo-gestione/dashboard" replace />} />
        <Route path="/controllo-gestione/uscite" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneUscite /></ProtectedRoute>} />
        <Route path="/controllo-gestione/calendario" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneCalendarioScadenze /></ProtectedRoute>} />
        <Route path="/controllo-gestione/spese-fisse" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneSpeseFisse /></ProtectedRoute>} />
        <Route path="/controllo-gestione/batch-pagamenti" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneBatchPagamenti /></ProtectedRoute>} />
        <Route path="/controllo-gestione/riconciliazione" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneRiconciliazione /></ProtectedRoute>} />
        <Route path="/controllo-gestione/utenze" element={<ProtectedRoute module="controllo-gestione"><ControlloGestioneUtenze /></ProtectedRoute>} />

        {/* --- STATISTICHE --- */}
        <Route path="/statistiche" element={
          <ModuleRedirect module="statistiche" targets={[
            { sub: "dashboard", path: "/statistiche/dashboard" },
            { sub: "coperti",   path: "/statistiche/coperti" },
            { path: "/statistiche/prodotti" },
            { path: "/statistiche/import" },
          ]} />
        } />
        <Route path="/statistiche/dashboard" element={<ProtectedRoute module="statistiche" sub="dashboard"><StatisticheDashboard /></ProtectedRoute>} />
        <Route path="/statistiche/prodotti" element={<ProtectedRoute module="statistiche"><StatisticheProdotti /></ProtectedRoute>} />
        <Route path="/statistiche/import" element={<ProtectedRoute module="statistiche"><StatisticheImport /></ProtectedRoute>} />
        <Route path="/statistiche/coperti" element={<ProtectedRoute module="statistiche" sub="coperti"><StatisticheCoperti /></ProtectedRoute>} />
        <Route path="/statistiche/storico" element={<ProtectedRoute module="statistiche"><StatisticheStorico /></ProtectedRoute>} />
        <Route path="/statistiche/servizio" element={<ProtectedRoute module="statistiche"><StatisticheServizio /></ProtectedRoute>} />
        <Route path="/statistiche/sito" element={<ProtectedRoute module="statistiche"><StatisticheSito /></ProtectedRoute>} />
        <Route path="/statistiche/canali" element={<ProtectedRoute module="statistiche"><StatisticheCanali /></ProtectedRoute>} />

        {/* --- DIPENDENTI (modulo top-level) ---
             PERMESSI (2026-09-01): fino a oggi queste route dichiaravano solo
             module="dipendenti", quindi i sotto-permessi gia' scritti in
             modules.json (buste-paga/anagrafica/scadenze/costi = solo admin)
             non venivano MAI letti. Chi conosceva l'URL entrava. Ora ogni route
             passa il suo `sub`, come fa il modulo Vini.
             Intermittenti e Reparti non hanno un sub proprio in modules.json:
             usano "impostazioni" (admin), che e' il livello giusto — la
             comunicazione UNI va al Ministero. */}
        <Route path="/dipendenti" element={
          <ModuleRedirect module="dipendenti" targets={[
            { sub: "buste-paga",   path: "/dipendenti/dashboard" },
            { sub: "turni",        path: "/dipendenti/turni" },
            { sub: "anagrafica",   path: "/dipendenti/anagrafica" },
            { sub: "buste-paga",   path: "/dipendenti/buste-paga" },
            { sub: "scadenze",     path: "/dipendenti/scadenze" },
            { sub: "costi",        path: "/dipendenti/costi" },
            { sub: "impostazioni", path: "/dipendenti/impostazioni" },
          ]} />
        } />
        <Route path="/dipendenti/dashboard" element={<ProtectedRoute module="dipendenti" sub="buste-paga"><DashboardDipendenti /></ProtectedRoute>} />
        <Route path="/dipendenti/anagrafica" element={<ProtectedRoute module="dipendenti" sub="anagrafica"><DipendentiAnagrafica /></ProtectedRoute>} />
        <Route path="/dipendenti/turni" element={<ProtectedRoute module="dipendenti" sub="turni"><FoglioSettimana /></ProtectedRoute>} />
        <Route path="/dipendenti/intermittenti" element={<ProtectedRoute module="dipendenti" sub="impostazioni"><Intermittenti /></ProtectedRoute>} />
        <Route path="/dipendenti/turni/mese" element={<ProtectedRoute module="dipendenti" sub="turni"><VistaMensile /></ProtectedRoute>} />
        {/* Ore del mese: la pagina è per admin (il backend risponde 403 agli altri) */}
        <Route path="/dipendenti/turni/ore-mese" element={<ProtectedRoute module="dipendenti" sub="turni"><OreDelMese /></ProtectedRoute>} />
        <Route path="/dipendenti/turni/dipendente" element={<ProtectedRoute module="dipendenti" sub="turni"><PerDipendente /></ProtectedRoute>} />
        {/* turni-legacy: vecchio editor calendario, non linkato da nessun menu.
            Va ad "impostazioni" (admin) e non a "turni": è un editor a tutti gli
            effetti e la pagina non ha il gating in sola lettura di FoglioSettimana. */}
        <Route path="/dipendenti/turni-legacy" element={<ProtectedRoute module="dipendenti" sub="impostazioni"><DipendentiTurni /></ProtectedRoute>} />
        <Route path="/dipendenti/impostazioni" element={<ProtectedRoute module="dipendenti" sub="impostazioni"><DipendentiImpostazioni /></ProtectedRoute>} />
        <Route path="/dipendenti/reparti" element={<ProtectedRoute module="dipendenti" sub="impostazioni"><GestioneReparti /></ProtectedRoute>} />
        <Route path="/dipendenti/costi" element={<ProtectedRoute module="dipendenti" sub="costi"><DipendentiCosti /></ProtectedRoute>} />
        <Route path="/dipendenti/buste-paga" element={<ProtectedRoute module="dipendenti" sub="buste-paga"><DipendentiBustePaga /></ProtectedRoute>} />
        <Route path="/dipendenti/scadenze" element={<ProtectedRoute module="dipendenti" sub="scadenze"><DipendentiScadenze /></ProtectedRoute>} />
        {/* Candidati (2026-10-16): CV di persone esterne, solo admin anche se la sub mancasse nel runtime */}
        <Route path="/dipendenti/candidati" element={<ProtectedRoute module="dipendenti" sub="candidati" roles={["admin"]}><DipendentiCandidati /></ProtectedRoute>} />

        {/* --- I MIEI TURNI (self-service, accessibile a tutti i ruoli autenticati) --- */}
        <Route path="/miei-turni" element={<MieiTurni />} />
        {/* --- LE MIE BUSTE PAGA (self-service, mig 198): solo le proprie, il backend risolve l'utente --- */}
        <Route path="/mie-buste-paga" element={<MieBustePaga />} />
        <Route path="/todo/board" element={<TodoBoard />} />
        {/* Redirect vecchi path admin */}
        <Route path="/admin/dipendenti/*" element={<Navigate to="/dipendenti" replace />} />

        {/* --- PRATICHE (enti, fornitori, studi, creditori) — solo admin --- */}
        <Route path="/pratiche" element={<ProtectedRoute module="pratiche" roles={["admin"]}><PraticheElenco /></ProtectedRoute>} />
        <Route path="/pratiche/:id" element={<ProtectedRoute module="pratiche" roles={["admin"]}><PraticaScheda /></ProtectedRoute>} />

        {/* --- COMANDA (comande in sala, in prova) — admin, capo sala, sala, sommelier --- */}
        <Route path="/comande" element={<ProtectedRoute module="comande" sub="tavoli"><ComandeTavoli /></ProtectedRoute>} />
        <Route path="/comande/conto/:id" element={<ProtectedRoute module="comande" sub="tavoli"><ComandeConto /></ProtectedRoute>} />
        <Route path="/comande/invii" element={<ProtectedRoute module="comande" sub="invii"><ComandeInvii /></ProtectedRoute>} />
        <Route path="/comande/schermo" element={<ProtectedRoute module="comande" sub="invii"><ComandeSchermo /></ProtectedRoute>} />
        <Route path="/comande/impostazioni" element={<ProtectedRoute module="comande" sub="impostazioni" roles={["admin"]}><ComandeImpostazioni /></ProtectedRoute>} />

        {/* --- GESTIONE CLIENTI CRM --- */}
        <Route path="/clienti" element={
          <ModuleRedirect module="clienti" targets={[
            { sub: "lista",     path: "/clienti/lista" },
            { sub: "dashboard", path: "/clienti/dashboard" },
            { path: "/clienti/preventivi" },
            { sub: "import",    path: "/clienti/impostazioni" },
          ]} />
        } />
        <Route path="/clienti/lista" element={<ProtectedRoute module="clienti" sub="lista"><ClientiLista /></ProtectedRoute>} />
        <Route path="/clienti/prenotazioni" element={<Navigate to="/prenotazioni/archivio" replace />} />
        <Route path="/clienti/preventivi" element={<ProtectedRoute module="clienti"><ClientiPreventivi /></ProtectedRoute>} />
        <Route path="/clienti/preventivi/:id" element={<ProtectedRoute module="clienti"><ClientiPreventivoScheda /></ProtectedRoute>} />
        <Route path="/clienti/giftcard" element={<ProtectedRoute module="clienti"><ClientiGiftCard /></ProtectedRoute>} />
        <Route path="/clienti/posta" element={<ProtectedRoute module="clienti" anySub={["posta", "posta_mia"]}><ClientiPosta /></ProtectedRoute>} />
        <Route path="/clienti/whatsapp" element={<ProtectedRoute module="clienti" sub="whatsapp"><ClientiWhatsAppChat /></ProtectedRoute>} />
        <Route path="/clienti/dashboard" element={<ProtectedRoute module="clienti" sub="dashboard"><ClientiDashboard /></ProtectedRoute>} />
        <Route path="/clienti/impostazioni" element={<ProtectedRoute module="clienti" sub="import"><ClientiImpostazioni /></ProtectedRoute>} />
        <Route path="/clienti/impostazioni/:section" element={<ProtectedRoute module="clienti" sub="import"><ClientiImpostazioni /></ProtectedRoute>} />
        <Route path="/clienti/:id" element={<ProtectedRoute module="clienti" sub="lista"><ClientiScheda /></ProtectedRoute>} />

        {/* --- PRENOTAZIONI --- */}
        <Route path="/prenotazioni" element={
          <ModuleRedirect module="prenotazioni" targets={[
            { path: "/prenotazioni/servizio" },   // pagina d'arrivo dal 2026-11-26 (Marco)
            { path: `/prenotazioni/planning/${new Date().toISOString().slice(0,10)}` },
            { path: "/prenotazioni/mappa" },
            { path: "/prenotazioni/mese" },
            { path: "/prenotazioni/impostazioni" },
          ]} />
        } />
        {/* Senza data = oggi (i tab Planning/Settimana puntano qui; prima finivano sulla Home) */}
        <Route path="/prenotazioni/planning" element={<ProtectedRoute module="prenotazioni"><PrenotazioniPlanning /></ProtectedRoute>} />
        <Route path="/prenotazioni/planning/:data" element={<ProtectedRoute module="prenotazioni"><PrenotazioniPlanning /></ProtectedRoute>} />
        {/* Mese al posto della Settimana (2026-11-26): i vecchi indirizzi /settimana aprono il mese */}
        <Route path="/prenotazioni/mese" element={<ProtectedRoute module="prenotazioni"><PrenotazioniMese /></ProtectedRoute>} />
        <Route path="/prenotazioni/mese/:anno/:mese" element={<ProtectedRoute module="prenotazioni"><PrenotazioniMese /></ProtectedRoute>} />
        <Route path="/prenotazioni/settimana" element={<ProtectedRoute module="prenotazioni"><PrenotazioniMese /></ProtectedRoute>} />
        <Route path="/prenotazioni/settimana/:data" element={<ProtectedRoute module="prenotazioni"><PrenotazioniMese /></ProtectedRoute>} />
        <Route path="/prenotazioni/impostazioni" element={<ProtectedRoute module="prenotazioni"><PrenotazioniImpostazioni /></ProtectedRoute>} />
        <Route path="/prenotazioni/archivio" element={<ProtectedRoute module="prenotazioni"><PrenotazioniArchivio /></ProtectedRoute>} />
        <Route path="/prenotazioni/recensioni" element={<ProtectedRoute module="prenotazioni"><PrenotazioniRecensioni /></ProtectedRoute>} />
        <Route path="/prenotazioni/tavoli" element={<ProtectedRoute module="prenotazioni"><TavoliEditor /></ProtectedRoute>} />
        <Route path="/prenotazioni/mappa" element={<ProtectedRoute module="prenotazioni"><TavoliMappa /></ProtectedRoute>} />
        <Route path="/prenotazioni/mappa/:data/:turno" element={<ProtectedRoute module="prenotazioni"><TavoliMappa /></ProtectedRoute>} />
        <Route path="/prenotazioni/servizio" element={<ProtectedRoute module="prenotazioni"><PrenotazioniServizio /></ProtectedRoute>} />
        <Route path="/prenotazioni/servizio/:data" element={<ProtectedRoute module="prenotazioni"><PrenotazioniServizio /></ProtectedRoute>} />
        <Route path="/prenotazioni/mappa/:data" element={<ProtectedRoute module="prenotazioni"><TavoliMappa /></ProtectedRoute>} />
        <Route path="/prenotazioni/servizio/:data/:turno" element={<ProtectedRoute module="prenotazioni"><PrenotazioniServizio /></ProtectedRoute>} />

        {/* --- SELEZIONI DEL GIORNO (modulo unico 4 zone: macellaio/pescato/salumi/formaggi) --- */}
        <Route path="/selezioni" element={<Navigate to="/selezioni/macellaio" replace />} />
        <Route path="/selezioni/:zona" element={<ProtectedRoute module="selezioni"><SelezioniDelGiorno /></ProtectedRoute>} />

        {/* Redirect legacy → nuova route /selezioni/:zona (bookmark utenti / deep link) */}
        <Route path="/macellaio" element={<Navigate to="/selezioni/macellaio" replace />} />
        <Route path="/salumi"    element={<Navigate to="/selezioni/salumi"    replace />} />
        <Route path="/formaggi"  element={<Navigate to="/selezioni/formaggi"  replace />} />
        <Route path="/pescato"   element={<Navigate to="/selezioni/pescato"   replace />} />

        {/* --- TASK MANAGER (ex-Cucina): checklist ricorrenti + task singoli --- */}
        <Route path="/tasks" element={<ProtectedRoute module="tasks"><TasksHome /></ProtectedRoute>} />
        <Route path="/tasks/agenda" element={<ProtectedRoute module="tasks" sub="agenda"><TasksAgendaGiornaliera /></ProtectedRoute>} />
        <Route path="/tasks/agenda/settimana" element={<ProtectedRoute module="tasks" sub="agenda"><TasksAgendaSettimana /></ProtectedRoute>} />
        <Route path="/tasks/instances/:id" element={<ProtectedRoute module="tasks" sub="agenda"><TasksInstanceDetail /></ProtectedRoute>} />
        <Route path="/tasks/templates" element={<ProtectedRoute module="tasks" sub="templates"><TasksTemplateList /></ProtectedRoute>} />
        <Route path="/tasks/templates/nuovo" element={<ProtectedRoute module="tasks" sub="templates"><TasksTemplateEditor /></ProtectedRoute>} />
        <Route path="/tasks/templates/:id" element={<ProtectedRoute module="tasks" sub="templates"><TasksTemplateEditor /></ProtectedRoute>} />
        <Route path="/tasks/tasks" element={<ProtectedRoute module="tasks" sub="tasks"><TasksTaskList /></ProtectedRoute>} />
        {/* Modulo I — Report HACCP mensile (sessione 59 cont.) */}
        <Route path="/tasks/haccp" element={<ProtectedRoute module="tasks" sub="haccp"><TasksReportHACCP /></ProtectedRoute>} />
        {/* Registro attività — chi ha fatto cosa e quando (2026-10-18). Stessi ruoli del Report HACCP. */}
        <Route path="/tasks/registro" element={<ProtectedRoute module="tasks" sub="haccp"><TasksRegistro /></ProtectedRoute>} />

        {/* Redirect legacy /cucina/* → /tasks/* (bookmark utenti) */}
        <Route path="/cucina"                  element={<Navigate to="/tasks"                  replace />} />
        <Route path="/cucina/agenda"           element={<Navigate to="/tasks/agenda"           replace />} />
        <Route path="/cucina/agenda/settimana" element={<Navigate to="/tasks/agenda/settimana" replace />} />
        <Route path="/cucina/tasks"            element={<Navigate to="/tasks/tasks"            replace />} />
        <Route path="/cucina/templates"        element={<Navigate to="/tasks/templates"        replace />} />
        <Route path="/cucina/templates/nuovo"  element={<Navigate to="/tasks/templates/nuovo"  replace />} />
        <Route path="/cucina/templates/:id"    element={<Navigate to="/tasks/templates/:id"    replace />} />
        <Route path="/cucina/instances/:id"    element={<Navigate to="/tasks/instances/:id"    replace />} />

        {/* --- COMUNICAZIONI (Bacheca Staff) — accessibile a tutti i loggati --- */}
        <Route path="/comunicazioni" element={<Comunicazioni />} />

        {/* --- CAMBIO PIN --- */}
        <Route path="/cambio-pin" element={<CambioPIN />} />

        {/* --- IMPOSTAZIONI SISTEMA (admin only) --- */}
        <Route path="/impostazioni" element={<ProtectedRoute module="impostazioni"><ImpostazioniSistema /></ProtectedRoute>} />
        <Route path="/admin/impostazioni" element={<Navigate to="/impostazioni" replace />} />

        {/* --- DEMO MATTONE M.E CALENDAR (admin only, NON linkata da menu) --- */}
        <Route path="/calendario-demo" element={<ProtectedRoute module="impostazioni"><CalendarDemo /></ProtectedRoute>} />

        {/* CATCH-ALL */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      </SezionePinGate>
      </Suspense>
      </ErrorBoundary>

      {/* Banner auto-update — polling /version.json */}
      {updateAvailable && (
        <div className="fixed bottom-0 inset-x-0 z-50 flex items-center justify-center gap-3 bg-brand-blue px-4 py-2.5 text-white text-sm shadow-lg">
          <span>Nuova versione disponibile</span>
          <button
            onClick={reload}
            className="rounded bg-white/20 px-3 py-1 text-white font-medium hover:bg-white/30 transition-colors"
          >
            Aggiorna
          </button>
        </div>
      )}
    </BrowserRouter>
    </ToastProvider>
  );
}
