import * as THREE from 'three';
import { Pass, type Sky } from './sky';
import { SKY } from './glsl';

/** A real ocean spectrum, turned into waves on the GPU every frame (inverse FFT, three sizes of sea).
 *  The three tile sizes share no common multiple, so no pattern repeats in view. */
const LEN = [311, 53, 11.3];
const G = 9.81;
const mrt = (n: number, count: number, type: THREE.TextureDataType, filter: THREE.MagnificationTextureFilter, mip: boolean) => {
  const r = new THREE.WebGLRenderTarget(n, n, { count, type, format: THREE.RGBAFormat, depthBuffer: false, minFilter: mip ? THREE.LinearMipmapLinearFilter : filter, magFilter: filter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: mip });
  r.textures.forEach(t => { t.colorSpace = THREE.NoColorSpace; }); return r;
};
export interface Sea { wind: number; swell: number; chop: number; deep: [number, number, number]; glow: [number, number, number]; foam: number }
interface Cascade { h0: THREE.DataTexture; a: THREE.WebGLRenderTarget; b: THREE.WebGLRenderTarget; out: [THREE.WebGLRenderTarget, THREE.WebGLRenderTarget]; flip: number; varS: number }

export class Ocean {
  mesh: THREE.Mesh; mat: THREE.ShaderMaterial; cas: Cascade[] = []; N: number; uniforms: Record<string, THREE.IUniform>; private spec: Pass; private fft: Pass; private asm: Pass; private type: THREE.TextureDataType; sea: Sea = { wind: 8, swell: .8, chop: 1, deep: [.004, .032, .052], glow: [.02, .13, .13], foam: 1 }; speed = 9.2; dist = 0; private first = true; steps = 1;
  constructor(private r: THREE.WebGLRenderer, sky: Sky, base: string, readonly tier: 0 | 1 | 2) {
    this.N = tier === 2 ? 256 : 128; const n = this.N; const float = r.extensions.has('EXT_color_buffer_float'); this.type = float ? THREE.FloatType : THREE.HalfFloatType;
    const count = tier === 0 ? 2 : 3; 
    for (let i = 0; i < count; i++) { const h0 = new THREE.DataTexture(new Float32Array(n * n * 4), n, n, THREE.RGBAFormat, THREE.FloatType); h0.magFilter = h0.minFilter = THREE.NearestFilter; this.cas.push({ h0, a: mrt(n, 2, this.type, THREE.NearestFilter, false), b: mrt(n, 2, this.type, THREE.NearestFilter, false), out: [mrt(n, 2, THREE.HalfFloatType, THREE.LinearFilter, true), mrt(n, 2, THREE.HalfFloatType, THREE.LinearFilter, true)], flip: 0, varS: 0 }); this.cas[i].out.forEach(o => o.textures.forEach(t => { t.anisotropy = tier === 2 ? 4 : 2; })); }
    const raw = { vertexShader: `void main(){ gl_Position = vec4(position.xy, 0., 1.); }` };
    this.spec = new Pass(`precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2D h0; uniform float L, t, N;
      vec2 mul(vec2 a, vec2 b){ return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }
      void main(){ vec2 p = floor(gl_FragCoord.xy); vec2 n = p - step(N * .5, p) * N; vec2 k = n * 6.2831853 / L; float kl = length(k); vec4 h = texelFetch(h0, ivec2(p), 0); float ik = kl > 1e-5 ? 1. / kl : 0.; float w = sqrt(${G} * kl) * t; vec2 e = vec2(cos(w), sin(w)); vec2 H = mul(h.xy, e) + mul(h.zw, vec2(e.x, -e.y)); vec2 I = vec2(-H.y, H.x);
        vec2 Dx = I * k.x * ik, Dy = H, Dz = I * k.y * ik, Dxx = -H * k.x * k.x * ik, Dyx = I * k.x, Dzx = -H * k.x * k.y * ik, Dyz = I * k.y, Dzz = -H * k.y * k.y * ik;
        o0 = vec4(Dx.x - Dz.y, Dx.y + Dz.x, Dy.x - Dzx.y, Dy.y + Dzx.x); o1 = vec4(Dyx.x - Dyz.y, Dyx.y + Dyz.x, Dxx.x - Dzz.y, Dxx.y + Dzz.x); }`, { h0: { value: null }, L: { value: 1 }, t: { value: 0 }, N: { value: n } }, raw);
    this.fft = new Pass(`precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2D a, b; uniform float N, S; uniform bool hor;
      vec4 mulw(vec2 w, vec4 z){ return vec4(w.x * z.x - w.y * z.y, w.x * z.y + w.y * z.x, w.x * z.z - w.y * z.w, w.x * z.w + w.y * z.z); }
      void main(){ vec2 p = floor(gl_FragCoord.xy); float i = hor ? p.x : p.y; float ev = floor(i / S) * (S * .5) + mod(i, S * .5); ivec2 q0 = hor ? ivec2(ev, p.y) : ivec2(p.x, ev), q1 = hor ? ivec2(ev + N * .5, p.y) : ivec2(p.x, ev + N * .5); float an = 6.2831853 * (i / S); vec2 w = vec2(cos(an), sin(an)); o0 = texelFetch(a, q0, 0) + mulw(w, texelFetch(a, q1, 0)); o1 = texelFetch(b, q0, 0) + mulw(w, texelFetch(b, q1, 0)); }`, { a: { value: null }, b: { value: null }, N: { value: n }, S: { value: 2 }, hor: { value: true } }, raw);
    this.asm = new Pass(`precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2D a, b, prev; uniform float lam, dt, reset;
      void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec4 A = texelFetch(a, p, 0), B = texelFetch(b, p, 0); float J = (1. + lam * B.z) * (1. + lam * B.w) - lam * lam * A.w * A.w; float f = texelFetch(prev, p, 0).a; f = mix(f + dt * .42 / max(J, .5), 1., reset); f = min(J, min(f, 2.)); o0 = vec4(lam * A.x, A.z, lam * A.y, f); o1 = vec4(B.x, B.y, lam * B.z, lam * B.w); }`, { a: { value: null }, b: { value: null }, prev: { value: null }, lam: { value: 1 }, dt: { value: 0 }, reset: { value: 1 } }, raw);
    const TL = new THREE.TextureLoader(); const tex = (f: string, w: THREE.Wrapping, aniso = 4) => { const t = TL.load(`${base}/t/${f}`); t.wrapS = t.wrapT = w; t.colorSpace = THREE.NoColorSpace; t.anisotropy = aniso; return t; };
    const C = count; this.uniforms = { ...sky.uniforms,
      uD: { value: this.cas.map(c => c.out[0].textures[0]) }, uV: { value: this.cas.map(c => c.out[0].textures[1]) }, uOff: { value: this.cas.map(() => 0) }, uVar: { value: this.cas.map(() => 0) }, uCam: { value: new THREE.Vector3() }, uDeep: { value: new THREE.Color() }, uGlow: { value: new THREE.Color() }, uSunL: { value: new THREE.Color() }, uSpecDir: { value: new THREE.Vector3(0, 1, 0) }, uFoamT: { value: tex('foam.webp', THREE.RepeatWrapping) }, uWakeH: { value: tex('wake-h.webp', THREE.ClampToEdgeWrapping) }, uWakeF: { value: tex('wake-f.webp', THREE.ClampToEdgeWrapping) }, uWakeB: { value: tex('wake-b.png', THREE.ClampToEdgeWrapping) },
      uRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uReflK: { value: 0 }, uWake: { value: 1 }, uDist: { value: 0 }, uFoamK: { value: 1 }, uTime: { value: 0 }, uHazeK: { value: 1 / 26000 }, uShip: { value: 1 }, uLampC: { value: new THREE.Color(0, 0, 0) }, uShore: { value: 0 } };
    const WAKE = `vec2 wuv(vec2 p){ return vec2((p.x + 700.) / 830., abs(p.y) / 150.); } bool inWake(vec2 q){ return uWake > .01 && q.x > 0. && q.x < 1. && q.y < 1.; }`;
    this.mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.uniforms, side: THREE.DoubleSide,
      vertexShader: `precision highp float; uniform sampler2D uD[${C}], uWakeH, uWakeB; uniform float uOff[${C}]; uniform vec3 uCam; uniform float uWake; out vec3 vP; out vec2 vQ; out float vH; ${WAKE}
        void main(){ vec2 q = position.xz + uCam.xz; float r = length(position.xz); float sp = position.y; vec3 d = vec3(0.); float fade = 1.;
          ${LEN.slice(0, C).map((L, i) => `{ float lod = log2(max(sp * ${(n / L).toFixed(4)}, 1.)); d += textureLod(uD[${i}], (q + vec2(uOff[${i}], 0.)) / ${L.toFixed(1)}, lod).xyz; }`).join('\n')}
          vec2 w = wuv(q); if (inWake(w)){ float b = textureLod(uWakeB, w, 0.).r; float calm = b > .85 ? 1. : b * .7; d *= 1. - calm * uWake; if (b < .85) d.y += (textureLod(uWakeH, w, 0.).r - .5) * 5. * uWake; }
          vec3 p = vec3(q.x + d.x, d.y - r * r / 12.72e6, q.y + d.z); vP = p; vQ = q; vH = d.y; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vP; in vec2 vQ; in float vH; out vec4 o; ${SKY} ${WAKE.replace('vec2 wuv', 'uniform float uWake; vec2 wuv')}
        uniform sampler2D uD[${C}], uV[${C}], uFoamT, uWakeH, uWakeF, uWakeB, uRefl, uAmbTex; uniform float uOff[${C}], uVar[${C}]; uniform vec3 uCam, uDeep, uGlow, uSunL, uSpecDir, uLampC; uniform mat4 uReflM; uniform float uReflK, uDist, uFoamK, uTime, uHazeK, uShip;
        float boxShade(vec3 p, vec3 l){ // the ship's own shadow on the sea
          vec3 a = vec3(-99., -4., -14.5), b = vec3(74., 25., 14.5); vec3 q = 1. / (l + vec3(1e-4)); vec3 t0 = (a - p) * q, t1 = (b - p) * q; vec3 mn = min(t0, t1), mx = max(t0, t1); float n = max(max(mn.x, mn.y), mn.z), f = min(min(mx.x, mx.y), mx.z); return 1. - smoothstep(-2., 7., f - max(n, 0.)) * step(0., f); }
        void main(){ vec3 V = uCam - vP; float dist = length(V); V /= dist; vec2 q = vQ; vec2 w = wuv(q); bool iw = inWake(w); float wb = iw ? texture(uWakeB, w).r : 0.; if (iw && uShip > .5 && wb > .93) discard; float calm = iw ? min(wb, .72) * uWake : 0.;
          vec2 s = vec2(0.); float lost = 2e-5; float turb = 0.; vec2 fw = vec2(length(dFdx(q)), length(dFdy(q))); float foot = sqrt(fw.x * fw.y);
          ${LEN.slice(0, C).map((L, i) => `{ vec2 u = (q + vec2(uOff[${i}], 0.)) / ${L.toFixed(1)}; vec4 v = texture(uV[${i}], u); float k = ${i === 0 ? '1.' : '1. - calm'}; s += v.xy / (1. + abs(v.zw)) * k; float l = clamp(log2(max(foot * ${(n / L).toFixed(4)}, 1.)) / ${Math.log2(n).toFixed(1)} * ${(1.55).toFixed(2)}, 0., 1.); lost += uVar[${i}] * l * k * k; turb += ${i === 2 ? '.35' : '1.'} * (1. - texture(uD[${i}], u).a); }`).join('\n')}
          if (iw){ vec2 e = vec2(1. / 2048., 1. / 512.); float hx = texture(uWakeH, w + vec2(e.x, 0.)).r - texture(uWakeH, w - vec2(e.x, 0.)).r, hz = texture(uWakeH, w + vec2(0., e.y)).r - texture(uWakeH, w - vec2(0., e.y)).r; s += vec2(hx / .81, hz / .586 * sign(q.y)) * 5. * uWake; }
          vec3 N = normalize(vec3(-s.x, 1., -s.y)); float nv = dot(N, V); if (nv < .02){ N = normalize(N + V * (.02 - nv)); nv = .02; }
          float a = sqrt(2. * lost); float F = .02 + .98 * pow(1. - nv, 5. * exp(-2.69 * a)) / (1. + 22.7 * pow(a, 1.5));
          vec3 R = reflect(-V, N); R.y = abs(R.y) + .012 + a * .10; R = normalize(R); vec3 sky; { vec3 c = skyClear(R); vec4 k = cloudAt(R, c, 1.5 + a * 6.); sky = mix(c, k.rgb, k.a * .92); }
          vec3 amb = texelFetch(uAmbTex, ivec2(0), 0).rgb; float sh = uShip > .5 ? boxShade(vP, uSpecDir) : 1.;
          // the ship mirrored in the sea
          if (uReflK > .01){ vec4 c = uReflM * vec4(vP.x, 0., vP.z, 1.); vec2 uv = c.xy / c.w; vec2 dv = vec2(dot(N.xz, normalize(vec2(V.z, -V.x) + 1e-5)), dot(N.xz, normalize(V.xz + 1e-5))); float am = 9. / (9. + dist * .10); uv += vec2(-dv.x * .10, dv.y * .34) * clamp(am, .12, 1.); float lod = clamp(a * 13., 0., 4.); vec4 m = vec4(0.); for (int i = 0; i < 4; i++){ vec2 u2 = uv + vec2(0., (float(i) - 1.5) * a * .05); m += textureLod(uRefl, u2, lod); } m *= .25; vec2 ed = smoothstep(vec2(0.), vec2(.04), uv) * smoothstep(vec2(0.), vec2(.04), 1. - uv); sky = mix(sky, m.rgb / max(m.a, .02), clamp(m.a, 0., 1.) * uReflK * ed.x * ed.y); }
          // light thrown back from under the surface
          float sunUp = max(uSpecDir.y, 0.); vec3 body = uDeep * (amb * 2.6 + uSunL * sunUp * .32 * sh); float cr = clamp(vH * .42 + .30, 0., 1.6); float thru = pow(max(dot(vec3(uSpecDir.x, 0., uSpecDir.z), -vec3(V.x, 0., V.z)), 0.), 3.); body += uGlow * (uSunL * sh * (.055 * cr * thru * pow(max(.5 - .5 * dot(uSpecDir, N), 0.), 2.) * 5. + .010 * cr * sunUp) + amb * .07 * cr);
          vec3 col = body * (1. - F) + sky * F;
          // glitter
          vec3 Hh = normalize(uSpecDir + V); float a2 = max(a * a, 1.4e-3); float hy = Hh.y * 0. + dot(Hh, N); float D = exp((hy * hy - 1.) / (a2 * hy * hy)) / (3.14159 * a2 * hy * hy * hy * hy); float Fh = .02 + .98 * pow(1. - max(dot(V, Hh), 0.), 5.); vec3 sp = uSunL * sh * Fh * D / (4. * max(nv, .12)) * step(0., uSpecDir.y + .02); col += min(sp, vec3(60.));
          // foam: broken crests, then the wake
          float fo = 0.; vec2 fuv = q + vec2(uDist, 0.); float near = exp(-foot * 1.6);
          { float cov = clamp((turb - .62) * 1.35, 0., 1.) * uFoamK * (1. - calm); if (cov > .003){ float t1 = texture(uFoamT, fuv / 17.3).r; float t2 = texture(uFoamT, fuv.yx / 6.1 + .3).r; float t = mix(.5, t1 * .6 + t2 * .5, near * .9 + .1); fo = smoothstep(1. - cov, 1. - cov * .35 + .12, t) * .8; } }
          float wf = 0.; vec3 churn = vec3(1.); if (iw){ float d = texture(uWakeF, w).r * uWake; d = d - .22 * d * d; if (d > .004){ vec2 g = vec2(q.x + uDist, q.y); float n1 = texture(uFoamT, g / vec2(31., 15.) + vec2(0., uTime * .004)).r, n2 = texture(uFoamT, g / vec2(11.3, 6.7) + vec2(.37, -uTime * .006)).r, n3 = texture(uFoamT, g.yx / 3.9).r; float t = n1 * .5 + n2 * .38 + n3 * .22 * near + .06; t = mix(.5, t, .25 + .75 * near); wf = smoothstep(.98 - d * 1.02, 1.12 - d * .62, t); churn = mix(vec3(1.), mix(vec3(.50, .72, .76), vec3(1.06), smoothstep(.30, .66, n1 * .3 + n2 * .4 + n3 * .3)), (.35 + .65 * near) * smoothstep(.2, .7, d)); col = mix(col, uGlow * (amb * 1.7 + uSunL * sunUp * .26 * sh) + sky * F * .8, clamp(d * 1.1 - wf, 0., .62)); } }
          float fm = max(fo, wf); vec3 fc = vec3(.80, .84, .85) * (amb * 1.0 + uSunL * sh * (.30 * max(dot(N, uSpecDir), 0.) + .05 * sunUp) / 1.0 * .9 + uLampC); col = mix(col, fc * churn, fm * .93);
          col = hazeTo(col, -V, dist, uHazeK * uHaze2()); o = vec4(col, 1.); }`.replace('uniform sampler2D uD[', 'uniform float uHazeM; float uHaze2(){ return uHazeM; } uniform sampler2D uD[') });
    this.uniforms.uHazeM = { value: 1 };
    this.mesh = new THREE.Mesh(this.grid(tier), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.setSea(this.sea);
  }
  /** rings round the camera, fine near and coarse far; y carries the local spacing */
  private grid(t: number) { const na = [160, 260, 384][t], nr = [120, 180, 250][t]; const g = new THREE.BufferGeometry(); const p = new Float32Array((nr + 1) * na * 3); const r0 = .8, r1 = 34000; const q = Math.pow(r1 / r0, 1 / nr); let k = 0; for (let j = 0; j <= nr; j++) { const r = j === 0 ? 0 : r0 * Math.pow(q, j); const sp = Math.max(r * (q - 1), r * Math.PI * 2 / na, .02); for (let i = 0; i < na; i++) { const a = (i + (j % 2) * .5) / na * Math.PI * 2; p[k++] = Math.cos(a) * r; p[k++] = sp; p[k++] = Math.sin(a) * r; } }
    const ix = new Uint32Array(nr * na * 6); k = 0; for (let j = 0; j < nr; j++) for (let i = 0; i < na; i++) { const a = j * na + i, b = j * na + (i + 1) % na, c = a + na, d = b + na; ix[k++] = a; ix[k++] = b; ix[k++] = c; ix[k++] = b; ix[k++] = d; ix[k++] = c; } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(ix, 1)); return g; }
  setSea(s: Sea) {
    this.sea = s; const n = this.N; let sd = 12345; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return (sd + 1) / 4294967297; }; const gauss = () => Math.sqrt(-2 * Math.log(rnd())) * Math.cos(6.2831853 * rnd());
    const spectrum = (k: number, th: number, U: number, F: number, sc: number, spread: number, dir: number) => { const w = Math.sqrt(G * k), wp = 22 * Math.pow(G * G / (U * F), 1 / 3), al = .076 * Math.pow(U * U / (F * G), .22); const sg = w <= wp ? .07 : .09; const r = Math.exp(-((w - wp) ** 2) / (2 * sg * sg * wp * wp)); const S = sc * al * G * G / w ** 5 * Math.exp(-1.25 * (wp / w) ** 4) * 3.3 ** r; const c = Math.cos(th - dir); const D = (1 - spread) * (c > 0 ? 2 / Math.PI * Math.pow(c, 2) : 0) + spread / (2 * Math.PI); return S * D * Math.abs(.5 * G / w) / k; };
    const cut = [0, Math.PI * 2 / LEN[1] * 5, Math.PI * 2 / LEN[2] * 5, 1e9];
    this.cas.forEach((c, i) => { const L = LEN[i], dk = Math.PI * 2 / L, d = c.h0.image.data as Float32Array; const re = new Float32Array(n * n), im = new Float32Array(n * n); let vs = 0; const hi = i === this.cas.length - 1 ? 1e9 : cut[i + 1];
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const kx = (x < n / 2 ? x : x - n) * dk, kz = (y < n / 2 ? y : y - n) * dk; const k = Math.hypot(kx, kz); const g1 = gauss(), g2 = gauss(); if (k < 1e-4 || k < cut[i] || k >= hi) continue; const th = Math.atan2(kz, kx); const e = (spectrum(k, th, s.wind, 90000, 1, .25, 2.55) + spectrum(k, th, 9, 420000, s.swell * .5, .02, 2.05)) * Math.exp(-k * k * .0009); const A = Math.sqrt(2 * e * dk * dk) / Math.SQRT2 * .5; re[y * n + x] = g1 * A; im[y * n + x] = g2 * A; vs += k * k * e * dk * dk; }
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const j = y * n + x, m = ((n - y) % n) * n + (n - x) % n; d[j * 4] = re[j]; d[j * 4 + 1] = im[j]; d[j * 4 + 2] = re[m]; d[j * 4 + 3] = -im[m]; } c.h0.needsUpdate = true; c.varS = vs * .5; });
    const u = this.uniforms; u.uVar.value = this.cas.map(c => c.varS); (u.uDeep.value as THREE.Color).setRGB(...s.deep); (u.uGlow.value as THREE.Color).setRGB(...s.glow); u.uFoamK.value = s.foam; this.first = true;
  }
  update(t: number, dt: number) {
    const r = this.r, keep = r.getRenderTarget(), n = this.N, lg = Math.log2(n); this.dist += this.speed * dt; const u = this.uniforms; u.uTime.value = t; u.uDist.value = this.dist % 3720.6;
    this.cas.forEach((c, i) => {
      const s = this.spec.mat.uniforms; s.h0.value = c.h0; s.L.value = LEN[i]; s.t.value = t; this.spec.render(r, c.a); let src = c.a, dst = c.b; const f = this.fft.mat.uniforms;
      for (let p = 0; p < 2 * lg; p++) { f.hor.value = p < lg; f.S.value = 2 ** ((p % lg) + 1); f.a.value = src.textures[0]; f.b.value = src.textures[1]; this.fft.render(r, dst); const k = src; src = dst; dst = k; }
      const o = c.out[1 - c.flip], q = this.asm.mat.uniforms; q.a.value = src.textures[0]; q.b.value = src.textures[1]; q.prev.value = c.out[c.flip].textures[0]; q.lam.value = this.sea.chop; q.dt.value = Math.min(dt, .1); q.reset.value = this.first ? 1 : 0; this.asm.render(r, o); c.flip = 1 - c.flip; u.uD.value[i] = o.textures[0]; u.uV.value[i] = o.textures[1]; u.uOff.value[i] = this.dist % LEN[i];
    }); this.first = false; r.setRenderTarget(keep);
  }
}
