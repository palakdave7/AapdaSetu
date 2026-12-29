import Link from "next/link";
import { ArrowRight, HeartPulse, Languages, RadioTower, ShieldCheck } from "lucide-react";

export default function Home() {
  return (
    <main className="shell">
      <header className="topbar">
        <div className="brand"><span className="brand-mark"><RadioTower size={21}/></span>AapdaSetu Voice</div>
        <nav><a href="#how">How it works</a><a href="#safety">Safety</a><Link href="/dashboard">Coordinator dashboard</Link></nav>
      </header>
      <section className="hero">
        <div>
          <div className="eyebrow">Voice-first flood response</div>
          <h1>Help starts with a conversation.</h1>
          <p className="lead">Report flood emergencies in your language. No complicated application. Just call and tell us what happened.</p>
          <div className="actions">
            <Link className="btn primary" href="/call"><HeartPulse size={18}/> Start a voice call <ArrowRight size={17}/></Link>
            <Link className="btn secondary" href="/demo">Try the demo</Link>
          </div>
        </div>
        <div className="call-card">
          <span className="status-pill"><span className="dot"/> Prototype service</span>
          <h2>One call. One verified incident.</h2>
          <p className="muted">Speak naturally in English or Hindi. The assistant gathers location, affected people, immediate danger and support needs.</p>
          <div className="notice"><strong>Not an emergency dispatch service.</strong> This prototype does not replace official emergency services. In immediate danger, contact your local emergency number.</div>
        </div>
      </section>
      <section className="section" id="how">
        <div className="eyebrow">How it works</div>
        <h2>From a natural conversation to coordinated action</h2>
        <div className="grid3">
          <article className="feature"><Languages/><h3>Speak naturally</h3><p>Choose English or Hindi and explain the situation without navigating a complicated form.</p></article>
          <article className="feature"><ShieldCheck/><h3>Details are verified</h3><p>Important facts are confirmed before the incident is registered and a reference is issued.</p></article>
          <article className="feature"><RadioTower/><h3>Coordination begins</h3><p>The dashboard receives the incident, priority explanation and human-review status in real time.</p></article>
        </div>
      </section>
      <footer className="footer" id="safety">AapdaSetu Voice is a hackathon prototype using synthetic demo data. It does not dispatch rescue teams or replace official emergency services.</footer>
    </main>
  );
}
