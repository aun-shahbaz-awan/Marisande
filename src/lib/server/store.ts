import 'server-only';
import { createClient, type SupabaseClient } from '@supabase/supabase-js';
import { promises as fs } from 'node:fs';
import path from 'node:path';
import { randomUUID } from 'node:crypto';
import { DEFAULT_PRICES, sampleStatus, type Plan, type Prices } from '../plan.ts';
import { EXTRAS, FARES, SAILINGS, type Sailing } from '../catalog.ts';
import { CABINS, type CabinType } from '../ship.ts';
import type { VoyageId } from '../voyages.ts';
import type { Status } from '../types.ts';

export interface Guest { name: string; email: string; phone: string; country: string; note: string; needs: string }
export type ReqStatus = 'new' | 'contacted' | 'confirmed' | 'declined';
export interface Req { id: string; ref: string; sailing: string; cabin: string; plan: Plan; guest: Guest; total: number; status: ReqStatus; note: string; created: string }
export interface Store {
  kind: 'supabase' | 'file';
  prices(): Promise<Prices>; setPrices(amounts: Record<string, number>): Promise<void>; setSailings(s: Sailing[]): Promise<void>;
  states(sailing: string): Promise<{ cabin: string; status: Status; holder: string | null; until: string | null }[]>;
  hold(sailing: string, cabin: string, holder: string, minutes: number): Promise<string | null>; release(holder: string): Promise<void>;
  setCabin(sailing: string, cabin: string, status: 'free' | 'sold' | 'blocked'): Promise<void>;
  savePlan(code: string, plan: Plan): Promise<void>; plan(code: string): Promise<Plan | null>;
  request(r: { ref: string; sailing: string; cabin: string; holder: string; plan: Plan; guest: Guest; total: number }): Promise<string | null>; requests(): Promise<Req[]>; setRequest(id: string, status: ReqStatus, note: string): Promise<void>;
}
/** prices are stored as a flat list: fare:gulf:inside, extra:full */
export function toPrices(rows: Record<string, number>, sailings: Sailing[]): Prices { const f = structuredClone(FARES); for (const v of Object.keys(f) as VoyageId[]) for (const t of Object.keys(f[v]) as CabinType[]) { const n = rows[`fare:${v}:${t}`]; if (Number.isFinite(n)) f[v][t] = n; } const e = { ...DEFAULT_PRICES.extras }; for (const x of EXTRAS) { const n = rows[`extra:${x.id}`]; if (Number.isFinite(n)) e[x.id] = n; } return { fares: f, extras: e, sailings: [...sailings].sort((a, b) => a.departs.localeCompare(b.departs)) }; }

// ------------------------------------------------------------------ Supabase
class Supa implements Store {
  kind = 'supabase' as const; constructor(private db: SupabaseClient) {}
  private ok<T>(r: { data: T; error: { message: string } | null }): T { if (r.error) throw new Error(`Database: ${r.error.message}`); return r.data; }
  async prices() { const [p, s] = await Promise.all([this.db.from('prices').select('id,amount'), this.db.from('sailings').select('id,voyage,departs,open')]); const S = this.ok(s) as Sailing[]; return toPrices(Object.fromEntries((this.ok(p) as { id: string; amount: number }[]).map(r => [r.id, Number(r.amount)])), S.length ? S : SAILINGS); }
  async setPrices(a: Record<string, number>) { this.ok(await this.db.from('prices').upsert(Object.entries(a).map(([id, amount]) => ({ id, amount, updated_at: new Date().toISOString() })))); }
  async setSailings(s: Sailing[]) { this.ok(await this.db.from('sailings').upsert(s)); }
  async states(sailing: string) { return this.ok(await this.db.from('cabin_states').select('cabin,status,holder,until').eq('sailing', sailing).limit(2000)) as { cabin: string; status: Status; holder: string | null; until: string | null }[]; }
  async hold(sailing: string, cabin: string, holder: string, minutes: number) { const r = this.ok(await this.db.rpc('hold_cabin', { p_sailing: sailing, p_cabin: cabin, p_holder: holder, p_minutes: minutes })) as { held_until: string }[] | null; return r?.[0]?.held_until ?? null; }
  async release(holder: string) { this.ok(await this.db.rpc('release_cabin', { p_holder: holder })); }
  async setCabin(sailing: string, cabin: string, status: 'free' | 'sold' | 'blocked') { this.ok(await this.db.from('cabin_states').upsert({ sailing, cabin, status, holder: null, until: null, request: null, updated_at: new Date().toISOString() })); }
  async savePlan(code: string, plan: Plan) { this.ok(await this.db.from('plans').insert({ code, plan })); }
  async plan(code: string) { return ((this.ok(await this.db.from('plans').select('plan').eq('code', code).maybeSingle()) as { plan: Plan } | null)?.plan) ?? null; }
  async request(r: Parameters<Store['request']>[0]) { return this.ok(await this.db.rpc('place_request', { p_ref: r.ref, p_sailing: r.sailing, p_cabin: r.cabin, p_holder: r.holder, p_plan: r.plan, p_guest: r.guest, p_total: r.total })) as string | null; }
  async requests() { return (this.ok(await this.db.from('requests').select('*').order('created_at', { ascending: false }).limit(500)) as Record<string, unknown>[]).map(r => ({ ...r, total: Number(r.total), created: r.created_at }) as unknown as Req); }
  async setRequest(id: string, status: ReqStatus, note: string) { const r = this.ok(await this.db.from('requests').update({ status, note }).eq('id', id).select('sailing,cabin').single()) as { sailing: string; cabin: string }; await this.setCabin(r.sailing, r.cabin, status === 'confirmed' ? 'sold' : status === 'declined' ? 'free' : 'blocked'); }
}
// ------------------------------------------------------------------ one JSON file, for running without a database
interface FileData { amounts: Record<string, number>; sailings: Sailing[]; states: Record<string, { status: Status; holder: string | null; until: string | null; request?: string }>; plans: Record<string, Plan>; requests: Req[] }
const DIR = process.env.DATA_DIR || path.join(/* turbopackIgnore: true */ process.cwd(), '.data'); const FILE = path.join(DIR, 'marisande.json'), LOCK = path.join(DIR, 'lock');
class File_ implements Store {
  kind = 'file' as const; private line: Promise<unknown> = Promise.resolve();
  private async read(): Promise<FileData> { try { return JSON.parse(await fs.readFile(FILE, 'utf8')) as FileData; } catch (e) { if ((e as NodeJS.ErrnoException).code !== 'ENOENT') throw e; return { amounts: {}, sailings: SAILINGS, states: {}, plans: {}, requests: [] }; } }
  /** one change at a time, also between several server processes: the lock file can only be created once */
  private change<T>(f: (d: FileData) => T): Promise<T> { const run = async () => { await fs.mkdir(DIR, { recursive: true }); const t0 = Date.now(); for (;;) { try { await (await fs.open(LOCK, 'wx')).close(); break; } catch (e) { if ((e as NodeJS.ErrnoException).code !== 'EEXIST') throw e; const st = await fs.stat(LOCK).catch(() => null); if (st && Date.now() - st.mtimeMs > 10_000) { await fs.rm(LOCK, { force: true }); continue; } if (Date.now() - t0 > 8_000) throw new Error('The data file is busy'); await new Promise(r => setTimeout(r, 15 + Math.random() * 25)); } } try { const d = await this.read(); const r = f(d); const tmp = `${FILE}.${process.pid}.${randomUUID().slice(0, 8)}`; await fs.writeFile(tmp, JSON.stringify(d)); await fs.rename(tmp, FILE); return r; } finally { await fs.rm(LOCK, { force: true }); } }; const p = this.line.then(run, run); this.line = p.catch(() => undefined); return p; }
  async prices() { const d = await this.read(); return toPrices(d.amounts, d.sailings); }
  setPrices(a: Record<string, number>) { return this.change(d => { Object.assign(d.amounts, a); }); }
  setSailings(s: Sailing[]) { return this.change(d => { const m = new Map(d.sailings.map(q => [q.id, q])); s.forEach(q => m.set(q.id, q)); d.sailings = [...m.values()]; }); }
  async states(sailing: string) { const d = await this.read(); return Object.entries(d.states).filter(([k]) => k.startsWith(sailing + '/')).map(([k, v]) => ({ cabin: k.slice(sailing.length + 1), status: v.status, holder: v.holder, until: v.until })); }
  hold(sailing: string, cabin: string, holder: string, minutes: number) { return this.change(d => { const k = `${sailing}/${cabin}`, s = d.states[k], now = Date.now(); const open = !s || s.status === 'free' || (s.status === 'held' && (s.holder === holder || Date.parse(s.until ?? '') < now)); if (!open) return null; for (const [q, v] of Object.entries(d.states)) if (v.holder === holder && v.status === 'held') delete d.states[q]; const until = new Date(now + minutes * 60_000).toISOString(); d.states[k] = { status: 'held', holder, until }; return until; }); }
  release(holder: string) { return this.change(d => { for (const [q, v] of Object.entries(d.states)) if (v.holder === holder && v.status === 'held') delete d.states[q]; }); }
  setCabin(sailing: string, cabin: string, status: 'free' | 'sold' | 'blocked') { return this.change(d => { d.states[`${sailing}/${cabin}`] = { status, holder: null, until: null }; }); }
  savePlan(code: string, plan: Plan) { return this.change(d => { d.plans[code] = plan; }); }
  async plan(code: string) { return (await this.read()).plans[code] ?? null; }
  request(r: Parameters<Store['request']>[0]) { return this.change(d => { const k = `${r.sailing}/${r.cabin}`, s = d.states[k]; if (!s || s.status !== 'held' || s.holder !== r.holder || Date.parse(s.until ?? '') < Date.now()) return null; const id = randomUUID(); d.requests.unshift({ id, ref: r.ref, sailing: r.sailing, cabin: r.cabin, plan: r.plan, guest: r.guest, total: r.total, status: 'new', note: '', created: new Date().toISOString() }); d.states[k] = { status: 'blocked', holder: null, until: null, request: id }; return id; }); }
  async requests() { return (await this.read()).requests; }
  setRequest(id: string, status: ReqStatus, note: string) { return this.change(d => { const r = d.requests.find(q => q.id === id); if (!r) throw new Error('No such request'); r.status = status; r.note = note; d.states[`${r.sailing}/${r.cabin}`] = { status: status === 'confirmed' ? 'sold' : status === 'declined' ? 'free' : 'blocked', holder: null, until: null, request: id }; }); }
}
let S: Store | null = null;
export function store(): Store { if (S) return S; const url = process.env.SUPABASE_URL, key = process.env.SUPABASE_SECRET_KEY; S = url && key ? new Supa(createClient(url, key, { auth: { persistSession: false, autoRefreshToken: false } })) : new File_(); return S; }
/** Netlify and similar hosts have no lasting disk */
export const canSave = () => store().kind === 'supabase' || !(process.env.NETLIFY || process.env.AWS_LAMBDA_FUNCTION_NAME || process.env.VERCEL);
/** the state of every cabin on one sailing: sample sales first, then what has really happened */
export async function availability(sailing: string, holder: string | null) { const rows = await store().states(sailing); const m = new Map(rows.map(r => [r.cabin, r])); const status: Record<string, Status> = {}; let mine: { cabin: string; until: string } | null = null; const now = Date.now(); for (const c of CABINS) { const r = m.get(c.no); let s: Status; if (!r) s = sampleStatus(sailing, c.no); else if (r.status === 'held') { if (Date.parse(r.until ?? '') < now) s = 'free'; else { s = 'held'; if (holder && r.holder === holder) mine = { cabin: c.no, until: r.until! }; } } else s = r.status; if (s !== 'free') status[c.no] = s; } return { status, mine }; }
export async function isOpen(sailing: string, cabin: string) { const r = (await store().states(sailing)).find(q => q.cabin === cabin); return r ? true : sampleStatus(sailing, cabin) === 'free'; }
