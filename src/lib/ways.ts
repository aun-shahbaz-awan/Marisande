/* How the places on board are joined: which door leads where, how far it is, and how to get there.
   Only numbers and names, so the same plan drives the 3D walk, the small map and the tests. */
import { CABINS, cabinOf, plan, VENUES, xOf, type Cabin, type VenueId } from './ship.ts';

export type HallId = 'hall6' | 'hall7' | 'hall8' | 'hall9' | 'hall10'; export type WayId = HallId | 'fore' | 'aft';
/** every space a visitor can stand in. Cabins are written c7112 */
export type SpaceId = WayId | VenueId | 'lift' | `c${string}`;
/** one side of a door: where it is in its own space, and the heading of someone leaving through it */
export interface End { at: SpaceId; x: number; y: number; z: number; yaw: number }
export interface Door { id: string; kind: 'cabin' | 'double' | 'lift'; a: End; b: End; w: number }
export interface Area { r: [number, number, number, number]; y: number; y1?: number; ax?: 'x' | 'z'; /** a slice of a ring instead: centre x, z, inner and outer radius, from and to angle */ arc?: [number, number, number, number, number, number] }
export interface Pose { x: number; z: number; yaw: number; pitch?: number; y?: number }

export const HALLS: HallId[] = ['hall6', 'hall7', 'hall8', 'hall9', 'hall10']; export const hallDeck = (s: string) => Number(s.slice(4)); export const isHall = (s: string): s is HallId => s.startsWith('hall'); export const RISE = 2.9;
export const WAYS: Record<WayId, { name: string; slug: string; deck: number; line: string }> = {
  hall6: { name: 'Deck 6 corridor', slug: 'deck-6', deck: 6, line: 'Sea-view and inside cabins on both sides. The doors near the middle open onto the top gallery of the atrium.' },
  hall7: { name: 'Deck 7 corridor', slug: 'deck-7', deck: 7, line: 'Balcony and inside cabins on both sides. Stairs and lifts are forward, in the middle and aft.' },
  hall8: { name: 'Deck 8 corridor', slug: 'deck-8', deck: 8, line: 'Balcony cabins, with suites at the stern.' },
  hall9: { name: 'Deck 9 corridor', slug: 'deck-9', deck: 9, line: 'The highest cabin deck. Suites forward and aft, and the pool one flight up.' },
  hall10: { name: 'Lido hall', slug: 'lido-hall', deck: 10, line: 'Top of the forward stairs. One pair of doors opens to the pool, the other to the spa.' },
  fore: { name: 'Picture gallery', slug: 'picture-gallery', deck: 5, line: 'Sixteen metres of paintings and books between the atrium and the theatre, with the sea alongside.' },
  aft: { name: 'Long gallery', slug: 'long-gallery', deck: 4, line: 'Fifty-six metres of windows from the atrium to the restaurant at the stern.' },
};
export const wayBySlug = (s: string | undefined | null) => (Object.entries(WAYS).find(([, w]) => w.slug === s)?.[0] ?? null) as WayId | null;
export const spaceName = (s: SpaceId): string => s === 'lift' ? 'Lift' : s in WAYS ? WAYS[s as WayId].name : s in VENUES ? VENUES[s as VenueId].name : `Cabin ${s.slice(1)}`;
export const spaceDeck = (s: SpaceId): number => s === 'lift' ? 0 : s in WAYS ? WAYS[s as WayId].deck : s in VENUES ? VENUES[s as VenueId].deck : cabinOf(s.slice(1))!.deck;
/** the same name in the middle of a sentence */
const SAID: Record<VenueId, string> = { atrium: 'the atrium', restaurant: 'Wake', theatre: 'the Playhouse', spa: 'the spa', pool: 'the pool deck' };
export const said = (s: SpaceId): string => s in VENUES ? SAID[s as VenueId] : s === 'fore' || s === 'aft' ? `the ${WAYS[s].name.toLowerCase()}` : s === 'hall10' ? 'the lido hall' : isHall(s) ? `deck ${hallDeck(s)}` : s === 'lift' ? 'the lift' : `cabin ${s.slice(1)}`;
/** how many eight-metre pieces lie between the two ends of each gallery */
export const MIDS = { fore: 1, aft: 6 }; export const galleryEnd = (g: 'fore' | 'aft') => 6 + 8 * MIDS[g];

// ------------------------------------------------------------------ corridors, halls, stairs
export interface Lobby { name: 'Forward' | 'Atrium' | 'Aft'; x: number; m0: number; lo: number; hi: number }
export const LOBBIES: Lobby[] = plan.lobbies.map(l => ({ name: l.name as Lobby['name'], m0: l.m0, x: xOf(l.m0, 3), lo: l.name === 'Atrium' ? 7 : 6, hi: l.name === 'Forward' ? 10 : 9 }));
export const lobbiesOn = (deck: number) => LOBBIES.filter(l => deck >= l.lo && deck <= l.hi);
const N = Math.PI, W = Math.PI / 2; // heading of someone walking towards: -z is 0, +z is N, -x is W, +x is -W
const X0 = xOf(plan.modules - 1) - plan.module / 2, X1 = plan.xFwd;
/** where a cabin's own front door is, from both sides */
export const cabinDoor = (c: Cabin): Door => { const s = c.side === 'starboard' ? 1 : -1, d = c.type === 'suite' ? -.73 : .80, w = c.type === 'suite' ? .86 : .76; const out = c.type === 'inside' ? { x: c.x - s * d, z: s * 5.1, yaw: s > 0 ? 0 : N } : { x: c.x + s * d, z: s * 6.4, yaw: s > 0 ? N : 0 }; return { id: `d${c.no}`, kind: 'cabin', w, a: { at: `hall${c.deck}` as HallId, y: 0, ...out }, b: { at: `c${c.no}`, x: d, y: 0, z: 0, yaw: 0 } }; };
const T = .13; // from the face of a wall to the middle of a public door
const pair = (id: string, a: End, b: End): Door => ({ id, kind: 'double', a, b, w: 1.8 });
const EF = galleryEnd('fore'), EA = galleryEnd('aft');
export const DOORS: Door[] = [
  pair('atrium-fore', { at: 'atrium', x: 10.06 + T, y: 3.4, z: 0, yaw: -W }, { at: 'fore', x: -2 - T, y: 0, z: 2.05, yaw: W }),
  pair('fore-theatre', { at: 'fore', x: EF + T, y: 0, z: 2.05, yaw: -W }, { at: 'theatre', x: -16.9 - T, y: 2.21, z: 0, yaw: W }),
  pair('atrium-aft', { at: 'atrium', x: -10.06 - T, y: 0, z: -6.36, yaw: W }, { at: 'aft', x: -2 - T, y: 0, z: 2.05, yaw: W }),
  pair('aft-restaurant', { at: 'aft', x: EA + T, y: 0, z: 2.05, yaw: -W }, { at: 'restaurant', x: 15.87 + T, y: 0, z: 0, yaw: -W }),
  pair('six-fore', { at: 'hall6', x: xOf(14), y: 0, z: 5.1 - T, yaw: 0 }, { at: 'atrium', x: 10.06 + T, y: 7, z: 0, yaw: -W }),
  pair('six-aft', { at: 'hall6', x: xOf(17), y: 0, z: -5.1 + T, yaw: N }, { at: 'atrium', x: -10.06 - T, y: 7, z: 0, yaw: W }),
  pair('lido-spa', { at: 'hall10', x: LOBBIES[0].x, y: 0, z: 5.1 + T, yaw: N }, { at: 'spa', x: -14.86 - T, y: 0, z: 4.3, yaw: W }),
  pair('lido-pool', { at: 'hall10', x: LOBBIES[0].x, y: 0, z: -5.1 - T, yaw: 0 }, { at: 'pool', x: 29.42 + T, y: .014, z: 5.6, yaw: -W }),
];
/** doors that stay shut, with what is behind them */
export const SHUT: { at: SpaceId; x: number; z: number; yaw: number; name: string; m?: number; side?: 1 | -1 }[] = [
  ...[7, 8, 9].flatMap(d => ([1, -1] as const).map(s => ({ at: `hall${d}` as HallId, x: xOf(17), z: s * 5.1, yaw: s > 0 ? 0 : N, name: 'Linen and pantry', m: 17, side: s }))),
  { at: 'hall8', x: xOf(1), z: 5.1, yaw: 0, name: 'Bridge', m: 1, side: 1 }, { at: 'hall9', x: xOf(1), z: 5.1, yaw: 0, name: 'Observation bar', m: 1, side: 1 },
  { at: 'fore', x: .5, z: 0, yaw: 0, name: 'Library' }, { at: 'aft', x: .5, z: 0, yaw: 0, name: 'Galley' },
];
// ------------------------------------------------------------------ lifts
export interface LiftStop { id: string; at: SpaceId; deck: number; bank: Lobby['name']; ends: End[]; to: string }
const lz = [-2.7, 0, 2.7];
export const STOPS: LiftStop[] = [
  ...[4, 5, 6].map((deck, i): LiftStop => ({ id: `atrium-${deck}`, at: 'atrium', deck, bank: 'Atrium', to: ['Atrium, restaurant', 'Picture gallery, theatre', 'Atrium, top gallery'][i], ends: [-5.2, -2.9, 2.9, 5.2].map(z => ({ at: 'atrium', x: 10.16, y: [0, 3.4, 7][i], z, yaw: -W })) })),
  ...HALLS.flatMap(h => lobbiesOn(hallDeck(h)).map((l): LiftStop => ({ id: `${l.name}-${hallDeck(h)}`.toLowerCase(), at: h, deck: hallDeck(h), bank: l.name, to: h === 'hall10' ? 'Pool, spa' : 'Cabins', ends: lz.map(z => ({ at: h, x: l.x + 5.65, y: 0, z, yaw: -W })) }))),
];
/** the buttons inside a lift that was called at one of its stops */
export function panel(from: LiftStop): LiftStop[] { const at = (d: number, b: string) => STOPS.find(s => s.deck === d && s.bank === b); return [10, 9, 8, 7, 6, 5, 4].map(d => d === from.deck ? from : at(d, from.bank) ?? at(d, 'Atrium') ?? at(d, 'Forward')!); }

// ------------------------------------------------------------------ where a visitor can put a foot
/** the same for every hall: the round table is walked round, the sofas are left alone, the stairs go up and down */
export function hallFloor(deck: number): Area[] {
  const out: Area[] = []; const top = deck === 10; if (!top) for (const s of [1, -1]) out.push({ r: [X0 + .75, s > 0 ? 5.42 : -6.08, X1 - .55, s > 0 ? 6.08 : -5.42], y: 0 });
  for (const l of lobbiesOn(deck)) { const x = l.x; const A = (a: number, b: number, c: number, d: number, y = 0, y1?: number) => out.push({ r: [x + a, b, x + c, d], y, ...(y1 !== undefined ? { y1, ax: 'x' as const } : {}) });
    A(-1.3, -4.75, .95, 4.75); A(2.85, -4.0, 5.2, 4.0); for (const s of [1, -1]) { const q = (a: number, b: number, c: number, d: number) => s > 0 ? A(a, b, c, d) : A(a, -d, c, -b); q(.7, .98, 3.1, 4.75); q(-3.25, 1.85, -1.1, 4.75); q(-4.9, 1.85, -1.1, 2.0); if (!top) { q(-1.35, 4.5, 1.35, 5.7); q(-3.1, 4.5, -2.15, 5.7); q(2.15, 4.5, 4.6, 5.7); } }
    if (deck < l.hi) { A(-3.94, .34, -1.55, 1.14, 1.535, 0); A(-5.1, -1.12, -3.85, 1.12, 1.535); A(-3.94, -1.14, -1.62, -.34, 1.535, RISE); A(-1.7, -1.14, -.6, -.34, RISE); A(-1.7, .34, -1.2, 1.14); }
    if (deck > l.lo) { A(-3.94, .34, -1.55, 1.14, 1.535 - RISE, -RISE); A(-5.1, -1.12, -3.85, 1.12, 1.535 - RISE); A(-3.94, -1.14, -1.62, -.34, 1.535 - RISE, 0); A(-1.7, .34, -.6, 1.14, -RISE); A(-1.7, -1.14, -1.2, -.34); } }
  return out;
}
export const galleryFloor = (g: 'fore' | 'aft'): Area[] => { const e = galleryEnd(g); const out: Area[] = [{ r: [-1.55, 1.15, e - .45, 2.75], y: 0 }, { r: [-1.1, .55, 1.6, 3.6], y: 0 }, { r: [e - 3.6, .55, e - .9, 3.6], y: 0 }]; for (let i = 0; i < MIDS[g]; i++) { const c = 6 + 8 * i; out.push({ r: [c - 3.4, 2.6, c - 2.6, 3.75], y: 0 }, { r: [c + 1.9, 2.6, c + 3.4, 3.75], y: 0 }); } return out; };
/** ways from the usual paths of a room to its doors */
export const MORE: Partial<Record<VenueId, Area[]>> = {
  atrium: [{ r: [6.8, -.55, 9.75, .55], y: 3.4 }, { r: [6.8, -.55, 9.75, .55], y: 7 }, { r: [7.6, -2.45, 9.7, 2.45], y: 3.4 }, { r: [7.6, -2.45, 9.7, 2.45], y: 7 }, { r: [-9.75, -.55, -6.8, .55], y: 7 }, { r: [-9.75, -6.9, -6.6, -5.9], y: 0 }, ...[1, -1].flatMap((s): Area[] => [...[0, 3.4, 7].map((y): Area => ({ r: s > 0 ? [7.6, 2.35, 9.7, 5.7] : [7.6, -5.7, 9.7, -2.35], y })), { r: s > 0 ? [5.0, 3.38, 9.7, 5.7] : [5.0, -5.7, 9.7, -3.38], y: 0 }, /* between the columns */ ...[3.4, 7].map((y): Area => ({ r: [0, 0, 0, 0], arc: [0, 0, 6.72, 8.9, s > 0 ? .49 : -1.08, s > 0 ? 1.08 : -.49], y }))])],
  spa: [{ r: [-14.2, 3.7, -9.2, 5.0], y: 0 }], pool: [{ r: [24.0, 5.45, 28.95, 6.3], y: .014 }], restaurant: [{ r: [14.5, -.7, 15.3, .7], y: 0 }],
};
/** where to stand when arriving by address rather than on foot */
export const START: Record<WayId, Pose> = { hall6: st(LOBBIES[0].x), hall7: st(LOBBIES[1].x), hall8: st(LOBBIES[1].x), hall9: st(LOBBIES[0].x), hall10: st(LOBBIES[0].x), fore: { x: -.9, z: 2.3, yaw: -1.50, pitch: -.02 }, aft: { x: -.9, z: 2.3, yaw: -1.52, pitch: -.02 } };
function st(x: number): Pose { return { x: x + 3.5, z: 3.5, yaw: 1.02, pitch: -.06 }; }

// ------------------------------------------------------------------ finding the way
const PACE = 1.25; export const minutes = (seconds: number) => Math.max(1, Math.round(seconds / 60));
export interface Leg { by: 'walk' | 'lift' | 'stairs'; door?: string; from?: string; to?: string; metres: number; seconds: number; in: SpaceId; text: string; lobby?: Lobby['name'] }
export interface Trip { from: SpaceId; to: SpaceId; metres: number; seconds: number; legs: Leg[] }
const inHall = (deck: number, a: { x: number; z: number }, b: { x: number; z: number }) => { const L = lobbiesOn(deck); const ca = Math.abs(a.z) > 4.8, cb = Math.abs(b.z) > 4.8, dx = Math.abs(a.x - b.x); if (deck === 10) return dx + Math.abs(a.z - b.z); if (ca && cb) return a.z * b.z > 0 ? dx + Math.abs(a.z - b.z) : Math.min(...L.map(l => Math.abs(a.x - l.x) + Math.abs(b.x - l.x))) + Math.abs(a.z - b.z); if (!ca && !cb && dx > 9) return dx + 11.5 - Math.abs(a.z) - Math.abs(b.z); return dx + Math.abs(a.z - b.z); };
/** metres on foot between two points of one space; no way on foot between the levels of the atrium is counted, the lift is quicker */
export function onFoot(s: SpaceId, a: { x: number; y: number; z: number }, b: { x: number; y: number; z: number }): number { if (isHall(s)) return inHall(hallDeck(s), a, b); if (Math.abs(a.y - b.y) > 1 && s === 'atrium') return Infinity; const d = Math.hypot(a.x - b.x, a.z - b.z); return s === 'atrium' ? (d > 9 ? d * 1.35 : d * 1.1) : d * 1.05; }
interface Node { key: string; at: SpaceId; x: number; y: number; z: number; door?: Door; stop?: LiftStop; stair?: { l: Lobby; up: boolean } }
const NODES: Node[] = [];
for (const d of DOORS) for (const e of [d.a, d.b]) NODES.push({ key: `${d.id}@${e.at}`, ...e, door: d });
for (const s of STOPS) NODES.push({ key: s.id, ...s.ends[s.at === 'atrium' ? 3 : 1], stop: s });
for (const h of HALLS) for (const l of lobbiesOn(hallDeck(h))) { const d = hallDeck(h); if (d < l.hi) NODES.push({ key: `${l.name}-${d}-up`, at: h, x: l.x - 1.2, y: 0, z: .74, stair: { l, up: true } }); if (d > l.lo) NODES.push({ key: `${l.name}-${d}-down`, at: h, x: l.x - 1.2, y: 0, z: -.74, stair: { l, up: false } }); }
/** the door through which a place is reached. Rooms with several doors are entered by the nearest one */
export const doorOf = (s: SpaceId) => s.startsWith('c') ? cabinDoor(cabinOf(s.slice(1))!) : null;
export interface Here { at: SpaceId; x: number; y: number; z: number }
/** quickest way from a point to a place */
export function trip(from: Here, to: SpaceId): Trip | null {
  if (from.at === to) return { from: from.at, to, metres: 0, seconds: 0, legs: [] };
  const nodes: Node[] = [...NODES]; const start: Node = { key: 'start', ...from }; const add = (s: SpaceId) => { const d = doorOf(s); if (d) for (const e of [d.a, d.b]) if (!nodes.some(n => n.key === `${d.id}@${e.at}`)) nodes.push({ key: `${d.id}@${e.at}`, ...e, door: d }); }; if (from.at.startsWith('c')) add(from.at); if (to.startsWith('c')) add(to);
  const cost = new Map<string, number>([['start', 0]]), prev = new Map<string, { n: Node; leg: Partial<Leg> }>(), done = new Set<string>(); const all = [start, ...nodes]; let end: Node | null = null;
  for (;;) { let n: Node | null = null, c = Infinity; for (const q of all) { const k = cost.get(q.key); if (k !== undefined && k < c && !done.has(q.key)) { c = k; n = q; } } if (!n) return null; if (n.at === to && !(to === 'atrium' && n.stop?.deck === 5)) { end = n; break; } done.add(n.key); const reach = (m: Node, sec: number, leg: Partial<Leg>) => { const v = c + sec; if (v < (cost.get(m.key) ?? Infinity)) { cost.set(m.key, v); prev.set(m.key, { n: n!, leg }); } };
    for (const m of nodes) { if (done.has(m.key)) continue; if (m.at === n.at) { const d = onFoot(n.at, n, m); if (d < 900) reach(m, d / PACE + .01, { by: 'walk', metres: d }); } if (n.door && m.door === n.door && m.at !== n.at) reach(m, 1.5, { by: 'walk', metres: .5, door: n.door.id }); if (n.stop && m.stop && panel(n.stop).includes(m.stop) && m !== n) reach(m, 26 + 4 * Math.abs(m.stop.deck - n.stop.deck), { by: 'lift', metres: 0, from: n.stop.id, to: m.stop.id }); if (n.stair && m.stair && n.stair.l === m.stair.l && n.stair.up && !m.stair.up && hallDeck(m.at) === hallDeck(n.at) + 1) reach(m, 14, { by: 'stairs', metres: 9, lobby: n.stair.l.name }); if (n.stair && m.stair && n.stair.l === m.stair.l && !n.stair.up && m.stair.up && hallDeck(m.at) === hallDeck(n.at) - 1) reach(m, 12, { by: 'stairs', metres: 9, lobby: n.stair.l.name }); } }
  const chain: { a: Node; b: Node; leg: Partial<Leg> }[] = []; for (let n = end!; prev.has(n.key);) { const p = prev.get(n.key)!; chain.unshift({ a: p.n, b: n, leg: p.leg }); n = p.n; }
  const legs: Leg[] = []; let metres = 0, turned = from.at.startsWith('c') ? 0 : -1; for (const { a, b, leg } of chain) { const s = (leg.by === 'walk' ? leg.metres! / PACE + (leg.door ? 1.5 : 0) : leg.by === 'lift' ? 26 + 4 * Math.abs(a.stop!.deck - b.stop!.deck) : 13); metres += leg.metres ?? 0; let text = ''; const m = Math.round(leg.metres ?? 0);
    if (leg.by === 'lift') text = `Lift from deck ${a.stop!.deck} to deck ${b.stop!.deck}`; else if (leg.by === 'stairs') text = `Stairs ${hallDeck(b.at) > hallDeck(a.at) ? 'up' : 'down'} to deck ${hallDeck(b.at)}`;
    else if (leg.door) text = b.at === to ? `You are at ${said(to)}` : '';
    else if (isHall(a.at)) { const dx = b.x - a.x; const goal = b.stop ? `the ${b.stop.bank.toLowerCase()} lifts` : b.stair ? `the ${b.stair.l.name.toLowerCase()} stairs` : b.door ? (b.door.kind === 'cabin' ? `cabin ${b.door.id.slice(1)}` : said(b.door.a.at === a.at ? b.door.b.at : b.door.a.at)) : ''; text = turned === 0 && Math.abs(a.z) > 4.8 && Math.abs(dx) > 1 ? `Turn ${turn(a, dx)} and walk ${m} m to ${goal}` : m > 14 ? `${m} m along deck ${hallDeck(a.at)} to ${goal}` : m > 3 ? `Across to ${goal}` : ''; turned = 1; }
    else if (a.at === 'fore' || a.at === 'aft') text = `${m} m through ${said(a.at)}`; else if (a.key !== 'start') text = m > 3 ? `Across ${said(a.at)}, ${m} m` : ''; else text = m > 3 ? `Leave ${said(a.at)}` : '';
    legs.push({ by: leg.by!, metres: leg.metres ?? 0, seconds: s, in: a.at, door: leg.door, from: leg.from, to: leg.to, lobby: leg.lobby, text }); }
  return { from: from.at, to, metres: Math.round(metres), seconds: legs.reduce((s, l) => s + l.seconds, 0), legs };
}
/** coming out of a cabin and facing the opposite wall, which hand is the way */
const turn = (a: Node, dx: number) => { const s = a.z > 0 ? 1 : -1, out = Math.abs(a.z) > 5.75; /* outside cabins open inwards to the middle, inside cabins towards the sea */ const face = out ? -s : s; return (face < 0) === (dx > 0) ? 'right' : 'left'; };
/** which way in for someone who starts nowhere yet */
export const door = (id: string): Door | null => DOORS.find(d => d.id === id) ?? (/^d\d{4}$/.test(id) && cabinOf(id.slice(1)) ? cabinDoor(cabinOf(id.slice(1))!) : null);
/** every door that opens into a space */
export const doorsIn = (s: SpaceId): Door[] => isHall(s) ? [...DOORS.filter(d => d.a.at === s || d.b.at === s), ...CABINS.filter(c => c.deck === hallDeck(s)).map(cabinDoor)] : s.startsWith('c') ? [doorOf(s)!] : DOORS.filter(d => d.a.at === s || d.b.at === s);
