/** Shared shader code: the atmosphere, the sky lookup and small helpers. */
export const FULL_VERT = /* glsl */`out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;

export const ATMOS = /* glsl */`
const float Rg = 6360.; const float Rt = 6460.;
uniform float uHaze;
void medium(vec3 p, out vec3 ray, out vec3 mie, out vec3 ext){
  float h = max(length(p) - Rg, 0.);
  float dr = exp(-h / 8.), dm = exp(-h / 1.2) * uHaze;
  ray = vec3(5.802, 13.558, 33.1) * 1e-3 * dr; mie = vec3(3.996e-3) * dm;
  vec3 oz = vec3(.65, 1.881, .085) * 1e-3 * max(0., 1. - abs(h - 25.) / 15.);
  ext = ray + mie + vec3(4.4e-4) * dm + oz;
}
float hit(vec3 ro, vec3 rd, float r){
  float b = dot(ro, rd), c = dot(ro, ro) - r * r; if (c > 0. && b > 0.) return -1.;
  float d = b * b - c; if (d < 0.) return -1.; return d > b * b ? -b + sqrt(d) : -b - sqrt(d);
}
float phR(float c){ return .0596831 * (1. + c * c); }
float phM(float c){ const float g = .8; float k = 3. / (8. * 3.14159265) * (1. - g * g) / (2. + g * g); return k * (1. + c * c) / pow(max(1. + g * g - 2. * g * c, 1e-4), 1.5); }
vec3 lutAt(sampler2D t, vec3 p, vec3 s){ float h = length(p); vec3 up = p / h; return texture(t, vec2(.5 + .5 * dot(s, up), clamp((h - Rg) / (Rt - Rg), 0., 1.))).rgb; }
`;

/** Needs: uSkyView, uSun, uCloudA..C, uCloud*, see Sky.uniforms */
export const SKY = /* glsl */`
uniform sampler2D uSkyView, uCloudA, uCloudB;
uniform vec3 uSun, uSunC, uCloudSun, uSkyAmb, uMoon; uniform vec4 uCloudW0; uniform vec2 uCloudW1;
uniform float uCloudAmt, uCloudRot, uNight, uSunDisc, uMoonK, uTimeSky;
vec3 skyClear(vec3 d){
  float el = asin(clamp(d.y, -1., 1.)); const float hor = 0.0056;
  float a = el + hor; float v = .5 + .5 * sign(a) * sqrt(abs(a) / 1.5708);
  vec2 s = normalize(uSun.xz + vec2(1e-5, 0.)), q = normalize(d.xz + vec2(1e-6, 0.)); float az = acos(clamp(dot(s, q), -1., 1.)) / 3.14159265;
  vec3 c = texture(uSkyView, vec2(az, clamp(v, .004, .996))).rgb;
  float up = clamp(d.y, 0., 1.);
  return c + uNight * mix(vec3(.0050, .0068, .0108), vec3(.0016, .0025, .0054), pow(up, .45));
}
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 stars(vec3 d){
  if (uNight < .02 || d.y < .02) return vec3(0.);
  vec3 col = vec3(0.), a = abs(d); vec2 p; float face; if (a.x > a.y && a.x > a.z){ p = d.yz / d.x; face = d.x > 0. ? 3. : 11.; } else if (a.y > a.z){ p = d.xz / d.y; face = 23.; } else { p = d.xy / d.z; face = d.z > 0. ? 37. : 53.; }
  for (int k = 0; k < 2; k++){
    float n = k == 0 ? 34. : 71.; vec2 g = p * n + face * 7.13; vec2 id = floor(g), f = fract(g) - .5;
    float h = h21(id + float(k) * 17.); if (h > .80){ vec2 o = vec2(h21(id + 3.1), h21(id + 7.7)) * .7 - .35; float b = pow((h - .80) / .20, 6.); float r = length(f - o) / n; col += mix(vec3(.75, .85, 1.), vec3(1., .86, .7), h21(id + 9.)) * smoothstep(.0017 + b * .0008, .0004, r) * (.10 + b * 1.9); }
  }
  return col * uNight * .05 * smoothstep(.02, .3, d.y);
}
vec4 cloudAt(vec3 d, vec3 base, float lod){
  float el = asin(clamp(d.y, 0., 1.)); float v = pow(el / 1.5708, .625); float u = atan(d.z, d.x) / 6.2831853 + uCloudRot;
  vec2 q = vec2(u, clamp(v, .002, .998));
  // the seam in atan would pick the smallest mip: take gradients from a second copy of u
  vec2 dx = dFdx(q), dy = dFdy(q); float u2 = fract(atan(d.z, d.x) / 6.2831853); float ddx = dFdx(u2), ddy = dFdy(u2);
  if (abs(ddx) < abs(dx.x)) dx.x = ddx; if (abs(ddy) < abs(dy.x)) dy.x = ddy; float k = exp2(lod); dx *= k; dy *= k;
  vec4 B = textureGrad(uCloudB, q, dx, dy); float a = B.b * uCloudAmt; if (a < .003) return vec4(0.);
  vec4 A = textureGrad(uCloudA, q, dx, dy);
  float L = dot(A, uCloudW0) + dot(B.rg, uCloudW1);
  float c = dot(d, uSun); float ph = .55 + 1.9 * pow(max(c, 0.), 9.) * (1. - a * .55) + .5 * pow(max(c, 0.), 2.);
  vec3 up = skyClear(normalize(vec3(d.x * .35, .72, d.z * .35))) * .75 + skyClear(normalize(vec3(-d.x, .10, -d.z))) * .28; vec3 col = uCloudSun * L * ph * .30 + mix(vec3(dot(up, vec3(.3, .5, .2))), up, .72) * (.35 * B.r + .55 * B.g + .30) * 1.05;
  // far clouds sink into the haze
  col = mix(base, col, exp(-B.a * 1.55)); return vec4(col, a);
}
vec3 skyFull(vec3 d, float lod){
  vec3 c = skyClear(d); vec3 st = stars(d);
  if (d.y > 0.){
    vec4 cl = cloudAt(d, c, lod); vec3 disc = vec3(0.);
    float m = dot(d, uSun); disc = uSunC * uSunDisc * (smoothstep(.99998, .999993, m) * 55. + .9 * pow(max(m, 0.), 2600.) );
    float mm = dot(d, uMoon); vec3 mo = vec3(.85, .92, 1.) * uMoonK * (smoothstep(.99990, .99993, mm) * 1.4 + .035 * pow(max(mm, 0.), 900.) + .008 * pow(max(mm, 0.), 60.));
    c = mix(c + st + disc + mo, cl.rgb, cl.a);
  }
  return c;
}
/** haze between the eye and something at distance r (metres) */
vec3 hazeTo(vec3 col, vec3 dir, float r, float k){
  float f = 1. - exp(-r * k); vec3 h = skyClear(normalize(vec3(dir.x, .012 + abs(dir.y) * .3, dir.z))); return mix(col, h, f);
}
`;
