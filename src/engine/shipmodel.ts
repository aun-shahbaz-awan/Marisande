import * as THREE from 'three';
import type { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { CABINS, plan, xOf, deckOf } from '../lib/ship';
import { Mats, type LightMap } from './mats';

export interface Lit { sky: number; lamps: number; skyP?: number; lampsP?: number }
interface Meta extends Lit { props: Record<string, number[][]> }
const REFLECT = 1; // layer drawn again in the sea's mirror picture
export const LIFT: Record<number, number> = { 5: 9, 6: 20, 7: 31, 8: 42, 9: 53, 10: 65, 11: 78, 12: 82 };

export function lightmap(base: string, f: string) { const t = new THREE.TextureLoader().load(`${base}/m/${f}.webp`); t.flipY = true; t.channel = 1; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 2; return t; }

/** the outside of the ship: static parts by deck, plus every bay, boat, sun bed and guest as instances */
export class ShipModel {
  root = new THREE.Group(); decks: Record<number, THREE.Group> = {}; hull = new THREE.Group(); ready = false; private bays: { mesh: THREE.InstancedMesh; ids: string[]; full: THREE.Matrix4[] }[] = []; people: THREE.Object3D[] = []; poolStand: THREE.Object3D | null = null; open = 0; openTo = 0; hide: number[] = []; focus: number | null = null; private y: Record<number, number> = {}; private hidden = new Set<string>(); small: THREE.Object3D[] = [];
  constructor(private base: string, private mats: Mats) { this.root.add(this.hull); for (let d = 5; d <= 12; d++) { const g = new THREE.Group(); this.decks[d] = g; this.root.add(g); this.y[d] = 0; } }
  async load(loader: GLTFLoader) {
    const [gltf, meta] = await Promise.all([loader.loadAsync(`${this.base}/m/ship.glb`), fetch(`${this.base}/m/ship.json`).then(r => r.json() as Promise<Meta>)]);
    const L: LightMap = { sky: lightmap(this.base, 'ship-sky'), lamps: lightmap(this.base, 'ship-lamps'), k: new THREE.Vector2(meta.sky, meta.lamps), room: false }, P: LightMap = { sky: lightmap(this.base, 'ship-sky-p'), lamps: lightmap(this.base, 'ship-lamps-p'), k: new THREE.Vector2(meta.skyP, meta.lampsP), room: false };
    const cs = new Map<string, THREE.Material>(), cp = new Map<string, THREE.Material>(); const mat = (n: string, p: boolean) => { const c = p ? cp : cs; let m = c.get(n); if (!m) { m = this.mats.make(n, p ? P : L); c.set(n, m); } return m; };
    const parts = (n: string) => { const o = gltf.scene.getObjectByName(n); const r: THREE.Mesh[] = []; o?.traverse(q => { if ((q as THREE.Mesh).isMesh) r.push(q as THREE.Mesh); }); return r; };
    const flags = (m: THREE.Mesh, name: string) => { const g = name === 'glass' || name.startsWith('name') || name === 'funnelmark'; m.castShadow = !g && name !== 'win'; m.receiveShadow = !g; m.layers.enable(REFLECT); if (g) m.renderOrder = 6; };
    for (const n of ['hull', 'd5', 'd6', 'd7', 'd8', 'd9', 'd10', 'd10pool', 'd11', 'd12']) { const g = n === 'hull' ? this.hull : this.decks[parseInt(n.slice(1))]; const holder = new THREE.Group(); for (const p of parts(n)) { const name = (p.material as THREE.Material).name; const m = new THREE.Mesh(p.geometry, mat(name, false)); m.position.copy(p.position); m.quaternion.copy(p.quaternion); m.scale.copy(p.scale); if (p.parent && p.parent !== gltf.scene) { p.parent.updateWorldMatrix(true, false); p.updateWorldMatrix(true, false); p.matrixWorld.decompose(m.position, m.quaternion, m.scale); } flags(m, name); holder.add(m); } g.add(holder); if (n === 'd10pool') this.poolStand = holder; }
    const T = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    const at = (x: number, y: number, z: number, r: number, k = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), Q.setFromAxisAngle(Y, r).clone(), one.clone().multiplyScalar(k));
    const inst = (n: string, deck: number, ms: THREE.Matrix4[], ids?: string[], colors?: THREE.Color[]) => { if (!ms.length) return []; return parts(n).map(p => { const name = (p.material as THREE.Material).name; p.updateWorldMatrix(true, false); const im = new THREE.InstancedMesh(p.geometry, mat(name, true), ms.length); const full = ms.map(m => m.clone().multiply(p.matrixWorld)); full.forEach((m, i) => im.setMatrixAt(i, m)); if (colors && /cloth|cushion/.test(name)) colors.forEach((c, i) => im.setColorAt(i, c)); im.frustumCulled = false; flags(im, name); this.decks[deck].add(im); if (ids) this.bays.push({ mesh: im, ids, full }); return im; }); };
    for (const d of [6, 7, 8, 9]) { const y = deckOf(d).y, ms: THREE.Matrix4[] = [], ids: string[] = [], pm: THREE.Matrix4[] = [], pid: string[] = []; for (const c of CABINS) { if (c.deck !== d || c.type === 'inside') continue; const s = c.side === 'starboard' ? 1 : -1; for (let k = 0; k < c.w; k++) { ms.push(at(xOf(c.m + k), y, 0, s > 0 ? 0 : Math.PI)); ids.push(c.no); const inner = c.w === 2 && ((s > 0 && k === 0) || (s < 0 && k === 1)); if (!inner) { pm.push(at(xOf(c.m + k), y, 0, s > 0 ? 0 : Math.PI)); pid.push(c.no); } } } inst(d === 6 ? 'sea' : 'bal', d, ms, ids); if (d > 6) inst('par', d, pm); }
    const bt: THREE.Matrix4[] = []; for (const x of plan.boats.x) for (const s of [1, -1]) bt.push(at(x, plan.boats.y, s * plan.boats.z, s > 0 ? 0 : Math.PI)); inst('boat', 6, bt); inst('davit', 6, bt);
    const hues = ['#d8d2c2', '#2d5b55', '#c98b3a', '#9b4a38', '#e9e6dc', '#54707a', '#b9ada0', '#7a2f2a']; let q = 7; const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647;
    for (const [n, rows] of Object.entries(meta.props)) { const by = new Map<number, number[][]>(); rows.forEach(r => { const a = by.get(r[0]) ?? []; a.push(r); by.set(r[0], a); }); for (const [d, rs] of by) { const cloth = n === 'stand' || n === 'lie'; const made = inst(n, d, rs.map(r => at(r[1], r[2], r[3], r[4], r[5])), undefined, cloth ? rs.map(() => new THREE.Color(hues[Math.floor(rnd() * hues.length)])) : undefined); if (n !== 'palm') made.forEach(m => m.layers.disable(REFLECT)); /* too small to be seen in the water */ if (cloth) this.people.push(...made); if (d === 10 && n !== 'cafe') this.small.push(...made.filter((_, i) => i >= 0)); } }
    void T; this.ready = true;
  }
  /** take one cabin's bay away so its full model can stand there */
  hideBay(no: string | null) { this.hidden.clear(); if (no) this.hidden.add(no); const zero = new THREE.Matrix4().makeScale(0, 0, 0); for (const b of this.bays) { b.ids.forEach((id, i) => b.mesh.setMatrixAt(i, this.hidden.has(id) ? zero : b.full[i])); b.mesh.instanceMatrix.needsUpdate = true; } }
  /** closed and in place at once, for stepping inside: no deck may still be on its way down past the visitor */
  settle() { this.open = this.openTo = 0; this.focus = null; this.wasFocus = false; for (let d = 5; d <= 12; d++) { this.y[d] = 0; this.decks[d].position.y = 0; } }
  target(d: number) { const f = this.focus; if (d < 5) return 0; let y = (LIFT[d] ?? 0) * this.open; if (f !== null) { y = d <= f ? (d < 5 ? 0 : 0) : 70 + (d - f) * 9; } return y; }
  update(dt: number, reduced = false) { let moving = false; if (Math.abs(this.openTo - this.open) > 1e-4) { const k = reduced ? 1 : Math.min(1, dt / 2.6); this.open = this.openTo > this.open ? Math.min(this.openTo, this.open + k) : Math.max(this.openTo, this.open - k * 1.3); moving = true; }
    for (let d = 5; d <= 12; d++) { const n = (d - 5) / 7; const f = this.focus; let y: number, op = 1; const e = (t: number) => { t = THREE.MathUtils.clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
      const spread = e(THREE.MathUtils.clamp(this.open * 1.75 - (1 - n) * .75, 0, 1)); y = LIFT[d] * spread; if (f !== null) { y = d <= f ? 0 : 0; op = d <= f ? 1 : 0; if (d > f) y = 60 + (d - f) * 8; }
      const g = this.decks[d]; const cur = this.y[d]; const nx = f === null && !this.wasFocus ? y : cur + (y - cur) * (reduced ? 1 : 1 - Math.exp(-dt * 3.2)); if (Math.abs(nx - cur) > .002) moving = true; this.y[d] = nx; g.position.y = nx; g.visible = !this.hide.includes(d) && !(f !== null && d > f && nx > 45); void op; }
    if (this.wasFocus && this.focus === null && !moving) this.wasFocus = false; if (this.focus !== null) this.wasFocus = true; return moving; }
  private wasFocus = false; lifted(d: number) { return d < 5 ? 0 : this.y[d]; }
}
