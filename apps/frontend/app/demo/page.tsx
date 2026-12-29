"use client";

import { useState } from "react";
import { Send } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Demo() {
  const [text,setText] = useState("");
  const [reply,setReply] = useState("SIMULATED: Tell me that rising water is entering a home with four people.");
  const [busy,setBusy] = useState(false);
  async function send() {
    setBusy(true);
    const response = await fetch(`${API}/api/demo/chat`, {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
    const data = await response.json();
    setReply(data.reply);
    setBusy(false);
  }
  return <main style={{padding:"5rem 7vw",maxWidth:850,margin:"auto"}}>
    <div className="eyebrow">Clearly simulated - no Twilio call</div><h1>Voice conversation simulator</h1>
    <p className="lead">This demo exercises the incident conversation locally and does not contact emergency organizations.</p>
    <div className="call-card">
      <label>Describe a synthetic flood incident</label>
      <input type="text" value={text} onChange={e=>setText(e.target.value)} placeholder="Four people are trapped, water is rising quickly..." />
      <button className="btn primary" style={{marginTop:"1rem"}} onClick={send} disabled={busy}><Send size={17}/> Send</button>
      <div className="call-log">{reply}</div>
    </div>
  </main>;
}
