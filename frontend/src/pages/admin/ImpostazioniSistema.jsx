// @version: v1.10 — tab «🔌 Connettore» (accessi esterni e registro del connettore MCP), solo superadmin (2026-12-11)
// v1.9 — tab Email: «Elimina» su tutte le caselle, con conferma che dice quante mail restano in archivio (2026-12-03)
// v1.8 — tab Email: tre tipi di casella alla creazione (comune, personale, PEC), «Elimina» per le caselle mai lette (2026-12-02)
// v1.7 — tab Email: caselle personali — «Di chi è» (utente) e «La legge anche Q» su ogni casella (2026-12-02)
// v1.6 — tab Email: un riquadro solo «📥 Caselle lette dal gestionale» (trgb@ in testa + le altre), via il riquadro «Posta in arrivo» a parte (2026-11-19)
// v1.5 — tab Email: «📬 Altre caselle del locale» (info@, prenotazioni@, PEC… in sola lettura: server, password cifrata, cartelle, prova, stato per casella) (2026-11-19)
// v1.4 — tab Email: «📥 Posta in arrivo» (lettura IMAP in sola lettura, stato del job, Leggi adesso) (2026-11-13)
// v1.3 — «Vedi come»: durata e registro sotto Utenti, solo superadmin (2026-11-06)
// v1.2 — tab "Home per ruolo" (sessione 49)
import React, { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { API_BASE, apiFetch } from "../../config/api";
import { invalidateModulesCache } from "../../hooks/useModuleAccess";
import NotificheImpostazioni from "./NotificheImpostazioni";
import ConnettoreImpostazioni from "./ConnettoreImpostazioni";
import TabHomeActions from "./TabHomeActions";
import { Btn, StatusBadge, EmptyState } from "../../components/ui";

// ---------------------------------------------------------------------------
// COSTANTI
// ---------------------------------------------------------------------------
const ROLES = ["contabile", "chef", "sous_chef", "commis", "sommelier", "capo_sala", "sala", "viewer"];
const ROLE_LABELS = {
  admin:     { label: "Admin",     icon: "👑" },
  contabile: { label: "Contabile", icon: "📊" },
  chef:      { label: "Chef",      icon: "👨‍🍳" },
  sous_chef: { label: "Sous Chef", icon: "🥘" },
  commis:    { label: "Commis",    icon: "🔪" },
  sommelier: { label: "Sommelier", icon: "🍷" },
  capo_sala: { label: "Capo Sala", icon: "🎩" },
  sala:      { label: "Sala",      icon: "🍽️" },
  viewer:    { label: "Viewer",    icon: "👁" },
};
const ALL_ROLES = ["admin", "contabile", "chef", "sous_chef", "commis", "sommelier", "capo_sala", "sala", "viewer"];
const VALID_TABS = ["utenti", "moduli", "notifiche", "email", "home-actions", "backup", "connettore"];

// ---------------------------------------------------------------------------
// COMPONENTE PRINCIPALE
// ---------------------------------------------------------------------------
export default function ImpostazioniSistema() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const currentUsername = localStorage.getItem("username") || "";
  const role = localStorage.getItem("role");

  // Leggi tab dal query param ?tab=utenti|moduli|backup
  const tabParam = searchParams.get("tab");
  const [tab, setTab] = useState(VALID_TABS.includes(tabParam) ? tabParam : "utenti");

  // Sync tab con query param quando cambia
  useEffect(() => {
    if (VALID_TABS.includes(tabParam) && tabParam !== tab) setTab(tabParam);
  }, [tabParam]);

  useEffect(() => {
    if (role !== "admin" && role !== "superadmin") navigate("/");
  }, []);

  return (
    <div className="min-h-screen bg-brand-cream p-6 font-sans">
      <div className="max-w-4xl mx-auto bg-white shadow-2xl rounded-3xl p-10 border border-neutral-200">

        {/* HEADER */}
        <div className="flex flex-col sm:flex-row justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-bold text-neutral-800 mb-1">⚙️ Impostazioni Sistema</h1>
            <p className="text-neutral-500 text-sm">Gestione utenti e permessi moduli.</p>
          </div>
          <Btn variant="secondary" size="md" onClick={() => navigate("/")} className="self-start">
            ← Home
          </Btn>
        </div>

        {/* TAB BAR */}
        <div className="flex gap-1 bg-neutral-100 rounded-xl p-1 mb-8 w-fit flex-wrap">
          {[
            { key: "utenti",       label: "👤 Utenti" },
            { key: "moduli",       label: "🔐 Moduli & Permessi" },
            { key: "notifiche",    label: "🔔 Notifiche" },
            { key: "email",        label: "📧 Email" },
            { key: "home-actions", label: "🏠 Home per ruolo" },
            { key: "backup",       label: "💾 Backup" },
            // il connettore MCP lo gestisce solo il superadmin (come il backend: /connettore/…)
            ...(role === "superadmin" ? [{ key: "connettore", label: "🔌 Connettore" }] : []),
          ].map((t) => (
            <button key={t.key} onClick={() => setTab(t.key)}
              className={`px-5 py-2 rounded-lg text-sm font-medium transition
                ${tab === t.key ? "bg-white shadow text-neutral-900" : "text-neutral-500 hover:text-neutral-700"}`}>
              {t.label}
            </button>
          ))}
        </div>

        {/* CONTENUTO */}
        {tab === "utenti" && <TabUtenti currentUsername={currentUsername} />}
        {tab === "utenti" && role === "superadmin" && !localStorage.getItem("vedi_come") && <VediComeImpostazioni />}
        {tab === "moduli" && <TabModuli />}
        {tab === "notifiche" && <NotificheImpostazioni />}
        {tab === "email" && <TabEmail />}
        {tab === "home-actions" && <TabHomeActions />}
        {tab === "backup" && <TabBackup />}
        {tab === "connettore" && role === "superadmin" && <ConnettoreImpostazioni />}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// TAB UTENTI
// ---------------------------------------------------------------------------
function TabUtenti({ currentUsername }) {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [modal, setModal] = useState(null);
  const [selectedUser, setSelectedUser] = useState(null);
  const [newUser, setNewUser] = useState({ username: "", password: "", role: "viewer" });
  const [pwForm, setPwForm] = useState({ current_password: "", new_password: "", confirm: "" });
  const [formError, setFormError] = useState("");
  const [formOk, setFormOk] = useState("");
  const [saving, setSaving] = useState(false);

  async function loadUsers() {
    setLoading(true);
    setError("");
    try {
      const res = await apiFetch(`${API_BASE}/auth/users/`);
      if (!res.ok) throw new Error("Errore nel caricamento");
      setUsers(await res.json());
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  useEffect(() => { loadUsers(); }, []);

  function openModal(type, user = null) {
    setFormError(""); setFormOk("");
    setPwForm({ current_password: "", new_password: "", confirm: "" });
    setSelectedUser(user);
    setModal(type);
  }

  async function handleAddUser(e) {
    e.preventDefault(); setFormError("");
    if (!newUser.username || !newUser.password) { setFormError("Username e password obbligatori"); return; }
    setSaving(true);
    try {
      const res = await apiFetch(`${API_BASE}/auth/users/`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newUser),
      });
      if (!res.ok) { const e = await res.json(); throw new Error(e.detail); }
      setModal(null); setNewUser({ username: "", password: "", role: "viewer" }); loadUsers();
    } catch (e) { setFormError(e.message); }
    finally { setSaving(false); }
  }

  async function handleChangePassword(e) {
    e.preventDefault(); setFormError(""); setFormOk("");
    if (pwForm.new_password !== pwForm.confirm) { setFormError("Le password non coincidono"); return; }
    if (pwForm.new_password.length < 4) { setFormError("Minimo 4 caratteri"); return; }
    setSaving(true);
    try {
      const body = { new_password: pwForm.new_password };
      if (selectedUser.username === currentUsername) body.current_password = pwForm.current_password;
      const res = await apiFetch(`${API_BASE}/auth/users/${selectedUser.username}/password`, {
        method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      if (!res.ok) { const e = await res.json(); throw new Error(e.detail); }
      setFormOk("Password aggiornata");
      setTimeout(() => setModal(null), 1200);
    } catch (e) { setFormError(e.message); }
    finally { setSaving(false); }
  }

  async function handleChangeRole(username, newRole) {
    const res = await apiFetch(`${API_BASE}/auth/users/${username}/role`, {
      method: "PUT", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ new_role: newRole }),
    });
    if (!res.ok) { const e = await res.json(); alert(e.detail); return; }
    loadUsers();
  }

  async function handleDelete() {
    setSaving(true);
    try {
      const res = await apiFetch(`${API_BASE}/auth/users/${selectedUser.username}`, { method: "DELETE" });
      if (!res.ok && res.status !== 204) { const e = await res.json(); throw new Error(e.detail); }
      setModal(null); loadUsers();
    } catch (e) { setFormError(e.message); }
    finally { setSaving(false); }
  }

  if (loading) return <p className="text-center text-neutral-400 py-12">Caricamento...</p>;
  if (error) return <div className="bg-red-50 text-red-700 border border-red-200 rounded-xl p-4">{error}</div>;

  return (
    <>
      <div className="flex justify-end mb-4">
        <Btn variant="primary" size="md" onClick={() => openModal("add")}>
          + Nuovo utente
        </Btn>
      </div>

      <div className="overflow-x-auto rounded-xl border border-neutral-200">
        <table className="w-full text-sm">
          <thead className="bg-neutral-50 border-b border-neutral-200">
            <tr>
              <th className="text-left px-5 py-3 font-semibold text-neutral-600">Username</th>
              <th className="text-left px-5 py-3 font-semibold text-neutral-600">Ruolo</th>
              <th className="text-right px-5 py-3 font-semibold text-neutral-600">Azioni</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.username} className="border-b border-neutral-100 hover:bg-neutral-50">
                <td className="px-5 py-4 font-medium text-neutral-800">
                  {u.username}
                  {u.username === currentUsername && (
                    <span className="ml-2 text-xs bg-neutral-100 text-neutral-700 rounded-full px-2 py-0.5">Tu</span>
                  )}
                </td>
                <td className="px-5 py-4">
                  <select value={u.role} onChange={(e) => handleChangeRole(u.username, e.target.value)}
                    disabled={u.username === currentUsername}
                    className="text-sm border border-neutral-200 rounded-lg px-2 py-1 bg-white disabled:opacity-50">
                    {ALL_ROLES.map((r) => (
                      <option key={r} value={r}>{ROLE_LABELS[r].icon} {ROLE_LABELS[r].label}</option>
                    ))}
                  </select>
                </td>
                <td className="px-5 py-4 text-right">
                  <div className="flex justify-end gap-2">
                    <Btn variant="chip" tone="blue" size="sm" onClick={() => openModal("password", u)}>
                      🔑 Password
                    </Btn>
                    {u.username !== currentUsername && (
                      <Btn variant="chip" tone="red" size="sm" onClick={() => openModal("delete", u)}>
                        🗑 Elimina
                      </Btn>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* MODAL */}
      {modal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-8">

            {modal === "add" && (
              <>
                <h2 className="text-xl font-bold mb-6">➕ Nuovo utente</h2>
                <form onSubmit={handleAddUser} className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-neutral-600 mb-1">Username</label>
                    <input type="text" value={newUser.username}
                      onChange={(e) => setNewUser({ ...newUser, username: e.target.value })}
                      className="w-full border border-neutral-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-neutral-400" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-neutral-600 mb-1">Password</label>
                    <input type="password" value={newUser.password}
                      onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                      className="w-full border border-neutral-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-neutral-400" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-neutral-600 mb-1">Ruolo</label>
                    <select value={newUser.role} onChange={(e) => setNewUser({ ...newUser, role: e.target.value })}
                      className="w-full border border-neutral-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-neutral-400">
                      {ALL_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABELS[r].icon} {ROLE_LABELS[r].label}</option>)}
                    </select>
                  </div>
                  {formError && <p className="text-red-600 text-sm">{formError}</p>}
                  <div className="flex gap-3 pt-2">
                    <Btn type="submit" variant="primary" size="md" disabled={saving} loading={saving} className="flex-1">
                      Crea utente
                    </Btn>
                    <Btn type="button" variant="secondary" size="md" onClick={() => setModal(null)} className="flex-1">
                      Annulla
                    </Btn>
                  </div>
                </form>
              </>
            )}

            {modal === "password" && selectedUser && (
              <>
                <h2 className="text-xl font-bold mb-2">🔑 Cambia password</h2>
                <p className="text-sm text-neutral-500 mb-6">Utente: <strong>{selectedUser.username}</strong></p>
                <form onSubmit={handleChangePassword} className="space-y-4">
                  {selectedUser.username === currentUsername && (
                    <div>
                      <label className="block text-sm font-medium text-neutral-600 mb-1">Password attuale</label>
                      <input type="password" value={pwForm.current_password}
                        onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
                        className="w-full border border-neutral-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
                    </div>
                  )}
                  <div>
                    <label className="block text-sm font-medium text-neutral-600 mb-1">Nuova password</label>
                    <input type="password" value={pwForm.new_password}
                      onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
                      className="w-full border border-neutral-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-neutral-600 mb-1">Conferma</label>
                    <input type="password" value={pwForm.confirm}
                      onChange={(e) => setPwForm({ ...pwForm, confirm: e.target.value })}
                      className="w-full border border-neutral-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
                  </div>
                  {formError && <p className="text-red-600 text-sm">{formError}</p>}
                  {formOk && <p className="text-green-600 text-sm font-medium">{formOk}</p>}
                  <div className="flex gap-3 pt-2">
                    <Btn type="submit" variant="primary" size="md" disabled={saving} loading={saving} className="flex-1">
                      Aggiorna
                    </Btn>
                    <Btn type="button" variant="secondary" size="md" onClick={() => setModal(null)} className="flex-1">
                      Annulla
                    </Btn>
                  </div>
                </form>
              </>
            )}

            {modal === "delete" && selectedUser && (
              <>
                <h2 className="text-xl font-bold mb-4">🗑 Elimina utente</h2>
                <p className="text-sm text-neutral-600 mb-6">
                  Sicuro di voler eliminare <strong>{selectedUser.username}</strong>? L'operazione non è reversibile.
                </p>
                {formError && <p className="text-red-600 text-sm mb-4">{formError}</p>}
                <div className="flex gap-3">
                  <Btn variant="danger" size="md" onClick={handleDelete} disabled={saving} loading={saving} className="flex-1">
                    Elimina
                  </Btn>
                  <Btn variant="secondary" size="md" onClick={() => setModal(null)} className="flex-1">
                    Annulla
                  </Btn>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}

// ---------------------------------------------------------------------------
// TAB MODULI — con sotto-moduli espandibili
// ---------------------------------------------------------------------------
function TabModuli() {
  const [modules, setModules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [expanded, setExpanded] = useState({}); // { moduleKey: true/false }

  useEffect(() => {
    apiFetch(`${API_BASE}/settings/modules/`)
      .then((r) => r.json())
      .then(setModules)
      .catch(() => setError("Errore nel caricamento"))
      .finally(() => setLoading(false));
  }, []);

  // Toggle espansione sotto-moduli
  function toggleExpand(key) {
    setExpanded(prev => ({ ...prev, [key]: !prev[key] }));
  }

  // Check se un ruolo è attivo per un modulo
  function hasRole(moduleKey, checkRole) {
    return modules.find((x) => x.key === moduleKey)?.roles?.includes(checkRole) ?? false;
  }

  // Check se un ruolo è attivo per un sotto-modulo
  function hasSubRole(moduleKey, subKey, checkRole) {
    const mod = modules.find((x) => x.key === moduleKey);
    if (!mod?.sub) return false;
    const sub = mod.sub.find(s => s.key === subKey);
    return sub?.roles?.includes(checkRole) ?? false;
  }

  // Toggle ruolo modulo — se si toglie un ruolo dal modulo padre, si toglie anche da tutti i sotto-moduli
  function toggleRole(moduleKey, checkRole) {
    if (moduleKey === "impostazioni" || checkRole === "admin") return;
    setModules((prev) =>
      prev.map((m) => {
        if (m.key !== moduleKey) return m;
        const has = m.roles.includes(checkRole);
        const newRoles = has ? m.roles.filter((r) => r !== checkRole) : [...m.roles, checkRole];
        // Se si toglie il ruolo dal modulo, toglilo anche da tutti i sotto-moduli
        let newSub = m.sub;
        if (has && m.sub) {
          newSub = m.sub.map(s => ({
            ...s,
            roles: s.roles.filter(r => r !== checkRole),
          }));
        }
        return { ...m, roles: newRoles, sub: newSub };
      })
    );
    setSaved(false);
  }

  // Toggle ruolo sotto-modulo
  function toggleSubRole(moduleKey, subKey, checkRole) {
    if (checkRole === "admin") return;
    // Il ruolo deve essere abilitato nel modulo padre
    if (!hasRole(moduleKey, checkRole)) return;
    setModules((prev) =>
      prev.map((m) => {
        if (m.key !== moduleKey || !m.sub) return m;
        return {
          ...m,
          sub: m.sub.map(s => {
            if (s.key !== subKey) return s;
            const has = s.roles.includes(checkRole);
            return { ...s, roles: has ? s.roles.filter(r => r !== checkRole) : [...s.roles, checkRole] };
          }),
        };
      })
    );
    setSaved(false);
  }

  async function handleSave() {
    setSaving(true); setError(""); setSaved(false);
    try {
      const payload = modules.map(({ key, roles, sub }) => ({
        key, roles,
        ...(sub ? { sub: sub.map(s => ({ key: s.key, roles: s.roles })) } : {}),
      }));
      const res = await apiFetch(`${API_BASE}/settings/modules/`, {
        method: "PUT", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) { const e = await res.json(); throw new Error(e.detail); }
      const updated = await res.json();
      setModules(updated);
      invalidateModulesCache(); // Forza ricaricamento della cache globale
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (e) { setError(e.message); }
    finally { setSaving(false); }
  }

  if (loading) return <p className="text-center text-neutral-400 py-12">Caricamento...</p>;
  if (error && modules.length === 0) return <div className="bg-red-50 text-red-700 border border-red-200 rounded-xl p-4">{error}</div>;

  // Componente checkbox riutilizzabile
  const Chk = ({ checked, locked, dimmed, onClick }) => (
    <div className="flex justify-center">
      <button onClick={onClick} disabled={locked}
        className={`w-5 h-5 rounded border-2 transition flex items-center justify-center
          ${locked ? "cursor-not-allowed opacity-30 border-neutral-200 bg-neutral-100" : "cursor-pointer"}
          ${dimmed && !locked ? "opacity-40" : ""}
          ${!locked && checked ? "bg-teal-600 border-teal-600" : ""}
          ${!locked && !checked ? "bg-white border-neutral-300 hover:border-neutral-400" : ""}
        `}>
        {checked && (
          <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
          </svg>
        )}
      </button>
    </div>
  );

  return (
    <>
      <div className="overflow-x-auto rounded-2xl border border-neutral-200 mb-6">
        <table className="w-full text-sm">
          <thead className="bg-neutral-50 border-b border-neutral-200">
            <tr>
              <th className="text-left px-5 py-4 font-semibold text-neutral-600 min-w-[200px]">Modulo</th>
              <th className="text-center px-3 py-4 font-semibold text-neutral-400">
                <div>{ROLE_LABELS.admin.icon}</div>
                <div className="text-[10px]">{ROLE_LABELS.admin.label}</div>
              </th>
              {ROLES.map((r) => (
                <th key={r} className="text-center px-3 py-4 font-semibold text-neutral-600">
                  <div>{ROLE_LABELS[r].icon}</div>
                  <div className="text-[10px]">{ROLE_LABELS[r].label}</div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {modules.map((m) => {
              const hasSubs = m.sub && m.sub.length > 0;
              const isExpanded = expanded[m.key];
              const lockedModule = m.key === "impostazioni";

              return (
                <React.Fragment key={m.key}>
                  {/* RIGA MODULO */}
                  <tr className="border-b border-neutral-100 hover:bg-neutral-50/60">
                    <td className="px-5 py-3.5">
                      <div className="flex items-center gap-2">
                        {hasSubs ? (
                          <button onClick={() => toggleExpand(m.key)}
                            className="w-5 h-5 flex items-center justify-center rounded hover:bg-neutral-200 transition text-neutral-400">
                            <svg className={`w-3.5 h-3.5 transition-transform duration-200 ${isExpanded ? "rotate-90" : ""}`}
                              fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                              <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                            </svg>
                          </button>
                        ) : (
                          <div className="w-5" />
                        )}
                        <span className="text-lg">{m.icon}</span>
                        <div>
                          <div className="font-semibold text-neutral-800">{m.label}</div>
                          {hasSubs && (
                            <div className="text-[11px] text-neutral-400">
                              {m.sub.length} sotto-sezioni
                            </div>
                          )}
                        </div>
                      </div>
                    </td>
                    {/* Admin — sempre spuntato */}
                    <td className="text-center px-3 py-3.5">
                      <Chk checked locked />
                    </td>
                    {ROLES.map((r) => (
                      <td key={r} className="text-center px-3 py-3.5">
                        <Chk
                          checked={hasRole(m.key, r)}
                          locked={lockedModule}
                          onClick={() => toggleRole(m.key, r)}
                        />
                      </td>
                    ))}
                  </tr>

                  {/* RIGHE SOTTO-MODULI (espandibili) */}
                  {isExpanded && hasSubs && m.sub.map((s) => (
                    <tr key={`${m.key}-${s.key}`} className="border-b border-neutral-50 bg-neutral-50/30">
                      <td className="pl-16 pr-5 py-2.5">
                        <span className="text-[13px] text-neutral-600">{s.label}</span>
                      </td>
                      {/* Admin — sempre spuntato */}
                      <td className="text-center px-3 py-2.5">
                        <Chk checked locked />
                      </td>
                      {ROLES.map((r) => {
                        const parentHas = hasRole(m.key, r);
                        const subHas = hasSubRole(m.key, s.key, r);
                        return (
                          <td key={r} className="text-center px-3 py-2.5">
                            <Chk
                              checked={subHas}
                              locked={!parentHas}
                              dimmed={!parentHas}
                              onClick={() => toggleSubRole(m.key, s.key, r)}
                            />
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </React.Fragment>
              );
            })}
          </tbody>
        </table>
      </div>

      <p className="text-xs text-neutral-400 mb-6">
        Admin e Superadmin hanno sempre accesso a tutto. Clicca la freccia per espandere i sotto-moduli.
        Togliendo un ruolo dal modulo principale, viene rimosso anche da tutti i sotto-moduli.
      </p>

      {error && <p className="text-red-600 text-sm mb-4">{error}</p>}

      <div className="flex items-center gap-4">
        <Btn variant="success" size="md" onClick={handleSave} disabled={saving} loading={saving}>
          Salva permessi
        </Btn>
        {saved && <StatusBadge tone="success" size="md">✓ Salvato</StatusBadge>}
      </div>
    </>
  );
}

// ---------------------------------------------------------------------------
// TAB BACKUP
// ---------------------------------------------------------------------------
function TabBackup() {
  const [info, setInfo] = useState(null);
  const [backups, setBackups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);
  const [downloadingFile, setDownloadingFile] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // ── Health del sistema di backup post-incidente 4 mag 2026 ──
  // Legge /system/backup-health (popolato da scripts/backup_db.sh v2 +
  // check_backup_health.sh). Vedi docs/sicurezza_backup.md.
  const [health, setHealth] = useState(null);
  const [healthExpanded, setHealthExpanded] = useState(false);

  async function loadHealth() {
    try {
      const res = await apiFetch(`${API_BASE}/system/backup-health`);
      if (res.ok) setHealth(await res.json());
    } catch (e) { /* silente, non bloccante */ }
  }
  useEffect(() => { loadHealth(); }, []);

  async function loadData() {
    setLoading(true);
    setError("");
    try {
      const [infoRes, listRes] = await Promise.all([
        apiFetch(`${API_BASE}/backup/info`),
        apiFetch(`${API_BASE}/backup/list`),
      ]);
      if (!infoRes.ok || !listRes.ok) throw new Error("Errore nel caricamento");
      setInfo(await infoRes.json());
      const listData = await listRes.json();
      setBackups(listData.backups || []);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  useEffect(() => { loadData(); }, []);

  async function handleDownloadNow() {
    setDownloading(true);
    setError("");
    setSuccess("");
    try {
      const res = await apiFetch(`${API_BASE}/backup/download`);
      if (!res.ok) throw new Error("Errore durante il backup");
      const blob = await res.blob();
      const filename = res.headers.get("Content-Disposition")?.match(/filename="(.+)"/)?.[1]
        || `trgb-backup-${new Date().toISOString().slice(0,16).replace(/[T:]/g, "-")}.tar.gz`;
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      setSuccess("Backup scaricato!");
      setTimeout(() => setSuccess(""), 4000);
    } catch (e) { setError(e.message); }
    finally { setDownloading(false); }
  }

  async function handleDownloadDaily(filename) {
    setDownloadingFile(filename);
    setError("");
    try {
      const res = await apiFetch(`${API_BASE}/backup/download/${filename}`);
      if (!res.ok) throw new Error("Errore nel download");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (e) { setError(e.message); }
    finally { setDownloadingFile(null); }
  }

  if (loading) return <p className="text-center text-neutral-400 py-12">Caricamento...</p>;
  if (error && !info) return <div className="bg-red-50 text-red-700 border border-red-200 rounded-xl p-4">{error}</div>;

  // Stato di allarme sul backup automatico:
  //   verde  = < 30h      (cron giornaliero regolare)
  //   amber  = 30h – 48h  (saltato 1 giorno, ancora tollerabile)
  //   red    = > 48h o null (sistema rotto o mai fatto)
  const ageH = info?.last_backup_age_hours;
  let backupAlert = null;
  if (info) {
    if (ageH == null) {
      backupAlert = {
        tone: "red",
        title: "Nessun backup automatico trovato",
        msg: "Il cron di backup giornaliero non ha mai prodotto un file, oppure la cartella è vuota. Controlla lo script scripts/backup_db.sh sul VPS.",
      };
    } else if (ageH > 48) {
      backupAlert = {
        tone: "red",
        title: `Ultimo backup di ${Math.round(ageH)} ore fa`,
        msg: `Sono passate più di 48 ore dall'ultimo backup automatico. Verifica che il cron e scripts/backup_db.sh funzionino.`,
      };
    } else if (ageH > 30) {
      backupAlert = {
        tone: "amber",
        title: `Ultimo backup di ${Math.round(ageH)} ore fa`,
        msg: "Il backup notturno potrebbe essere stato saltato. Se persiste oltre le 48h diventa un allarme rosso.",
      };
    }
  }

  return (
    <div className="space-y-8">

      {/* ── HEALTH SISTEMA BACKUP (post-incidente 4 mag 2026) ── */}
      {health && <BackupHealthCard health={health} expanded={healthExpanded} setExpanded={setHealthExpanded} onReload={loadHealth} />}

      {/* WARNING ETÀ BACKUP */}
      {backupAlert && (
        <div className={
          backupAlert.tone === "red"
            ? "bg-red-50 border border-red-200 text-red-800 rounded-2xl px-5 py-4"
            : "bg-amber-50 border border-amber-200 text-amber-800 rounded-2xl px-5 py-4"
        }>
          <div className="flex items-start gap-3">
            <span className="text-2xl leading-none">
              {backupAlert.tone === "red" ? "🚨" : "⚠️"}
            </span>
            <div className="flex-1">
              <p className="font-semibold text-sm">{backupAlert.title}</p>
              <p className="text-xs mt-1 opacity-90">{backupAlert.msg}</p>
            </div>
          </div>
        </div>
      )}

      {/* STATO DATABASE */}
      {info && (
        <div>
          <h3 className="text-lg font-semibold text-neutral-800 mb-3">Database attivi</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {info.databases.filter(d => d.exists).map((db) => (
              <div key={db.name} className="flex items-center justify-between bg-neutral-50 rounded-xl px-4 py-3 border border-neutral-200">
                <span className="text-sm font-medium text-neutral-700">{db.name}</span>
                <span className="text-xs text-neutral-500">{db.size_mb} MB</span>
              </div>
            ))}
          </div>
          {info.last_backup && (
            <p className="text-xs text-neutral-400 mt-3">
              Ultimo backup automatico: <strong>{info.last_backup.date}</strong> ({info.last_backup.size_mb} MB)
              {ageH != null && ageH <= 30 && (
                <span className="ml-2 text-emerald-600">· {ageH < 1 ? "poco fa" : `${Math.round(ageH)}h fa`}</span>
              )}
            </p>
          )}
        </div>
      )}

      {/* DOWNLOAD ISTANTANEO */}
      <div className="bg-neutral-50 border border-neutral-200 rounded-2xl p-6">
        <h3 className="text-lg font-semibold text-neutral-800 mb-2">Scarica backup adesso</h3>
        <p className="text-sm text-neutral-600 mb-4">
          Crea un backup fresco di tutti i database e scaricalo sul tuo computer.
        </p>
        <Btn variant="primary" size="md" onClick={handleDownloadNow} disabled={downloading} loading={downloading}>
          💾 Scarica backup completo
        </Btn>
        {success && <p className="text-green-600 text-sm font-medium mt-3">{success}</p>}
        {error && <p className="text-red-600 text-sm mt-3">{error}</p>}
      </div>

      {/* LISTA BACKUP GIORNALIERI */}
      {backups.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-neutral-800 mb-3">Backup giornalieri sul server</h3>
          <div className="overflow-x-auto rounded-xl border border-neutral-200">
            <table className="w-full text-sm">
              <thead className="bg-neutral-50 border-b border-neutral-200">
                <tr>
                  <th className="text-left px-5 py-3 font-semibold text-neutral-600">Data</th>
                  <th className="text-right px-5 py-3 font-semibold text-neutral-600">Dimensione</th>
                  <th className="text-right px-5 py-3 font-semibold text-neutral-600"></th>
                </tr>
              </thead>
              <tbody>
                {backups.slice(0, 10).map((b) => (
                  <tr key={b.filename} className="border-b border-neutral-100 hover:bg-neutral-50">
                    <td className="px-5 py-3 text-neutral-800">{b.date}</td>
                    <td className="px-5 py-3 text-right text-neutral-500">{b.size_mb} MB</td>
                    <td className="px-5 py-3 text-right">
                      <Btn
                        variant="chip"
                        tone="blue"
                        size="sm"
                        onClick={() => handleDownloadDaily(b.filename)}
                        disabled={downloadingFile === b.filename}
                        loading={downloadingFile === b.filename}
                      >
                        Scarica
                      </Btn>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {backups.length > 10 && (
            <p className="text-xs text-neutral-400 mt-2">Mostrati i 10 backup più recenti su {backups.length} totali.</p>
          )}
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// BACKUP HEALTH CARD — dashboard visiva sistema backup post-incidente 4 mag 2026
// Legge /system/backup-health (vedi main.py) e mostra:
//  - Status badge generale (verde/giallo/rosso)
//  - 4 mini-card: hourly, daily, drive, last_known_good
//  - Tabella espandibile dei file LKG con dimensione/età/integrità
//  - Lista issues attive
// ---------------------------------------------------------------------------
function BackupHealthCard({ health, expanded, setExpanded, onReload }) {
  const statusColors = {
    healthy:   { bg: "bg-emerald-50", border: "border-emerald-200", text: "text-emerald-800", icon: "✅", label: "SISTEMA SANO" },
    unhealthy: { bg: "bg-red-50",     border: "border-red-200",     text: "text-red-800",     icon: "🚨", label: "PROBLEMI RILEVATI" },
    unknown:   { bg: "bg-amber-50",   border: "border-amber-200",   text: "text-amber-800",   icon: "⚠️", label: "STATO SCONOSCIUTO" },
  };
  const sc = statusColors[health.status] || statusColors.unknown;

  const fmtAge = (val, unit) => {
    if (val == null) return "—";
    if (unit === "min" && val >= 60) return `${Math.floor(val / 60)}h ${val % 60}m fa`;
    return `${val} ${unit} fa`;
  };

  // Mini-card colore: verde se entro soglia, ambra warning, rosso oltre
  const ageBadge = (val, warnThr, errThr, unit) => {
    if (val == null) return { color: "bg-red-100 text-red-700", text: "mai" };
    if (val > errThr) return { color: "bg-red-100 text-red-700", text: fmtAge(val, unit) };
    if (val > warnThr) return { color: "bg-amber-100 text-amber-700", text: fmtAge(val, unit) };
    return { color: "bg-emerald-100 text-emerald-700", text: fmtAge(val, unit) };
  };

  const hourly = ageBadge(health.ages?.hourly_min, 70, 180, "min");
  const daily  = ageBadge(health.ages?.daily_h, 12, 25, "h");
  const drive  = ageBadge(health.ages?.drive_h, 12, 25, "h");
  const lkg = health.lkg_summary || { ok: 0, total_expected: 0, missing: 0, stub: 0, corrupt: 0 };
  const lkgOk = lkg.ok === lkg.total_expected && lkg.total_expected > 0;
  const lkgBadge = lkgOk
    ? { color: "bg-emerald-100 text-emerald-700", text: `${lkg.ok}/${lkg.total_expected} integri` }
    : { color: "bg-red-100 text-red-700", text: `${lkg.ok}/${lkg.total_expected} OK · ${lkg.missing}M ${lkg.stub}S ${lkg.corrupt}C` };
  // Restore di prova settimanale (scripts/restore_test.py): fallito = rosso,
  // oltre 8 giorni = rosso, mai fatto = ambra (parte al primo daily delle 03:00).
  const rt = health.last_restore_test;
  const rtDays = rt ? Math.floor((rt.age_h ?? 0) / 24) : null;
  const rtWhen = rt ? (rtDays === 0 ? "oggi" : rtDays === 1 ? "ieri" : `${rtDays} giorni fa`) : null;
  const restoreBadge = !rt
    ? { color: "bg-amber-100 text-amber-700", text: "mai provato" }
    : rt.status !== "ok"
      ? { color: "bg-red-100 text-red-700", text: `fallito ${rtWhen}` }
      : (rt.age_h ?? 0) > 192
        ? { color: "bg-red-100 text-red-700", text: rtWhen }
        : { color: "bg-emerald-100 text-emerald-700", text: `${rt.db_ok}/${rt.db_total} DB · ${rtWhen}` };

  return (
    <div className={`${sc.bg} ${sc.border} border-2 rounded-2xl p-5`}>
      {/* HEADER */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <span className="text-2xl">{sc.icon}</span>
          <div>
            <h3 className={`font-bold ${sc.text}`}>{sc.label}</h3>
            <p className="text-xs text-neutral-600">Stato sistema backup post-incidente 4 mag 2026</p>
          </div>
        </div>
        <button onClick={onReload} className="text-xs text-neutral-600 hover:text-neutral-800 underline">
          ↻ Ricarica
        </button>
      </div>

      {/* MINI CARDS */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 mb-3">
        <MiniCard icon="⏱" label="Backup orario"  badge={hourly} />
        <MiniCard icon="📅" label="Backup daily"   badge={daily} />
        <MiniCard icon="☁️" label="Drive sync"     badge={drive} />
        <MiniCard icon="🛡" label="Last known good" badge={lkgBadge} />
        <MiniCard icon="🧪" label="Restore di prova" badge={restoreBadge} />
      </div>

      {/* ISSUES */}
      {health.issues?.length > 0 && (
        <div className="bg-white/60 rounded-xl px-4 py-3 mb-3">
          <p className="text-xs font-semibold text-neutral-700 mb-1">⚠️ Issues attive ({health.issues.length}):</p>
          <ul className="text-xs text-neutral-700 space-y-0.5 list-disc list-inside">
            {health.issues.map((iss, i) => <li key={i}>{iss}</li>)}
          </ul>
        </div>
      )}

      {/* TOGGLE EXPANDED */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="text-xs text-neutral-600 hover:text-neutral-800 underline"
      >
        {expanded ? "▲ Nascondi dettaglio file" : "▼ Mostra dettaglio file last_known_good"}
      </button>

      {/* TABELLA FILE LKG */}
      {expanded && health.lkg_files?.length > 0 && (
        <div className="mt-3 bg-white rounded-xl overflow-hidden border border-neutral-200">
          <table className="w-full text-xs">
            <thead className="bg-neutral-50 text-neutral-600">
              <tr>
                <th className="text-left px-3 py-2 font-semibold">File</th>
                <th className="text-right px-3 py-2 font-semibold">Dimensione</th>
                <th className="text-right px-3 py-2 font-semibold">Età</th>
                <th className="text-center px-3 py-2 font-semibold">Stato</th>
              </tr>
            </thead>
            <tbody>
              {health.lkg_files.map((f) => {
                const ok = f.status === "ok";
                return (
                  <tr key={f.name} className="border-t border-neutral-100">
                    <td className="px-3 py-1.5 font-mono">{f.name}</td>
                    <td className="px-3 py-1.5 text-right text-neutral-600">
                      {f.size_mb > 0 ? `${f.size_mb.toFixed(1)} MB` : "—"}
                    </td>
                    <td className="px-3 py-1.5 text-right text-neutral-600">
                      {f.age_h == null ? "—" : f.age_h < 1 ? "< 1h" : `${f.age_h}h`}
                    </td>
                    <td className="px-3 py-1.5 text-center">
                      {ok
                        ? <span className="text-emerald-600">✓</span>
                        : <span className="text-red-600 font-mono">{f.status}</span>}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* TIMESTAMP ULTIMO CHECK */}
      {health.last_health_check?.timestamp && (
        <p className="text-xs text-neutral-500 mt-3">
          Ultimo check: {health.last_health_check.timestamp}
        </p>
      )}
    </div>
  );
}

function MiniCard({ icon, label, badge }) {
  return (
    <div className="bg-white rounded-xl px-3 py-2.5 border border-neutral-200">
      <div className="flex items-center gap-1.5 text-neutral-600 text-xs mb-1">
        <span>{icon}</span>
        <span>{label}</span>
      </div>
      <span className={`inline-block text-xs font-semibold px-2 py-0.5 rounded ${badge.color}`}>
        {badge.text}
      </span>
    </div>
  );
}

// ---------------------------------------------------------------------------
// TAB EMAIL — canale di invio (mattone M.D)
// ---------------------------------------------------------------------------
// Config del locale, non del server: ogni installazione ha la sua casella e la
// imposta da qui, senza aprire un terminale. Il .env resta come fallback per
// chi era già configurato così. La password non torna mai dall'API: si vede
// "impostata" e si può solo sostituire.
function TabEmail() {
  const VUOTO = { host: "", port: "465", user: "", from_addr: "", from_name: "", test_to: "" };
  const [form, setForm] = useState(VUOTO);
  const [stato, setStato] = useState(null);
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [okMsg, setOkMsg] = useState("");

  const carica = async () => {
    try {
      const res = await apiFetch(`${API_BASE}/email/config/`);
      const d = await res.json();
      if (!res.ok) throw new Error(d.detail || "Errore");
      setStato(d);
      setForm({
        host: d.host || "", port: d.port || "465", user: d.utente || "",
        from_addr: d.mittente || "", from_name: d.mittente_nome || "", test_to: d.test_to || "",
      });
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { carica(); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, []);

  const salva = async () => {
    setSaving(true); setError(""); setOkMsg("");
    try {
      const body = { ...form };
      if (password) body.password = password;
      const res = await apiFetch(`${API_BASE}/email/config/`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const d = await res.json();
      if (!res.ok) throw new Error(d.detail || "Errore salvataggio");
      setStato(d.stato); setPassword("");
      setOkMsg("Salvato. Vale da subito, senza riavviare niente.");
      setTimeout(() => setOkMsg(""), 5000);
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const prova = async () => {
    setSaving(true); setError(""); setOkMsg("");
    try {
      const res = await apiFetch(`${API_BASE}/email/test/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form.test_to ? { to: form.test_to } : {}),
      });
      const d = await res.json();
      if (d.ok) setOkMsg(`Email di prova inviata a ${form.test_to || "destinatario salvato"}.`);
      else setError(d.errore || d.detail || "Invio fallito");
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const campo = (key, label, extra = {}) => (
    <div>
      <label className="block text-xs font-semibold text-neutral-600 mb-1">{label}</label>
      <input
        value={form[key]}
        onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
        className="w-full px-3 py-2 border border-neutral-300 rounded-lg text-sm"
        {...extra}
      />
    </div>
  );

  if (loading) return <div className="text-sm text-neutral-500">Caricamento…</div>;

  return (
    <div className="max-w-2xl">
      <h2 className="text-lg font-bold text-neutral-800 mb-1">📧 Canale email</h2>
      <p className="text-sm text-neutral-500 mb-5">
        La casella da cui il gestionale manda le email: comunicazioni agli intermittenti oggi,
        domani anche il resto. Configurazione <strong>di questo locale</strong> — su un'altra
        installazione si mette la sua, senza toccare il server.
      </p>

      {error && <div className="mb-4 px-4 py-3 rounded-lg text-sm bg-red-50 border border-red-200 text-red-800 whitespace-pre-wrap">{error}</div>}
      {okMsg && <div className="mb-4 px-4 py-3 rounded-lg text-sm bg-green-50 border border-green-200 text-green-800">{okMsg}</div>}

      <div className="mb-5 flex items-center gap-3">
        <StatusBadge tone={stato?.configurato ? "success" : "warning"} dot>
          {stato?.configurato ? "Configurato" : "Non configurato"}
        </StatusBadge>
        <span className="text-xs text-neutral-500">
          {stato?.origine === "gestionale"
            ? "impostato da qui"
            : "in uso i valori del file .env del server"}
          {stato?.mancanti?.length ? ` — manca: ${stato.mancanti.join(", ")}` : ""}
        </span>
      </div>

      <div className="bg-neutral-50 border border-neutral-200 rounded-xl p-5 space-y-4">
        <div className="grid grid-cols-2 gap-4">
          {campo("host", "Server SMTP", { placeholder: "smtps.aruba.it" })}
          {campo("port", "Porta", { placeholder: "465" })}
        </div>
        <p className="text-[11px] text-neutral-400 -mt-2">
          Porta 465 = SSL, 587 = STARTTLS. Su Gmail serve una password per app, non quella dell'account.
        </p>

        {campo("user", "Utente", { placeholder: "trgb@tregobbi.it" })}

        <div>
          <label className="block text-xs font-semibold text-neutral-600 mb-1">
            Password {stato?.ha_password && <span className="text-green-700 font-normal">— già impostata, scrivi solo per sostituirla</span>}
          </label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder={stato?.ha_password ? "••••••••" : "password della casella"}
            className="w-full px-3 py-2 border border-neutral-300 rounded-lg text-sm"
          />
          <p className="text-[11px] text-neutral-400 mt-1">
            Salvata cifrata: i backup escono dalla macchina, e in un backup la password non ci deve
            essere in chiaro. La chiave di cifratura sta nel <code>.env</code>, quindi nei backup non c'è.
            {stato && !stato.chiave_cifratura && (
              <span className="text-amber-700"> Chiave non ancora presente: al primo salvataggio ti dico quale riga aggiungere.</span>
            )}
          </p>
        </div>

        <div className="grid grid-cols-2 gap-4">
          {campo("from_addr", "Mittente (From)", { placeholder: "trgb@tregobbi.it" })}
          {campo("from_name", "Nome mittente", { placeholder: "Osteria Tre Gobbi" })}
        </div>
        <p className="text-[11px] text-neutral-400 -mt-2">
          Il mittente dev'essere una casella vera del dominio: quasi tutti i provider rifiutano
          indirizzi inventati.
        </p>

        {campo("test_to", "Destinatario dell'email di prova", { placeholder: "dove mandare la prova" })}

        <div className="flex items-center gap-3 pt-1">
          <Btn onClick={salva} disabled={saving}>{saving ? "Salvo…" : "Salva"}</Btn>
          <Btn variant="secondary" onClick={prova} disabled={saving || !stato?.configurato || !form.test_to}>
            Manda email di prova
          </Btn>
        </div>
      </div>

      <CaselleLette />
    </div>
  );
}

// Caselle lette dal gestionale (2026-11-19): in testa quella del gestionale (trgb@, stesse credenziali del
// canale email qui sopra, risposte ai preventivi), poi le altre del locale (info@, prenotazioni@, la PEC…).
// Tutte in SOLA LETTURA, così il giro mail di Q non dipende dal Mac acceso.
const CARTELLE_CASELLA = [
  ["in_arrivo", "Posta in arrivo"],
  ["inviata", "Inviata (solo intestazioni: per sapere a cosa si è risposto)"],
  ["spam", "Spam"],
  ["cestino", "Cestino"],
];

function CaselleLette() {
  const VUOTA = { id: "", indirizzo: "", nome: "", imap_host: "", imap_port: "993", utente: "", attiva: true,
                  tipo: "comune", proprietario: "", q: true, ruoli: CARTELLE_CASELLA.map(([k]) => k) };
  const TIPI = [
    ["comune", "Comune", "Del locale: la vede chi ha Clienti › Posta (info@, prenotazioni@…)."],
    ["personale", "Personale", "Aziendale ma di una persona: in Posta la vedono lei e il superadmin."],
    ["pec", "PEC", "Posta certificata: a parte in Posta, solo chi ha «Posta · PEC». Da TRGB non parte mai: solo bozza."],
  ];
  const [daEliminare, setDaEliminare] = useState(null);

  const elimina = async (id) => {
    setBusy(true);
    try {
      const r = await apiFetch(`${API_BASE}/email/caselle/${encodeURIComponent(id)}`, { method: "DELETE" });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || `Errore ${r.status}`);
      setDaEliminare(null);
      carica();
    } catch (e) {
      setMsg((m) => ({ ...m, [id]: e.message }));
    } finally {
      setBusy(false);
    }
  };
  const [st, setSt] = useState(null);
  const [lt, setLt] = useState(null);           // lettura della casella del gestionale (/email/lettura/)
  const [form, setForm] = useState(null);       // null = nessun modulo aperto
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState({});           // {id: testo} sotto ogni casella, "" = modulo
  const [errore, setErrore] = useState("");
  const fmt = (s) => (s ? `${s.slice(8, 10)}/${s.slice(5, 7)} ${s.slice(11, 16)}` : "—");

  const carica = () => {
    apiFetch(`${API_BASE}/email/caselle/`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setSt(d))
      .catch(() => {});
    apiFetch(`${API_BASE}/email/lettura/`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setLt(d))
      .catch(() => {});
  };

  const leggiTrgb = async () => {
    setBusy(true);
    try {
      const r = await apiFetch(`${API_BASE}/email/lettura/giro`, { method: "POST" });
      const d = await r.json();
      setMsg((m) => ({ ...m, _trgb: d.esito === "ok" ? `Letta: ${d.nuove} nuove${d.nota ? ` (${d.nota})` : ""}.`
        : d.esito === "saltato" ? `Non letta: ${d.nota}.` : `Errore: ${d.errore || d.detail}` }));
      carica();
    } catch (e) {
      setMsg((m) => ({ ...m, _trgb: e.message }));
    } finally {
      setBusy(false);
    }
  };

  const accendiTrgb = async (attiva) => {
    setBusy(true);
    try {
      const r = await apiFetch(`${API_BASE}/email/lettura/`, {
        method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ attiva }),
      });
      if (r.ok) setLt(await r.json());
    } finally {
      setBusy(false);
    }
  };
  useEffect(() => { carica(); }, []);

  const apri = (c) => {
    setErrore(""); setPassword("");
    setForm(c ? { ...VUOTA, ...c, imap_port: String(c.imap_port || 993) } : { ...VUOTA });
  };

  const salva = async () => {
    setBusy(true); setErrore("");
    try {
      const body = { ...form };
      if (!body.id) delete body.id; else delete body.indirizzo;
      if (password) body.password = password;
      ["ha_password", "password_da", "mancanti", "ultimo_giro", "ultimo_esito", "ultimo_ok", "errori_di_fila",
       "ultimo_errore", "nota", "cartelle"].forEach((k) => delete body[k]);
      body.tipo = body.tipo || "comune";
      body.proprietario = body.tipo === "personale" ? (body.proprietario || "") : "";
      body.q = body.q !== false;
      delete body.pec; delete body.mail_lette;
      const r = await apiFetch(`${API_BASE}/email/caselle/`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Errore salvataggio");
      setForm(null); setPassword("");
      setMsg((m) => ({ ...m, [d.id]: "Salvata. Premi «Prova» per vedere se entra e quali cartelle trova." }));
      carica();
    } catch (e) {
      setErrore(e.message);
    } finally {
      setBusy(false);
    }
  };

  const prova = async (id) => {
    setBusy(true); setMsg((m) => ({ ...m, [id]: "Provo…" }));
    try {
      const r = await apiFetch(`${API_BASE}/email/caselle/${encodeURIComponent(id)}/prova`, { method: "POST" });
      const d = await r.json();
      const testo = d.ok
        ? "Entra. Cartelle: " + Object.entries(d.cartelle_trovate || {})
            .map(([k, v]) => `${k} → ${v.length ? v.join(", ") : "non trovata"}`).join(" · ")
        : `Non entra: ${d.errore || d.detail}`;
      setMsg((m) => ({ ...m, [id]: testo }));
    } catch (e) {
      setMsg((m) => ({ ...m, [id]: e.message }));
    } finally {
      setBusy(false);
    }
  };

  const leggiOra = async (id) => {
    if (!id && lt?.attiva && lt?.configurata) await leggiTrgb();
    setBusy(true);
    try {
      const q = id ? `?casella=${encodeURIComponent(id)}` : "";
      const r = await apiFetch(`${API_BASE}/email/caselle/giro${q}`, { method: "POST" });
      const d = await r.json();
      (d.caselle || []).forEach((c) => {
        const cid = (st?.caselle || []).find((x) => x.indirizzo === c.casella)?.id;
        if (cid) setMsg((m) => ({ ...m, [cid]: c.esito === "ok" ? `Letta: ${c.nuove} nuove${c.nota ? ` (${c.nota})` : ""}.`
          : c.esito === "saltato" ? `Non letta: ${c.nota}.` : `Errore: ${c.errore}` }));
      });
      if (d.esito === "saltato") setErrore(d.nota);
      carica();
    } catch (e) {
      setErrore(e.message);
    } finally {
      setBusy(false);
    }
  };

  const accendi = async (attiva) => {
    setBusy(true);
    try {
      const r = await apiFetch(`${API_BASE}/email/caselle/impostazioni`, {
        method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ attiva }),
      });
      if (r.ok) setSt(await r.json());
    } finally {
      setBusy(false);
    }
  };

  const campo = (key, label, extra = {}) => (
    <div>
      <label className="block text-xs font-semibold text-neutral-600 mb-1">{label}</label>
      <input
        value={form[key] ?? ""}
        onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
        className="w-full px-3 py-2 border border-neutral-300 rounded-lg text-sm"
        {...extra}
      />
    </div>
  );

  if (!st) return null;
  const caselle = st.caselle || [];
  return (
    <div className="mt-8">
      <h2 className="text-lg font-bold text-neutral-800 mb-1">📥 Caselle lette dal gestionale</h2>
      <p className="text-sm text-neutral-500 mb-4">
        Le caselle del locale lette in <strong>sola lettura</strong>: il gestionale non cancella, non sposta, non segna
        come lette e non manda niente. Delle altre caselle legge posta in arrivo, spam e cestino (le mail vere finite lì
        si vedono) e le intestazioni dell'Inviata, per sapere a cosa si è già risposto. Si leggono tutte insieme in
        Clienti › Posta, e Q le legge dal connettore per il giro della posta, anche col Mac spento.
      </p>

      {errore && <div className="mb-4 px-4 py-3 rounded-lg text-sm bg-red-50 border border-red-200 text-red-800 whitespace-pre-wrap">{errore}</div>}

      <div className="space-y-3">
        {lt && (
          <div className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 text-sm">
            <div className="flex flex-wrap items-center gap-3">
              <strong className="text-neutral-800">{lt.utente || "Casella del gestionale"}</strong>
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-700 font-medium">gestionale · preventivi</span>
              <StatusBadge tone={!lt.attiva ? "neutral" : lt.errori_di_fila > 0 || !lt.configurata ? "warning" : "success"} dot>
                {!lt.attiva ? "Spenta" : !lt.configurata ? "Non configurata" : lt.errori_di_fila > 0 ? "Errori" : "Attiva"}
              </StatusBadge>
              <span className="text-xs text-neutral-500">
                {lt.imap_host ? `${lt.imap_host}:${lt.imap_port} · ${lt.cartella}` : "server IMAP non impostato"} · ogni {lt.minuti} min
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs text-neutral-600 mt-2">
              <div>Ultimo giro: <strong>{fmt(lt.ultimo_giro)}</strong></div>
              <div>Ultima lettura riuscita: <strong>{fmt(lt.ultimo_ok)}</strong></div>
            </div>
            <div className="text-[11px] text-neutral-500 mt-1">
              Server e password sono quelli del canale email qui sopra. Le risposte dei clienti si collegano da sole ai preventivi
              {lt.mancanti?.length ? ` — manca: ${lt.mancanti.join(", ")}` : ""}.
            </div>
            {lt.ultimo_errore && (
              <div className="mt-2 px-3 py-2 rounded-lg text-xs bg-amber-50 border border-amber-200 text-amber-800">
                {lt.errori_di_fila} giri falliti di fila — {lt.ultimo_errore}
              </div>
            )}
            {msg._trgb && <div className="text-xs text-neutral-700 mt-2">{msg._trgb}</div>}
            <div className="flex flex-wrap items-center gap-2 mt-3">
              <Btn size="sm" variant="secondary" onClick={leggiTrgb} disabled={busy || !lt.attiva || !lt.configurata}>Leggi adesso</Btn>
              <Btn size="sm" variant="secondary" onClick={() => accendiTrgb(!lt.attiva)} disabled={busy}>
                {lt.attiva ? "Spegni" : "Accendi"}
              </Btn>
            </div>
          </div>
        )}
        {caselle.map((c) => (
          <div key={c.id} className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 text-sm">
            <div className="flex flex-wrap items-center gap-3">
              <strong className="text-neutral-800">{c.indirizzo}</strong>
              {c.tipo === "pec"
                ? <span className="text-[10px] px-1.5 py-0.5 rounded bg-violet-700 text-white font-medium">⚖️ PEC</span>
                : c.proprietario
                  ? <span className="text-[10px] px-1.5 py-0.5 rounded bg-violet-100 text-violet-700 font-medium">👤 personale · {c.proprietario}</span>
                  : <span className="text-[10px] px-1.5 py-0.5 rounded bg-teal-100 text-teal-800 font-medium">comune</span>}
              {c.q === false && <span className="text-[10px] px-1.5 py-0.5 rounded bg-neutral-200 text-neutral-600 font-medium">Q non la legge</span>}
              <StatusBadge
                tone={!c.attiva ? "neutral" : c.mancanti?.length || c.errori_di_fila > 0 ? "warning" : c.ultimo_ok ? "success" : "neutral"}
                dot
              >
                {!c.attiva ? "Spenta" : c.mancanti?.length ? `Manca: ${c.mancanti.join(", ")}`
                  : c.errori_di_fila > 0 ? "Errori" : c.ultimo_ok ? "Attiva" : "Mai letta"}
              </StatusBadge>
              <span className="text-xs text-neutral-500">
                {c.imap_host}:{c.imap_port}
                {c.password_da === "env" ? " · password dal .env" : ""}
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs text-neutral-600 mt-2">
              <div>Ultimo giro: <strong>{fmt(c.ultimo_giro)}</strong></div>
              <div>Ultima lettura riuscita: <strong>{fmt(c.ultimo_ok)}</strong></div>
            </div>
            {c.cartelle && (
              <div className="text-[11px] text-neutral-500 mt-1">
                {Object.entries(c.cartelle).map(([k, v]) => `${k}: ${v.length ? v.join(", ") : "—"}`).join(" · ")}
              </div>
            )}
            {c.nota && <div className="text-[11px] text-amber-700 mt-1">{c.nota}</div>}
            {c.ultimo_errore && (
              <div className="mt-2 px-3 py-2 rounded-lg text-xs bg-amber-50 border border-amber-200 text-amber-800">
                {c.errori_di_fila} giri falliti di fila — {c.ultimo_errore}
              </div>
            )}
            {msg[c.id] && <div className="text-xs text-neutral-700 mt-2">{msg[c.id]}</div>}
            <div className="flex flex-wrap items-center gap-2 mt-3">
              <Btn size="sm" variant="secondary" onClick={() => apri(c)} disabled={busy}>Modifica</Btn>
              <Btn size="sm" variant="secondary" onClick={() => prova(c.id)} disabled={busy || c.mancanti?.length > 0}>Prova</Btn>
              <Btn size="sm" variant="secondary" onClick={() => leggiOra(c.id)} disabled={busy || c.mancanti?.length > 0}>Leggi adesso</Btn>
              {daEliminare !== c.id && (
                <Btn size="sm" variant="ghost" className="ml-auto" onClick={() => setDaEliminare(c.id)} disabled={busy}
                  title="Toglie la casella dall'elenco: il gestionale smette di leggerla">Elimina</Btn>
              )}
            </div>
            <div>
              {daEliminare === c.id && (
                <div className="mt-3 px-3 py-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-900">
                  <p>
                    Togliere <strong>{c.indirizzo}</strong> dall'elenco? Il gestionale smette di leggerla e sparisce da Posta e da Q.
                    {c.mail_lette > 0
                      ? ` Le ${c.mail_lette} mail già lette non si cancellano: restano in archivio, nascoste, e tornano se ricolleghi la stessa casella.`
                      : " Non ha mai letto una mail."}
                    {" "}Nella casella vera (Mail, Aruba) non cambia niente.
                  </p>
                  <div className="flex gap-2 mt-2">
                    <Btn size="sm" variant="danger" onClick={() => elimina(c.id)} disabled={busy}>Sì, elimina</Btn>
                    <Btn size="sm" variant="ghost" onClick={() => setDaEliminare(null)} disabled={busy}>No</Btn>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {form && (
        <div className="mt-4 bg-white border border-neutral-300 rounded-xl p-5 space-y-4">
          <h3 className="font-semibold text-neutral-800">{form.id ? `Modifica ${form.indirizzo}` : "Nuova casella"}</h3>
          <div className="grid grid-cols-2 gap-4">
            {form.id
              ? <div><label className="block text-xs font-semibold text-neutral-600 mb-1">Indirizzo</label><div className="py-2 text-sm">{form.indirizzo}</div></div>
              : campo("indirizzo", "Indirizzo", { placeholder: "info@tuodominio.it" })}
            {campo("nome", "Nome breve (facoltativo)", { placeholder: "info" })}
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div className="col-span-2">{campo("imap_host", "Server IMAP", { placeholder: "imaps.aruba.it" })}</div>
            {campo("imap_port", "Porta", { placeholder: "993" })}
          </div>
          <p className="text-[11px] text-neutral-400 -mt-2">
            Aruba: caselle del dominio imaps.aruba.it, PEC imaps.pec.aruba.it — porta 993 (SSL).
          </p>
          {campo("utente", "Utente (vuoto = l'indirizzo)", { placeholder: form.indirizzo || "" })}
          <div>
            <label className="block text-xs font-semibold text-neutral-600 mb-1">
              Password {form.ha_password && <span className="text-green-700 font-normal">— già impostata, scrivi solo per sostituirla</span>}
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={form.ha_password ? "••••••••" : "password della casella"}
              autoComplete="new-password"
              className="w-full px-3 py-2 border border-neutral-300 rounded-lg text-sm"
            />
            <p className="text-[11px] text-neutral-400 mt-1">
              Salvata cifrata, come quella del canale email: non esce mai da qui, nemmeno verso Q.
              {!st.chiave_cifratura && <span className="text-amber-700"> Chiave di cifratura non ancora presente: al salvataggio ti dico quale riga aggiungere al .env.</span>}
            </p>
          </div>
          <div>
            <div className="text-xs font-semibold text-neutral-600 mb-1">Cartelle da leggere</div>
            <div className="space-y-1">
              {CARTELLE_CASELLA.map(([k, label]) => (
                <label key={k} className="flex items-center gap-2 text-sm min-h-[32px]">
                  <input
                    type="checkbox"
                    checked={form.ruoli.includes(k)}
                    onChange={(e) => setForm((f) => ({
                      ...f, ruoli: e.target.checked ? [...f.ruoli, k] : f.ruoli.filter((x) => x !== k),
                    }))}
                  />
                  {label}
                </label>
              ))}
            </div>
            <p className="text-[11px] text-neutral-400 mt-1">I nomi delle cartelle li trova da solo (anche «Posta inviata», «Indesiderata», «Cestino»).</p>
          </div>
          <div>
            <div className="text-xs font-semibold text-neutral-600 mb-1">Che casella è</div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              {TIPI.map(([k, nome, cosa]) => (
                <label key={k} className={`flex items-start gap-2 p-3 rounded-lg border text-sm cursor-pointer min-h-[44px] ${(form.tipo || "comune") === k ? "border-brand-blue bg-blue-50" : "border-neutral-200 bg-white"}`}>
                  <input type="radio" name="tipo-casella" className="mt-1" checked={(form.tipo || "comune") === k}
                    onChange={() => setForm((f) => ({ ...f, tipo: k }))} />
                  <span><strong className="block text-neutral-800">{nome}</strong><span className="text-[11px] text-neutral-500">{cosa}</span></span>
                </label>
              ))}
            </div>
            {form.tipo === "personale" && (
              <div className="mt-2">
                <label className="block text-xs font-semibold text-neutral-600 mb-1">Di chi è</label>
                <select
                  value={form.proprietario || ""}
                  onChange={(e) => setForm((f) => ({ ...f, proprietario: e.target.value }))}
                  className="w-full px-3 py-2 border border-neutral-300 rounded-lg text-sm bg-white min-h-[40px]"
                >
                  <option value="">Scegli l'utente…</option>
                  {(st.utenti || []).map((u) => <option key={u} value={u}>{u}</option>)}
                </select>
                <p className="text-[11px] text-neutral-400 mt-1">Ognuno può anche collegare la propria da Clienti › Posta › «La mia casella».</p>
              </div>
            )}
          </div>
          <label className="flex items-center gap-2 text-sm min-h-[32px]">
            <input type="checkbox" checked={form.q !== false} onChange={(e) => setForm((f) => ({ ...f, q: e.target.checked }))} />
            La legge anche Q (l'AI, dal connettore: giro della posta, bozze di risposta)
          </label>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={!!form.attiva} onChange={(e) => setForm((f) => ({ ...f, attiva: e.target.checked }))} />
            Leggila
          </label>
          <div className="flex items-center gap-3 pt-1">
            <Btn onClick={salva} disabled={busy}>{busy ? "Salvo…" : "Salva"}</Btn>
            <Btn variant="secondary" onClick={() => setForm(null)} disabled={busy}>Annulla</Btn>
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-3 mt-4">
        {!form && <Btn onClick={() => apri(null)} disabled={busy}>+ Aggiungi casella</Btn>}
        {caselle.length > 0 && (
          <>
            <Btn variant="secondary" onClick={() => leggiOra(null)} disabled={busy}>{busy ? "Leggo…" : "Leggi tutte adesso"}</Btn>
            <Btn variant="secondary" onClick={() => accendi(!st.attiva)} disabled={busy}>
              {st.attiva ? "Spegni la lettura delle altre caselle" : "Accendi la lettura delle altre caselle"}
            </Btn>
          </>
        )}
      </div>
    </div>
  );
}


// ---------------------------------------------------------------------------
// «VEDI COME» — durata (minuti) e registro, solo superadmin (2026-11-06)
// ---------------------------------------------------------------------------
function VediComeImpostazioni() {
  const [minuti, setMinuti] = useState("");
  const [salvati, setSalvati] = useState(null);
  const [registro, setRegistro] = useState([]);
  const [msg, setMsg] = useState("");

  const carica = () =>
    apiFetch(`${API_BASE}/auth/vedi-come/impostazioni`)
      .then((r) => r.json())
      .then((d) => { setMinuti(String(d.minuti)); setSalvati(d.minuti); setRegistro(d.registro || []); })
      .catch(() => setMsg("Non riesco a leggere le impostazioni di «Vedi come»"));
  useEffect(() => { carica(); }, []);

  async function salva() {
    setMsg("");
    const n = parseInt(minuti, 10);
    const r = await apiFetch(`${API_BASE}/auth/vedi-come/impostazioni`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ minuti: n }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { setMsg(typeof d.detail === "string" ? d.detail : "Valore non valido (1–1440)"); return; }
    setSalvati(d.minuti); setMsg("Salvato");
  }

  return (
    <div className="mt-6 bg-white rounded-[14px] shadow-[0_2px_10px_rgba(0,0,0,.06)] p-5">
      <h3 className="text-base font-semibold text-brand-ink">👁 Vedi come</h3>
      <p className="text-sm text-neutral-500 mt-1">
        Dal 👁 in alto vedi e provi TRGB come una persona o un ruolo. Scade da sola dopo:
      </p>
      <div className="flex items-center gap-2 mt-3">
        <input
          type="number" min={1} max={1440} value={minuti}
          onChange={(e) => setMinuti(e.target.value)}
          className="w-24 border border-neutral-300 rounded-lg px-3 py-2 text-sm"
        />
        <span className="text-sm text-neutral-600">minuti</span>
        <Btn size="sm" onClick={salva} disabled={String(salvati) === minuti}>Salva</Btn>
        {msg && <span className="text-xs text-neutral-500">{msg}</span>}
      </div>
      <div className="text-[11px] uppercase tracking-wider text-neutral-400 mt-5 mb-1">Registro</div>
      {registro.length === 0
        ? <div className="text-sm text-neutral-400">Ancora nessuna volta.</div>
        : (
          <ul className="text-sm text-neutral-700 space-y-1">
            {registro.map((r) => <li key={r.id}>{r.frase}</li>)}
          </ul>
        )}
    </div>
  );
}
