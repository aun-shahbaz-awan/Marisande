import * as THREE from 'three';

interface Item { hi: THREE.InstancedMesh; lo: THREE.InstancedMesh | null; m: Float32Array; c: Float32Array; at: Float32Array; near: Uint8Array; skin: () => THREE.Material }

/** repeated furniture: full shape close by, a lighter shape further away */
export class Lods {
  private items: Item[] = []; private last = new THREE.Vector3(1e9, 0, 0); private p = new THREE.Vector3(); private inv = new THREE.Matrix4(); private alive = true;
  constructor(private radius: number) {}
  add(hi: THREE.InstancedMesh, at: [number, number, number][], skin: () => THREE.Material) { if (hi.count < 6 || (hi.geometry.index?.count ?? 0) < 360) return; const cell = hi.geometry.getAttribute('aCell') as THREE.InstancedBufferAttribute; this.items.push({ hi, lo: null, m: (hi.instanceMatrix.array as Float32Array).slice(), c: (cell.array as Float32Array).slice(), at: new Float32Array(at.flat()), near: new Uint8Array(hi.count).fill(1), skin }); }
  /** made in the browser once, while the room loads. Cloth has an inner and an outer face that would cut through each other when simplified, so the light shape shows outer faces only. */
  async build(root: THREE.Object3D) {
    if (!this.items.length) return; const { MeshoptSimplifier: S } = await import('three/examples/jsm/libs/meshopt_simplifier.module.js'); await S.ready;
    for (const it of this.items) { if (!this.alive) return; const g = it.hi.geometry, a = g.getAttribute('position'), ix = g.index!; const P = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) { P[i * 3] = a.getX(i); P[i * 3 + 1] = a.getY(i); P[i * 3 + 2] = a.getZ(i); }
      const I = Uint32Array.from(ix.array as ArrayLike<number>); const [out] = S.simplify(I, P, 3, Math.max(36, Math.floor(I.length * .2 / 3) * 3), .06, []); if (out.length > I.length * .8) continue;
      const lg = new THREE.BufferGeometry(); for (const [k, v] of Object.entries(g.attributes)) if (k !== 'aCell') lg.setAttribute(k, v); lg.setIndex(new THREE.BufferAttribute(a.count < 65536 ? Uint16Array.from(out) : out, 1)); lg.boundingBox = g.boundingBox; lg.setAttribute('aCell', new THREE.InstancedBufferAttribute(it.c.slice(), 3));
      const lo = new THREE.InstancedMesh(lg, it.skin(), it.hi.count); lo.castShadow = it.hi.castShadow; lo.receiveShadow = it.hi.receiveShadow; lo.renderOrder = it.hi.renderOrder; lo.boundingSphere = it.hi.boundingSphere!.clone(); lo.count = 0; lo.visible = false; root.add(lo); it.lo = lo; await new Promise(r => setTimeout(r, 0)); }
    this.last.x = 1e9;
  }
  update(cam: THREE.Vector3, root: THREE.Object3D) {
    if (!this.items.length || cam.distanceToSquared(this.last) < .09) return; this.last.copy(cam); this.p.copy(cam).applyMatrix4(this.inv.copy(root.matrix).invert()); const p = this.p;
    for (const it of this.items) { if (!it.lo) continue; const n = it.near.length; let change = false; for (let i = 0; i < n; i++) { const d = Math.hypot(it.at[i * 3] - p.x, it.at[i * 3 + 1] - p.y, it.at[i * 3 + 2] - p.z); const v = d < this.radius * (it.near[i] ? 1.12 : 1) ? 1 : 0; if (v !== it.near[i] || it.lo.count + it.hi.count !== n) { it.near[i] = v; change = true; } } if (!change && it.lo.visible) continue;
      let a = 0, b = 0; const ha = it.hi.geometry.getAttribute('aCell'), la = it.lo.geometry.getAttribute('aCell'); for (let i = 0; i < n; i++) { const [q, cell, j] = it.near[i] ? [it.hi, ha, a++] as const : [it.lo, la, b++] as const; (q.instanceMatrix.array as Float32Array).set(it.m.subarray(i * 16, i * 16 + 16), j * 16); (cell.array as Float32Array).set(it.c.subarray(i * 3, i * 3 + 3), j * 3); }
      it.hi.count = a; it.lo.count = b; it.hi.visible = a > 0; it.lo.visible = b > 0; it.hi.instanceMatrix.needsUpdate = it.lo.instanceMatrix.needsUpdate = ha.needsUpdate = la.needsUpdate = true; }
  }
  dispose() { this.alive = false; for (const it of this.items) { it.lo?.geometry.dispose(); it.lo?.dispose(); it.hi.dispose(); } this.items = []; }
}
