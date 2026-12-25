// The house is not lit in the browser. Cycles computed its light once for day and once for night (scripts/web_bake.py);
// this shader mixes the two, adds the grain of the materials and the reflections, and ends in the same AgX transform as the renders.
export const VERT = /* glsl */`
precision highp float; precision highp int;
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform mat3 uHouse; uniform highp sampler2D uMat; uniform vec4 uTop; uniform float uNight;
in vec3 position, normal; in vec2 uv, uv1; in vec4 _mat, _ld, _ln;
out vec3 vH, vN, vE; out vec2 vUv, vL; flat out vec4 fA, fP, fG, fK; flat out ivec4 fI;
vec3 cube(vec3 v) { return v * v * v; }
void main() {
  int id = int(_mat.x + .5), fl = int(_mat.w + .5);
  vec4 w = modelMatrix * vec4(position, 1.); vH = vec3(w.x, -w.z, w.y);
  vec3 n = mat3(modelMatrix) * normal; vN = normalize(vec3(n.x, -n.z, n.y));
  vec4 a = texelFetch(uMat, ivec2(id, 0), 0), p = texelFetch(uMat, ivec2(id, 1), 0), e = texelFetch(uMat, ivec2(id, 2), 0), k = texelFetch(uMat, ivec2(id, 3), 0), s = texelFetch(uMat, ivec2(id, 4), 0);
  float tint = 1. - k.z + 2. * k.z * _mat.y / 255.;
  fA = vec4(a.rgb * tint, a.a); fP = p; fG = vec4(e.rgb * mix(s.x, s.y, uNight), e.a); fK = vec4(k.x, k.y, _mat.z, k.w); fI = ivec4(id, fl, 0, 0);
  vUv = k.x == 6. ? uv : uv * 32.; vL = uv1; vE = mix(cube(_ld.rgb) * uTop.z, cube(_ln.rgb) * uTop.w, uNight);
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler3D; precision highp sampler2DArray;
uniform highp sampler2D uMat; uniform sampler2DArray uEnvD, uEnvN; uniform sampler3D uLut; uniform float uNight, uEv, uEnvTop, uCut, uTime; uniform vec3 uEye; uniform mat3 uWb; uniform vec3 uGain[8]; uniform float uSpot[8]; uniform vec2 uRef[8]; uniform vec3 uAt[11], uBoxA[11], uBoxB[11];
in vec3 vH, vN, vE; in vec2 vUv, vL; flat in vec4 fA, fP, fG, fK; flat in ivec4 fI; out vec4 outColor;
vec3 cube(vec3 v) { return v * v * v; }      // points and panoramas: cube root
float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
float hash(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float noise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
float fbm(vec3 p, float px) { float s = 0., a = .5, t = 0.; for (int k = 0; k < 4; k++) { float vis = 1. - smoothstep(.25, .9, px); s += a * mix(.5, noise(p), vis); t += a; a *= .5; p = p * 2.03 + 7.1; px *= 2.03; } return s / t; }
vec3 env(vec3 r, float rough, int zone) {
  int k = int(uSpot[zone] + .5); if (uBoxB[k].x > uBoxA[k].x) { vec3 p = clamp(vH, uBoxA[k] + .01, uBoxB[k] - .01), d = r + vec3(1e-5), t = max((uBoxA[k] - p) / d, (uBoxB[k] - p) / d); r = normalize(p + r * min(t.x, min(t.y, t.z)) - uAt[k]); }      // looked up where the ray meets a wall of the room
  vec3 q = vec3(.5 + atan(r.x, r.y) / 6.2831853, .5 + asin(clamp(r.z, -1., 1.)) / 3.14159265, uSpot[zone]); float lod = max(0., 8. * sqrt(rough) - 1.2); return mix(cube(textureLod(uEnvD, q, lod).rgb), cube(textureLod(uEnvN, q, lod).rgb), uNight) * uEnvTop; }
vec3 finish(vec3 c) { c = max(uWb * (c * uEv), 0.); vec3 t = clamp((log2(max(c, vec3(1e-4))) + 10.) / 16.5, 0., 1.); vec3 o = texture(uLut, t * (31. / 32.) + .5 / 32.).rgb; return o + (hash(vec3(gl_FragCoord.xy, uTime)) - .5) / 255.; }
`;

export const SOLID = COMMON + /* glsl */`
uniform sampler2D uP0, uP1, uP2, uP3, uLD, uLN; uniform vec4 uTop; uniform float uEyeOut;
vec3 lamp(sampler2D t, vec2 p) {
  vec2 q = clamp(p, .001, .999), sz = vec2(textureSize(t, 0)); float y = (4. + 2. * q.y) / 7., r = texture(t, vec2(q.x * .5, y)).r * 3., b = texture(t, vec2(.5 + q.x * .5, y)).r * 3., fine = (texture(t, vec2(q.x * .25, (6. + q.y) / 7.)).r - .5) / 40.;
  vec2 s = vec2(p.x, q.y * .5714286) * sz - .5, f = fract(s), e = 1. - f, a = e * e * e / 6., c = (4. - 6. * f * f + 3. * f * f * f) / 6., d = f * f * f / 6., g = a + c; s -= f; vec2 u = (s - .5 + c / g) / sz, v = (s + 1.5 + d / (1. - g)) / sz;
  float even = g.y * (g.x * texture(t, u).r + (1. - g.x) * texture(t, vec2(v.x, u.y)).r) + (1. - g.y) * (g.x * texture(t, vec2(u.x, v.y)).r + (1. - g.x) * texture(t, v).r), one = texture(t, vec2(p.x, q.y * .5714286)).r;      // a smooth curve through the texels where they differ by a step or two, the plain value at the edge of a shadow
  return exp2((mix(even, one, smoothstep(1.5, 4., abs(even - one) * 255.)) + fine - 1.) * 12.5) * vec3(r, max(0., 1. - .35 * r - .2 * b) / .45, b); }      // light maps: above the brightness in twelve and a half stops, below the share of red and of blue, last what the eight bits lost
float ramp(float f, float c) { return f < .52 ? mix(1. - c, 1., smoothstep(.28, .52, f)) : mix(1., 1. + c * .5, smoothstep(.52, .75, f)); }
float joint(float v, float s, float w) { float f = (.5 - abs(fract(v / s) - .5)) * s, a = fwidth(v); return (1. - smoothstep(w, w + a * 1.1, f)) * min(1., w * 3. / a); }
vec3 strata(vec3 p) { float h = clamp((p.z - fP.x) / (-.2 - fP.x), 0., 1.) + .16 * fbm(p * .55, 0.) + .006 * noise(p * 38.); h = clamp(h - .0, 0., .999);
  const float S[12] = float[12](0., .17, .27, .36, .45, .52, .555, .67, .75, .83, .92, 1.01);
  const vec3 C[11] = vec3[11](vec3(.068, .051, .039), vec3(.107, .080, .061), vec3(.084, .064, .051), vec3(.178, .136, .102), vec3(.124, .093, .067), vec3(.352, .262, .174), vec3(.147, .109, .080), vec3(.205, .156, .117), vec3(.133, .102, .076), vec3(.223, .168, .114), vec3(.171, .126, .091));
  vec3 c = C[0]; float a = fwidth(h) + .004; for (int k = 1; k < 11; k++) c = mix(c, C[k], smoothstep(S[k] - a, S[k] + a, h)); return c * mix(.8, 1.2, fbm(p * 2.4, 0.)); }
void main() {
  if (vH.z > uCut) discard;
  vec3 V = normalize(uEye - vH), N = normalize(vN); int kind = int(fK.x + .5), zone = int(fK.z + .5), fl = fI.y; bool back = !gl_FrontFacing;
  if (back && uCut < 50. && ((fl & 16) != 0 || kind == 8)) { outColor = vec4(kind == 8 ? vec3(.36, .30, .25) : vec3(.70, .36, .25), 1.); return; }      // the section slider: cut walls show the same clay colour as the model
  if (back) N = -N;
  vec3 c = fA.rgb; float rough = fA.a, metal = fG.a; vec2 dx = dFdx(vUv), dy = dFdy(vUv); float px = length(fwidth(vH)), near = 1. - smoothstep(.0006, .004, px);
  if (kind == 1) {
    if ((fl & 1) != 0) { float r = length(vUv - vec2(.0, .5)); c *= mix(.78, .86, .5 + .5 * sin(r * 420. + 5. * noise(vec3(vUv * 40., 0.)))); }
    else { vec2 q = vUv * vec2(1.3, fP.y); float f = fbm(vec3(q * 1.6, 0.) + .6 * noise(vec3(q, 3.)), length(fwidth(q)) * 1.6); f = .5 + (f - .5) * .72; c *= ramp(f, fP.x); c *= 1. + near * fP.x * (.5 * noise(vec3(vUv * vec2(11., 420.), 1.)) - .25); rough += .10 - .2 * f; }
  } else if (kind == 2) { float f = fbm(vH * fP.x, px * fP.x); c *= mix(1. - fP.y, 1. + fP.y, smoothstep(.3, .7, f)); c *= 1. + near * .05 * (noise(vH * fP.z * 6.) - .5); }
  else if (kind == 3) {
    float z = vH.z - (vH.z < -.35 ? fP.w : 0.), u = vH.x + vH.y, up = smoothstep(fP.z - .001, fP.z + .001, z); vec3 paint = texelFetch(uMat, ivec2(fI.x, 5), 0).rgb, gap = texelFetch(uMat, ivec2(fI.x, 6), 0).rgb;
    float j = max(joint(u, fP.x, .0016), joint(z, fP.y, .0016)); c *= mix(.90, 1.10, hash(vec3(floor(u / fP.x), floor(z / fP.y), 1.))); c = mix(mix(c, gap, j), paint, up); rough = mix(mix(.2, .7, j), .85, up); }
  else if (kind == 4) { float f = noise(vH * (fP.x > 0. ? 7. : 90.)); c *= 1. + (f - .5) * (.07 + fP.x * .3); c *= 1. + near * .16 * (noise(vH * vec3(520., 520., 150.)) - .5); }
  else if (kind == 5) { float a = noise(vec3(vUv * vec2(300., 9.), 0.)); c *= mix(.86, 1.12, mix(.5, a, near)); c *= .97 + .06 * noise(vec3(vUv * 3., 2.)); }
  else if (kind == 6) { int s = int(fP.x + .5); vec4 t = s == 0 ? textureGrad(uP0, vUv, dx, dy) : s == 1 ? textureGrad(uP1, vUv, dx, dy) : s == 2 ? textureGrad(uP2, vUv, dx, dy) : textureGrad(uP3, vUv, dx, dy); c = t.rgb; }
  else if (kind == 8) c = strata(vH);
  vec3 E = (fl & 2) != 0 ? (uNight <= 0. ? lamp(uLD, vL) * uTop.x : uNight >= 1. ? lamp(uLN, vL) * uTop.y : mix(lamp(uLD, vL) * uTop.x, lamp(uLN, vL) * uTop.y, uNight)) : vE;
  if ((fl & 32) != 0) E *= mix(.3, .88, smoothstep(.0015, .007, sqrt(length(cross(dFdx(vH), dFdy(vH))))));      // joints between floor boards: dark close by, melting into the floor before they are finer than a pixel
  float nv = max(dot(N, V), 0.), fr = pow(1. - nv, 5.); rough = clamp(rough, .03, 1.); vec3 f0 = mix(vec3(.04), c, metal); vec3 F = f0 + (max(vec3(1. - rough), f0) - f0) * fr; vec4 q_ = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a_ = min(q_.x * q_.x, exp2(-9.28 * nv)) * q_.x + q_.y; F = mix(vec3(.04 * (q_.z - 1.04 * a_) + q_.w + 1.04 * a_), F, metal);      // a dull surface reflects little even at a flat angle
  float room = mix(uRef[zone].x, uRef[zone].y, uNight), occ = clamp(sqrt(lum(E) / max(room, 1e-4)), 0., 1.);
  vec3 R = reflect(-V, N); if (kind == 7) { vec2 g = normalize(vUv - .5 + 1e-5); R = normalize(R + vec3(g, 0.) * .10 * sin(length(vUv) * 900.)); }
  vec3 spec = mix(env(R, rough, zone), E * .4, smoothstep(.22, .55, rough) * (1. - metal)) * F;      // and what it reflects is close by: as bright as its own light, not the far side of the room
  if (fK.w > 0.) spec += env(R, .08, zone) * (.04 + .96 * fr) * fK.w * .8;
  if (kind == 3) spec *= .6;                                                              // glaze over grout: less even than glass
  if (kind == 4) spec = E * c * fP.x * pow(1. - nv, 2.) * 1.6;
  spec *= mix(occ, max(occ, .45), metal); if (metal > .0) { vec3 L = c * E * min(1., ((fl & 2) != 0 ? 30. : 4.) * room / max(lum(E), 1e-4)); if (kind == 0 && rough > .25) L *= 1. + near * .22 * (noise(vH * vec3(18., 18., 900.) + vH.xyx * vec3(900., 0., 0.)) - .5); spec = mix(spec, L, metal * clamp((fl & 2) != 0 ? rough * 1.5 - .1 : rough * 2.3 - .1, 0., .85)) + metal * L * (1. - rough) * 1.1 * smoothstep(.5, .98, R.z); }      // the panoramas hold no lamps: rough metal also takes the light that falls on it, smooth metal shows it from above
  if (uCut < 50. || uEyeOut > .5) E += .012;
  vec3 col = c * E * (1. - metal) + spec + fG.rgb; col *= uGain[zone];
  outColor = vec4(finish(col), 1.);
}`;

export const GLASS = COMMON + /* glsl */`
void main() {
  if (vH.z > uCut) discard;
  vec3 V = normalize(uEye - vH), N = normalize(vN); if (!gl_FrontFacing) N = -N; int kind = int(fK.x + .5), zone = int(fK.z + .5);
  float nv = max(dot(N, V), 0.), fr = .04 + .96 * pow(1. - nv, 5.); vec3 r = env(reflect(-V, N), .04, zone) * fr;
  if (kind == 10) { float a = clamp(fr * 1.1 + fK.y * .28, 0., 1.); outColor = vec4(finish((r + fA.rgb * vE * fK.y * .25) / max(a, .02) * uGain[zone]), a); }
  else { float a = mix(fK.y * .62, 1., 1. - nv); outColor = vec4(finish((fA.rgb * vE * .9 + r * 1.2) * uGain[zone]), clamp(a, 0., 1.)); }
}`;

export const CAP_V = /* glsl */`
precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }`;
export const CAP_F = /* glsl */`
precision highp float; precision highp sampler2DArray; uniform sampler2DArray uMap; uniform float uLayer, uNight; in vec2 vUv; out vec4 outColor;
void main() { vec2 s = texture(uMap, vec3(vUv, uLayer)).rg, a = clamp((s - .5) / max(fwidth(s), vec2(.02)) + .5, 0., 1.); if (max(a.x, a.y) < .5) discard; outColor = vec4(mix(vec3(.36, .30, .25), vec3(.72, .37, .26), step(.5, a.x)) * mix(1., .5, uNight), 1.); }`;
export const GROUND_V = /* glsl */`
precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec3 position; in vec2 uv; out vec2 vUv; out vec3 vW;
void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
export const GROUND_F = /* glsl */`
precision highp float; uniform sampler2D uLD, uLN; uniform vec2 uTop; uniform vec3 uPaper; uniform float uNight; in vec2 vUv; in vec3 vW; out vec4 outColor;
vec3 lamp(sampler2D t, vec2 p) {
  vec2 q = clamp(p, .001, .999), sz = vec2(textureSize(t, 0)); float y = (4. + 2. * q.y) / 7., r = texture(t, vec2(q.x * .5, y)).r * 3., b = texture(t, vec2(.5 + q.x * .5, y)).r * 3., fine = (texture(t, vec2(q.x * .25, (6. + q.y) / 7.)).r - .5) / 40.;
  vec2 s = vec2(p.x, q.y * .5714286) * sz - .5, f = fract(s), e = 1. - f, a = e * e * e / 6., c = (4. - 6. * f * f + 3. * f * f * f) / 6., d = f * f * f / 6., g = a + c; s -= f; vec2 u = (s - .5 + c / g) / sz, v = (s + 1.5 + d / (1. - g)) / sz;
  float even = g.y * (g.x * texture(t, u).r + (1. - g.x) * texture(t, vec2(v.x, u.y)).r) + (1. - g.y) * (g.x * texture(t, vec2(u.x, v.y)).r + (1. - g.x) * texture(t, v).r), one = texture(t, vec2(p.x, q.y * .5714286)).r;      // a smooth curve through the texels where they differ by a step or two, the plain value at the edge of a shadow
  return exp2((mix(even, one, smoothstep(1.5, 4., abs(even - one) * 255.)) + fine - 1.) * 12.5) * vec3(r, max(0., 1. - .35 * r - .2 * b) / .45, b); }      // light maps: above the brightness in twelve and a half stops, below the share of red and of blue, last what the eight bits lost
float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
void main() { float r = length(vUv - .5) * 2.; float e = mix(lum(lamp(uLD, vUv)) * uTop.x, lum(lamp(uLN, vUv)) * uTop.y, uNight), far = mix(lum(lamp(uLD, vec2(.04, .5))) * uTop.x, lum(lamp(uLN, vec2(.04, .5))) * uTop.y, uNight);
  float k = pow(clamp(e / max(far, 1e-4), 0., 1.), .45); outColor = vec4(mix(uPaper, vec3(.02, .03, .055), uNight), clamp((1. - k) * 1.04 - .03, 0., 1.) * mix(.72, .6, uNight) * (1. - smoothstep(.62, .96, r))); }      // only the shadow is drawn: the colour of the floor is the colour of the page`;

export const MIRROR_V = /* glsl */`
precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix, uSee; in vec3 position; out vec4 vT; void main() { vec4 w = modelMatrix * vec4(position, 1.); vT = uSee * w; gl_Position = projectionMatrix * viewMatrix * w; }`;
export const MIRROR_F = /* glsl */`
precision highp float; uniform sampler2D uMap; in vec4 vT; out vec4 outColor; void main() { outColor = vec4(texture(uMap, vT.xy / vT.w * .5 + .5).rgb * vec3(.945, .955, .95), 1.); }`;
