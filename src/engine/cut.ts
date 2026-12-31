import * as THREE from 'three';

/** a box to take out of a room, in the room's own metres. `whole`: only shapes that lie completely inside it */
export interface Cut { id: string; box: [number, number, number, number, number, number]; whole?: boolean }
const entry = (x: number, w: number): Cut => ({ id: 'entry', whole: true, box: [x - w / 2 - .003, -.02, -.02, x + w / 2 + .003, 2.052, .13] });
export const CUTS: Record<string, Cut[]> = {
  balcony: [entry(.8, .76)], sea: [entry(.8, .76)], inside: [entry(.8, .76)], suite: [entry(-.73, .86)],
  restaurant: [{ id: 'main', box: [15.6, -.03, -.9, 16.3, 2.3, .9] }], theatre: [{ id: 'main', box: [-17.4, 2.18, -.9, -16.7, 4.51, .9] }], spa: [{ id: 'main', box: [-15.2, -.03, 3.4, -14.6, 2.3, 5.2] }],
  atrium: [{ id: 'atrium-fore', box: [9.9, 3.37, -.9, 10.4, 5.7, .9] }, { id: 'six-fore', box: [9.9, 6.97, -.9, 10.4, 9.3, .9] }, { id: 'six-aft', box: [-10.4, 6.97, -.9, -9.9, 9.3, .9] }, { id: 'atrium-aft', box: [-10.4, -.03, -7.26, -9.9, 2.3, -5.46] },
    ...[0, 3.4, 7].flatMap((y, i) => [-5.2, -2.9, 2.9, 5.2].map((z, j): Cut => ({ id: `atrium-${4 + i}:${j}`, box: [9.85, y - .02, z - .6, 10.4, y + 2.1, z + .6] })))],
};
/** the glass doors behind the pool bar, on the ship itself */
export const BULKHEAD: Cut = { id: 'bulkhead', box: [19.7, 22.78, 4.7, 20.4, 25.13, 6.5] };

type V = number[]; // position, normal, texture, light map
const mix = (a: V, b: V, t: number) => a.map((v, i) => v + (b[i] - v) * t);
/** cut a flat piece in two along one plane; the first half lies on the wanted side */
function halve(P: V[], ax: number, at: number, keep: 1 | -1): [V[], V[]] { const A: V[] = [], B: V[] = []; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; const dp = (p[ax] - at) * keep, dq = (q[ax] - at) * keep; if (dp >= 0) A.push(p); if (dp <= 0) B.push(p); if (dp > 0 && dq < 0 || dp < 0 && dq > 0) { const m = mix(p, q, dp / (dp - dq)); A.push(m); B.push(m); } } return [A, B]; }
/** take a box out of every plain mesh below `root`. What was inside it comes back as a group that can be shown or hidden */
export function carve(root: THREE.Object3D, cut: Cut, own?: { dispose(): void }[], base = new THREE.Matrix4()): THREE.Group {
  const out = new THREE.Group(); out.name = `plug:${cut.id}`; const [x0, y0, z0, x1, y1, z1] = cut.box; const lo = [x0, y0, z0], hi = [x1, y1, z1]; const box = new THREE.Box3(new THREE.Vector3(x0, y0, z0), new THREE.Vector3(x1, y1, z1)); const list: THREE.Mesh[] = [];
  root.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh && !(m as THREE.InstancedMesh).isInstancedMesh && m.geometry.index && !m.userData.plug) list.push(m); });
  for (const m of list) { const g = m.geometry; const T = new THREE.Matrix4(); for (let q: THREE.Object3D | null = m; q && q !== root; q = q.parent) { if (q.matrixAutoUpdate) q.updateMatrix(); T.premultiply(q.matrix); } T.premultiply(base); if (!g.boundingBox) g.computeBoundingBox(); if (!g.boundingBox!.clone().applyMatrix4(T).intersectsBox(box)) continue;
    const P = g.getAttribute('position'), Nn = g.getAttribute('normal'), U = g.getAttribute('uv'), L = g.getAttribute('uv1'); const nm = new THREE.Matrix3().getNormalMatrix(T); const p = new THREE.Vector3(); const pos = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i).applyMatrix4(T); pos[i * 3] = p.x; pos[i * 3 + 1] = p.y; pos[i * 3 + 2] = p.z; }
    const vert = (i: number): V => { p.fromBufferAttribute(Nn, i).applyMatrix3(nm).normalize(); return [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], p.x, p.y, p.z, U ? U.getX(i) : 0, U ? U.getY(i) : 0, L ? L.getX(i) : 0, L ? L.getY(i) : 0]; };
    const ix = g.index!, stay: number[] = [], inner: V[][] = [], rest: V[][] = []; const inside = (i: number) => [0, 1, 2].every(k => pos[i * 3 + k] >= lo[k] && pos[i * 3 + k] <= hi[k]);
    for (let t = 0; t < ix.count; t += 3) { const a = ix.getX(t), b = ix.getX(t + 1), c = ix.getX(t + 2); let hit = true; for (let k = 0; k < 3 && hit; k++) { const u = pos[a * 3 + k], v = pos[b * 3 + k], w = pos[c * 3 + k]; if (Math.max(u, v, w) < lo[k] || Math.min(u, v, w) > hi[k]) hit = false; } if (!hit || cut.whole && !(inside(a) && inside(b) && inside(c))) { stay.push(a, b, c); continue; } if (cut.whole) { inner.push([vert(a), vert(b), vert(c)]); continue; }
      let poly = [vert(a), vert(b), vert(c)]; const off: V[][] = []; for (let k = 0; k < 3 && poly.length > 2; k++) { let r = halve(poly, k, lo[k], 1); if (r[1].length > 2) off.push(r[1]); poly = r[0]; if (poly.length < 3) break; r = halve(poly, k, hi[k], -1); if (r[1].length > 2) off.push(r[1]); poly = r[0]; } if (poly.length < 3) stay.push(a, b, c); else { inner.push(poly); rest.push(...off); } }
    if (!inner.length) continue; const n = new THREE.BufferGeometry(); for (const [k, v] of Object.entries(g.attributes)) n.setAttribute(k, v); n.setIndex(P.count < 65536 ? new THREE.Uint16BufferAttribute(stay, 1) : new THREE.Uint32BufferAttribute(stay, 1)); n.boundingBox = g.boundingBox; n.boundingSphere = g.boundingSphere; m.geometry = n; own?.push(n);
    const make = (Q: V[][]) => { const q = new THREE.BufferGeometry(), F: number[][] = [[], [], [], []]; for (const f of Q) for (let i = 1; i < f.length - 1; i++) for (const v of [f[0], f[i], f[i + 1]]) { F[0].push(v[0], v[1], v[2]); F[1].push(v[3], v[4], v[5]); F[2].push(v[6], v[7]); F[3].push(v[8], v[9]); } q.setAttribute('position', new THREE.Float32BufferAttribute(F[0], 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(F[1], 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(F[2], 2)); q.setAttribute('uv1', new THREE.Float32BufferAttribute(F[3], 2)); own?.push(q); const e = new THREE.Mesh(q, m.material); e.castShadow = m.castShadow; e.receiveShadow = m.receiveShadow; e.renderOrder = m.renderOrder; e.layers.mask = m.layers.mask; e.userData.plug = 1; e.matrixAutoUpdate = false; return e; };
    out.add(make(inner)); if (rest.length) { const e = make(rest); e.userData.plug = 0; (base.equals(ID) ? root : out.userData.rest ??= new THREE.Group()).add(e); } }
  return out;
}
const ID = new THREE.Matrix4();
