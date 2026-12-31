import * as THREE from 'three';
import { CABINS, CLOSED, DECKS, cabinOf, deckOf, plan, xOf, type VenueId } from '../lib/ship';
import type { ShipModel } from './shipmodel';
import { foot } from './decks';

/** something on the ship a visitor can point at */
export interface Target { cabin?: string; venue?: VenueId; closed?: string; deck?: number }
export const sameTarget = (a: Target | null, b: Target | null) => a === b || !!a && !!b && a.cabin === b.cabin && a.venue === b.venue && a.closed === b.closed && a.deck === b.deck;
type P3 = [number, number, number];

/** the open venues as areas on a deck: x from, x to, half width */
const AREA: { id: VenueId; decks: number[]; x0: number; x1: number; z: number }[] = [
  { id: 'atrium', decks: [4, 5], x0: -12.6, x1: 7.6, z: 11 }, { id: 'atrium', decks: [6], x0: -9.6, x1: 5.2, z: 5.1 }, { id: 'restaurant', decks: [4, 5], x0: -101, x1: -68, z: 13 },
  { id: 'theatre', decks: [4, 5], x0: 24, x1: 58, z: 12 }, { id: 'pool', decks: [10, 11], x0: -34, x1: 18, z: 14 }, { id: 'spa', decks: [10], x0: 33, x1: 70, z: 13.5 },
];
const areaAt = (deck: number, x: number, z: number): Target | null => { for (const a of AREA) if (a.decks.includes(deck) && x >= a.x0 && x <= a.x1 && Math.abs(z) <= a.z) return { venue: a.id, deck }; const c = CLOSED.find(q => q.deck === deck && x >= q.x0 && x <= q.x1); return c ? { closed: c.name, deck } : null; };
const bowHalf = (x: number, y: number) => { if (x <= 57) return 15.05; const top = y > 11.6; const len = top ? 13.5 + Math.max(0, 20 - y) * .5 : 46 + y * .55; const u = (x - 57) / len; return u >= 1 ? 0 : (top ? 14 : 15) * Math.pow(1 - Math.pow(u, top ? 2.4 : 1.7), top ? .5 : .85); };
/** is a point inside the closed ship? close enough to tell what the eye is resting on */
const solid = (x: number, y: number, z: number) => { if (y < 0 || x < -103 || x > 110) return false; if (y < 22.9) return Math.abs(z) <= (x < -78 && y > 11.2 ? 0 : bowHalf(x, y)); if (y < 26.4) { if (x > -36 && x < 18.5) return false; return x > -68 && Math.abs(z) <= Math.min(13.9, bowHalf(x, y)); } return y < 29.8 && x > 29 && x < 60 && Math.abs(z) < 11.5; };

export function pickClosed(ray: THREE.Ray): Target | null {
  const box = new THREE.Box3(new THREE.Vector3(-103, 0, -15.1), new THREE.Vector3(110, 30, 15.1)), p = new THREE.Vector3(); if (!ray.intersectBox(box, p)) return null; const d = ray.direction, s = .6; for (let i = 0; i < 260; i++, p.addScaledVector(d, s)) { if (p.y < -.5 || Math.abs(p.z) > 16 || p.x < -105 || p.x > 112) return null; if (!solid(p.x, p.y, p.z)) continue; const { x, y, z } = p;
    if (y >= 22.2 && x > -36 && x < 18.5 && d.y < 0) return { venue: 'pool', deck: 10 }; if (y >= 26.3) return areaAt(11, x, 0) ?? { closed: 'Lookout lounge', deck: 11 }; if (y >= 22.8) return areaAt(10, x, 0);
    if (y >= 11.2) { const deck = [9, 8, 7, 6].find(n => y >= deckOf(n).y)!; if (x > plan.xFwd || x < xOf(plan.modules - 1) - plan.module / 2) return areaAt(deck, x, 0); const m = Math.floor((plan.xFwd - x) / plan.module); const side = z > 0 ? 'starboard' : 'port'; const c = CABINS.find(q => q.deck === deck && q.side === side && q.type !== 'inside' && m >= q.m && m < q.m + q.w); return c ? { cabin: c.no, deck } : null; }
    if (y >= 4.2) return areaAt(y >= 7.6 ? 5 : 4, x, 0); return null; }
  return null;
}
/** the same with the decks lifted apart, or with one deck in view */
export function pickOpen(ray: THREE.Ray, ship: ShipModel, only: number | null): Target | null {
  const p = new THREE.Vector3(), b = new THREE.Box3(); let best: { t: number; q: Target } | null = null;
  for (const d of DECKS) { if (d.n < 4 || only !== null && d.n !== only) continue; const y = d.y + ship.lifted(d.n); b.min.set(d.n === 4 ? -101 : d.n === 5 ? -66 : -80, y - .4, -15.2); b.max.set(d.n >= 11 ? 60 : 72, y + 2.4, 15.2); if (!ray.intersectBox(b, p)) continue; const t = p.distanceTo(ray.origin); if (best && t > best.t) continue; if (Math.abs(p.y - b.max.y) > .02 && ray.direction.y < 0) ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -(y + 1)), p); best = { t, q: areaAt(d.n, p.x, p.z) ?? { deck: d.n } }; }
  return best?.q ?? null;
}

/** where to look and from which side when flying to a target on the closed ship */
export function approach(q: Target, from: THREE.Vector3): { t: P3; az: number; el: number; r: number } | null {
  const s = from.z >= 0 ? 1 : -1; if (q.cabin) { const c = cabinOf(q.cabin)!; if (c.type === 'inside') return null; const k = c.side === 'starboard' ? 1 : -1; return { t: [c.x, deckOf(c.deck).y + 1.5, k * 13], az: k > 0 ? 0 : Math.PI, el: .05, r: 9 }; }
  switch (q.venue) { case 'pool': return { t: [-6, 23.6, 0], az: s > 0 ? .5 : Math.PI - .5, el: .5, r: 34 }; case 'spa': return { t: [62, 24.4, 0], az: Math.PI / 2, el: .06, r: 24 }; case 'restaurant': return { t: [-96, 7.6, 0], az: -Math.PI / 2, el: .06, r: 24 }; case 'atrium': return { t: [-2.5, 8.6, s * 12], az: s > 0 ? 0 : Math.PI, el: .04, r: 20 }; case 'theatre': return { t: [41, 8, s * 12], az: s > 0 ? 0 : Math.PI, el: .05, r: 26 }; default: return null; }
}

/** a glowing line round whatever is being pointed at */
export class Outline {
  root = new THREE.Group(); private seg: THREE.InstancedMesh; private fill: THREE.Mesh; private pts: P3[] = []; private m: THREE.MeshBasicMaterial; private f: THREE.MeshBasicMaterial; private k = 0; on = false; private q: Target | null = null; private bars: [number, number][] = [];
  constructor() { this.m = new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, fog: false }); this.f = new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false }); this.seg = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), this.m, 96); this.seg.frustumCulled = false; this.seg.renderOrder = 21; this.fill = new THREE.Mesh(new THREE.BufferGeometry(), this.f); this.fill.frustumCulled = false; this.fill.renderOrder = 20; this.root.add(this.fill, this.seg); this.root.visible = false; }
  /** a line round four corners that somebody else worked out */
  box(p: THREE.Vector3[] | null) { this.q = null; this.on = !!p; if (p) this.build([p.map(a => [a.x, a.y, a.z] as P3)]); }
  /** loops: closed outlines; the first one is also filled */
  private build(loops: P3[][], bars: [P3, P3][] = []) { this.pts = []; this.bars = []; const add = (a: P3, b: P3) => { this.bars.push([this.pts.length, this.pts.length + 1]); this.pts.push(a, b); }; for (const l of loops) l.forEach((a, i) => add(a, l[(i + 1) % l.length])); bars.forEach(([a, b]) => add(a, b)); const g = this.fill.geometry; g.dispose(); const n = new THREE.BufferGeometry(); const pos: number[] = []; for (const l of loops.slice(0, 2)) { const c = l.reduce((s, q) => [s[0] + q[0] / l.length, s[1] + q[1] / l.length, s[2] + q[2] / l.length] as P3, [0, 0, 0] as P3); l.forEach((a, i) => pos.push(...c, ...a, ...l[(i + 1) % l.length])); if (loops.length > 1 && l === loops[0]) continue; } if (loops.length > 1) { pos.length = 0; const [a, b] = loops; a.forEach((_, i) => { const j = (i + 1) % a.length; pos.push(...a[i], ...a[j], ...b[j], ...a[i], ...b[j], ...b[i]); }); } n.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); this.fill.geometry = n; }
  show(q: Target | null, ship: ShipModel, open: boolean, eye: THREE.Vector3) {
    if (sameTarget(q, this.q) && this.on === !!q) return; this.q = q; this.on = !!q; if (!q) return; const s = eye.z >= 0 ? 1 : -1; const rect = (x0: number, x1: number, y0: number, y1: number, z: number): P3[] => [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]; const flat = (x0: number, x1: number, z: number, y: number): P3[] => [[x0, y, -z], [x1, y, -z], [x1, y, z], [x0, y, z]];
    if (q.cabin) { const c = cabinOf(q.cabin)!; const w = c.w * plan.module / 2, y = deckOf(c.deck).y, k = c.side === 'starboard' ? 1 : -1; if (open) { const f = foot(c), yy = y + ship.lifted(c.deck) + 2.3; this.build([[[f.x - f.w / 2, yy, f.z - f.d / 2], [f.x + f.w / 2, yy, f.z - f.d / 2], [f.x + f.w / 2, yy, f.z + f.d / 2], [f.x - f.w / 2, yy, f.z + f.d / 2]]]); } else this.build([rect(c.x - w + .06, c.x + w - .06, y + .02, y + 2.78, k * (c.type === 'sea' ? 12.75 : 15.12))]); return; }
    const d = q.deck ?? 4, base = deckOf(d).y;
    if (open) { const a = q.venue ? AREA.find(z => z.id === q.venue && z.decks.includes(d)) : q.closed ? CLOSED.find(z => z.name === q.closed && z.deck === d) : null; const y = base + ship.lifted(d) + 2.35; if (a) this.build([flat(Math.max(a.x0, -100), a.x1, 'z' in a ? (a.z as number) : 12.6, y)]); else this.build([flat(d === 4 ? -101 : d === 5 ? -66 : -76.5, d >= 11 ? 60 : 62, 15.1, y)]); return; }
    if (q.venue === 'pool') { this.build([flat(-33, 17.6, 13.7, 22.95)]); return; }
    const arc = (x0: number, x1: number, z: number, y: number): P3[] => { const n = 14, r: P3[] = [[x0, y, -z]]; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + Math.PI * i / n; r.push([57 + (x1 - 57) * Math.pow(Math.cos(a), .8), y, z * Math.sin(a)]); } r.push([x0, y, z]); return r; };
    if (q.venue === 'spa') { const lo = arc(34, 71.2, 13.7, 22.95), hi = arc(34, 70.4, 13.7, 26.1); this.build([lo, hi]); return; }
    if (q.venue === 'restaurant') { const lo: P3[] = [[-68, 4.5, 14.6], [-90, 4.5, 14.2], [-97, 4.5, 12.6], [-101.8, 4.5, 9.6], [-101.8, 4.5, -9.6], [-97, 4.5, -12.6], [-90, 4.5, -14.2], [-68, 4.5, -14.6]]; this.build([lo, lo.map(a => [a[0] - (a[0] < -100 ? .8 : 0), 10.7, a[2]] as P3)]); return; }
    if (q.venue === 'atrium') { this.build([rect(-12.6, 7.6, 4.5, 13.9, s * 15.1)]); return; } if (q.venue === 'theatre') { this.build([rect(24, 57, 4.5, 11, s * 15.1)]); return; }
    const c = CLOSED.find(z => z.name === q.closed && z.deck === d); if (c) { if (d >= 10) this.build([flat(c.x0, c.x1, 12.8, base + 3.2)]); else this.build([rect(c.x0, c.x1, base + .1, base + 2.8, s * (c.x0 > 56 ? 13.4 : 15.1))]); } else this.on = false;
  }
  update(dt: number, cam: THREE.PerspectiveCamera, ev: number, h: number) {
    this.k += ((this.on ? 1 : 0) - this.k) * (1 - Math.exp(-dt * 12)); this.root.visible = this.k > .02; if (!this.root.visible) return; const muted = !!this.q?.closed; const g = 1 / Math.max(ev, .02); this.m.color.setRGB(muted ? .42 * g : .95 * g, muted ? .48 * g : .47 * g, muted ? .46 * g : .11 * g); this.m.opacity = this.k; this.f.color.setRGB(muted ? .04 * g : .17 * g, muted ? .05 * g : .085 * g, muted ? .05 * g : .02 * g); this.f.opacity = this.k;
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), d = new THREE.Vector3(), M = new THREE.Matrix4(), R = new THREE.Matrix4(), u = new THREE.Vector3(), v = new THREE.Vector3(); const px = 2 * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) / h; let n = 0; for (const [i, j] of this.bars) { if (n >= 96) break; a.set(...this.pts[i]); b.set(...this.pts[j]); c.addVectors(a, b).multiplyScalar(.5); d.subVectors(b, a); const len = d.length(); d.normalize(); const w = c.distanceTo(cam.position) * px * 2.6; u.set(0, 1, 0); if (Math.abs(d.y) > .9) u.set(1, 0, 0); v.crossVectors(d, u).normalize(); u.crossVectors(v, d); R.makeBasis(d.clone().multiplyScalar(len + w), u.clone().multiplyScalar(w), v.clone().multiplyScalar(w)); M.copy(R).setPosition(c); this.seg.setMatrixAt(n++, M); }
    this.seg.count = n; this.seg.instanceMatrix.needsUpdate = true;
  }
}
