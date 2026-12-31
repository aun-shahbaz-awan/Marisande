'use client';
import dynamic from 'next/dynamic';
import { usePathname } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';
import { useApp } from './store';
import { DeckTags, Header, Loader, PriceSheet, Sound, SunDial, Toast, Tooltip, Waterline } from './Hud';
import { Mark } from './bits';
import { GuideBar, LiftPanel, Stick } from './walk-panels';
import { cabinOf } from '@/lib/ship';
const Stage = dynamic(() => import('./Stage'), { ssr: false });
const still = (p: string, v: string | null) => { const s = p.split('/').filter(Boolean); if (s[0] === 'cabins') return `cabin-${cabinOf(s[1])?.type ?? 'balcony'}`; if (s[0] === 'on-board' && s[1]) return s[1]; if (s[0] === 'walk') return /gallery/.test(s[1] ?? '') ? 'gallery' : /hall/.test(s[1] ?? '') ? 'hall' : 'corridor'; if (s[0] === 'ship' || s[0] === 'compare' || s[0] === 'on-board') return 'ship'; if (s[0] === 'voyages' && s[1]) return s[1]; if (s[0] === 'days' && v) return v; return 'sea'; };
/** ?speed=1 shows how fast this device draws, to check a phone or an older laptop */
function Speed() { const st = useApp(s => s.stats), on = useApp(s => s.mounted) && new URLSearchParams(location.search).has('speed'); const [keep, set] = useState(false); useEffect(() => { if (on) set(true); }, [on]); return keep && st ? <output className="speed"><b>{Math.round(st.fps)}</b> frames a second, {['low', 'medium', 'high'][st.tier]} quality, {Math.round(st.scale * 100)}% resolution</output> : null; }
/** everything that stays on screen while the address changes */
export function Shell({ children }: { children: React.ReactNode }) { const noGL = useApp(s => s.noGL), film = useApp(s => s.film), v = useApp(s => s.plan.v); const path = usePathname(); useEffect(() => { if (film) document.documentElement.dataset.film = '1'; return () => { delete document.documentElement.dataset.film; }; }, [film]);
  const first = useRef(true); useEffect(() => { if (first.current) { first.current = false; return; } const h = document.querySelector<HTMLElement>('#panel h1'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } }, [path]); // a new screen starts at its title, also for screen readers
  return <><a href="#panel" className="skip">Skip the picture</a><Stage />{noGL && <><img className="still" src={`/still/${still(path, v)}.jpg`} alt="" width={1200} height={630} /><p className="nogl" role="status">This browser cannot draw the live 3D picture, so you see still pictures. Everything else works.</p></>}<Header /><main id="panel" tabIndex={-1} key={path} style={{ outline: 0 }}>{children}</main><DeckTags /><SunDial /><Sound /><PriceSheet /><Tooltip /><GuideBar /><LiftPanel /><Stick show={path.startsWith('/walk') || path.startsWith('/cabins/') || path.startsWith('/on-board/')} /><Waterline /><Toast /><Speed /><Loader />{film && <div className="film-t" aria-hidden="true"><div className="film-a"><b>MS Sabine</b><span>Marisande</span></div><div className="film-b"><Mark size={130} outer="#fbf8ec" /><b>Marisande</b><span>Your cabin, before you sail.</span><small>Concept project</small></div></div>}</>; }
