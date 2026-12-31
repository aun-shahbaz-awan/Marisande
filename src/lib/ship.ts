import plan from './ship-plan.json' with { type: 'json' };
export { plan };
export type CabinType = 'inside' | 'sea' | 'balcony' | 'suite';
export type Side = 'port' | 'starboard';
export interface Cabin { no: string; deck: number; type: CabinType; side: Side; m: number; w: number; x: number; zone: 'forward' | 'midship' | 'aft'; lift: { name: string; metres: number }; noise: { source: string; metres: number; level: 0 | 1 | 2 }[]; quiet: number; above: string; below: string; blocked: boolean; motion: 0 | 1 | 2; area: number; balcony: number; sleeps: number }
export const DECKS = plan.decks; export const deckOf = (n: number) => DECKS.find(d => d.n === n)!;
const W = plan.module; export const xOf = (m: number, w = 1) => plan.xFwd - (m + w / 2) * W;
const inLobby = (m: number) => plan.lobbies.some(l => m >= l.m0 && m <= l.m1);
/** which outside modules on which deck are suites; a suite takes two modules */
const suiteAt = (deck: number, m: number) => (deck === 9 && (m < 12 || m >= 30)) || (deck === 8 && m >= 32);
const insideHere = (deck: number, m: number) => deck === 6 || deck === 7 || (deck === 8 && m >= 4 && m < 32) || (deck === 9 && ((m >= 8 && m < 14) || (m >= 18 && m < 26)));
export const TYPES: Record<CabinType, { name: string; area: number; balcony: number; sleeps: number; line: string; has: string[] }> = {
  inside: { name: 'Inside', area: 18, balcony: 0, sleeps: 2, line: 'No window, so nothing wakes you. A lit wall follows the real time of day outside.', has: ['Queen bed or two singles', 'Daylight wall', 'Rain shower', 'Writing desk'] },
  sea: { name: 'Sea view', area: 22, balcony: 0, sleeps: 3, line: 'A window two and a half metres wide with a seat built into it.', has: ['Queen bed or two singles', 'Window seat', 'Rain shower', 'Sofa for a third guest'] },
  balcony: { name: 'Balcony', area: 25, balcony: 7, sleeps: 3, line: 'Glass doors, two chairs and the sea at the end of the bed.', has: ['King bed', 'Private balcony', 'Rain shower', 'Sofa for a third guest'] },
  suite: { name: 'Suite', area: 50, balcony: 13, sleeps: 4, line: 'A bedroom and a living room side by side, with one long balcony across both.', has: ['King bed', 'Separate living room', 'Bath facing the sea', 'Table for four', 'Double-length balcony'] },
};
interface Src { source: string; deck: number; x0: number; x1: number; loud: number; when: string }
/** places that can be heard, and when */
export const SOURCES: Src[] = [
  { source: 'Pool deck', deck: 10, x0: -34, x1: 18, loud: 2, when: '08:00 to 19:00' }, { source: 'Lido café', deck: 10, x0: -66, x1: -38, loud: 1, when: '06:30 to 22:00' }, { source: 'Theatre', deck: 5, x0: 24, x1: 58, loud: 2, when: '19:30 to 23:00' },
  { source: 'Restaurant', deck: 5, x0: -100, x1: -68, loud: 1, when: '18:30 to 23:00' }, { source: 'Atrium bar', deck: 6, x0: -12.6, x1: 7.6, loud: 1, when: '11:00 to 00:30' }, { source: 'Engine casing', deck: 7, x0: -45, x1: -28, loud: 1, when: 'under way' }, { source: 'Mooring deck', deck: 5, x0: 66, x1: 104, loud: 1, when: 'port days' },
];
const RISE = 3; const nameAt = (deck: number, x: number) => { if (deck === 10) return x < -38 ? 'Lido café' : x < 18 ? 'Pool deck' : x < 33 ? 'Lift lobby' : 'Spa'; if (deck === 5) return x > 24 && x < 58 ? 'Theatre' : x < -68 ? 'Restaurant' : 'Promenade'; return 'Cabins'; };
function build(): Cabin[] {
  const out: Cabin[] = [];
  for (const deck of [6, 7, 8, 9]) for (const side of ['port', 'starboard'] as Side[]) {
    let n = side === 'port' ? 2 : 1; const add = (type: CabinType, m: number, w: number, base: number) => {
      const x = xOf(m, w); let lift = { name: '', metres: 1e9 }; for (const l of plan.lobbies) { const a = xOf(l.m0) + W / 2, b = xOf(l.m1) - W / 2; const d = x > a ? x - a : x < b ? b - x : 0; if (d < lift.metres) lift = { name: l.name, metres: d }; } lift.metres = Math.max(3, Math.round(lift.metres + (type === 'inside' ? 2 : 3)));
      const noise = SOURCES.map(s => { const dx = x > s.x1 ? x - s.x1 : x < s.x0 ? s.x0 - x : 0; const dv = Math.abs(s.deck - deck); const metres = Math.round(Math.hypot(dx, dv * RISE)); const reach = s.loud === 2 ? 12 : 7; const level = (metres <= reach * .45 ? 2 : metres <= reach ? 1 : 0) as 0 | 1 | 2; return { source: s.source, metres, level: (s.loud === 1 && level === 2 ? 1 : level) as 0 | 1 | 2 }; }).sort((a, b) => b.level - a.level || a.metres - b.metres).slice(0, 3);
      const walk = lift.metres < 6 ? 1 : 0; const lv = noise.map(q => q.level); const quiet = Math.max(1, 5 - lv[0] - (lv[0] === 2 ? 1 : 0) - (lv[1] ? 1 : 0) - walk); const mid = Math.abs(x + 9); const zone = m < 12 ? 'forward' : m < 24 ? 'midship' : 'aft';
      const blocked = deck === 6 && type === 'sea' && plan.boats.x.some(b => Math.abs(b - x) < plan.boats.len / 2 + .2);
      const num = base + n; out.push({ no: `${deck}${String(num).padStart(3, '0')}`, deck, type, side, m, w, x, zone, lift, noise, quiet, above: nameAt(deck + 1, x), below: nameAt(deck - 1, x), blocked, motion: mid < 28 ? 0 : mid < 52 ? 1 : 2, area: TYPES[type].area, balcony: TYPES[type].balcony, sleeps: TYPES[type].sleeps }); n += 2; };
    for (let m = 0; m < plan.modules;) { if (suiteAt(deck, m)) { add('suite', m, 2, 0); m += 2; } else { add(deck === 6 ? 'sea' : 'balcony', m, 1, 0); m++; } }
    n = side === 'port' ? 2 : 1; for (let m = 0; m < plan.modules; m++) if (!inLobby(m) && insideHere(deck, m) && !(deck === 6 && m >= 13 && m <= 18)) add('inside', m, 1, 200);
  }
  return out;
}
export const CABINS = build(); const byNo = new Map(CABINS.map(c => [c.no, c])); export const cabinOf = (no: string | null | undefined) => (no ? byNo.get(no) : undefined);
export const VENUES = {
  atrium: { name: 'The Atrium', deck: 4, line: 'Three decks around one staircase, with the bar at its foot.', open: '24 hours; bar 11:00 to 00:30' },
  pool: { name: 'Lido pool deck', deck: 10, line: 'A 25-metre pool under open sky, with a gallery of sun beds above it.', open: '07:00 to 23:00' },
  restaurant: { name: 'Wake', deck: 4, line: 'The main restaurant. Two decks of glass at the very stern, looking back along the wake.', open: '07:00 to 10:00, 12:30 to 14:30, 18:30 to 23:00' },
  theatre: { name: 'The Playhouse', deck: 4, line: 'Four hundred and fifty velvet seats, none more than twenty metres from the stage.', open: 'Shows at 19:30 and 21:45' },
  spa: { name: 'Saltwater Spa', deck: 10, line: 'Warm salt pool and heated beds behind curved glass, right above the bow.', open: '08:00 to 22:00' },
} as const; export type VenueId = keyof typeof VENUES;
/** what else is on the plan but cannot be visited here */
export const CLOSED: { deck: number; x0: number; x1: number; name: string }[] = [
  { deck: 3, x0: -98, x1: 90, name: 'Crew and stores' }, { deck: 4, x0: 9, x1: 23, name: 'Shops' }, { deck: 4, x0: -66, x1: -14, name: 'Galley' }, { deck: 5, x0: 9, x1: 23, name: 'Library' }, { deck: 5, x0: -66, x1: -14, name: 'Gallery bar' }, { deck: 6, x0: 57, x1: 71, name: 'Officers' }, { deck: 7, x0: 57, x1: 70, name: 'Card room' }, { deck: 8, x0: 57, x1: 69, name: 'Bridge' }, { deck: 9, x0: 57, x1: 67, name: 'Observation bar' }, { deck: 10, x0: -66, x1: -38, name: 'Lido café' }, { deck: 10, x0: 20, x1: 31, name: 'Lift lobby' }, { deck: 11, x0: 30, x1: 58, name: 'Lookout lounge' },
];
