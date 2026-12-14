import React from 'react';

const events = [
  { brand: 'Gucci', designer: 'Demna', date: '13 Mar 2025', status: 'Appointment' },
  { brand: 'Burberry', designer: 'Daniel Lee', date: '29 Sep 2022', status: 'Appointment' },
  { brand: 'Bottega Veneta', designer: 'Louise Trotter', date: '12 Dec 2024', status: 'Appointment' },
  { brand: 'Chanel', designer: 'Matthieu Blazy', date: '12 Dec 2024', status: 'Appointment' },
  { brand: 'Saint Laurent', designer: 'Anthony Vaccarello', date: '03 Apr 2016', status: 'Appointment' },
];

export default function App() {
  return <main className="shell">
    <header><p className="eyebrow">FASHION × DATA × STRATEGY</p><h1>The Creative Director Effect</h1>
      <p className="sub">A data-led observatory of creative leadership, cultural attention and disclosed business performance.</p></header>
    <section className="stats"><article><span>01</span><b>Leadership events</b><small>Source-linked event register</small></article><article><span>02</span><b>Consumer attention</b><small>Google Trends indices</small></article><article><span>03</span><b>Financial context</b><small>Reported metrics with disclosure labels</small></article></section>
    <section><div className="section-head"><div><p className="eyebrow">THE DATASET</p><h2>Creative transitions</h2></div><small>Seeded events · verify before analysis</small></div>
      <div className="table-wrap"><table><thead><tr><th>House</th><th>Creative lead</th><th>Announcement</th><th>Event</th></tr></thead><tbody>{events.map(e=><tr key={e.brand}><td>{e.brand}</td><td>{e.designer}</td><td>{e.date}</td><td><i>{e.status}</i></td></tr>)}</tbody></table></div>
    </section>
    <section className="notice"><b>Research note</b><p>This dashboard is a starter interface. Charts will populate when sourced observations are added. Parent-group financial figures must never be presented as standalone brand revenue.</p></section>
    <footer>THE CREATIVE DIRECTOR EFFECT · PORTFOLIO RESEARCH PROJECT</footer>
  </main>;
}
