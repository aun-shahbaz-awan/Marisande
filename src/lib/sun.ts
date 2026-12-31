/** Where the sun really is, for a place, a day and a clock time. */
export interface Place { lat: number; day: number; noon: number; heading: number }
const R = Math.PI / 180;
export const declination = (day: number) => 23.44 * R * Math.sin(2 * Math.PI * (284 + day) / 365);
export function sunAt(p: Place, hour: number) { const d = declination(p.day), f = p.lat * R, H = (hour - p.noon) * 15 * R; const alt = Math.asin(Math.sin(f) * Math.sin(d) + Math.cos(f) * Math.cos(d) * Math.cos(H)); const az = Math.atan2(-Math.sin(H) * Math.cos(d), Math.sin(d) * Math.cos(f) - Math.cos(d) * Math.sin(f) * Math.cos(H)); return { alt, az }; }
/** direction in ship coordinates: x to the bow, z to starboard */
export function sunVector(p: Place, hour: number): [number, number, number] { const { alt, az } = sunAt(p, hour); const rel = az - p.heading * R; return [Math.cos(alt) * Math.cos(rel), Math.sin(alt), Math.cos(alt) * Math.sin(rel)]; }
export function riseSet(p: Place) { const d = declination(p.day), f = p.lat * R; const c = Math.max(-1, Math.min(1, (Math.sin(-.833 * R) - Math.sin(f) * Math.sin(d)) / (Math.cos(f) * Math.cos(d)))); const h = Math.acos(c) / R / 15; return { rise: p.noon - h, set: p.noon + h }; }
export const clock = (h: number) => { const m = Math.round((((h % 24) + 24) % 24) * 60); return `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
