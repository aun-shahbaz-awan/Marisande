import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { Sky } from './sky';
import { SKY } from './glsl';
import { Ocean, type Sea } from './ocean';
import { Post } from './post';
import { Rig } from './rig';
import { Mats, makeDecals, shared } from './mats';
import { ShipModel } from './shipmodel';
import { sunVector, type Place } from '../lib/sun';
import { HOME_PLACE } from '../lib/voyages';

export type Tier = 0 | 1 | 2;
export const SEAS: Record<string, Sea> = {
  open: { wind: 7.4, swell: .62, chop: 1.05, deep: [.0035, .024, .040], glow: [.018, .115, .120], foam: .9 },
  gulf: { wind: 5.2, swell: .16, chop: .95, deep: [.006, .058, .064], glow: [.030, .190, .170], foam: .55 },
  med: { wind: 6.2, swell: .34, chop: 1.0, deep: [.0035, .030, .060], glow: [.018, .120, .150], foam: .7 },
  north: { wind: 3.6, swell: .05, chop: .8, deep: [.0040, .022, .024], glow: [.018, .080, .072], foam: .35 },
};
export interface EngineOptions { canvas: HTMLCanvasElement; base?: string; tier?: Tier; fixed?: boolean; reduced?: boolean; font: string; onProgress?: (p: number, label: string) => void }

export class Engine {
  r: THREE.WebGLRenderer; scene = new THREE.Scene(); sky: Sky; ocean: Ocean; post: Post; rig = new Rig(); mats: Mats; ship: ShipModel; sun = new THREE.DirectionalLight('#fff', 1); loader = new GLTFLoader(); tier: Tier; place: Place = HOME_PLACE; hour = 18.1; hourTo = 18.1; time = 0; private last = 0; private raf = 0; private env: THREE.Texture | null = null; private pmrem: THREE.PMREMGenerator; private envScene = new THREE.Scene(); private envMat: THREE.ShaderMaterial; private envRT: THREE.WebGLRenderTarget | null = null; private envAt = -1; private envDirty = true; private skyDirty = true; private refl: THREE.WebGLRenderTarget; private reflCam = new THREE.PerspectiveCamera(); shadowDirty = 3; w = 1; h = 1; dpr = 1; scale = 1; private fps: number[] = []; onStats: ((s: { fps: number; scale: number; tier: Tier; calls: number; tris: number }) => void) | null = null; paused = false; hooks: ((dt: number) => void)[] = []; inside = false; seaOn = true; shipShade = true; exposureK = 1; lampK = 1; glow = 0; base: string; private statT = 0; manual = false; envFrom: { scene: THREE.Object3D; at: THREE.Vector3 } | null = null; dead = false;
  constructor(public opt: EngineOptions) {
    this.base = opt.base ?? ''; const r = new THREE.WebGLRenderer({ canvas: opt.canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false, alpha: false }); this.r = r; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false; r.info.autoReset = false;
    this.tier = opt.tier ?? guessTier(r); this.rig.reduced = !!opt.reduced; this.loader.setMeshoptDecoder(MeshoptDecoder);
    this.sky = new Sky(r, this.base); this.ocean = new Ocean(r, this.sky, this.base, this.tier); this.post = new Post(r, this.tier); this.mats = new Mats(this.base, this.tier === 2 ? 8 : 4, this.tier); makeDecals(this.mats, opt.font); this.ship = new ShipModel(this.base, this.mats);
    shared.uAmbTex.value = this.sky.amb.texture; this.scene.add(this.sky.dome, this.ocean.mesh, this.ship.root, this.sun, this.sun.target); const S = [1024, 2048, 4096][this.tier]; this.sun.castShadow = true; this.sun.shadow.mapSize.set(S, S); this.sun.shadow.bias = -.0004; this.sun.shadow.normalBias = .12; this.sun.shadow.radius = 1.6;
    this.pmrem = new THREE.PMREMGenerator(r); this.envMat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, depthWrite: false, uniforms: { ...this.sky.uniforms, uDeep: this.ocean.uniforms.uDeep }, vertexShader: `out vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); }`, fragmentShader: `precision highp float; in vec3 vD; out vec4 o; uniform vec3 uDeep; uniform sampler2D uAmbTex; ${SKY} void main(){ vec3 d = normalize(vD); vec3 c; if (d.y > 0.) { c = skyClear(d); vec4 k = cloudAt(d, c, 1.); c = mix(c, k.rgb, k.a); float m = dot(d, uSun); c += uSunC * .05 * pow(max(m, 0.), 220.); } else { vec3 q = normalize(vec3(d.x, -d.y + .06, d.z)); float F = .02 + .75 * pow(1. - clamp(-d.y, 0., 1.), 4.); c = mix(uDeep * texelFetch(uAmbTex, ivec2(0), 0).rgb * 2.8 + uSunC * max(uSun.y, 0.) * uDeep * .3, skyClear(q), F); } o = vec4(min(c, vec3(30.)), 1.); }` });
    const ball = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), this.envMat); this.envScene.add(ball);
    this.refl = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); this.ocean.uniforms.uRefl.value = this.refl.texture; this.reflCam.layers.set(1);
    this.setSea('open'); this.lightAt(this.hour);
  }
  async load() { const p = this.opt.onProgress; p?.(.08, 'Raising the sky'); await this.sky.setAir({ haze: 1.15, clouds: 'home', cloudAmt: 1 }); p?.(.3, 'Laying the keel'); await this.ship.load(this.loader); p?.(.78, 'Filling the sea'); this.shadowDirty = 3; this.lightAt(this.hour); this.refreshEnv(true); }
  setSea(k: string) { this.ocean.setSea(SEAS[k]); this.envDirty = true; }
  setTime(h: number, now = false) { this.hourTo = h; if (now) { this.hour = h; this.skyDirty = true; } }
  /** true in places without windows, where no sun can reach */
  noSun = false;
  /** everything that depends on the hour */
  lightAt(h: number) {
    const v = sunVector(this.place, h); this.sky.sun.set(...v); this.sky.update(); const e = this.sky.elevation, S = this.sky; const m = THREE.MathUtils.smoothstep;
    const dusk = 1 - m(e, -3, 9), night = S.night; const moon = m(-e, 4, 10);
    const dir = moon > .02 && e < -3 ? S.moon : S.sun; this.sun.position.copy(dir).multiplyScalar(400).add(this.sun.target.position); const u = this.ocean.uniforms;
    if (dir === S.sun) { this.sun.color.copy(S.sunColor); this.sun.intensity = this.inside ? .95 : .9; (u.uSunL.value as THREE.Color).copy(S.sunColor); } else { const k = moon * .16; this.sun.color.setRGB(.60 * k, .74 * k, 1.0 * k); this.sun.intensity = 1; (u.uSunL.value as THREE.Color).setRGB(.60 * k, .74 * k, 1.0 * k); }
    if (this.noSun) this.sun.intensity = 0; (u.uSpecDir.value as THREE.Vector3).copy(dir); if (dir === S.sun && e < -.9) (u.uSunL.value as THREE.Color).multiplyScalar(0);
    // exposure follows the eye: each row is sun height in degrees, brightness of the picture
    const T = [[-18, 8.5], [-12, 9.5], [-9, 12], [-6, 11], [-4, 5.4], [-2, 2.3], [0, 1.25], [2, .92], [8, .56], [24, .34]]; let ev = e <= -18 ? 8.5 : .34; for (let i = 0; i < T.length - 1; i++) if (e >= T[i][0] && e < T[i + 1][0]) { const k = (e - T[i][0]) / (T[i + 1][0] - T[i][0]); ev = Math.exp(Math.log(T[i][1]) * (1 - k) + Math.log(T[i + 1][1]) * k); }
    // lamps come on as the light goes, and always read the same in the finished picture
    const on = m(-e, -7, 4); this.glow = on; this.evNow = ev; const lv = THREE.MathUtils.lerp(.022, 1.45, on ** 1.3) / ev * this.lampK; shared.uLamps.value.setRGB(1.0 * lv, .80 * lv, .58 * lv); shared.uLit.value = .10 + on * .72; shared.uGlowK.value = THREE.MathUtils.lerp(.10, 2.1, on ** 1.2) / ev; (u.uLampC.value as THREE.Color).setRGB(.07 * on / ev, .06 * on / ev, .05 * on / ev);
    this.exterior = ev; this.post.uniforms.uWarm.value = dusk * (1 - night) * .7; this.post.uniforms.uB.value = .035 + on * .045; this.envDirty = true; this.shadowDirty = Math.max(this.shadowDirty, 1);
  }
  private exterior = .3; evNow = 1; exposureNow = 0; insideEV: ((elevation: number, ext: number) => number) | null = null;
  envDirtyNow() { this.envDirty = true; this.envAt = -1; }
  overlay: ((dt: number) => void) | null = null; globeFull: (() => boolean) | null = null;
  /** the light the ship's paint and glass reflect */
  refreshEnv(force = false) { if (!force && !this.envDirty) return; if (!force && this.time - this.envAt < (this.envFrom ? .55 : .13)) return; this.envDirty = false; this.envAt = this.time; const keep = this.r.getRenderTarget(); let rt: THREE.WebGLRenderTarget; const size = this.tier === 0 ? 64 : 128;
    if (this.envFrom) { const f = this.envFrom; const dome = this.sky.uniforms.uSunDisc.value; this.sky.uniforms.uSunDisc.value = .02; const vis = this.ocean.mesh.visible; rt = this.pmrem.fromScene(this.scene, 0, .05, 30000, { size, position: f.at }); this.sky.uniforms.uSunDisc.value = dome; this.ocean.mesh.visible = vis; }
    else rt = this.pmrem.fromScene(this.envScene, 0, .1, 100, { size });
    this.envRT?.dispose(); this.envRT = rt; this.env = rt.texture; this.scene.environment = this.env; this.r.setRenderTarget(keep); }
  shadowBox(c: THREE.Vector3, half: number, depth = 400, nb = .12) { const s = this.sun.shadow.camera; s.left = -half; s.right = half; s.top = half * (half > 60 ? .5 : 1); s.bottom = -half * (half > 60 ? .5 : 1); s.near = 400 - depth; s.far = 400 + depth; this.sun.target.position.copy(c); this.sun.shadow.normalBias = nb; this.sun.shadow.bias = -(half > 60 ? .32 : (.02 + half * .002) * (this.tier ? 1 : 1.7)) / (2 * depth); this.sun.target.updateMatrixWorld(); s.updateProjectionMatrix(); this.shadowDirty = 3; }
  resize(w: number, h: number, dpr = window.devicePixelRatio) { this.w = w; this.h = h; const cap = [1, 1.5, 2][this.tier]; const px = [1.0e6, 1.9e6, 3.4e6][this.tier]; this.dpr = Math.min(dpr, cap, Math.sqrt(px / (w * h))); this.rig.aspect = w / h; this.apply(); }
  private apply() { const W = Math.max(2, Math.round(this.w * this.dpr * this.scale)), H = Math.max(2, Math.round(this.h * this.dpr * this.scale)); this.r.setPixelRatio(1); this.r.setSize(W, H, false); this.post.size(W, H); const k = [.33, .42, .5][this.tier] * (this.easy ? .6 : 1); this.refl.setSize(Math.max(8, Math.round(W * k)), Math.max(8, Math.round(H * k))); }
  private mirror() { // the ship upside down, for the sea to reflect
    const c = this.rig.cam, q = this.reflCam; if (c.position.y < .5) return; /* a little wider than the picture, so waves near the border still find something to reflect */ const wide = this.wide.copy(c.projectionMatrix); for (const i of [0, 1, 4, 5, 8, 9, 12, 13]) wide.elements[i] *= .86; q.projectionMatrix.copy(wide); const m = new THREE.Matrix4().makeScale(1, -1, 1); const flipY = new THREE.Matrix4().makeScale(1, -1, 1); q.matrixAutoUpdate = false; q.matrixWorld.multiplyMatrices(m, c.matrixWorld).multiply(flipY); q.matrixWorldInverse.copy(q.matrixWorld).invert(); q.matrixWorldAutoUpdate = false;
    // cut away everything under the waterline
    const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), .15).applyMatrix4(q.matrixWorldInverse); const cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), P = q.projectionMatrix, e = P.elements; const v = new THREE.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(v)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w; q.projectionMatrixInverse.copy(P).invert();
    const r = this.r, bg = this.scene.background; r.setRenderTarget(this.refl); r.setClearColor(0, 0); r.clear(); const vis = this.sky.dome.visible; this.sky.dome.visible = false; r.render(this.scene, q); this.sky.dome.visible = vis; this.scene.background = bg; const bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1); (this.ocean.uniforms.uReflM.value as THREE.Matrix4).copy(bias).multiply(new THREE.Matrix4().multiplyMatrices(this.wide, q.matrixWorldInverse)); }
  frame(dt: number) {
    if (this.dead) return; this.time += dt; const t = this.time; shared.uTime.value = t; this.sky.uniforms.uCloudRot.value = (t * .00035) % 1; const dh = this.hourTo - this.hour; if (Math.abs(dh) > .002) { this.hour += dh * (this.rig.reduced ? 1 : 1 - Math.exp(-dt * 5)); this.skyDirty = true; } if (this.skyDirty) { this.skyDirty = false; this.lightAt(this.hour); }
    if (this.ship.update(dt, this.rig.reduced)) this.shadowDirty = Math.max(this.shadowDirty, 1); for (const h of this.hooks) h(dt);
    this.rig.update(dt, t); this.refreshEnv(); const r = this.r; r.info.reset(); if (this.seaOn && !this.globeFull?.()) this.ocean.update(t, dt); this.ocean.mesh.visible = this.seaOn; const u = this.ocean.uniforms; (u.uCam.value as THREE.Vector3).copy(this.rig.cam.position); this.ocean.mesh.position.set(0, 0, 0); u.uShip.value = this.shipShade ? 1 : 0;
    if (this.shadowDirty > 0) { this.shadowDirty--; r.shadowMap.needsUpdate = true; this.sun.position.copy((u.uSpecDir.value as THREE.Vector3)).multiplyScalar(400).add(this.sun.target.position); }
    if (this.seaOn && this.mirrorOn && !this.globeFull?.()) { if (!this.easy || (this.turn = !this.turn)) this.mirror(); u.uReflK.value = 1; } else u.uReflK.value = 0;
    const raw = !!this.globeFull?.(); if (raw) this.overlay?.(dt); else { r.setRenderTarget(this.post.main); r.setClearColor(0, 1); r.clear(); r.render(this.scene, this.rig.cam); } this.post.uniforms.uRaw.value = raw ? 1 : 0;
    const want = this.insideEV ? this.insideEV(this.sky.elevation, this.exterior) : this.exterior; const g = want * this.exposureK; this.exposureNow = this.exposureNow ? Math.exp(Math.log(this.exposureNow) + (Math.log(g) - Math.log(this.exposureNow)) * (this.post.blend < .05 ? 1 : 1 - Math.exp(-dt * 2.6))) : g; this.post.exposure = this.exposureNow; this.post.render(t, dt, null); if (!raw) this.overlay?.(dt);
  }
  mirrorOn = true; private turn = false; private wide = new THREE.Matrix4();
  start() { const loop = (now: number) => { if (this.dead) return; this.raf = requestAnimationFrame(loop); if (this.paused || this.manual) { this.last = now; return; } const raw = (now - this.last) / 1000; this.last = now; if (raw <= 0) return; this.frame(Math.min(raw, .1)); this.measure(raw); }; this.last = performance.now(); this.raf = requestAnimationFrame(loop); }
  /** drop resolution first when frames run slow, and give it back when there is room */
  private measure(dt: number) { if (dt > .5) return; this.fps.push(dt); this.statT += dt; if (this.statT < 1.2 || this.fps.length < 12) return; const s = [...this.fps].sort((a, b) => a - b); const med = s[s.length >> 1]; this.fps = []; this.statT = 0; this.onStats?.({ fps: 1 / med, scale: this.scale, tier: this.tier, calls: this.r.info.render.calls, tris: this.r.info.render.triangles }); if (this.opt.fixed) return; const goal = this.tier === 0 ? 1 / 32 : 1 / 50; if (med > goal * 1.12 && this.scale > .5) { this.scale = Math.max(.5, this.scale * (med > goal * 1.8 ? .78 : .9)); this.apply(); this.good = 0; } else if (med > goal * 1.12 && !this.easy) { this.easy = true; this.apply(); this.slower(); } else if (med < goal * .72 && this.scale < 1) { if (++this.good > 4) { this.scale = Math.min(1, this.scale * 1.08); this.apply(); this.good = 0; } } }
  private good = 0; private easy = false;
  /** this computer is slower than we thought: start one level lower next time */
  private slower() { try { localStorage.setItem('marisande-tier', String(Math.max(0, this.tier - 1))); } catch { /* private window */ } }
  hold(fade = false, dur?: number) { if (!this.post.main) return; this.post.hold(fade || this.rig.reduced, dur); }
  dispose() { this.dead = true; cancelAnimationFrame(this.raf); this.r.dispose(); }
}
export function guessTier(r: THREE.WebGLRenderer): Tier { try { const known = localStorage.getItem('marisande-tier'); if (known !== null && /^[01]$/.test(known)) return Number(known) as Tier; } catch { /* private window */ } const g = r.getContext(); const d = g.getExtension('WEBGL_debug_renderer_info'); const n = d ? String(g.getParameter(d.UNMASKED_RENDERER_WEBGL)) : ''; const touch = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches; if (/swiftshader|llvmpipe|software/i.test(n)) return 0; if (touch) return /apple gpu|adreno.*[78]\d\d|mali-g7[1-9]|immortalis/i.test(n) && (navigator.hardwareConcurrency ?? 4) >= 6 ? 1 : 0; if (/apple m\d|rtx|radeon (pro )?(rx|5[3-9]\d\d|w|vega)|geforce/i.test(n)) return 2; return 1; }
