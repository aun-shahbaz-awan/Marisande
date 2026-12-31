import * as THREE from 'three';
import { ATMOS, FULL_VERT, SKY } from './glsl';

const E0 = 20; // strength of sunlight above the air; everything else is relative to this
const HF = THREE.HalfFloatType;
const rt = (w: number, h: number, type: THREE.TextureDataType = HF) => { const r = new THREE.WebGLRenderTarget(w, h, { type, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); r.texture.generateMipmaps = false; return r; };

export class Pass {
  scene = new THREE.Scene(); cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); mesh: THREE.Mesh; mat: THREE.ShaderMaterial;
  static geo: THREE.BufferGeometry | null = null;
  constructor(frag: string, uniforms: Record<string, THREE.IUniform>, extra: Partial<THREE.ShaderMaterialParameters> = {}) {
    if (!Pass.geo) { Pass.geo = new THREE.BufferGeometry(); Pass.geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); Pass.geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); }
    this.mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: FULL_VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra });
    this.mesh = new THREE.Mesh(Pass.geo, this.mat); this.mesh.frustumCulled = false; this.scene.add(this.mesh);
  }
  render(r: THREE.WebGLRenderer, target: THREE.WebGLRenderTarget | null) { r.setRenderTarget(target); r.render(this.scene, this.cam); }
}

/** light left after crossing the air, worked out on the CPU for the lamps and the exposure */
export function transmittance(mu: number, h: number, haze: number): [number, number, number] {
  const Rg = 6360, Rt = 6460, p = [0, Rg + h], d = [Math.sqrt(Math.max(0, 1 - mu * mu)), mu]; const b = p[1] * d[1]; const c = p[1] * p[1] - Rg * Rg; const disc = b * b - c; 
  let soft = 1; if (b < 0 && disc > 0) { soft = 0; }
  const t = -b + Math.sqrt(Math.max(0, b * b - (p[1] * p[1] - Rt * Rt))); const o = [0, 0, 0]; const N = 40;
  for (let i = 0; i < N; i++) { const s = ((i + .5) / N) ** 2 * t, ds = (((i + 1) / N) ** 2 - (i / N) ** 2) * t; const x = p[0] + d[0] * s, y = p[1] + d[1] * s; const a = Math.max(0, Math.hypot(x, y) - Rg); const r = Math.exp(-a / 8), m = Math.exp(-a / 1.2) * haze, z = Math.max(0, 1 - Math.abs(a - 25) / 15);
    o[0] += (5.802e-3 * r + 4.44e-3 * m + .65e-3 * z) * ds; o[1] += (13.558e-3 * r + 4.44e-3 * m + 1.881e-3 * z) * ds; o[2] += (33.1e-3 * r + 4.44e-3 * m + .085e-3 * z) * ds; }
  // the sun is a disc: let it fade as it touches the horizon
  const hz = -Math.sqrt(Math.max(0, 1 - (Rg / p[1]) ** 2)); const f = THREE.MathUtils.smoothstep(mu, hz - .010, hz + .006); if (!soft && f <= 0) return [0, 0, 0];
  return [Math.exp(-o[0]) * f, Math.exp(-o[1]) * f, Math.exp(-o[2]) * f];
}

export interface Air { haze: number; clouds: string; cloudAmt: number }
export class Sky {
  trans = rt(256, 64); multi = rt(32, 32); view = rt(192, 160); amb = rt(1, 1);
  sun = new THREE.Vector3(0, 1, 0); moon = new THREE.Vector3(-.55, .5, .5).normalize(); elevation = 0; haze = 1;
  sunColor = new THREE.Color(); cloudSun = new THREE.Color(); night = 0;
  uniforms: Record<string, THREE.IUniform>; private pT: Pass; private pM: Pass; private pV: Pass; private pA: Pass; private hazeDone = -1; dome: THREE.Mesh; private textures = new Map<string, Promise<THREE.Texture[]>>(); air: Air | null = null; onChange: (() => void) | null = null;
  constructor(private r: THREE.WebGLRenderer, private base: string) {
    const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true;
    const uHaze = { value: 1 }, uSun = { value: this.sun };
    this.uniforms = { uHaze, uSkyView: { value: this.view.texture }, uCloudA: { value: blank }, uCloudB: { value: blank }, uSun, uSunC: { value: this.sunColor }, uCloudSun: { value: this.cloudSun }, uSkyAmb: { value: new THREE.Color() }, uMoon: { value: this.moon }, uCloudW0: { value: new THREE.Vector4() }, uCloudW1: { value: new THREE.Vector2() }, uCloudAmt: { value: 0 }, uCloudRot: { value: 0 }, uNight: { value: 0 }, uSunDisc: { value: 1 }, uMoonK: { value: 0 }, uTimeSky: { value: 0 }, uAmbTex: { value: this.amb.texture } };
    this.pT = new Pass(`precision highp float; in vec2 vUv; out vec4 o; ${ATMOS} void main(){ float c = 2. * vUv.x - 1.; float h = mix(Rg + .001, Rt - .001, vUv.y); vec3 p = vec3(0., h, 0.), d = vec3(sqrt(max(0., 1. - c * c)), c, 0.); if (hit(p, d, Rg) > 0.) { o = vec4(0., 0., 0., 1.); return; } float D = hit(p, d, Rt); vec3 s = vec3(0.), a, b, e; for (int i = 0; i < 40; i++){ float t0 = float(i) / 40., t1 = float(i + 1) / 40.; t0 *= t0; t1 *= t1; medium(p + d * D * (t0 + t1) * .5, a, b, e); s += e * (t1 - t0) * D; } o = vec4(exp(-s), 1.); }`, { uHaze });
    this.pM = new Pass(`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uT; ${ATMOS} void main(){ float c = 2. * vUv.x - 1.; float h = mix(Rg + .001, Rt - .001, vUv.y); vec3 p = vec3(0., h, 0.), s = vec3(sqrt(max(0., 1. - c * c)), c, 0.), lum = vec3(0.), fm = vec3(0.);
      for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++){ float th = 3.14159265 * (float(i) + .5) / 8., ph = acos(1. - 2. * (float(j) + .5) / 8.); vec3 d = vec3(sin(ph) * cos(th), cos(ph), sin(ph) * sin(th)); float a = hit(p, d, Rt), g = hit(p, d, Rg); float D = g > 0. ? g : a; vec3 T = vec3(1.), L = vec3(0.), F = vec3(0.), r, m, e; float dt = D / 20.;
        for (int k = 0; k < 20; k++){ vec3 q = p + d * (float(k) + .3) * dt; medium(q, r, m, e); vec3 st = exp(-e * dt), sc = r + m; F += T * (sc - sc * st) / e; vec3 sun = lutAt(uT, q, s); vec3 I = sc * .0795775 * sun; L += T * (I - I * st) / e; T *= st; }
        if (g > 0.){ vec3 q = p + g * d; if (dot(p, d) < 0.){ q = normalize(q) * Rg; L += T * .06 * lutAt(uT, q, s) / 3.14159265 * max(0., dot(normalize(q), s)); } } lum += L / 64.; fm += F / 64.; }
      o = vec4(lum / (1. - fm), 1.); }`, { uHaze, uT: { value: this.trans.texture } });
    this.pV = new Pass(`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uT, uM; uniform vec3 uSun; ${ATMOS} void main(){ vec3 p = vec3(0., Rg + .1, 0.); float az = vUv.x * 3.14159265; float v = vUv.y, c = 2. * v - 1.; float el = sign(c) * c * c * 1.5708 - .0056; vec3 d = vec3(cos(el) * cos(az), sin(el), cos(el) * sin(az)); vec3 s = vec3(length(uSun.xz), uSun.y, 0.);
      float a = hit(p, d, Rt), g = hit(p, d, Rg), D = g > 0. ? g : a; float cs = dot(d, s), pr = phR(cs), pm = phM(cs); vec3 L = vec3(0.), T = vec3(1.), r, m, e; float t = 0.;
      float pw = mix(2., 1.15, smoothstep(.06, -.05, uSun.y)); for (int i = 0; i < 40; i++){ float n = float(i + 1) / 40.; n = pow(n, pw) * D; float dt = n - t; vec3 q = p + d * (t + dt * .4); t = n; medium(q, r, m, e); vec3 st = exp(-e * dt), sun = lutAt(uT, q, s), ms = lutAt(uM, q, s); vec3 I = r * (pr * sun + ms) + m * (pm * sun + ms); L += T * (I - I * st) / e; T *= st; } float low = smoothstep(.16, .0, abs(uSun.y)) * smoothstep(.55, -.6, dot(normalize(d.xz + 1e-5), vec2(1., 0.))); L = mix(L, vec3(dot(L, vec3(.30, .52, .18))) * vec3(1.05, .93, 1.06), .50 * low); o = vec4(L * ${E0.toFixed(1)}, 1.); }`, { uHaze, uT: { value: this.trans.texture }, uM: { value: this.multi.texture }, uSun });
    this.pA = new Pass(`precision highp float; in vec2 vUv; out vec4 o; ${SKY} void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = 0; i < 12; i++) for (int j = 0; j < 4; j++){ float a = (float(i) + .5) / 12. * 6.2831853, y = (float(j) + .5) / 4.; float r = sqrt(1. - y * y); vec3 d = vec3(cos(a) * r, y, sin(a) * r); vec3 c = skyClear(d); vec4 k = cloudAt(d, c, 0.); s += mix(c, k.rgb, k.a * .8) ; w += 1.; } o = vec4(s / w, 1.); }`, this.uniforms);
    this.dome = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { ...this.uniforms, uInv: { value: new THREE.Matrix4() }, uBelow: { value: 0 } }, depthWrite: false, depthTest: true, side: THREE.DoubleSide,
      vertexShader: `out vec3 vD; uniform mat4 uInv; void main(){ vec2 q = position.xy; gl_Position = vec4(q, 1., 1.); vec4 v = inverse(projectionMatrix) * vec4(q, 1., 1.); vD = mat3(uInv) * v.xyz; }`, fragmentShader: `precision highp float; in vec3 vD; out vec4 o; ${SKY} void main(){ vec3 d = normalize(vD); o = vec4(skyFull(vec3(d.x, max(d.y, .0008), d.z), 0.), 1.); }` }));
    this.dome.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.dome.frustumCulled = false; this.dome.renderOrder = 1000;
    this.dome.onBeforeRender = (_r, _s, cam) => { (this.dome.material as THREE.ShaderMaterial).uniforms.uInv.value.copy(cam.matrixWorld); };
  }
  /** the file holds eight grey pictures; a small pass packs them into two textures with mip levels */
  loadClouds(name: string) {
    let p = this.textures.get(name); if (p) return p;
    p = new Promise<THREE.Texture[]>(res => new THREE.TextureLoader().load(`${this.base}/t/cloud-${name}.webp`, t => {
      t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; const w = t.image.width, h = t.image.height / 8; const keep = this.r.getRenderTarget();
      const out = [0, 1].map(k => { const q = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping }); const P = new Pass(`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform float k; float g(float i){ return texture(t, vec2(vUv.x, 1. - (i + 1.) / 8. + clamp(vUv.y, .002, .998) / 8.)).r; } void main(){ o = vec4(g(k), g(k + 1.), g(k + 2.), g(k + 3.)); }`, { t: { value: t }, k: { value: k * 4 } }); P.render(this.r, q); P.mat.dispose(); return q.texture; });
      this.r.setRenderTarget(keep); t.dispose(); res(out);
    }, undefined, () => res([this.uniforms.uCloudA.value, this.uniforms.uCloudA.value])));
    this.textures.set(name, p); return p;
  }
  async setAir(a: Air) { this.air = a; const t = await this.loadClouds(a.clouds); if (this.air !== a) return; const u = this.uniforms; u.uCloudA.value = t[0]; u.uCloudB.value = t[1]; u.uCloudAmt.value = a.cloudAmt; this.haze = a.haze; u.uHaze.value = a.haze; this.update(true); this.onChange?.(); }
  /** call after changing `sun` */
  update(force = false) {
    const r = this.r, keep = r.getRenderTarget(), u = this.uniforms; this.elevation = Math.asin(THREE.MathUtils.clamp(this.sun.y, -1, 1)) * 180 / Math.PI;
    if (force || this.hazeDone !== this.haze) { this.pT.render(r, this.trans); this.pM.render(r, this.multi); this.hazeDone = this.haze; }
    this.pV.render(r, this.view);
    const e = this.elevation; const c = transmittance(this.sun.y, .02, this.haze); const soft = (q: number[], k: number): [number, number, number] => { const l = q[0] * .35 + q[1] * .5 + q[2] * .15; const t = k * THREE.MathUtils.smoothstep(-e, -14, 2); return [q[0] + (l * 1.18 - q[0]) * t, q[1] + (l * .84 - q[1]) * t, q[2] + (l * .52 - q[2]) * t]; }; const c1 = soft(c, .5); this.sunColor.setRGB(c1[0] * E0, c1[1] * E0, c1[2] * E0);
    const k = transmittance(this.sun.y, 3.2, this.haze * .7); const k1 = soft(k, .42); this.cloudSun.setRGB(k1[0] * E0, k1[1] * E0, k1[2] * E0);
    this.night = THREE.MathUtils.smoothstep(-e, 3, 11); u.uNight.value = THREE.MathUtils.smoothstep(-e, 1, 7) * (1 + 1.5 * Math.exp(-(((-e) - 6.5) ** 2) / 9)); u.uMoonK.value = THREE.MathUtils.smoothstep(-e, 3, 11);
    // weights of the six stored light directions
    const a = -u.uCloudRot.value * Math.PI * 2 * 0; const s = this.sun, mo = this.moon; const use = e > -6 ? s : mo; const x = use.x * Math.cos(a), z = use.z, y = Math.max(use.y, -.12); const w = (v: number) => Math.max(0, v) ** 1.4;
    const W = [w(x), w(-x), w(z), w(-z), w(y), w(-y)]; const sum = W.reduce((p, q) => p + q, 0) || 1; u.uCloudW0.value.set(W[0] / sum, W[1] / sum, W[2] / sum, W[3] / sum); u.uCloudW1.value.set(W[4] / sum, W[5] / sum);
    if (e <= -6) { const m = u.uMoonK.value * .055; this.cloudSun.setRGB(m * .62, m * .76, m); }
    // first estimate of the ambient colour for the clouds themselves
    const d = THREE.MathUtils.clamp(e, -18, 60); const day = THREE.MathUtils.smoothstep(d, -8, 14); const amb = u.uSkyAmb.value as THREE.Color; amb.setRGB(.004 + day * day * .62 + .10 * THREE.MathUtils.smoothstep(d, -7, 3), .006 + day * day * .86 + .085 * THREE.MathUtils.smoothstep(d, -8, 2), .012 + day * day * 1.25 + .12 * THREE.MathUtils.smoothstep(d, -11, 1)).multiplyScalar(.9);
    this.pA.render(r, this.amb); r.setRenderTarget(keep);
  }
}
