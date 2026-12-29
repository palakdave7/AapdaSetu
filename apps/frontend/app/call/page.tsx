"use client";

import { useEffect, useState } from "react";
import { Device } from "@twilio/voice-sdk";
import { Mic, MicOff, Phone, PhoneOff } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function CallPage() {
  const [language, setLanguage] = useState("en");
  const [status, setStatus] = useState("Ready");
  const [device, setDevice] = useState<Device | null>(null);
  const [call, setCall] = useState<any>(null);
  const [transcript, setTranscript] = useState<string[]>([]);

  useEffect(() => () => device?.destroy(), [device]);

  async function startCall() {
    setStatus("Connecting");
    try {
      const response = await fetch(`${API}/api/voice/token?language=${language}`, { method: "POST" });
      if (!response.ok) throw new Error("Twilio calling is not enabled. Try the labelled demo.");
      const { token } = await response.json();
      const nextDevice = new Device(token);
      await nextDevice.register();
      const activeCall = await nextDevice.connect({ params: { Language: language } });
      activeCall.on("disconnect", () => { setStatus("Call ended"); setCall(null); });
      setDevice(nextDevice);
      setCall(activeCall);
      setStatus("Live call");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Unable to connect");
    }
  }

  function hangUp() {
    call?.disconnect();
    device?.destroy();
    setDevice(null);
    setCall(null);
  }

  return (
    <main className="shell" style={{padding:"3rem 7vw"}}>
      <div style={{maxWidth:760,margin:"0 auto"}}>
        <div className="eyebrow">Twilio browser calling</div>
        <h1>Talk to AapdaSetu</h1>
        <p className="lead">This interface initiates a real Twilio browser call when credentials are configured.</p>
        <div className="call-card">
          <label htmlFor="language">Conversation language</label>
          <select id="language" value={language} onChange={(e)=>setLanguage(e.target.value)}>
            <option value="en">English</option>
            <option value="hi">Hindi</option>
            <option value="gu" disabled>Gujarati - experimental, not verified</option>
          </select>
          <p className="status-pill" style={{marginTop:"1rem"}}><span className="dot"/>{status}</p>
          <div className="actions">
            {!call ? <button className="btn primary" onClick={startCall}><Phone size={18}/> Start call</button> :
              <button className="btn" style={{background:"#d84b4b",color:"white"}} onClick={hangUp}><PhoneOff size={18}/> Hang up</button>}
            <button className="btn secondary" onClick={()=>setTranscript(["Microphone is active only during a live call."])}><Mic size={18}/> Microphone status</button>
          </div>
          <div className="call-log">{transcript.length ? transcript.map((line,i)=><div key={i}>{line}</div>) : "Transcript appears here after consent and connection."}</div>
        </div>
      </div>
    </main>
  );
}
