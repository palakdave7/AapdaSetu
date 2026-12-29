"use client";

import { useEffect, useState } from "react";
import { Activity, AlertTriangle, LayoutDashboard, MapPin, Users } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Dashboard() {
  const [data,setData] = useState<any>(null);
  useEffect(()=>{
    const load=()=>fetch(`${API}/api/dashboard`).then(r=>r.json()).then(setData).catch(()=>setData(null));
    load();
    const source = new EventSource(`${API}/api/events`);
    source.onmessage=load;
    return ()=>source.close();
  },[]);
  const metrics=[["Total incidents",data?.total],["Critical",data?.critical],["High",data?.high],["Unassigned",data?.unassigned]];
  return <main className="dashboard">
    <aside className="sidebar"><div className="brand" style={{marginBottom:"2rem"}}><span className="brand-mark">A</span>AapdaSetu</div>
      <a href="#"><LayoutDashboard size={18}/> Overview</a><a href="#incidents"><AlertTriangle size={18}/> Incidents</a><a href="#"><MapPin size={18}/> Live map</a><a href="#"><Users size={18}/> Volunteers</a><a href="#"><Activity size={18}/> Activity</a>
    </aside>
    <section className="content">
      <div className="page-head"><div><div className="eyebrow">Operations console</div><h1>Incident overview</h1></div><span className="status-pill"><span className="dot"/> Live database</span></div>
      <div className="metric-grid">{metrics.map(([label,value])=><div className="metric" key={label}><span className="muted">{label}</span><strong>{value ?? "—"}</strong></div>)}</div>
      <h2 id="incidents" style={{marginTop:"2.2rem"}}>Recent incidents</h2>
      <div style={{overflowX:"auto"}}>
        <table className="table"><thead><tr><th>Reference</th><th>Location</th><th>Priority</th><th>Status</th><th>Reported</th></tr></thead>
          <tbody>{data?.incidents?.length ? data.incidents.map((i:any)=><tr key={i.reference}><td><strong>{i.reference}</strong></td><td>{i.location}</td><td><span className={`priority ${i.priority}`}>{i.priority}</span></td><td>{i.status}</td><td>{new Date(i.created_at).toLocaleString()}</td></tr>) :
            <tr><td colSpan={5} className="muted">No incidents yet. Create a synthetic incident through the demo or live call.</td></tr>}</tbody>
        </table>
      </div>
    </section>
  </main>;
}
