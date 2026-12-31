'use client';
import { useEffect, useRef } from 'react';
import { usePathname, useRouter } from 'next/navigation';
import { getWorld, recall, setWorld, useApp } from './store';
import { cleanPlan, packPlan, perPerson, unpackPlan } from '@/lib/plan';
import { cabinOf, type Cabin, type VenueId, VENUES } from '@/lib/ship';
import { voyageOf, type VoyageId } from '@/lib/voyages';
import type { View } from '@/engine/world';

const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
/** which scene belongs to an address */
export function viewFor(path: string, day: number, ref: string | null, voyage: VoyageId | null): View { const p = path.split('/').filter(Boolean); if (p[0] === 'voyages') return p[1] && voyageOf(p[1]) ? { k: 'voyage', id: p[1] as VoyageId, day } : { k: 'globe' }; if (p[0] === 'ship') return { k: 'ship', deck: p[1] ? Number(p[1]) : null }; if (p[0] === 'compare' || p[0] === 'on-board' && !p[1]) return { k: 'ship', deck: null }; if (p[0] === 'cabins' && cabinOf(p[1])) return { k: 'cabin', no: p[1] }; if (p[0] === 'on-board' && p[1] in VENUES) return { k: 'venue', id: p[1] as VenueId }; if (p[0] === 'book' && ref) return { k: 'pass' }; if ((p[0] === 'days' || p[0] === 'book' || p[0] === 'p') && voyage) return { k: 'voyage', id: voyage, day }; return { k: 'sea' }; }

export default function Stage() {
  const cv = useRef<HTMLCanvasElement>(null), port = useRef<HTMLDivElement>(null); const path = usePathname(), router = useRouter(); const go = useRef(router); go.current = router; const pathRef = useRef(path); pathRef.current = path;
  const ready = useApp(s => s.ready), day = useApp(s => s.day), planDay = useApp(s => s.planDay), ref = useApp(s => s.ref), voyage = useApp(s => s.plan.v), film = useApp(s => s.film);
  // ------------------------------------------------ start the engine once
  useEffect(() => {
    const A = useApp.getState(); const q = new URLSearchParams(location.search); const isFilm = q.get('film') === '1'; const saved = recall(); const old = saved ? unpackPlan(saved) : null; if (old && !location.pathname.startsWith('/p/') && !A.plan.v) A.set({ plan: cleanPlan(old) }); A.set({ mounted: true, film: isFilm, ...(isFilm ? { hour: 18.4 } : {}) }); void A.loadPrices().then(() => useApp.getState().loadStatus());
    let dead = false; const canvas = cv.current!; const off: (() => void)[] = [];
    void (async () => {
      const ok = (() => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; } })(); if (!ok) { A.set({ noGL: true, ready: true, progress: 1 }); return; }
      try {
        const [{ World }] = await Promise.all([import('@/engine/world'), document.fonts.load("600 40px 'Ysabeau Office Variable'"), document.fonts.load("600 40px 'Sofia Sans Extra Condensed Variable'")]); if (dead) return; const t = q.get('q'); const tier = t === 'high' ? 2 : t === 'medium' ? 1 : t === 'low' ? 0 : undefined;
        const w = new World({ canvas, tier, fixed: tier !== undefined, reduced: reduced() && !isFilm, font: "'Ysabeau Office Variable'", onProgress: (p, step) => useApp.getState().set({ progress: p, step }) }); setWorld(w); (window as unknown as { marisande?: unknown }).marisande = w; w.narrow = innerWidth < 860; const size = () => { w.narrow = innerWidth < 860; w.e.resize(innerWidth, innerHeight); frameUp(); }; size(); addEventListener('resize', size); off.push(() => removeEventListener('resize', size));
        w.e.setTime(useApp.getState().hour, true); await w.load(); if (dead) return; const S = useApp.getState();
        w.onLost = t => useApp.getState().note(t, true); w.onBusy = b => useApp.getState().set({ busy: b }); w.onStop = id => useApp.getState().set({ stop: id }); w.onHover = h => useApp.getState().set({ tip: h }); w.e.onStats = s => useApp.getState().set({ stats: s });
        w.onPick = p => { const st = useApp.getState(); if (p.route) go.current.push(`/voyages/${p.route}`, { scroll: false }); else if (p.deck) go.current.push(`/ship/${p.deck}`, { scroll: false }); else if (p.cabin) { st.set({ pick: p.cabin, sheet: st.sheet || 1 }); } };
        if (isFilm) { const { startFilm } = await import('@/engine/film'); await startFilm(w); } else await w.show(viewFor(pathRef.current, S.day, S.ref, S.plan.v), true);
        w.e.start(); S.set({ progress: 1, step: 'Ready' }); setTimeout(() => { if (!dead) useApp.getState().set({ ready: true }); }, 350); if (!isFilm) setTimeout(() => { if (!dead) w.needDecks().catch(() => undefined); }, 2500);
      } catch (e) { console.error(e); A.set({ noGL: true, ready: true, progress: 1 }); }
    })();
    const vis = () => { const w = getWorld(); if (w) w.e.paused = document.hidden; }; document.addEventListener('visibilitychange', vis); off.push(() => document.removeEventListener('visibilitychange', vis));
    return () => { dead = true; off.forEach(f => f()); getWorld()?.dispose(); setWorld(null); };
  }, []);
  // ------------------------------------------------ follow the address
  const pd = path.startsWith('/days') ? planDay : day;
  useEffect(() => { const w = getWorld(); if (!ready || !w || film) return; const v = viewFor(path, pd, ref, voyage); useApp.getState().set({ tip: null, doorOpen: false, stop: null, ...(v.k !== 'ship' ? { pick: null } : {}) }); void w.show(v).then(() => { useApp.getState().set({ stop: w.stopId }); frameUp(); }); if (voyage && (v.k === 'cabin' || v.k === 'venue' || v.k === 'ship')) void w.setRegion(voyage, useApp.getState().day); else if (v.k === 'ship' || v.k === 'cabin' || v.k === 'venue') void w.setRegion('home'); if (v.k === 'globe') w.globe.show(null); if (v.k === 'voyage') w.globe.show(v.id, v.day); frameUp(); }, [path, pd, ref, voyage, ready, film]);
  // ------------------------------------------------ data the ship needs to show
  useEffect(() => useApp.subscribe((s, o) => { const w = getWorld(); if (!w) return; if (s.status !== o.status || s.filter !== o.filter || s.plan !== o.plan || s.prices !== o.prices || (s.ready && !o.ready)) w.setData(s.status, cabinTest()); if (s.hour !== o.hour) w.e.setTime(s.hour); if (s.lamps !== o.lamps) w.setLamps(s.lamps); if (s.doorOpen !== o.doorOpen) w.door(s.doorOpen); if (s.compare !== o.compare || s.pick !== o.pick) { w.compareNo = s.compare; w.lookAt(s.pick); } if (s.sheet !== o.sheet) setTimeout(frameUp, 30); }), []);
  // ------------------------------------------------ hands: mouse, touch, keys
  useEffect(() => {
    const c = cv.current!; const P = new Map<number, { x: number; y: number }>(); let moved = 0, d0 = 0, t0 = 0, last = { x: 0, y: 0 };
    const down = (e: PointerEvent) => { c.setPointerCapture(e.pointerId); P.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0; t0 = performance.now(); last = { x: e.clientX, y: e.clientY }; if (P.size === 2) { const [a, b] = [...P.values()]; d0 = Math.hypot(a.x - b.x, a.y - b.y); } c.classList.add('is-held'); };
    const move = (e: PointerEvent) => { const w = getWorld(); if (!w) return; const p = P.get(e.pointerId); if (!p) { if (e.pointerType === 'mouse') { const h = w.hover(e.clientX, e.clientY); c.classList.toggle('is-over', h); } return; } const dx = e.clientX - p.x, dy = e.clientY - p.y; moved += Math.abs(dx) + Math.abs(dy); p.x = e.clientX; p.y = e.clientY; if (P.size === 2) { const [a, b] = [...P.values()]; const d = Math.hypot(a.x - b.x, a.y - b.y); if (d0) w.e.rig.zoom(d0 / d); d0 = d; w.e.rig.pan(dx / 2, dy / 2); return; } if (w.view.k === 'globe') w.globe.drag(dx, dy); else if (w.view.k === 'pass') { w.pass.tx = Math.max(-3.4, Math.min(3.4, w.pass.tx + dx * .008)); w.pass.ty = Math.max(-.7, Math.min(.7, w.pass.ty + dy * .005)); } else if (e.buttons === 2 || e.shiftKey) w.e.rig.pan(dx, dy); else w.e.rig.drag(e.pointerType === 'touch' ? dx * 1.35 : dx, e.pointerType === 'touch' ? dy * 1.2 : dy); };
    const up = (e: PointerEvent) => { const had = P.delete(e.pointerId); c.classList.remove('is-held'); d0 = 0; if (had && moved < 9 && performance.now() - t0 < 450 && e.type === 'pointerup') getWorld()?.tap(last.x, last.y); };
    const leave = () => { useApp.getState().set({ tip: null }); getWorld()?.decks.setHover(null); };
    const wheel = (e: WheelEvent) => { e.preventDefault(); const w = getWorld(); if (!w) return; if (e.ctrlKey || Math.abs(e.deltaY) > Math.abs(e.deltaX)) w.e.rig.zoom(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .0022)); };
    const typing = (t: EventTarget | null) => t instanceof HTMLElement && /INPUT|TEXTAREA|SELECT/.test(t.tagName) && !(t instanceof HTMLInputElement && t.type === 'range'); const MOVE = new Set(['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift']);
    const kd = (e: KeyboardEvent) => { const w = getWorld(); if (!w || typing(e.target) || e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key.toLowerCase(); if (k === 'escape') { const q = useApp.getState(); if (q.priceOpen) q.set({ priceOpen: false }); else if (q.pick && w.view.k === 'ship') q.set({ pick: null }); return; } const at = document.activeElement; const onStage = at === c || at === document.body || at?.tagName === 'H1'; if (!MOVE.has(k)) return; if (k.startsWith('arrow') && !onStage) return; if (w.e.rig.mode === 'walk') { w.e.rig.keys.add(k); if (k.startsWith('arrow')) e.preventDefault(); } else if (k.startsWith('arrow')) { w.e.rig.drag(k === 'arrowleft' ? 40 : k === 'arrowright' ? -40 : 0, k === 'arrowup' ? 30 : k === 'arrowdown' ? -30 : 0); e.preventDefault(); } };
    const ku = (e: KeyboardEvent) => getWorld()?.e.rig.keys.delete(e.key.toLowerCase()); const blur = () => getWorld()?.e.rig.keys.clear(); const menu = (e: Event) => e.preventDefault();
    c.addEventListener('pointerdown', down); c.addEventListener('pointermove', move); c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('pointerleave', leave); c.addEventListener('wheel', wheel, { passive: false }); c.addEventListener('contextmenu', menu); addEventListener('keydown', kd); addEventListener('keyup', ku); addEventListener('blur', blur);
    return () => { c.removeEventListener('pointerdown', down); c.removeEventListener('pointermove', move); c.removeEventListener('pointerup', up); c.removeEventListener('pointercancel', up); c.removeEventListener('pointerleave', leave); c.removeEventListener('wheel', wheel); c.removeEventListener('contextmenu', menu); removeEventListener('keydown', kd); removeEventListener('keyup', ku); removeEventListener('blur', blur); };
  }, []);
  void port;
  return <canvas ref={cv} className="stage" tabIndex={0} role="img" aria-label="Live 3D picture. Drag to look around; the panel beside it has the same choices as buttons." />;
}
/** keep the subject clear of the panel: beside it on a laptop, above it on a phone */
export function frameUp() { const w = getWorld(); if (!w) return; const s = useApp.getState(); const wide = innerWidth >= 860; const el = document.querySelector<HTMLElement>('.sheet'); const pw = wide && el ? el.offsetWidth : 0; const k = w.view.k; w.e.rig.shift = s.film ? 0 : !el ? (wide && k === 'sea' ? -.045 : 0) : wide ? (pw / innerWidth) * .5 : 0; const h = !wide && el ? el.getBoundingClientRect().height / innerHeight : 0; w.e.post.uniforms.uFrom.value = s.film ? 0 : h; /* the tide starts at the top of the panel, not behind it */ w.e.rig.lift = s.film ? 0 : !wide ? (k === 'cabin' || k === 'venue' ? h * .34 : h * .46) : k === 'sea' ? .02 : k === 'voyage' ? -.055 : 0; const g = document.querySelector<HTMLElement>('.porthole'); if (g && k === 'voyage' && !s.film) { const r = g.getBoundingClientRect(); w.port = { x: r.left, y: r.top, w: r.width, h: r.height, r: r.width / 2 }; } else w.port = null; }
/** does a cabin match what the visitor asked for */
export function cabinTest(): ((c: Cabin) => boolean) | null { const { filter: f, plan, prices } = useApp.getState(); const n = plan.a + plan.k; if (!f.types.length && !f.side && !f.max && f.quiet <= 1 && n <= 2) return null; return c => (!f.types.length || f.types.includes(c.type)) && (!f.side || c.side === f.side) && c.quiet >= f.quiet && c.sleeps >= n && (!f.max || perPerson(c, plan.v ?? 'mediterranean', prices) <= f.max); }
export { packPlan };
