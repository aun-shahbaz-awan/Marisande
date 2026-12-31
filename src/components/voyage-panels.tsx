'use client';
import Link from 'next/link';
import { useEffect, useMemo } from 'react';
import { useApp } from './store';
import { Go, Stepper } from './bits';
import { PortTags, Sheet } from './Hud';
import { frameUp } from './Stage';
import { VOYAGES, voyageOf, type VoyageId } from '@/lib/voyages';
import { dateOf, fmtDate, usd } from '@/lib/plan';
import { CABINS } from '@/lib/ship';

export function Home() { return <section className="hero"><h1>Your cabin, before you sail.</h1><p>MS Sabine has {CABINS.length} cabins on four decks. Open the ship, step inside the exact one you want, and look out from its window at any hour of the day.</p><div className="row"><Go href="/voyages">Choose a voyage</Go><Go href="/ship" quiet>Open the ship</Go></div><p className="hero-h"><span className="h-m">Or point at any balcony, pool or restaurant, then click to go in.</span><span className="h-t">Or tap any balcony, pool or restaurant on the ship.</span></p></section>; }

export function Voyages() { const P = useApp(s => s.prices), set = useApp(s => s.set); const tags = useMemo(() => VOYAGES.flatMap((v, i) => { const d = v.days.filter(q => q.kind !== 'sea'); const m = d[Math.floor(d.length / 2)]; return [{ name: v.region, lat: m.lat, lon: m.lon, on: true, i }]; }), []); useEffect(() => { set({ day: 0 }); }, [set]); return <><PortTags list={tags} /><Sheet title="Three voyages"><p className="lead">The same ship on three different seas. Pick a route and the water, the sky and the coast change with it.</p><ul className="routes">{VOYAGES.map(v => { const from = Math.min(...Object.values(P.fares[v.id])); return <li key={v.id}><Link href={`/voyages/${v.id}`} scroll={false}><h2>{v.name}</h2><p>{v.line}</p><div><span>{v.region}</span><span>{v.nights} nights</span><span>{v.season}</span><b>from {usd(from)}</b></div></Link></li>; })}</ul></Sheet></>; }

export function Voyage({ id }: { id: VoyageId }) {
  const v = voyageOf(id)!; const { plan, edit, day, set, prices } = useApp(); const mine = plan.v === id; const sails = prices.sailings.filter(s => s.voyage === id && s.open); const s = sails.find(q => q.id === plan.s) ?? sails[0]; const d = v.days[Math.min(day, v.days.length - 1)]; const fares = prices.fares[id];
  useEffect(() => { const st = useApp.getState(); if (st.plan.v !== id) st.edit({ v: id }); st.set({ day: 0, hour: v.hour }); setTimeout(frameUp, 60); }, [id, v.hour]); useEffect(() => { frameUp(); });
  const tags = useMemo(() => v.days.filter((q, i) => q.kind !== 'sea' && q.kind !== 'scenic' && i < v.days.length - (v.days[0].title === v.days[v.days.length - 1].title ? 1 : 0)).map((q, i) => ({ name: q.title.split(' for ')[0], lat: q.lat, lon: q.lon, on: q.title === d.title, i })), [v, d.title]);
  return <><div className="porthole" aria-hidden="true"><i /></div><PortTags list={tags} /><Sheet title={v.name} back={{ href: '/voyages', name: 'All voyages' }}><p className="lead">{v.line}</p>
    <div className="daybar" role="group" aria-label="Days of the voyage">{v.days.map((q, i) => <button key={q.n} type="button" aria-pressed={i === day} onClick={() => set({ day: i })} data-kind={q.kind} aria-label={`Day ${q.n}, ${q.title}`}>{q.n}</button>)}</div>
    <article className="dayinfo" aria-live="polite"><h2>{d.title}</h2><p className="when">{s && fmtDate(dateOf(s.departs, day), { weekday: 'long', day: 'numeric', month: 'long' })}{d.country && `, ${d.country}`}</p><p>{d.note}</p><p className="when">{d.from && `Alongside from ${d.from}`}{d.from && d.to && ' to '}{d.to && (d.from ? d.to : `Sails at ${d.to}`)}</p></article>
    <h3>When</h3><div className="dates">{sails.map(q => <button key={q.id} type="button" aria-pressed={mine && q.id === s?.id} onClick={() => edit({ v: id, s: q.id })}><b>{fmtDate(dateOf(q.departs), { day: 'numeric', month: 'long' })}</b><small>to {fmtDate(dateOf(q.departs, v.nights), { day: 'numeric', month: 'long', year: 'numeric' })}</small></button>)}{!sails.length && <p>No open dates for this voyage right now. The other two are open.</p>}</div>
    <h3>Who is coming</h3><Stepper label="Adults" value={plan.a} min={1} max={4 - plan.k} on={a => edit({ a })} /><Stepper label="Children" note="Under 16" value={plan.k} min={0} max={4 - plan.a} on={k => edit({ k })} />
    <h3>Cabins from, per person</h3><dl className="fares">{(['inside', 'sea', 'balcony', 'suite'] as const).map(t => <div key={t}><dt>{{ inside: 'Inside', sea: 'Sea view', balcony: 'Balcony', suite: 'Suite' }[t]}</dt><dd>{usd(fares[t])}</dd></div>)}</dl>
    <Go href="/ship">Choose your cabin</Go></Sheet></>; }
