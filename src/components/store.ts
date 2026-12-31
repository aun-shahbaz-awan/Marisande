'use client';
import { create } from 'zustand';
import { DEFAULT_PRICES, EMPTY, cleanPlan, clashes, packPlan, quote, type Plan, type Prices } from '@/lib/plan';
import type { Status } from '@/lib/types';
import type { CabinType, Side, VenueId } from '@/lib/ship';
import type { World, Lamps } from '@/engine/world';
import type { Guided, Where } from '@/engine/walk';
import type { LiftStop, SpaceId } from '@/lib/ways';

export interface Filter { types: CabinType[]; side: Side | null; max: number | null; quiet: number; deck: number | null }
export const NOFILTER: Filter = { types: [], side: null, max: null, quiet: 1, deck: null };
interface Tip { x: number; y: number; cabin?: string; venue?: VenueId; closed?: string; deck?: number; route?: string; name?: string; note?: string; door?: string; touch?: boolean }
interface S {
  plan: Plan; prices: Prices; source: string; status: Record<string, Status>; loadedFor: string | null; hold: { cabin: string; until: string } | null; filter: Filter; pick: string | null; compare: string | null; hour: number; lamps: Lamps; doorOpen: boolean; stop: string | null; ready: boolean; progress: number; step: string; busy: string | null; noGL: boolean; film: boolean; sound: boolean; toast: { text: string; bad?: boolean } | null; tip: Tip | null; sheet: 0 | 1 | 2; ref: string | null; day: number; planDay: number; mounted: boolean; priceOpen: boolean; stats: { fps: number; scale: number; tier: number } | null;
  where: Where | null; guide: Guided | null; lift: { here: LiftStop; stops: LiftStop[]; at: number; to: number | null } | null; walked: boolean; goTo: SpaceId | null;
  set(p: Partial<S>): void; edit(p: Partial<Plan>): void; note(text: string, bad?: boolean): void;
  loadPrices(): Promise<void>; loadStatus(force?: boolean): Promise<void>; takeHold(cabin: string): Promise<boolean>; dropHold(): Promise<void>; toggle(d: number, id: string, t: number): void; share(): Promise<string | null>;
}
let world: World | null = null; export const getWorld = () => world; export const setWorld = (w: World | null) => { world = w; };
const KEY = 'marisande-plan'; const remember = (p: Plan) => { try { localStorage.setItem(KEY, packPlan(p)); } catch { /* private window: the plan lives in memory only */ } };
export const recall = (): string | null => { try { return localStorage.getItem(KEY); } catch { return null; } };
async function call<T>(url: string, o?: RequestInit): Promise<T> { const r = await fetch(url, { ...o, headers: o?.body ? { 'Content-Type': 'application/json' } : undefined }); const d = await r.json().catch(() => ({})) as T & { error?: string }; if (!r.ok) throw new Error(d.error ?? 'Something went wrong. Try again.'); return d; }
export { call };
let timer: ReturnType<typeof setTimeout> | undefined;
export const useApp = create<S>((set, get) => ({
  plan: EMPTY, prices: DEFAULT_PRICES, source: '', status: {}, loadedFor: null, hold: null, filter: NOFILTER, pick: null, compare: null, hour: 18.36, lamps: 'bright', doorOpen: false, stop: null, ready: false, progress: 0, step: 'Raising the sky', busy: null, noGL: false, film: false, sound: false, toast: null, tip: null, sheet: 1, ref: null, day: 0, planDay: 0, mounted: false, priceOpen: false, stats: null, where: null, guide: null, lift: null, walked: false, goTo: null,
  set: p => set(p),
  edit: p => { const before = get().plan; const plan = cleanPlan({ ...before, ...p }); if (p.v && p.v !== before.v) { plan.items = []; plan.s = p.s ?? get().prices.sailings.find(s => s.voyage === p.v && s.open)?.id ?? null; } set({ plan }); remember(plan); if (plan.s !== before.s) void get().loadStatus(true); },
  note: (text, bad) => { clearTimeout(timer); set({ toast: { text, bad } }); timer = setTimeout(() => set({ toast: null }), 5200); },
  loadPrices: async () => { try { const d = await call<{ prices: Prices; source: string }>('/api/catalog'); set({ prices: d.prices, source: d.source }); } catch { /* the built-in prices stay */ } },
  loadStatus: async force => { const s = get().plan.s ?? get().prices.sailings[0]?.id; if (!s || (!force && get().loadedFor === s)) return; try { const d = await call<{ status: Record<string, Status>; mine: { cabin: string; until: string } | null }>(`/api/availability?sailing=${s}`); if ((get().plan.s ?? s) !== s) return; if (d.mine) delete d.status[d.mine.cabin]; set({ status: d.status, loadedFor: s, hold: d.mine }); } catch (e) { get().note((e as Error).message, true); } },
  takeHold: async cabin => { const { plan, note } = get(); if (!plan.s) { note('Choose a voyage and a date first.', true); return false; } try { const d = await call<{ cabin: string; until: string }>('/api/hold', { method: 'POST', body: JSON.stringify({ sailing: plan.s, cabin }) }); set({ hold: d }); get().edit({ c: cabin }); await get().loadStatus(true); note(`Cabin ${cabin} is yours for 15 minutes.`); return true; } catch (e) { note((e as Error).message, true); await get().loadStatus(true); return false; } },
  dropHold: async () => { try { await call('/api/hold', { method: 'DELETE' }); set({ hold: null }); await get().loadStatus(true); get().note('The hold is released.'); } catch (e) { get().note((e as Error).message, true); } },
  toggle: (d, id, t) => { const p = get().plan; const at = p.items.findIndex(i => i.d === d && i.id === id); const items = [...p.items]; if (at >= 0 && items[at].t === t) items.splice(at, 1); else if (at >= 0) items[at] = { d, id, t }; else items.push({ d, id, t }); get().edit({ items }); },
  share: async () => { const p = get().plan; if (!p.v) { get().note('Choose a voyage first, then share it.', true); return null; } try { const d = await call<{ code: string }>('/api/plans', { method: 'POST', body: JSON.stringify({ plan: p }) }); return `${location.origin}/p/${d.code}`; } catch (e) { get().note((e as Error).message, true); return null; } },
}));
export const useQuote = () => { const plan = useApp(s => s.plan), prices = useApp(s => s.prices); return quote(plan, prices); };
export const useClashes = () => clashes(useApp(s => s.plan));
