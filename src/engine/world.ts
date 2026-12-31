import * as THREE from 'three';
import { Engine, SEAS, type EngineOptions, type Tier } from './index';
import { DeckModel, foot } from './decks';
import { Room, type Stop } from './rooms';
import { Coast } from './coast';
import { Globe } from './globe';
import { Pass3D } from './boardingpass';
import { Pass } from './sky';
import { shared } from './mats';
import { cabinOf, deckOf, VENUES, type Cabin, type VenueId } from '../lib/ship';
import { HOME_PLACE, voyageOf, type VoyageId } from '../lib/voyages';
import type { Status } from '../lib/types';
import type { Limits, Orbit } from './rig';
import { Walk } from './walk';
import { isHall, WAYS, type SpaceId, type WayId } from '../lib/ways';
import { approach, Outline, pickClosed, pickOpen, sameTarget, type Target } from './pick';

export type View = { k: 'sea' } | { k: 'globe' } | { k: 'voyage'; id: VoyageId; day: number } | { k: 'ship'; deck: number | null } | { k: 'cabin'; no: string } | { k: 'venue'; id: VenueId } | { k: 'way'; id: WayId } | { k: 'pass' };
export interface Tune { sky: number; ev: number; lamp: number }
export const sameView = (a: View, b: View) => JSON.stringify(a) === JSON.stringify(b);
/** what lies under the pointer, and where on the screen */
export interface Pointed extends Target { route?: VoyageId; name?: string; note?: string; door?: string; x: number; y: number; touch?: boolean }
type Hit = Target & { route?: VoyageId; name?: string; note?: string; door?: string };
export interface Rect { x: number; y: number; w: number; h: number; r: number }
const AT: Record<VenueId, [number, number]> = { atrium: [-2.5, 4], restaurant: [-84, 4], theatre: [41, 4], spa: [48, 10], pool: [-9.5, 10] };
const HERO: Orbit = { t: [9, 11, 0], r: 216, az: .60, el: .072, fov: 40 }; const HERO_TALL: Orbit = { t: [14, 6, 0], r: 232, az: 1.10, el: .095, fov: 40 };
const OUT: Limits = { r: [70, 620], el: [.018, 1.25] };
export type Lamps = 'bright' | 'soft' | 'off';

/** decides what is on stage. The page only ever says where it wants to be. */
export class World {
  e: Engine; decks: DeckModel; coast: Coast; globe: Globe; room: Room | null = null; view: View = { k: 'sea' }; private want = 0; pass: Pass3D; private gRT: THREE.WebGLRenderTarget | null = null; private gPass: Pass; port: Rect | null = null; status: Record<string, Status> = {}; onPick: ((p: Pointed) => void) | null = null; onHover: ((p: Pointed | null) => void) | null = null; onFrame: (() => void) | null = null; busy = false; onBusy: ((b: string | null) => void) | null = null; onLost: ((what: string) => void) | null = null; region: VoyageId | 'home' = 'home'; private dayKey = ''; private speedTo = 9.2; private wakeTo = 1; lamps: Lamps = 'bright'; private globeFull = false; reduced: boolean; private anchor: THREE.Vector3 | null = null; compareNo: string | null = null; private envWait = 0; stopId: string | null = null; onStop: ((id: string | null) => void) | null = null; private noise: THREE.Texture | null = null; film: ((t: number) => void) | null = null; loaded = false; narrow = false;
  constructor(opt: EngineOptions) {
    const e = new Engine(opt); this.e = e; this.reduced = !!opt.reduced; this.decks = new DeckModel(e.base, e.mats, e.ship); this.decks.font = opt.font; this.coast = new Coast(e.base, e.sky, shared.uLamps, e.tier); e.scene.add(this.coast.root); this.globe = new Globe(e.base); this.pass = new Pass3D(opt.font); e.scene.add(this.pass.root);
    this.gPass = new Pass(`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform vec2 s; void main(){ vec2 q = (vUv - .5) * s; float r = s.y * .5; float d = length(max(abs(q) - (s * .5 - r), 0.)) - r; float a = 1. - smoothstep(-1.2, .3, d); vec3 c = texture(t, vUv).rgb; c = mix(c, c * .55, smoothstep(-r * .13, 0., d)); o = vec4(c, a); }`, { t: { value: null }, s: { value: new THREE.Vector2(1, 1) } }, { transparent: true });
    this.outline = new Outline(); e.scene.add(this.outline.root); e.hooks.push(dt => this.tick(dt)); e.overlay = dt => this.drawGlobe(dt); e.globeFull = () => this.globeFull; e.rig.drift = .010;
  }
  outline: Outline; walk = new Walk(this); /** the cabin this visitor holds */ mine: string | null = null; lampLevel = 1;
  async load() { await this.e.load(); this.e.rig.set(this.hero, OUT, true); this.e.shadowBox(new THREE.Vector3(0, 12, 0), 118); this.loaded = true; }
  private get hero() { return this.narrow ? HERO_TALL : HERO; }
  /** heavier parts of the ship arrive while the visitor looks at the sea */
  private deckLoad: Promise<void> | null = null; needDecks() { return this.deckLoad ??= this.decks.load(this.e.loader).then(() => { this.decks.setData(this.status, this.okFn); }); }
  private okFn: ((c: Cabin) => boolean) | null = null;
  setData(s: Record<string, Status>, ok: ((c: Cabin) => boolean) | null) { this.status = s; this.okFn = ok; this.decks.setData(s, ok); this.walk.paint(); this.e.shadowDirty = 2; }
  // -------------------------------------------------------------- weather and place
  async setRegion(id: VoyageId | 'home', day = 0) {
    const v = voyageOf(id); const key = `${id}:${v ? day : 0}`; if (key === this.dayKey) return; const first = this.region !== id; this.dayKey = key; this.region = id; const e = this.e; const d = v?.days[day];
    if (first) { e.place = v ? v.place : HOME_PLACE; e.setSea(v ? v.sea : 'open'); await e.sky.setAir(v ? { haze: v.haze, clouds: v.clouds, cloudAmt: v.cloudAmt } : { haze: 1.15, clouds: 'home', cloudAmt: 1 }); e.ocean.uniforms.uHazeM.value = v ? v.haze : 1; }
    const still = d?.kind === 'port' || d?.kind === 'leave'; this.speedTo = still ? 0 : d?.kind === 'scenic' ? 4 : 9.2; this.wakeTo = still ? 0 : d?.kind === 'scenic' ? .6 : 1; await this.coast.set(d?.coast ?? 'none', d?.side ?? 1, d?.far ?? 1000); e.lightAt(e.hour); e.refreshEnv(true); this.envWait = .3; }
  // -------------------------------------------------------------- moving between scenes
  async show(v: View, cut = false) {
    const e = this.e, prev = this.view; if (sameView(v, prev) && this.loaded && this.shownOnce) return; const n = ++this.want; this.view = v; const inside = v.k === 'cabin' || v.k === 'venue' || v.k === 'way'; const wasIn = prev.k === 'cabin' || prev.k === 'venue' || prev.k === 'way'; this.shownOnce = true;
    const exterior = v.k === 'sea' || v.k === 'voyage' || v.k === 'ship' || v.k === 'pass';
    if (v.k === 'ship') { if (!this.decks.ready) { this.onBusy?.('Opening the ship'); try { await this.needDecks(); } catch (x) { console.warn(x); this.deckLoad = null; this.onBusy?.(null); this.onLost?.('The decks could not be loaded. Check the connection and try again.'); this.shownOnce = false; return; } if (n !== this.want) return; this.onBusy?.(null); } }
    let room: Room | null = null; let step: (() => unknown) | null = null; if (v.k === 'way') { this.onBusy?.(`On the way to ${WAYS[v.id].name.toLowerCase()}`); try { step = await this.walk.start(v.id); } catch (x) { console.warn(x); if (n === this.want) { this.onBusy?.(null); this.onLost?.('This place could not be loaded. Check the connection and try again.'); this.shownOnce = false; } return; } if (n !== this.want) return; this.onBusy?.(null); }
    if (v.k === 'cabin' || v.k === 'venue') { const name = v.k === 'cabin' ? cabinOf(v.no)!.type : v.id; if (this.room?.name === name) room = this.room; else { if (!this.rooms.get(name)?.room.ready) this.onBusy?.(v.k === 'cabin' ? `Unlocking ${v.no}` : `On the way to ${VENUES[v.id].name}`); try { room = (await Promise.all([this.getRoom(name), v.k === 'venue' ? this.walk.prepare().catch(() => undefined) : null]))[0]; } catch (x) { console.warn(x); if (n === this.want) { this.onBusy?.(null); this.onLost?.('This place could not be loaded. Check the connection and try again.'); this.shownOnce = false; } return; } if (n !== this.want) return; this.onBusy?.(null); } }
    // the present picture stays up while the next one is set behind it
    const soft = exterior && (prev.k === 'sea' || prev.k === 'voyage' || prev.k === 'ship') && !cut; if (!soft && this.loaded && !cut) e.hold(v.k === 'cabin' && wasIn, 1.8);
    this.walk.clear(); if (this.room && this.room !== room) { this.room.root.removeFromParent(); this.room = null; } this.outline.show(null, e.ship, false, e.rig.cam.position); this.pointed = null; this.anchor = null;
    e.rig.drift = 0; e.envFrom = null; e.inside = inside; this.globeFull = v.k === 'globe'; this.pass.root.visible = v.k === 'pass'; e.mirrorOn = !inside; for (const p of e.ship.people) p.visible = !inside; this.sights(v);
    if (step) { this.decks.show(false); e.ship.settle(); step(); this.surround(v, this.walk.cur!.M, [this.walk.cur!.root]); this.roomFor = v.k === 'way' ? v.id : ''; this.stopId = null; this.tune = this.walk.cur!.tune; e.envFrom = { scene: this.walk.cur!.root, at: e.rig.p.clone().setY(e.rig.p.y + 1.6).applyMatrix4(this.walk.cur!.M) }; e.sky.uniforms.uSunDisc.value = 1; } else if ((v.k === 'cabin' || v.k === 'venue') && room) this.enter(v, room);
    else { e.ship.hideBay(null); e.insideEV = null; e.lampK = 1; shared.uSkyMul.value.setRGB(1, 1, 1); if (v.k !== 'globe') e.shadowBox(new THREE.Vector3(0, v.k === 'ship' ? 26 : 14, 0), v.k === 'ship' && v.deck === null ? 150 : 118); }
    const N = this.narrow;
    if (v.k === 'sea') { e.ship.openTo = 0; e.ship.focus = null; e.rig.set(this.hero, OUT, cut || wasIn || prev.k === 'globe', 3.2); e.rig.drift = .010; void this.setRegion('home'); this.decksOff(); }
    if (v.k === 'voyage') { e.ship.openTo = 0; e.ship.focus = null; const d = voyageOf(v.id)!.days[v.day]; const s = d.coast === 'none' ? 1 : -d.side; const q0 = N ? 1.02 : .62; const az = s > 0 ? q0 : Math.PI - q0; const same = prev.k === 'voyage' && prev.id === v.id; const go = () => { e.rig.set({ t: [4, d.coast.startsWith('fjord') ? 34 : 18, 0], r: N ? 268 : 236, az, el: d.coast === 'none' ? .07 : .062, fov: 42 }, OUT, !same || cut || wasIn, 3.4); e.rig.drift = .008; }; if (same && !cut) { const pd = voyageOf(v.id)!.days[(prev as { day: number }).day]; if (pd.coast !== d.coast || pd.side !== d.side) e.hold(false, 2.0); } go(); const pr = this.setRegion(v.id, v.day); void pr; this.decksOff(); }
    if (v.k === 'ship') { this.decks.show(true); e.ship.focus = v.deck; e.ship.openTo = 1; if (v.deck === null) e.rig.set({ t: [-4, 50, 0], r: N ? 305 : 255, az: N ? .98 : .70, el: .34, fov: 40 }, { r: [120, 520], el: [.04, 1.3] }, cut || wasIn || prev.k === 'globe', prev.k === 'ship' ? 2.2 : 3.4); else this.frameDeck(v.deck, cut || wasIn || prev.k === 'globe'); if (prev.k !== 'ship' && wasIn) { e.ship.open = 1; } e.rig.drift = v.deck === null ? .02 : 0; }
    if (v.k === 'pass') { e.ship.openTo = 0; e.ship.focus = null; e.rig.set({ ...HERO, r: 320, el: .05 }, OUT, true); this.decksOff(); }
    e.exposureNow = soft ? e.exposureNow : 0; e.lightAt(e.hour); if (!inside) e.refreshEnv(true); this.envWait = inside ? .02 : 0;
  }
  /** what can be seen from where the visitor stands: the ship, the coast and the sea, or none of them */
  private sights(v: View) { const e = this.e; const id = v.k === 'venue' ? v.id : null; const gallery = v.k === 'way' && !isHall(v.id); const blind = id === 'theatre' || v.k === 'cabin' && cabinOf(v.no)!.type === 'inside' || v.k === 'way' && !gallery; const pool = id === 'pool'; const inside = v.k === 'cabin' || v.k === 'venue' || v.k === 'way';
    e.ship.root.visible = v.k !== 'globe' && !blind && !gallery; this.coast.root.visible = e.seaOn = v.k !== 'globe' && !blind; e.sky.dome.visible = !blind; /* nothing bright behind the walls of a room without windows */ if (e.ship.poolStand) e.ship.poolStand.visible = !pool; for (const p of e.ship.small) p.visible = !pool; e.post.uniforms.uVig.value = inside ? .34 : .22; this.satTo = inside && !pool ? (id === 'theatre' ? 1 : 1.07) : 1.3; if (!this.walk.cur) e.post.uniforms.uSat.value = this.satTo;
    e.ship.hide = id === 'atrium' ? [5, 6, 7, 9, 10, 11, 12] : id === 'restaurant' ? [5, 8, 9, 10, 11, 12] : id === 'spa' ? [10, 6, 7, 8, 12] : []; /* rooms two and three decks high, and decks nobody can see from there */ if (e.noSun !== (inside && blind)) { e.noSun = inside && blind; e.lightAt(e.hour); } }
  private satTo = 1.3;
  /** the same while walking, when a door opens or closes: light, sun and view follow the space that has windows */
  surround(v: View, M: THREE.Matrix4, seen: THREE.Object3D[]) { const e = this.e; this.sights(v); if (v.k === 'way') { e.ship.hideBay(null); const gal = !isHall(v.id); if (gal) { const c = new THREE.Vector3(v.id === 'aft' ? 25 : 6, 1, 2).applyMatrix4(M); e.shadowBox(c, v.id === 'aft' ? 32 : 14, 400, .05); } } else if (v.k === 'cabin' || v.k === 'venue') { const q = this.where(v); e.ship.hideBay(v.k === 'cabin' && cabinOf(v.no)!.type !== 'inside' ? v.no : null); e.shadowBox(q.c, q.half, 400, q.half < 12 ? .02 : .05); } e.shadowDirty = 2; void seen; }
  /** the visitor has walked into another space; nothing on screen may jump */
  moved(v: View | null, room: Room | null, tune: Tune) { const e = this.e; this.room = room; this.tune = tune; if (v) { this.view = v; this.want++; this.roomFor = v.k === 'cabin' ? v.no : v.k === 'venue' || v.k === 'way' ? v.id : ''; } else this.roomFor = 'lift'; this.stopId = null; const m = room?.meta, M = this.walk.cur!.M; if (m) { const pa = m.look[0], pb = m.look[1] ?? pa; e.envFrom = { scene: room!.root, at: new THREE.Vector3((pa[0] + pb[0]) / 2, Math.max(1.3, (pa[1] + pb[1]) / 2), (pa[2] + pb[2]) / 2).applyMatrix4(M) }; } else e.envFrom = { scene: this.walk.cur!.root, at: e.rig.cam.position.clone() }; this.envWait = .35; }
  /** begin loading what lies behind a lift door while the lift is on its way */
  getRoomAhead(s: SpaceId) { if (s in VENUES) this.soon(s, 0); }
  /** where a room stands in the ship, and the part of the ship the sun has to be drawn for */
  where(v: { k: 'cabin'; no: string } | { k: 'venue'; id: VenueId }): { M: THREE.Matrix4; c: THREE.Vector3; half: number } { const M = new THREE.Matrix4(); const Ry = (r: number) => new THREE.Matrix4().makeRotationY(r); if (v.k === 'cabin') { const q = cabinOf(v.no)!; const s = q.side === 'starboard' ? 1 : -1, y = deckOf(q.deck).y + .02; if (q.type === 'inside') M.makeTranslation(q.x, y, s * 5.1).multiply(Ry(s > 0 ? Math.PI : 0)); else M.makeTranslation(q.x, y, 0).multiply(Ry(s > 0 ? 0 : Math.PI)).multiply(new THREE.Matrix4().makeTranslation(0, 0, 6.4)); return { M, c: new THREE.Vector3(0, 1.2, 4.6).applyMatrix4(M), half: q.type === 'suite' ? 9 : 7.5 }; } const [x, d] = AT[v.id]; M.makeTranslation(x, deckOf(d).y + .02, 0); return { M, c: new THREE.Vector3(x, deckOf(d).y + 2, 0), half: v.id === 'pool' ? 34 : v.id === 'atrium' ? 15 : 21 }; }
  /** daylight, exposure and lamps for one kind of room */
  tuneOf(v: { k: 'cabin'; no: string } | { k: 'venue'; id: VenueId }): Tune { if (v.k === 'cabin') return cabinOf(v.no)!.type === 'inside' ? { sky: 6, ev: 1.5, lamp: 3 } : { sky: 8, ev: 1.6, lamp: 3.9 }; return v.id === 'pool' ? { sky: 1, ev: 1.05, lamp: 4.4 } : v.id === 'theatre' ? { sky: 0, ev: 1, lamp: 2.6 } : { sky: v.id === 'spa' ? 3 : 5, ev: 1.5, lamp: v.id === 'restaurant' ? 3.5 : 2.4 }; }
  /** the cabin number or venue the present room stands for */
  roomFor = '';
  private shownOnce = false; private decksOff() { if (this.decks.shown) this.offAt = 2.4; } private offAt = 0;
  private frameDeck(d: number, cut: boolean, focus?: Cabin) { const y = deckOf(d).y; const N = this.narrow; const o: Orbit = focus ? { t: [focus.x, y, foot(focus).z * .55], r: 40, az: focus.side === 'starboard' ? .34 : Math.PI - .34, el: .92, fov: 38 } : d === 4 ? { t: [-14, y, 0], r: 205, az: N ? .95 : .22, el: .80, fov: 40 } : { t: [d >= 10 ? 0 : -8, y, 0], r: N ? 172 : 180, az: N ? 1.05 : .20, el: .86, fov: 40 }; this.e.rig.set(o, { r: [22, 300], el: [.28, 1.42] }, cut, 2.6); }
  /** close in on one cabin while the deck is open */
  lookAt(no: string | null) { this.decks.select(no, this.compareNo); this.e.shadowDirty = 2; const c = cabinOf(no); if (this.view.k === 'ship' && c && this.view.deck === c.deck) this.frameDeck(c.deck, false, c); else if (this.view.k === 'ship' && this.view.deck !== null && !c) this.frameDeck(this.view.deck, false); }
  private enter(v: { k: 'cabin'; no: string } | { k: 'venue'; id: VenueId }, room: Room) {
    const e = this.e; this.decks.show(false); e.ship.settle(); const { M, c, half } = this.where(v); e.ship.hideBay(v.k === 'cabin' && cabinOf(v.no)!.type !== 'inside' ? v.no : null);
    room.root.matrixAutoUpdate = false; room.root.matrix.copy(M); room.root.matrixWorldNeedsUpdate = true; if (!room.root.parent) e.scene.add(room.root); this.room = room; this.roomFor = v.k === 'cabin' ? v.no : v.id; room.doorT = room.doorTo = 0; if (room.door) room.door.position.x = 0; const m = room.meta; e.rig.doorOpen = false; e.rig.enter(M, m.walk, m.start); this.stopId = m.stops[0]?.id ?? null; e.shadowBox(c, half, 400, half < 12 ? .02 : .05); this.setLamps(this.lamps); this.tune = this.tuneOf(v); this.walk.settle(v, room);
    e.sky.uniforms.uSunDisc.value = 1; const pa = m.look[0], pb = m.look[1] ?? pa; e.envFrom = { scene: room.root, at: new THREE.Vector3((pa[0] + pb[0]) / 2, Math.max(1.3, (pa[1] + pb[1]) / 2), (pa[2] + pb[2]) / 2).applyMatrix4(M) }; }
  // -------------------------------------------------------------- flying in, and rooms kept at hand
  flying = false;
  /** glide up to something on the ship; the room itself loads meanwhile */
  async flyTo(q: Target) { const c = q.cabin ? cabinOf(q.cabin)! : null; const name = c ? c.type : q.venue; if (name) this.soon(name, 0); this.unpoint(); if (this.reduced || this.view.k === 'ship' && this.e.ship.open > .02) return; const a = approach(q, this.e.rig.cam.position); if (!a) return; this.flying = true; this.e.rig.drift = 0; this.e.rig.set({ t: a.t, az: a.az, el: a.el, r: a.r * (this.narrow ? 1.5 : 1), fov: 44 }, { r: [6, 620], el: [.01, 1.25] }, false, 1.7); await new Promise(r => setTimeout(r, 1380)); this.flying = false; }
  private rooms = new Map<string, { room: Room; ready: Promise<void>; used: number }>(); private soonT: ReturnType<typeof setTimeout> | undefined;
  /** begin loading a room the visitor seems to want */
  private soon(name: string, wait = 320) { clearTimeout(this.soonT); if (this.rooms.has(name)) return; this.soonT = setTimeout(() => { this.getRoom(name).catch(() => undefined); }, wait); }
  /** a room, loaded once and kept while there is space for it */
  async getRoom(name: string): Promise<Room> { let q = this.rooms.get(name); if (!q) { const room = new Room(name, this.e.base, this.e.mats, this.noise); q = { room, ready: room.load(this.e.loader), used: 0 }; this.rooms.set(name, q); q.ready.catch(() => { this.rooms.delete(name); room.dispose(); }); } q.used = performance.now(); await q.ready; this.tidy(name); return q.room; }
  /** let go of the rooms nobody has asked for lately */
  private tidy(keep: string) { const max = [2, 3, 5][this.e.tier]; const old = [...this.rooms.entries()].filter(([n, q]) => n !== keep && q.room !== this.room && q.room.ready && !q.room.root.parent).sort((a, b) => a[1].used - b[1].used); while (this.rooms.size > max && old.length) { const [n, q] = old.shift()!; q.room.dispose(); this.rooms.delete(n); } }
  tune = { sky: 2, ev: 1.6, lamp: 1 };
  setLamps(l: Lamps) { this.lamps = l; this.e.shadowDirty = 1; this.e.envDirtyNow(); this.envWait = .75; /* once more, for light that came back from the mirror and the brass */ }
  door(open: boolean) { if (!this.room?.door) return; this.room.doorTo = open ? 1 : 0; this.e.rig.doorOpen = open; }
  /** go to a named view; level changes are carried by the tide */
  stop(id: string) { const s = this.room?.meta.stops.find(q => q.id === id); if (!s) return; const rig = this.e.rig; this.walk.stray(); this.stopId = id; this.onStop?.(id); if (s.out && this.room?.door) this.door(true); const y = s.y ?? this.room!.meta.stops.find(q => q.id === id)!.y ?? null; const here = rig.p.y; const jump = (y !== null && Math.abs(y - here) > .8) || (y === null && here > 1.5 && this.room!.name === 'atrium') || this.reduced; if (!jump) { rig.go(s.x, s.z, s.yaw); if (rig.moving) { rig.gPitch = s.pitch ?? 0; return; } } this.e.hold(false, 1.3); rig.p.set(s.x, y ?? 0, s.z); const f = rig.floor(s.x, s.z); if (f !== null) rig.p.y = f; rig.yaw = rig.gYaw = s.yaw; rig.pitch = rig.gPitch = s.pitch ?? 0; }
  get stops(): Stop[] { return this.room?.meta.stops ?? []; }
  // -------------------------------------------------------------- every frame
  private tick(dt: number) {
    const e = this.e, u = e.ocean.uniforms; this.film?.(dt); if (this.offAt > 0 && (this.offAt -= dt) <= 0 && this.view.k !== 'ship') this.decks.show(false); e.ocean.speed += (this.speedTo - e.ocean.speed) * (1 - Math.exp(-dt * .9)); u.uWake.value += (this.wakeTo - u.uWake.value) * (1 - Math.exp(-dt * 1.1)); u.uFoamK.value = SEAS[voyageOf(this.region)?.sea ?? 'open'].foam;
    for (const q of [this.room, this.walk.other?.room]) if (q) { q.lods.update(e.rig.cam.position, q.root); if (q.update(dt)) e.shadowDirty = 1; } this.walk.tick(dt);
    if (this.room || this.walk.cur) { const on = e.glow; const T = this.tune; const l = this.lamps === 'off' ? 0 : this.lamps === 'soft' ? .38 : 1; const lit = this.walk.light(T, l); const ev = e.evNow * T.ev * (1 + .25 * on * (this.lamps === 'off' ? 1.6 : 0)); e.insideEV = () => ev; const lv = THREE.MathUtils.lerp(.8, 1.0, on) * T.lamp * lit / ev * 1.7; shared.uLamps.value.setRGB(lv, lv * .92, lv * .82); const k = T.sky; shared.uSkyMul.value.setRGB(k, k, k); const sat = e.post.uniforms.uSat; sat.value += (this.satTo - sat.value) * (1 - Math.exp(-dt * 3)); this.walk.draw(); }
    this.outline.update(dt, e.rig.cam, e.exposureNow || .5, e.h); this.decks.update(dt, e.exposureNow || .5, e.rig.cam.position.z); this.coast.update(e.rig.cam.position, u.uSunL.value as THREE.Color, u.uSpecDir.value as THREE.Vector3, e.evNow, e.glow, e.ocean.dist); if (this.envWait > 0 && (this.envWait -= dt) <= 0) e.refreshEnv(true);
    if (this.pass.root.visible) this.pass.update(dt, e.rig, e.exposureNow || .5, this.reduced); this.onFrame?.(); }
  /** called after the main picture */
  drawGlobe(dt: number) { const e = this.e, r = e.r; const full = this.globeFull; const p = full ? null : this.port; if (!full && !p) return; const k = r.domElement.width / e.w; const W = full ? r.domElement.width : Math.round(p!.w * k), H = full ? r.domElement.height : Math.round(p!.h * k); if (W < 8 || H < 8) return; this.globe.update(dt, W / H); if (full) { r.setRenderTarget(e.post.main); r.setClearColor(0, 1); r.clear(); const s = e.rig.shift, l = e.rig.lift; const A = W / H * 1000; this.globe.cam.setViewOffset(A, 1000, s * A, l * 1000, A, 1000); r.render(this.globe.scene, this.globe.cam); return; } this.globe.cam.clearViewOffset(); if (!this.gRT || this.gRT.width !== W || this.gRT.height !== H) { this.gRT?.dispose(); this.gRT = new THREE.WebGLRenderTarget(W, H, { samples: e.tier === 0 ? 0 : 4 }); } r.setRenderTarget(this.gRT); r.setClearColor(0, 1); r.clear(); r.render(this.globe.scene, this.globe.cam); r.setRenderTarget(null); const u = this.gPass.mat.uniforms; u.t.value = this.gRT.texture; (u.s.value as THREE.Vector2).set(W, H); const ac = r.autoClear; r.autoClear = false; const y = r.domElement.height - Math.round((p!.y + p!.h) * k); r.setViewport(Math.round(p!.x * k), y, W, H); this.gPass.render(r, null); r.setViewport(0, 0, r.domElement.width, r.domElement.height); r.autoClear = ac; }
  get full() { return this.globeFull; }
  // -------------------------------------------------------------- pointing
  private ray(x: number, y: number) { const e = this.e; const c = new THREE.Raycaster(); c.setFromCamera(new THREE.Vector2(x / e.w * 2 - 1, 1 - y / e.h * 2), e.rig.cam); return c.ray; }
  hit(x: number, y: number): Hit | null {
    const v = this.view; if (this.walk.cur) return this.walk.hit(this.ray(x, y)); if (v.k === 'globe') { const r = this.globe.pick(x / this.e.w * 2 - 1, 1 - y / this.e.h * 2); return r ? { route: r } : null; }
    if (v.k === 'sea' || v.k === 'voyage') return this.e.ship.open > .02 || this.flying ? null : pickClosed(this.ray(x, y)); if (v.k !== 'ship') return null;
    if (v.deck !== null) { const c = this.decks.pick(this.ray(x, y), v.deck); if (c) return { cabin: c, deck: v.deck }; const q = pickOpen(this.ray(x, y), this.e.ship, v.deck); return q && (q.venue || q.closed) ? q : null; } return this.flying ? null : pickOpen(this.ray(x, y), this.e.ship, null); }
  private pointed: Hit | null = null;
  private point(h: Hit | null) { this.pointed = h; if (this.walk.cur) { this.outline.box(h?.door ? this.walk.corners(h.door) : null); if (h?.cabin || h?.venue) this.soon(h.venue ?? cabinOf(h.cabin)!.type); return; } const open = this.view.k === 'ship'; const plain = !!h?.cabin && open; this.decks.setHover(plain ? h!.cabin! : null); this.outline.show(h && !plain && !h.route ? h : null, this.e.ship, open, this.e.rig.cam.position); this.globe.hover = h?.route ?? null; if (h?.venue || h?.cabin) this.soon(h.venue ?? cabinOf(h.cabin)!.type); }
  hover(x: number, y: number) { const h = this.hit(x, y); this.point(h); this.onHover?.(h ? { ...h, x, y } : null); return !!h && !h.closed; }
  /** nothing is pointed at any more */
  unpoint() { this.point(null); this.onHover?.(null); }
  /** a mouse click chooses at once. A finger cannot hover, so its first tap points and its second one chooses. */
  tap(x: number, y: number, touch = false) { if (this.walk.cur) { this.walk.stray(); if (this.walk.tap(this.ray(x, y))) { this.unpoint(); return; } const rig = this.e.rig; const inv = this.walk.cur.M.clone().invert(); const q = rig.land(this.ray(x, y).clone().applyMatrix4(inv)); if (q && rig.go(q[0], q[1], undefined, q[2])) { this.stopId = null; this.onStop?.(null); } return; } const h = this.hit(x, y); if (h) { const outside = this.view.k === 'sea' || this.view.k === 'voyage' || (this.view.k === 'ship' && !!(h.venue || h.closed)); if (h.closed || touch && outside && !(this.pointed && sameTarget(this.pointed, h))) { this.point(h); this.onHover?.({ ...h, x, y, touch }); return; } this.onPick?.({ ...h, x, y, touch }); return; } this.unpoint(); }
  /** screen place of a cabin, for its label */
  project(no: string): { x: number; y: number } | null { const c = cabinOf(no); if (!c) return null; const f = foot(c); const p = new THREE.Vector3(f.x, f.y + this.e.ship.lifted(c.deck) + 2.6, f.z).project(this.e.rig.cam); if (p.z > 1) return null; return { x: (p.x * .5 + .5) * this.e.w, y: (.5 - p.y * .5) * this.e.h }; }
  projectDeck(d: number): { x: number; y: number } | null { const p = new THREE.Vector3(d >= 10 ? 60 : 66, deckOf(d).y + this.e.ship.lifted(d) + 1.4, d >= 10 ? 13 : 13.5).project(this.e.rig.cam); if (p.z > 1) return null; return { x: (p.x * .5 + .5) * this.e.w, y: (.5 - p.y * .5) * this.e.h }; }
  /** for tests: what a line through the present scene would meet */
  caster(o: THREE.Vector3, d: THREE.Vector3) { return new THREE.Raycaster(o, d); }
  frame(dt: number) { this.e.frame(dt); }
  dispose() { clearTimeout(this.soonT); this.walk.dispose(); for (const q of this.rooms.values()) if (q.room.ready) q.room.dispose(); this.rooms.clear(); this.e.dispose(); }
}
export type { Tier };
