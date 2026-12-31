import type { Place } from './sun.ts';
export type VoyageId = 'gulf' | 'mediterranean' | 'fjords';
export type CoastKind = 'none' | 'skyline' | 'dunes' | 'arid' | 'cliffs' | 'white' | 'harbour' | 'fjord' | 'fjordwide' | 'islets';
export interface Day { n: number; title: string; country?: string; kind: 'embark' | 'port' | 'sea' | 'scenic' | 'leave'; from?: string; to?: string; lat: number; lon: number; coast: CoastKind; side: 1 | -1; far: number; note: string }
export interface Voyage { id: VoyageId; name: string; region: string; nights: number; line: string; season: string; place: Place; heading: number; clouds: 'gulf' | 'med' | 'north'; cloudAmt: number; haze: number; sea: 'gulf' | 'med' | 'north'; hour: number; days: Day[]; via: [number, number][]; ports: number }
/** Times, routes and notes are sample data. Port names are real places; the calls are invented. */
export const VOYAGES: Voyage[] = [
  { id: 'gulf', name: 'Pearl Banks', region: 'The Gulf', nights: 7, season: 'January to March', line: 'Warm winter water, low islands and city lights that start before the sun is down.', place: { lat: 25, day: 30, noon: 12.55, heading: 118 }, heading: 118, clouds: 'gulf', cloudAmt: .9, haze: 2.1, sea: 'gulf', hour: 16.9, ports: 6,
    days: [
      { n: 1, title: 'Dubai', country: 'United Arab Emirates', kind: 'embark', to: '18:00', lat: 25.27, lon: 55.28, coast: 'skyline', side: 1, far: 2100, note: 'Board from 13:00. Sail at sunset with the city lighting up along the starboard side.' },
      { n: 2, title: 'Abu Dhabi', country: 'United Arab Emirates', kind: 'port', from: '08:00', to: '22:00', lat: 24.53, lon: 54.38, coast: 'skyline', side: -1, far: 1500, note: 'A long day alongside, and dinner ashore if you want it.' },
      { n: 3, title: 'Sir Bani Yas Island', country: 'United Arab Emirates', kind: 'port', from: '08:00', to: '17:00', lat: 24.32, lon: 52.6, coast: 'dunes', side: 1, far: 1100, note: 'Tenders to the beach. Oryx and gazelle walk the salt flats behind it.' },
      { n: 4, title: 'Doha', country: 'Qatar', kind: 'port', from: '08:00', to: '20:00', lat: 25.3, lon: 51.55, coast: 'skyline', side: 1, far: 1300, note: 'Berth within walking distance of the old port.' },
      { n: 5, title: 'Manama', country: 'Bahrain', kind: 'port', from: '09:00', to: '18:00', lat: 26.24, lon: 50.6, coast: 'skyline', side: -1, far: 2400, note: 'The old pearl-diving quarter of Muharraq is ten minutes away.' },
      { n: 6, title: 'At sea', kind: 'sea', lat: 26.35, lon: 53.6, coast: 'none', side: 1, far: 0, note: 'Nothing on the horizon until tomorrow. The pool deck stays open until 23:00.' },
      { n: 7, title: 'Khasab', country: 'Oman', kind: 'port', from: '08:00', to: '17:00', lat: 26.2, lon: 56.25, coast: 'arid', side: 1, far: 900, note: 'Bare limestone walls straight out of the water, and dolphins most mornings.' },
      { n: 8, title: 'Dubai', country: 'United Arab Emirates', kind: 'leave', from: '07:00', lat: 25.27, lon: 55.28, coast: 'skyline', side: -1, far: 1500, note: 'Breakfast on board, then ashore from 08:30.' },
    ], via: [] },
  { id: 'mediterranean', name: 'Lemon Coast', region: 'Mediterranean', nights: 9, season: 'May to October', line: 'From the Tyrrhenian to the Aegean, with a harbour or a cliff village nearly every morning.', place: { lat: 38, day: 140, noon: 12.98, heading: 132 }, heading: 132, clouds: 'med', cloudAmt: 1, haze: 1.05, sea: 'med', hour: 18.2, ports: 7,
    days: [
      { n: 1, title: 'Civitavecchia for Rome', country: 'Italy', kind: 'embark', to: '18:00', lat: 42.09, lon: 11.79, coast: 'harbour', side: 1, far: 1300, note: 'Board from 13:00. An hour by train from the centre of Rome.' },
      { n: 2, title: 'Sorrento', country: 'Italy', kind: 'port', from: '08:00', to: '19:00', lat: 40.63, lon: 14.37, coast: 'cliffs', side: 1, far: 700, note: 'Anchored under the cliffs. Tenders every twenty minutes.' },
      { n: 3, title: 'Giardini Naxos for Taormina', country: 'Italy', kind: 'port', from: '08:00', to: '18:00', lat: 37.83, lon: 15.28, coast: 'cliffs', side: -1, far: 950, note: 'Etna on the port side at breakfast if the morning is clear.' },
      { n: 4, title: 'Valletta', country: 'Malta', kind: 'port', from: '07:00', to: '17:00', lat: 35.89, lon: 14.51, coast: 'harbour', side: -1, far: 620, note: 'The sail in past the bastions is worth the early alarm.' },
      { n: 5, title: 'At sea', kind: 'sea', lat: 36.0, lon: 19.8, coast: 'none', side: 1, far: 0, note: 'A full day across the Ionian.' },
      { n: 6, title: 'Santorini', country: 'Greece', kind: 'port', from: '09:00', to: '21:00', lat: 36.4, lon: 25.4, coast: 'white', side: 1, far: 820, note: 'Inside the caldera, with the white villages 300 metres above the deck.' },
      { n: 7, title: 'Mykonos', country: 'Greece', kind: 'port', from: '08:00', to: '23:00', lat: 37.45, lon: 25.32, coast: 'white', side: -1, far: 1150, note: 'Late departure, so dinner ashore is easy.' },
      { n: 8, title: 'Kuşadası', country: 'Türkiye', kind: 'port', from: '07:00', to: '17:00', lat: 37.86, lon: 27.25, coast: 'harbour', side: 1, far: 1000, note: 'For the ruins of Ephesus, half an hour inland.' },
      { n: 9, title: 'Cyclades, slow sailing', kind: 'scenic', lat: 37.3, lon: 24.9, coast: 'islets', side: -1, far: 1300, note: 'We take the narrow channels between the islands at eight knots.' },
      { n: 10, title: 'Piraeus for Athens', country: 'Greece', kind: 'leave', from: '06:00', lat: 37.94, lon: 23.62, coast: 'harbour', side: 1, far: 1400, note: 'Ashore from 08:00.' },
    ], via: [] },
  { id: 'fjords', name: 'Still Water', region: 'Norwegian fjords', nights: 7, season: 'June to September', line: 'Rock walls a kilometre high on both sides, and water so calm the ship hardly seems to move.', place: { lat: 61, day: 246, noon: 13.55, heading: 72 }, heading: 72, clouds: 'north', cloudAmt: 1, haze: .8, sea: 'north', hour: 17.4, ports: 6,
    days: [
      { n: 1, title: 'Bergen', country: 'Norway', kind: 'embark', to: '17:00', lat: 60.39, lon: 5.32, coast: 'fjordwide', side: 1, far: 1500, note: 'Board from 12:00. Out through the skerries before dinner.' },
      { n: 2, title: 'Flåm', country: 'Norway', kind: 'port', from: '08:00', to: '17:00', lat: 60.86, lon: 7.11, coast: 'fjord', side: 1, far: 620, note: 'The mountain railway starts at the end of the quay.' },
      { n: 3, title: 'Geirangerfjord', country: 'Norway', kind: 'port', from: '09:00', to: '18:00', lat: 62.1, lon: 7.2, coast: 'fjord', side: -1, far: 520, note: 'Past the waterfalls at six knots. Take the starboard side in and port side out.' },
      { n: 4, title: 'Ålesund', country: 'Norway', kind: 'port', from: '08:00', to: '20:00', lat: 62.47, lon: 6.15, coast: 'fjordwide', side: -1, far: 1300, note: 'Art nouveau streets on three islands. 418 steps to the best view.' },
      { n: 5, title: 'Åndalsnes', country: 'Norway', kind: 'port', from: '08:00', to: '18:00', lat: 62.57, lon: 7.69, coast: 'fjord', side: 1, far: 700, note: 'Under the Troll Wall, the tallest vertical rock face in Europe.' },
      { n: 6, title: 'Olden', country: 'Norway', kind: 'port', from: '08:00', to: '17:00', lat: 61.84, lon: 6.81, coast: 'fjord', side: -1, far: 640, note: 'Twenty kilometres from the foot of the Briksdal glacier.' },
      { n: 7, title: 'At sea', kind: 'sea', lat: 60.7, lon: 4.3, coast: 'none', side: 1, far: 0, note: 'Outside the islands, heading south. A good day for the spa.' },
      { n: 8, title: 'Bergen', country: 'Norway', kind: 'leave', from: '07:00', lat: 60.39, lon: 5.32, coast: 'fjordwide', side: -1, far: 1200, note: 'Ashore from 08:30.' },
    ], via: [] },
];
export const voyageOf = (id: string | null | undefined) => VOYAGES.find(v => v.id === id);
export const HOME_PLACE: Place = { lat: 36, day: 262, noon: 13, heading: 122 };
