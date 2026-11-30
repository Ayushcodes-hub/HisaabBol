import React, { useEffect, useMemo, useState } from "react";
import {
  LayoutDashboard, Users, ArrowLeftRight, Mic, Plus, Search,
  LogOut, Wallet, TrendingUp, IndianRupee, Menu, X, Send,
  CheckCircle2, AlertCircle, Volume2, RefreshCw, Store,
  ArrowDownLeft, ArrowUpRight, UserRound, LoaderCircle
} from "lucide-react";
import { supabase } from "./supabase";
import { api } from "./api";
import "./index.css";

type Customer = {
  id: string; name: string; phone?: string | null;
  balance: string | number; created_at?: string;
};
type Transaction = {
  id: string; customer_id: string; customer_name: string;
  transaction_type: "credit" | "repayment";
  amount: string | number; description?: string;
  created_at: string;
};
type Dashboard = {
  total_customers: number; outstanding: string;
  total_credit: string; total_repayment: string;
  today_credit: string; today_repayment: string;
};

const money = (n: unknown) =>
  "₹" + Number(n || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });

const dateText = (v?: string) =>
  v ? new Date(v).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "";

function App() {
  const [session, setSession] = useState<any>(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [authMode, setAuthMode] = useState<"login" | "signup">("login");
  const [authError, setAuthError] = useState("");
  const [authBusy, setAuthBusy] = useState(false);

  const [page, setPage] = useState("dashboard");
  const [shopName, setShopName] = useState("My Shop");
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [mobileMenu, setMobileMenu] = useState(false);

  const [newCustomer, setNewCustomer] = useState(false);
  const [customerName, setCustomerName] = useState("");
  const [customerPhone, setCustomerPhone] = useState("");
  const [savingCustomer, setSavingCustomer] = useState(false);

  const [command, setCommand] = useState("");
  const [listening, setListening] = useState(false);
  const [interpreting, setInterpreting] = useState(false);
  const [voiceResult, setVoiceResult] = useState<any>(null);
  const [voiceError, setVoiceError] = useState("");
  const [savingTransaction, setSavingTransaction] = useState(false);

  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null);
  const [customerHistory, setCustomerHistory] = useState<Transaction[]>([]);

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session);
      setAuthLoading(false);
    });
    const { data: listener } = supabase.auth.onAuthStateChange((_event, next) => {
      setSession(next);
    });
    return () => listener.subscription.unsubscribe();
  }, []);

  useEffect(() => {
    if (session) loadAll();
  }, [session]);

  async function loadAll() {
    setLoading(true);
    setError("");
    try {
      const [shop, dash, cust, tx] = await Promise.all([
        api.get("/api/shop"),
        api.get("/api/dashboard"),
        api.get("/api/customers"),
        api.get("/api/transactions?limit=100")
      ]);
      setShopName(shop.data.shop_name || "My Shop");
      setDashboard(dash.data);
      setCustomers(cust.data);
      setTransactions(tx.data);
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || "Could not load your data.");
    } finally {
      setLoading(false);
    }
  }

  async function authenticate(e: React.FormEvent) {
    e.preventDefault();
    setAuthBusy(true);
    setAuthError("");
    try {
      const result = authMode === "login"
        ? await supabase.auth.signInWithPassword({ email, password })
        : await supabase.auth.signUp({ email, password });
      if (result.error) throw result.error;
      if (authMode === "signup" && !result.data.session) {
        setAuthError("Account created. Verify your email, then log in.");
      }
    } catch (e: any) {
      setAuthError(e.message || "Authentication failed.");
    } finally {
      setAuthBusy(false);
    }
  }

  async function logout() {
    await supabase.auth.signOut();
    setPage("dashboard");
  }

  async function addCustomer(e: React.FormEvent) {
    e.preventDefault();
    if (!customerName.trim()) return;
    setSavingCustomer(true);
    try {
      await api.post("/api/customers", {
        name: customerName.trim(),
        phone: customerPhone.trim() || null
      });
      setCustomerName("");
      setCustomerPhone("");
      setNewCustomer(false);
      await loadAll();
    } catch (e: any) {
      alert(e.response?.data?.detail || "Could not add customer.");
    } finally {
      setSavingCustomer(false);
    }
  }

  async function interpret(textValue = command) {
    if (!textValue.trim()) return;
    setInterpreting(true);
    setVoiceError("");
    setVoiceResult(null);
    try {
      const { data } = await api.post("/api/voice/interpret", { text: textValue });
      setVoiceResult(data);
      if (data.clarification_message && !data.requires_confirmation) {
        setVoiceError(data.clarification_message);
      }
      if (data.intent === "get_customer_balance" && data.balance !== undefined) {
        speak(`${data.customer_name} ka balance ${data.balance} rupaye hai.`);
      }
    } catch (e: any) {
      setVoiceError(e.response?.data?.detail || "Could not understand that command.");
    } finally {
      setInterpreting(false);
    }
  }

  function speak(text: string) {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(new SpeechSynthesisUtterance(text));
    }
  }

  function startListening() {
    const SpeechRecognition = (window as any).SpeechRecognition ||
      (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceError("Speech recognition is not supported in this browser. Type your command instead.");
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = "hi-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => setListening(true);
    recognition.onend = () => setListening(false);
    recognition.onerror = () => {
      setListening(false);
      setVoiceError("Microphone issue. Please allow microphone access or type your command.");
    };
    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setCommand(transcript);
      interpret(transcript);
    };
    recognition.start();
  }

  async function confirmTransaction() {
    if (!voiceResult?.requires_confirmation) return;
    setSavingTransaction(true);
    try {
      await api.post("/api/transactions", {
        customer_id: voiceResult.customer_id,
        transaction_type: voiceResult.transaction_type,
        amount: voiceResult.amount,
        description: command,
        confirmed: true,
        idempotency_key: crypto.randomUUID()
      });
      speak("Transaction successfully saved.");
      setVoiceResult(null);
      setCommand("");
      setVoiceError("Transaction saved successfully!");
      await loadAll();
    } catch (e: any) {
      setVoiceError(e.response?.data?.detail || "Transaction could not be saved.");
    } finally {
      setSavingTransaction(false);
    }
  }

  async function openCustomer(customer: Customer) {
    setSelectedCustomer(customer);
    setPage("customer-detail");
    try {
      const { data } = await api.get(`/api/customers/${customer.id}/transactions`);
      setCustomerHistory(data);
    } catch {
      setCustomerHistory([]);
    }
  }

  const filteredCustomers = useMemo(() =>
    customers.filter(c =>
      c.name.toLowerCase().includes(query.toLowerCase()) ||
      (c.phone || "").includes(query)
    ), [customers, query]);

  if (authLoading) return <div className="loading-screen"><LoaderCircle className="spin" /> Loading HisaabBol...</div>;

  if (!session) return (
    <div className="auth-shell">
      <div className="auth-art">
        <div className="brand"><span className="brand-icon"><IndianRupee /></span> HisaabBol</div>
        <div className="auth-copy">
          <span className="eyebrow">YOUR BUSINESS. YOUR HISAB.</span>
          <h1>Hisab rakho.<br /><em>Business badhao.</em></h1>
          <p>Your friendly digital khata. Record udhaar, track payments and manage customers — just by speaking.</p>
          <div className="auth-feature"><CheckCircle2 /> Simple digital khata</div>
          <div className="auth-feature"><CheckCircle2 /> Voice-first transactions</div>
          <div className="auth-feature"><CheckCircle2 /> Your records, always organised</div>
        </div>
        <div className="auth-foot">Aap bolo. HisaabBol sambhalega.</div>
      </div>
      <form className="auth-card" onSubmit={authenticate}>
        <div className="mobile-brand"><span className="brand-icon"><IndianRupee /></span> HisaabBol</div>
        <span className="eyebrow">{authMode === "login" ? "WELCOME BACK" : "GET STARTED"}</span>
        <h2>{authMode === "login" ? "Sign in to your shop" : "Create your account"}</h2>
        <p className="muted">Manage your business khata in one place.</p>
        <label>Email address</label>
        <input type="email" required value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" />
        <label>Password</label>
        <input type="password" required minLength={6} value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 6 characters" />
        {authError && <div className="notice"><AlertCircle size={17} /> {authError}</div>}
        <button className="primary full" disabled={authBusy}>{authBusy ? "Please wait..." : authMode === "login" ? "Sign in" : "Create account"}</button>
        <p className="switch-auth">
          {authMode === "login" ? "New to HisaabBol?" : "Already have an account?"}
          <button type="button" onClick={() => { setAuthMode(authMode === "login" ? "signup" : "login"); setAuthError(""); }}>
            {authMode === "login" ? "Create account" : "Sign in"}
          </button>
        </p>
      </form>
    </div>
  );

  const nav = [
    { id: "dashboard", label: "Overview", icon: LayoutDashboard },
    { id: "customers", label: "Customers", icon: Users },
    { id: "transactions", label: "Transactions", icon: ArrowLeftRight },
    { id: "voice", label: "Voice assistant", icon: Mic }
  ];

  const title = nav.find(n => n.id === page)?.label ||
    (page === "customer-detail" ? "Customer khata" : "Overview");

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand"><span className="brand-icon"><IndianRupee /></span><span>HisaabBol</span></div>
        <div className="shop-switch"><span className="shop-avatar"><Store size={18} /></span><span><b>{shopName}</b><small>Business account</small></span></div>
        <div className="nav-caption">WORKSPACE</div>
        <nav>{nav.map(n => <button key={n.id} className={`nav-link ${page === n.id ? "active" : ""}`} onClick={() => { setPage(n.id); setMobileMenu(false); }}><n.icon size={19} />{n.label}{n.id === "voice" && <span className="nav-new">LIVE</span>}</button>)}</nav>
        <div className="sidebar-bottom">
          <div className="sidebar-tagline">Aap bolo. HisaabBol sambhalega.</div>
          <button className="nav-link logout" onClick={logout}><LogOut size={18} /> Sign out</button>
        </div>
      </aside>

      {mobileMenu && <div className="mobile-overlay" onClick={() => setMobileMenu(false)} />}
      <main className="main-area">
        <header className="topbar">
          <button className="icon-button mobile-menu-button" onClick={() => setMobileMenu(!mobileMenu)}>{mobileMenu ? <X /> : <Menu />}</button>
          <div><div className="breadcrumb">HisaabBol <span>/</span> {title}</div><h1>{title}</h1></div>
          <div className="top-actions"><span className="online-dot">● <span>Connected</span></span><button className="icon-button" onClick={loadAll} title="Refresh"><RefreshCw size={18} /></button><div className="avatar">{session.user.email?.[0]?.toUpperCase() || "A"}</div></div>
        </header>

        <div className="page-content">
          {error && <div className="notice"><AlertCircle size={18} /> {error} <button onClick={loadAll}>Retry</button></div>}

          {page === "dashboard" && <>
            <div className="welcome-row"><div><h2>Your business at a glance</h2><p>Here is what's happening with your khata today.</p></div><button className="primary" onClick={() => setPage("voice")}><Mic size={17} /> Record transaction</button></div>
            <div className="stat-grid">
              <div className="stat-card main-stat"><div className="stat-top"><span>Outstanding udhaar</span><span className="stat-icon green"><Wallet /></span></div><strong>{money(dashboard?.outstanding)}</strong><small>Total customer balance pending</small></div>
              <div className="stat-card"><div className="stat-top"><span>Total customers</span><span className="stat-icon blue"><Users /></span></div><strong>{dashboard?.total_customers ?? 0}</strong><small>Customers in your khata</small></div>
              <div className="stat-card"><div className="stat-top"><span>Total udhaar given</span><span className="stat-icon orange"><TrendingUp /></span></div><strong>{money(dashboard?.total_credit)}</strong><small>All-time credit recorded</small></div>
              <div className="stat-card"><div className="stat-top"><span>Total repayments</span><span className="stat-icon purple"><ArrowDownLeft /></span></div><strong>{money(dashboard?.total_repayment)}</strong><small>All-time payments received</small></div>
            </div>
            <div className="section-grid">
              <section className="panel"><div className="panel-head"><div><h3>Today's activity</h3><p>Movement in your khata today</p></div><span className="today-pill">TODAY</span></div><div className="activity-row"><span className="activity-icon credit"><ArrowUpRight /></span><div><b>New udhaar</b><small>Credit recorded today</small></div><strong>{money(dashboard?.today_credit)}</strong></div><div className="activity-row"><span className="activity-icon repayment"><ArrowDownLeft /></span><div><b>Payments received</b><small>Repayments today</small></div><strong>{money(dashboard?.today_repayment)}</strong></div></section>
              <section className="panel quick-panel"><h3>Quick actions</h3><p>Keep your business moving.</p><button onClick={() => setPage("voice")}><span className="quick-icon"><Mic /></span><span><b>Speak a transaction</b><small>Record udhaar or repayment</small></span><span className="quick-arrow">→</span></button><button onClick={() => setNewCustomer(true)}><span className="quick-icon blue"><UserRound /></span><span><b>Add a customer</b><small>Create a new khata account</small></span><span className="quick-arrow">→</span></button></section>
            </div>
            <section className="panel table-panel"><div className="panel-head"><div><h3>Recent transactions</h3><p>Your latest khata entries</p></div><button className="text-button" onClick={() => setPage("transactions")}>View all →</button></div><TransactionTable transactions={transactions.slice(0, 6)} /></section>
          </>}

          {page === "customers" && <>
            <div className="welcome-row"><div><h2>Your customers</h2><p>Manage every customer and their outstanding balance.</p></div><button className="primary" onClick={() => setNewCustomer(true)}><Plus size={17} /> Add customer</button></div>
            <div className="search-box"><Search size={18} /><input placeholder="Search customers by name or phone..." value={query} onChange={e => setQuery(e.target.value)} /></div>
            <section className="panel table-panel"><div className="panel-head"><div><h3>Customer directory</h3><p>{filteredCustomers.length} customers found</p></div></div>
              <div className="customer-list">{filteredCustomers.map(c => <button className="customer-row" key={c.id} onClick={() => openCustomer(c)}><span className="customer-avatar">{c.name[0]?.toUpperCase()}</span><span className="customer-info"><b>{c.name}</b><small>{c.phone || "No phone number"}</small></span><span className="customer-balance"><small>Balance due</small><b>{money(c.balance)}</b></span><span className="chevron">→</span></button>)}{filteredCustomers.length === 0 && <Empty text="No customers found. Add your first customer to get started." />}</div>
            </section>
          </>}

          {page === "transactions" && <>
            <div className="welcome-row"><div><h2>Transaction history</h2><p>A complete record of udhaar and repayments.</p></div><button className="primary" onClick={() => setPage("voice")}><Mic size={17} /> New transaction</button></div>
            <section className="panel table-panel"><div className="panel-head"><div><h3>All transactions</h3><p>{transactions.length} entries</p></div></div><TransactionTable transactions={transactions} /></section>
          </>}

          {page === "voice" && <>
            <div className="voice-intro"><span className="eyebrow">YOUR DIGITAL MUNIM</span><h2>Just say it. We'll handle the hisaab.</h2><p>Speak naturally in Hindi, Hinglish or English. Review every transaction before saving.</p></div>
            <section className="voice-card">
              <div className={`mic-orb ${listening ? "listening" : ""}`}><Mic size={32} /></div>
              <h3>{listening ? "Listening to you..." : "What happened today?"}</h3>
              <p>Try: "Ramesh ne 500 rupaye ka udhaar liya"</p>
              <button className={`mic-button ${listening ? "recording" : ""}`} onClick={startListening} disabled={listening}><Mic size={19} /> {listening ? "Listening..." : "Tap to speak"}</button>
              <div className="or-divider"><span>OR TYPE YOUR COMMAND</span></div>
              <div className="command-input"><input value={command} onChange={e => { setCommand(e.target.value); setVoiceResult(null); }} onKeyDown={e => e.key === "Enter" && interpret()} placeholder="e.g. Ramesh ne 200 rupaye wapas diye" /><button onClick={() => interpret()} disabled={interpreting || !command.trim()}>{interpreting ? <LoaderCircle className="spin" /> : <Send size={18} />}</button></div>
              <div className="examples"><span>TRY:</span><button onClick={() => { setCommand("Ramesh ne 500 rupaye ka udhaar liya"); setVoiceResult(null); }}>New udhaar</button><button onClick={() => { setCommand("Ramesh ne 200 rupaye wapas diye"); setVoiceResult(null); }}>Repayment</button><button onClick={() => { setCommand("Ramesh ka balance kya hai"); setVoiceResult(null); }}>Check balance</button></div>
              {voiceError && <div className="notice voice-notice"><AlertCircle size={17} /> {voiceError}</div>}
              {voiceResult && <div className="interpret-card"><div className="interpret-head"><CheckCircle2 size={19} /><b>{voiceResult.requires_confirmation ? "Review before saving" : "Command interpreted"}</b></div><div className="interpret-details"><div><small>CUSTOMER</small><b>{voiceResult.customer_name || "Not identified"}</b></div>{voiceResult.amount && <div><small>AMOUNT</small><b>{money(voiceResult.amount)}</b></div>}{voiceResult.transaction_type && <div><small>TYPE</small><b>{voiceResult.transaction_type === "credit" ? "New udhaar" : "Repayment"}</b></div>}{voiceResult.balance !== undefined && <div><small>CURRENT BALANCE</small><b>{money(voiceResult.balance)}</b></div>}</div>{voiceResult.requires_confirmation && <div className="confirm-actions"><button className="secondary" onClick={() => setVoiceResult(null)}>Cancel</button><button className="primary" onClick={confirmTransaction} disabled={savingTransaction}>{savingTransaction ? "Saving..." : <><CheckCircle2 size={17} /> Confirm & save</>}</button></div>}</div>}
            </section>
            <div className="voice-safety"><CheckCircle2 size={18} /><span><b>You stay in control.</b> HisaabBol never saves a financial transaction without your confirmation.</span></div>
          </>}

          {page === "customer-detail" && selectedCustomer && <>
            <button className="back-link" onClick={() => setPage("customers")}>← Back to customers</button>
            <div className="customer-detail-head"><span className="customer-avatar large">{selectedCustomer.name[0]?.toUpperCase()}</span><div><h2>{selectedCustomer.name}</h2><p>{selectedCustomer.phone || "No phone number added"}</p></div><div className="detail-balance"><small>OUTSTANDING BALANCE</small><strong>{money(selectedCustomer.balance)}</strong></div></div>
            <section className="panel table-panel"><div className="panel-head"><div><h3>Khata ledger</h3><p>All entries for {selectedCustomer.name}</p></div><button className="primary" onClick={() => setPage("voice")}><Mic size={16} /> Record entry</button></div><TransactionTable transactions={customerHistory.map(t => ({...t, customer_name: selectedCustomer.name}))} /></section>
          </>}
        </div>
      </main>

      {newCustomer && <div className="modal-backdrop" onClick={() => setNewCustomer(false)}><form className="modal" onSubmit={addCustomer} onClick={e => e.stopPropagation()}><div className="modal-head"><div><h3>Add a customer</h3><p>Create a new digital khata.</p></div><button type="button" className="icon-button" onClick={() => setNewCustomer(false)}><X /></button></div><label>Customer name *</label><input autoFocus required value={customerName} onChange={e => setCustomerName(e.target.value)} placeholder="e.g. Ramesh Kumar" /><label>Phone number (optional)</label><input value={customerPhone} onChange={e => setCustomerPhone(e.target.value)} placeholder="10-digit mobile number" /><div className="modal-actions"><button type="button" className="secondary" onClick={() => setNewCustomer(false)}>Cancel</button><button className="primary" disabled={savingCustomer}>{savingCustomer ? "Adding..." : "Add customer"}</button></div></form></div>}
      {loading && <div className="loading-strip"><LoaderCircle className="spin" size={16} /> Syncing your khata...</div>}
    </div>
  );
}

function TransactionTable({ transactions }: { transactions: Transaction[] }) {
  if (!transactions.length) return <Empty text="No transactions yet. Your entries will appear here." />;
  return <div className="table-scroll"><table><thead><tr><th>Customer</th><th>TYPE</th><th>DESCRIPTION</th><th>DATE</th><th className="right">AMOUNT</th></tr></thead><tbody>{transactions.map(t => <tr key={t.id}><td><b>{t.customer_name}</b></td><td><span className={`type-pill ${t.transaction_type}`}>{t.transaction_type === "credit" ? "Udhaar" : "Repayment"}</span></td><td className="muted">{t.description || "—"}</td><td className="muted">{dateText(t.created_at)}</td><td className={`right amount ${t.transaction_type}`}>{t.transaction_type === "credit" ? "+" : "−"}{money(t.amount)}</td></tr>)}</tbody></table></div>;
}

function Empty({ text }: { text: string }) {
  return <div className="empty-state"><span><Wallet size={22} /></span><p>{text}</p></div>;
}

export default App;
