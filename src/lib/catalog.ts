import type { CabinType } from './ship.ts';
import { VOYAGES, type VoyageId, type Day } from './voyages.ts';

export const CURRENCY = 'USD';
export interface Sailing { id: string; voyage: VoyageId; departs: string; open: boolean }
/** All prices are sample data in US dollars. The admin screen changes them; these are the starting values. */
export const FARES: Record<VoyageId, Record<CabinType, number>> = { gulf: { inside: 1190, sea: 1490, balcony: 1980, suite: 4250 }, mediterranean: { inside: 1980, sea: 2420, balcony: 3180, suite: 6900 }, fjords: { inside: 1740, sea: 2190, balcony: 2960, suite: 6350 } };
export const SAILINGS: Sailing[] = [
  { id: 'gulf-2027-01-30', voyage: 'gulf', departs: '2027-01-30', open: true }, { id: 'gulf-2027-02-13', voyage: 'gulf', departs: '2027-02-13', open: true }, { id: 'gulf-2027-03-06', voyage: 'gulf', departs: '2027-03-06', open: true },
  { id: 'mediterranean-2027-05-08', voyage: 'mediterranean', departs: '2027-05-08', open: true }, { id: 'mediterranean-2027-06-05', voyage: 'mediterranean', departs: '2027-06-05', open: true }, { id: 'mediterranean-2027-09-25', voyage: 'mediterranean', departs: '2027-09-25', open: true },
  { id: 'fjords-2027-06-19', voyage: 'fjords', departs: '2027-06-19', open: true }, { id: 'fjords-2027-07-24', voyage: 'fjords', departs: '2027-07-24', open: true }, { id: 'fjords-2027-09-04', voyage: 'fjords', departs: '2027-09-04', open: true },
];
export type DineId = 'main' | 'counter' | 'all'; export type DrinkId = 'none' | 'table' | 'full'; export type NetId = 'none' | 'one' | 'all';
export interface Extra { id: string; group: 'dine' | 'drink' | 'net' | 'fees'; name: string; note: string; price: number; per: 'person-night' | 'person' | 'person-port' }
export const EXTRAS: Extra[] = [
  { id: 'main', group: 'dine', name: 'Wake and the Lido café', note: 'Every meal in the two main restaurants. Included.', price: 0, per: 'person-night' },
  { id: 'counter', group: 'dine', name: 'Add the chef’s counter', note: 'Twelve seats in the Atrium, any two evenings.', price: 19, per: 'person-night' },
  { id: 'all', group: 'dine', name: 'Every table on board', note: 'The chef’s counter whenever there is a seat, and dinner on your balcony.', price: 38, per: 'person-night' },
  { id: 'none', group: 'drink', name: 'Pay as you go', note: 'Water, tea and coffee are always included.', price: 0, per: 'person-night' },
  { id: 'table', group: 'drink', name: 'With meals', note: 'Wine, beer and soft drinks at lunch and dinner.', price: 34, per: 'person-night' },
  { id: 'full', group: 'drink', name: 'All day', note: 'Every bar on board, including cocktails.', price: 68, per: 'person-night' },
  { id: 'nonet', group: 'net', name: 'No internet', note: 'The ship’s own app works without it.', price: 0, per: 'person-night' },
  { id: 'onenet', group: 'net', name: 'One device', note: 'Good enough for calls.', price: 14, per: 'person-night' },
  { id: 'port', group: 'fees', name: 'Port charges', note: 'Per person, for each port on the route.', price: 21, per: 'person-port' },
  { id: 'crew', group: 'fees', name: 'Crew service charge', note: 'Shared by everyone who looks after you.', price: 16, per: 'person-night' },
];
export const TAX = .05; // on the fare, sample rate
export type Kind = 'dining' | 'show' | 'spa' | 'trip' | 'deck';
export interface Happening { id: string; kind: Kind; name: string; where: string; venue?: string; mins: number; price: number; times: number[]; note: string; adults?: boolean; back?: number }
const H = (h: number, m = 0) => h * 60 + m;
const ON: (Happening & { when: (d: Day, i: number, n: number) => boolean })[] = [
  { id: 'sailaway', kind: 'deck', name: 'Sail-away on the pool deck', where: 'Lido pool deck', venue: 'pool', mins: 60, price: 0, times: [H(17, 30)], note: 'Music and a first drink as the lines come in.', when: d => d.kind === 'embark' },
  { id: 'swim', kind: 'deck', name: 'Sunrise swim', where: 'Lido pool deck', venue: 'pool', mins: 45, price: 0, times: [H(6, 45)], note: 'The pool before anyone else is up. Coffee after.', when: (d, i, n) => i > 0 && i < n - 1 },
  { id: 'lunch', kind: 'dining', name: 'Lunch at Wake', where: 'Wake', venue: 'restaurant', mins: 75, price: 0, times: [H(12, 30), H(13, 45)], note: 'Included.', when: d => d.kind !== 'embark' && d.kind !== 'leave' },
  { id: 'dinner', kind: 'dining', name: 'Dinner at Wake', where: 'Wake', venue: 'restaurant', mins: 105, price: 0, times: [H(18, 30), H(20, 30)], note: 'Four courses by the stern windows. Included.', when: d => d.kind !== 'leave' },
  { id: 'counter', kind: 'dining', name: 'Chef’s counter', where: 'Atrium', venue: 'atrium', mins: 135, price: 95, times: [H(19)], note: 'Seven small plates, twelve guests.', adults: true, when: (d, i) => d.kind !== 'leave' && i > 0 },
  { id: 'tasting', kind: 'dining', name: 'Wine at the cellar wall', where: 'Wake', venue: 'restaurant', mins: 75, price: 48, times: [H(15)], note: 'Six glasses from along the route.', adults: true, when: d => d.kind === 'sea' || d.kind === 'scenic' },
  { id: 'show', kind: 'show', name: 'Moon and Tide', where: 'The Playhouse', venue: 'theatre', mins: 75, price: 0, times: [H(19, 30), H(21, 45)], note: 'The house show, with a nine-piece band.', when: (d, i) => i % 2 === 1 && d.kind !== 'leave' },
  { id: 'comedy', kind: 'show', name: 'Late set', where: 'The Playhouse', venue: 'theatre', mins: 60, price: 0, times: [H(19, 30), H(21, 45)], note: 'A guest comedian or singer. Changes every voyage.', when: (d, i) => i % 2 === 0 && d.kind !== 'leave' },
  { id: 'piano', kind: 'show', name: 'Piano in the Atrium', where: 'Atrium', venue: 'atrium', mins: 60, price: 0, times: [H(22, 30)], note: 'Requests taken.', when: d => d.kind !== 'leave' },
  { id: 'salt', kind: 'spa', name: 'Salt pool and warm beds', where: 'Saltwater Spa', venue: 'spa', mins: 90, price: 45, times: [H(9), H(11), H(14), H(16, 30)], note: 'Ninety minutes with the bow in front of you.', adults: true, when: d => d.kind !== 'embark' && d.kind !== 'leave' },
  { id: 'massage', kind: 'spa', name: 'Massage, 50 minutes', where: 'Saltwater Spa', venue: 'spa', mins: 50, price: 140, times: [H(9, 30), H(11, 30), H(15), H(17, 30)], note: 'Say when you book if you want deep or light pressure.', adults: true, when: d => d.kind !== 'embark' && d.kind !== 'leave' },
];
const T = (id: string, name: string, note: string, start: number, mins: number, price: number): Happening => ({ id, kind: 'trip', name, note, where: 'Ashore', mins, price, times: [start] });
/** trips ashore, by voyage and day number */
const TRIPS: Record<string, Happening[]> = {
  'gulf-2': [T('t-mosque', 'Grand mosque and the corniche', 'Cover shoulders and knees. Scarves are lent at the door.', H(9), 240, 62), T('t-dhow', 'Mangroves by kayak', 'Flat water, two to a boat.', H(15), 180, 78)],
  'gulf-3': [T('t-wild', 'Wildlife drive', 'Open vehicles across the salt flats.', H(9), 180, 96), T('t-beach', 'Beach club, half day', 'Tender, sun bed and lunch.', H(10), 300, 58)],
  'gulf-4': [T('t-museum', 'Museums on foot', 'Two museums and a long lunch stop.', H(9), 270, 54), T('t-dune', 'Inland sea by 4×4', 'Dunes down to the water. Not for bad backs.', H(13), 300, 118)],
  'gulf-5': [T('t-pearl', 'The pearling path', 'Three kilometres of restored merchants’ houses.', H(10), 180, 48), T('t-fort', 'Fort and souq', 'A shaded walk, then coffee.', H(14), 180, 44)],
  'gulf-7': [T('t-dolphin', 'Dhow to the dolphins', 'Cushions, tea and a swim stop.', H(9), 240, 72), T('t-peak', 'Mountain road', 'To 1,600 metres and back.', H(10), 270, 84)],
  'mediterranean-2': [T('t-pompeii', 'Pompeii before the crowds', 'First tender. Uneven stone, bring good shoes.', H(8, 30), 270, 92), T('t-capri', 'Capri by small boat', 'Twelve guests and a swim stop.', H(9, 30), 390, 148)],
  'mediterranean-3': [T('t-etna', 'Etna, upper slopes', 'By cable car to 2,500 metres if the wind allows.', H(9), 330, 118), T('t-theatre', 'Greek theatre and gardens', 'An easy morning.', H(9, 30), 210, 58)],
  'mediterranean-4': [T('t-harbour', 'Harbour by dgħajsa', 'The small painted boats, around the three cities.', H(9), 120, 46), T('t-mdina', 'Mdina, the silent city', 'By bus, back for lunch.', H(9, 30), 210, 52)],
  'mediterranean-6': [T('t-oia', 'Oia and the winery', 'Cable car up, sunset from the terrace, back by nine.', H(16), 270, 98), T('t-caldera', 'Sail the caldera', 'A catamaran to the hot springs.', H(10), 270, 134)],
  'mediterranean-7': [T('t-delos', 'Delos', 'The island where nobody is allowed to stay overnight.', H(9), 240, 76), T('t-mbeach', 'South coast beaches', 'Transfer and sun bed.', H(11), 300, 64)],
  'mediterranean-8': [T('t-ephesus', 'Ephesus', 'The library façade, then the terrace houses.', H(8), 240, 74), T('t-village', 'Şirince village lunch', 'Hill village, home cooking.', H(10), 270, 68)],
  'fjords-2': [T('t-railway', 'Flåm mountain railway', 'Twenty kilometres of tunnels and waterfalls.', H(9), 150, 86), T('t-rib', 'Nærøyfjord by RIB', 'Fast boat, warm suits provided.', H(12, 30), 120, 98)],
  'fjords-3': [T('t-geirkayak', 'Kayak under the Seven Sisters', 'Double kayaks, dry suits.', H(10), 210, 112), T('t-dalsnibba', 'Dalsnibba skywalk', 'To 1,500 metres by coach.', H(10, 30), 180, 72)],
  'fjords-4': [T('t-aksla', 'Aksla steps and old town', 'All 418 of them, or the little train.', H(9, 30), 150, 38), T('t-birds', 'Runde bird cliffs', 'Puffins until early August.', H(9), 330, 104)],
  'fjords-5': [T('t-troll', 'Trollstigen road', 'Eleven hairpins and a stop at the top.', H(9), 210, 82), T('t-rauma', 'Rauma railway', 'Up the valley to Bjorli and back.', H(12), 210, 88)],
  'fjords-6': [T('t-briks', 'Briksdal glacier walk', 'Six kilometres there and back, gentle.', H(9), 240, 78), T('t-loen', 'Loen skylift', 'From the fjord to 1,011 metres in five minutes.', H(11), 180, 84)],
};
export function happenings(voyage: VoyageId, dayIndex: number): Happening[] { const v = VOYAGES.find(q => q.id === voyage)!; const d = v.days[dayIndex]; const n = v.days.length; return [...(TRIPS[`${voyage}-${d.n}`] ?? []), ...ON.filter(o => o.when(d, dayIndex, n)).map(({ when: _w, ...o }) => o)]; }
export const KINDS: Record<Kind, string> = { dining: 'Dining', show: 'Shows', spa: 'Spa', trip: 'Trips ashore', deck: 'On deck' };
export const hm = (m: number) => `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
export const toMin = (s?: string) => { if (!s) return null; const [a, b] = s.split(':').map(Number); return a * 60 + b; };
