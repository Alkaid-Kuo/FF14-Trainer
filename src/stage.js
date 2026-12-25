/* 場景：地面著色、場外地形、天空（載入階段時用顯示卡畫一次）、熔岩海、金色刻紋牆、環境微粒、標點光束。 */
(function (root) {
'use strict';
const T = root.THREE, A = root.UWU_ASSETS, PI = Math.PI;
const R0 = root.UWU.C.ARENA_R;
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash = (i, k) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };

// ------------------------------------------------------------------ 地面
// tile：每塊貼圖幾公尺；mix：混入第二層（轉角度、放大）避免看出重複；dark／lite：大範圍明暗染色；rock：陡坡顏色
const GROUNDS = {
  grass: { tile: 5, mix: 1, dark: 0x6f8f92, lite: 0xc4e0c8, k: 1.5, n: 0.9, ring: 0xbef0dc, rock: 0x4a5a58, far: 0.75 },
  dirt: { tile: 8, mix: 1, dark: 0x8e8a8c, lite: 0xe4dfd8, k: 0.82, n: 1.0, ring: 0xf0d7b4, rock: 0x3a3230, far: 0.3 },
  amber: { tile: 9, mix: 1, dark: 0x6e6a5a, lite: 0xf4ffcc, k: 1.0, n: 1.0, ring: 0x2c1006, rock: 0x3c241a, far: 0.22 },
  hex: { tile: 6 * 0.72 * Math.sqrt(3), tileZ: 8 * 1.5 * 0.72, mix: 0, dark: 0x8a90a0, lite: 0xe6eaf4, k: 1.1, n: 1.0, ring: 0xd7e4ff, rock: 0x3a3d46, far: 1 },
};
const texs = {};
const groundTex = (k) => texs[k] || (texs[k] = [A.image(A.bytes('g_' + k), true, true), A.image(A.bytes('g_' + k + '_n'), false, true)]);
/** 依世界座標貼圖的地面材質（地板、場外地形共用同一張，接起來沒有縫）。 */
function groundMat() {
  const u = { uG: { value: null }, uGn: { value: null }, uTile: { value: new T.Vector2() }, uMix: { value: 1 }, uDark: { value: new T.Color() }, uLite: { value: new T.Color() }, uRock: { value: new T.Color() }, uRing: { value: new T.Color() }, uK: { value: 1 }, uFar: { value: 1 }, uN: { value: 1 } };
  const mt = new T.MeshStandardMaterial({ roughness: 1, metalness: 0 }); mt.userData.u = u;
  mt.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vGw, vGn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGw = ( modelMatrix * vec4( position, 1.0 ) ).xyz; vGn = mat3( modelMatrix ) * normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vGw, vGn; uniform sampler2D uG, uGn; uniform vec2 uTile; uniform float uMix, uK, uN, uFar; uniform vec3 uDark, uLite, uRock, uRing; vec4 gN;
float gh( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float gv( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( gh( i ), gh( i + vec2( 1.0, 0.0 ) ), f.x ), mix( gh( i + vec2( 0.0, 1.0 ) ), gh( i + 1.0 ), f.x ), f.y ); }`)
      .replace('#include <map_fragment>', `
  vec2 gp = vGw.xz * uTile; float m1 = gv( vGw.xz * 0.17 + 7.0 ), m2 = gv( vGw.xz * 0.43 ), m3 = gv( vGw.xz * 0.06 + 3.0 );
  vec3 ga = texture2D( uG, gp ).rgb; gN = texture2D( uGn, gp );
  if ( uMix > 0.0 ) {
    vec2 gq = mat2( 0.8, 0.6, -0.6, 0.8 ) * gp * 0.61 + 0.37; vec4 nb = texture2D( uGn, gq ); nb.xy = ( nb.xy - 0.5 ) * mat2( 0.8, 0.6, -0.6, 0.8 ) + 0.5;
    float gk = smoothstep( 0.35, 0.65, m1 * 0.6 + m2 * 0.4 ) * uMix; ga = mix( ga, texture2D( uG, gq ).rgb, gk ); gN = mix( gN, nb, gk );
  }
  ga *= mix( uDark, uLite, smoothstep( 0.15, 0.85, m3 * 0.5 + m1 * 0.35 + m2 * 0.15 ) ) * uK;
  float slope = 1.0 - smoothstep( 0.62, 0.86, normalize( vGn ).y );
  if ( slope > 0.0 ) { vec3 rk = texture2D( uG, vec2( vGw.x + vGw.z, vGw.y * 1.3 ) * uTile * 0.6 ).rgb; ga = mix( ga, uRock * ( 0.35 + 1.6 * dot( rk, vec3( 0.4 ) ) ) , slope ); }
  float gr = length( vGw.xz ); ga *= mix( 1.0, uFar, smoothstep( 21.0, 44.0, gr ) ); float gw = fwidth( gr ), rg = 0.0;   // 距離參考環（5／10／15 公尺，練習用）
  for ( int i = 1; i < 4; i ++ ) rg = max( rg, 1.0 - smoothstep( 0.035, 0.035 + gw * 1.2, abs( gr - float( i ) * 5.0 ) ) );
  ga = mix( ga, uRing, rg * 0.2 ); diffuseColor.rgb *= ga;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * gN.b;')
      .replace('#include <normal_fragment_maps>', '{ vec2 nn = ( gN.xy - 0.5 ) * 2.0 * uN; normal = normalize( normal + ( viewMatrix * vec4( nn.x, 0.0, nn.y, 0.0 ) ).xyz ); }');
  };
  mt.customProgramCacheKey = () => 'uwu-ground';
  return mt;
}
function setGround(mt, kind) {
  const G = GROUNDS[kind], u = mt.userData.u, t = groundTex(kind);
  u.uG.value = t[0]; u.uGn.value = t[1]; u.uTile.value.set(1 / G.tile, 1 / (G.tileZ || G.tile)); u.uMix.value = G.mix; u.uK.value = G.k; u.uFar.value = G.far; u.uN.value = G.n;
  u.uDark.value.set(G.dark); u.uLite.value.set(G.lite); u.uRock.value.set(G.rock); u.uRing.value.set(G.ring);
}

// ------------------------------------------------------------------ 場外地形：場地是一片高地，邊緣往下掉，遠處有山
const vn = (x, z) => { const i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), h = (a, b) => hash(a, b); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; };
const fbm = (x, z) => vn(x, z) * 0.5 + vn(x * 2.1 + 5, z * 2.1) * 0.27 + vn(x * 4.3, z * 4.3 + 9) * 0.15 + vn(x * 8.7 + 3, z * 8.7) * 0.08;
function height(d, x, z) {
  const r = Math.hypot(x, z), a = Math.atan2(z, x), edge = 30 + 9 * vn(a * 2.2 + 20, 1.5), n = fbm(x * 0.11, z * 0.11);
  return smooth(R0 + 1.5, 28, r) * (n - 0.42) * 2.6 - smooth(edge, edge + 7, r) * (d.deep + 5 * (n - 0.5)) + smooth(64, 150, r) * (d.deep + d.hill * (0.25 + 1.3 * fbm(x * 0.021 + 3, z * 0.021) ** 1.5));
}
function terrain(d) {
  const rs = [R0, 20.6, 21.4]; for (let r = 22.4; r < 46; r += 1.25) rs.push(r); for (let r = 48; r < 200; r *= 1.085) rs.push(r);
  const n = 176, P = [], I = [];
  for (const r of rs) for (let i = 0; i < n; i++) { const a = i / n * PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r; P.push(x, r <= 21 ? 0 : height(d, x, z), z); }
  for (let j = 0; j < rs.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; I.push(a, b, a + n, b, b + n, a + n); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  return g;
}

// ------------------------------------------------------------------ 天空：一次畫成一張環景圖
const NOISE = `float h3( vec3 p ) { p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
float n3( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( h3( i ), h3( i + vec3( 1, 0, 0 ) ), f.x ), mix( h3( i + vec3( 0, 1, 0 ) ), h3( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( h3( i + vec3( 0, 0, 1 ) ), h3( i + vec3( 1, 0, 1 ) ), f.x ), mix( h3( i + vec3( 0, 1, 1 ) ), h3( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
float fbm( vec3 p ) { float s = 0.0, a = 0.5; for ( int i = 0; i < 6; i ++ ) { s += a * n3( p ); p = p * 2.03 + 11.7; a *= 0.5; } return s; }`;
const SKY_FS = `varying vec2 vUv; uniform vec3 uTop, uMid, uLow, uCd, uCl, uGlow; uniform float uCov, uScale, uDens, uStars, uFalls, uSeed;
${NOISE}
void main() {
  float ph = vUv.x * 6.2831853, th = ( 1.0 - vUv.y ) * 3.14159265; vec3 d = vec3( -cos( ph ) * sin( th ), cos( th ), sin( ph ) * sin( th ) ); float y = d.y;
  vec3 c = y > 0.0 ? mix( uMid, uTop, smoothstep( 0.0, 0.65, y ) ) : mix( uMid, uLow, smoothstep( 0.0, 0.25, -y ) );
  c += uGlow * exp( -abs( y ) * 7.0 ) * ( 0.35 + 1.3 * fbm( vec3( d.xz * 2.2, uSeed ) ) );
  vec2 q = d.xz / ( max( y, 0.0 ) + 0.2 ) * uScale; float w = fbm( vec3( q * 0.9, uSeed + 4.0 ) ), w2 = fbm( vec3( q * 0.9 + 31.0, uSeed ) ); vec2 p = q + vec2( w, w2 ) * 1.6;
  float a = fbm( vec3( p, uSeed ) ), b = fbm( vec3( p + vec2( 0.22, 0.16 ), uSeed ) ), den = smoothstep( uCov, uCov + 0.3, a ) * smoothstep( -0.03, 0.14, y ) * uDens;
  vec3 cl = mix( uCd, uCl, clamp( 0.5 + ( a - b ) * 5.0 + ( a - 0.5 ) * 0.7, 0.0, 1.0 ) ) + uGlow * 0.35 * exp( -max( y, 0.0 ) * 4.0 );
  if ( uStars > 0.0 ) { vec3 s = floor( d * 240.0 ); float r = h3( s + 7.0 ); vec3 f = fract( d * 240.0 ) - 0.5; c += uStars * step( 0.9975, r ) * smoothstep( 0.5, 0.0, length( f ) ) * ( 0.3 + 3.0 * h3( s * 1.7 ) ) * vec3( 0.8, 0.9, 1.2 ) * smoothstep( 0.0, 0.3, y ); }
  c = mix( c, cl, den );
  if ( uFalls > 0.0 ) for ( int i = 0; i < 9; i ++ ) {   // 遠處的熔岩瀑布
    float fi = float( i ), a0 = ( fi + 0.7 * h3( vec3( fi, 3.0, 1.0 ) ) ) / 9.0 * 6.2831853, az = atan( d.z, d.x ), wob = 0.05 * ( n3( vec3( y * 5.0, fi * 7.0, 2.0 ) ) - 0.5 ), e = abs( mod( az - a0 + wob + 9.42477796, 6.2831853 ) - 3.14159265 ), wd = 0.03 + 0.06 * h3( vec3( fi, 9.0, 4.0 ) ); wd *= 0.8 + 0.5 * n3( vec3( y * 9.0, fi, 1.0 ) );
    float k = smoothstep( wd, wd * 0.75, e ) * smoothstep( -0.16, -0.12, y ) * smoothstep( 0.85, 0.5, y ), st = fbm( vec3( ( az - a0 ) * 55.0, y * 2.6 + fi, fi ) ); st = smoothstep( 0.25, 0.75, st + 0.25 * ( 1.0 - e / wd ) );
    c = mix( c, mix( vec3( 0.32, 0.012, 0.004 ), vec3( 1.25, 0.24, 0.02 ), st * st * st ) * ( 1.0 - 0.55 * smoothstep( 0.1, 0.8, y ) ), k ); }
  gl_FragColor = vec4( c, 1.0 );
}`;
let skyRT = null;
function paintSky(renderer, o) {
  if (!skyRT) { skyRT = new T.WebGLRenderTarget(2560, 1280, { type: T.HalfFloatType, depthBuffer: false }); skyRT.texture.wrapS = T.RepeatWrapping; }
  const c = (h, k) => ({ value: new T.Color(h).multiplyScalar(k || 1) }), v = (x) => ({ value: x });
  const mt = new T.ShaderMaterial({ vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: SKY_FS, depthTest: false, depthWrite: false,
    uniforms: { uTop: c(o.top), uMid: c(o.mid), uLow: c(o.low), uCd: c(o.cd), uCl: c(o.cl), uGlow: c(o.glow, o.glowK), uCov: v(o.cov), uScale: v(o.scale), uDens: v(o.dens), uStars: v(o.stars || 0), uFalls: v(o.falls || 0), uSeed: v(o.seed) } });
  const q = new T.Mesh(new T.PlaneGeometry(2, 2), mt), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); q.frustumCulled = false;
  const old = renderer.getRenderTarget(); renderer.setRenderTarget(skyRT); renderer.render(q, cam); renderer.setRenderTarget(old); q.geometry.dispose(); mt.dispose();
  return skyRT.texture;
}

// ------------------------------------------------------------------ 熔岩海：兩層裂紋貼圖慢慢錯動
function lavaMat() {
  const mt = new T.MeshBasicMaterial({ color: 0xffffff }), u = { uT: { value: 0 }, uG: { value: groundTex('amber')[0] } }; mt.userData.u = u;
  mt.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vGw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGw = ( modelMatrix * vec4( position, 1.0 ) ).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vGw; uniform sampler2D uG; uniform float uT;').replace('#include <map_fragment>', `
  vec2 lp = vGw.xz; float la = texture2D( uG, lp * 0.031 + uT * vec2( 0.0035, 0.002 ) ).r, lb = texture2D( uG, lp.yx * 0.013 - uT * vec2( 0.0012, 0.0021 ) ).r, lk = clamp( ( la * 0.62 + lb * 0.75 ) * 1.15, 0.0, 1.0 );
  diffuseColor.rgb = mix( vec3( 0.03, 0.006, 0.003 ), vec3( 1.5, 0.16, 0.015 ), smoothstep( 0.16, 0.5, lk ) ) + vec3( 1.6, 0.85, 0.16 ) * smoothstep( 0.48, 0.95, lk );`);
  };
  return mt;
}

// ------------------------------------------------------------------ 金色刻紋牆（究極神兵場地）
const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
function goldWall() {
  const tex = new T.CanvasTexture(canvas(1024, 768, (x, W, H) => {
    x.fillStyle = '#0c0a08'; x.fillRect(0, 0, W, H); const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#ffe2a0'); g.addColorStop(0.5, '#d9a24a'); g.addColorStop(1, '#8a5a22'); x.strokeStyle = g; x.fillStyle = g; x.lineCap = 'round'; x.lineJoin = 'round';
    const line = (y, w) => { x.lineWidth = w; x.beginPath(); x.moveTo(0, y); x.lineTo(W, y); x.stroke(); };
    line(16, 14); line(44, 4); line(150, 6); line(162, 3); line(H - 130, 6); line(H - 14, 16); line(H - 44, 4);
    x.lineWidth = 9; for (let i = 0; i < 8; i++) { const a = i * 128; x.beginPath(); x.moveTo(a + 10, 136); x.lineTo(a + 10, 64); x.lineTo(a + 104, 64); x.lineTo(a + 104, 118); x.lineTo(a + 44, 118); x.lineTo(a + 44, 90); x.lineTo(a + 74, 90); x.stroke(); }   // 回紋
    for (let i = 0; i < 16; i++) { const a = i * 64 + 32; x.beginPath(); x.moveTo(a, H - 116); x.lineTo(a + 22, H - 86); x.lineTo(a, H - 56); x.lineTo(a - 22, H - 86); x.closePath(); x.lineWidth = 5; x.stroke(); x.beginPath(); x.arc(a, H - 86, 6, 0, PI * 2); x.fill(); }
    const cy = (162 + H - 130) / 2, spiral = (cx, y, r, dir, s) => { x.beginPath(); for (let i = 0; i <= 60; i++) { const k = i / 60, a = s + dir * k * PI * 4.2, q = r * (1 - k * 0.9); x[i ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * q, y + Math.sin(a) * q); } x.stroke(); };
    for (const cx of [256, 768]) {
      x.lineWidth = 8; for (const r of [150, 132, 66]) { x.beginPath(); x.arc(cx, cy, r, 0, PI * 2); x.stroke(); } x.lineWidth = 7; for (let i = 0; i < 8; i++) { const a = i * PI / 4; spiral(cx + Math.cos(a) * 99, cy + Math.sin(a) * 99, 27, i % 2 ? 1 : -1, a); }
      x.lineWidth = 6; for (let i = 0; i < 6; i++) { const a = i * PI / 3; x.beginPath(); x.moveTo(cx, cy); x.quadraticCurveTo(cx + Math.cos(a + 0.5) * 40, cy + Math.sin(a + 0.5) * 40, cx + Math.cos(a) * 62, cy + Math.sin(a) * 62); x.quadraticCurveTo(cx + Math.cos(a - 0.5) * 40, cy + Math.sin(a - 0.5) * 40, cx, cy); x.stroke(); } x.beginPath(); x.arc(cx, cy, 13, 0, PI * 2); x.fill();
      for (const s of [-1, 1]) for (const t of [-1, 1]) { x.lineWidth = 8; spiral(cx + s * 204, cy + t * 96, 58, s * t, PI / 2 * (1 - s) + 0.4); x.beginPath(); x.moveTo(cx + s * 152, cy + t * 20); x.quadraticCurveTo(cx + s * 214, cy + t * 10, cx + s * 254, cy + t * 150); x.stroke(); }
    }
  }));
  tex.colorSpace = T.SRGBColorSpace; tex.wrapS = T.RepeatWrapping; tex.repeat.set(12, 1); tex.anisotropy = 8;
  const g = new T.LatheGeometry([[22.6, 0], [22.9, 0.25], [24.9, 3.1], [25.2, 3.25], [25.35, 3.9]].map(([r, y]) => new T.Vector2(r, y)), 144), p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setY(i, p.getY(i) / 3.9);
  return new T.Mesh(g, new T.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffb84a, emissiveIntensity: 0.45, metalness: 0.7, roughness: 0.52, side: T.BackSide }));   // 只從場內看得到，鏡頭拉到牆外不會擋住
}

// ------------------------------------------------------------------ 空氣中的微粒（火星、灰塵、光點）
function motes(n) {
  const g = new T.BufferGeometry(), P = new Float32Array(n * 3), K = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { P.set([hash(i, 1), hash(i, 2), hash(i, 3)], i * 3); K.set([hash(i, 4), hash(i, 5), hash(i, 6)], i * 3); }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('aK', new T.BufferAttribute(K, 3));
  const u = { uT: { value: 0 }, uCol: { value: new T.Color() }, uVel: { value: new T.Vector3() }, uSize: { value: 1 }, uPx: { value: 600 } };
  const mt = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: `attribute vec3 aK; uniform float uT, uSize, uPx; uniform vec3 uVel; varying float vA;
void main() { vec3 b = vec3( 56.0, 13.0, 56.0 ), p = mod( position * b + uVel * uT * ( 0.5 + aK.x ), b ); vA = smoothstep( 0.0, 2.0, p.y ) * smoothstep( 13.0, 8.0, p.y ) * ( 0.35 + 0.65 * aK.z ) * ( 0.6 + 0.4 * sin( uT * ( 1.0 + 3.0 * aK.y ) + aK.x * 40.0 ) );
  p += vec3( sin( uT * 0.7 + aK.x * 30.0 ), 0.0, cos( uT * 0.6 + aK.y * 30.0 ) ) * 0.7; p.xz -= 28.0; vec4 v = modelViewMatrix * vec4( p, 1.0 ); gl_Position = projectionMatrix * v; gl_PointSize = clamp( uSize * ( 0.5 + aK.y ) * uPx / -v.z, 1.0, 14.0 ); }`,
    fragmentShader: 'uniform vec3 uCol; varying float vA; void main() { float r = length( gl_PointCoord - 0.5 ) * 2.0; gl_FragColor = vec4( uCol * vA * exp( -r * r * 4.0 ), 1.0 ); }' });
  const m = new T.Points(g, mt); m.frustumCulled = false; m.userData.u = u; return m;
}

// ------------------------------------------------------------------ 標點：地上的光圈、往上的光束、浮空的字（數字是方的）
let rays = null; const glyphs = {};
const rayTex = () => rays || (rays = Object.assign(new T.CanvasTexture(canvas(1024, 256, (x, W, H) => {
  const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.75, 'rgba(255,255,255,0.16)'); g.addColorStop(1, 'rgba(255,255,255,0.75)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  for (let i = 0; i < 40; i++) { const c = (i + 0.2 + 0.6 * hash(i, 1)) / 40 * W, w = 3 + 5 * hash(i, 2), h = H * (0.45 + 0.53 * hash(i, 3)), q = x.createLinearGradient(0, H - h, 0, H); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(255,255,255,0.95)'); x.fillStyle = q; x.beginPath(); x.moveTo(c - w, H); x.lineTo(c, H - h); x.lineTo(c + w, H); x.fill(); }
})), { wrapS: T.RepeatWrapping }));
const glyphTex = (k, col) => glyphs[k] || (glyphs[k] = new T.CanvasTexture(canvas(256, 256, (x) => {
  x.font = 'bold 190px "Segoe UI", Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.shadowColor = col; x.shadowBlur = 26; x.lineWidth = 20; x.strokeStyle = col; x.strokeText(k, 128, 138); x.shadowBlur = 8; x.fillStyle = '#ffffff'; x.fillText(k, 128, 138);
})));
const beamGeo = [new T.CylinderGeometry(1.3, 1.3, 2.7, 40, 1, true), new T.CylinderGeometry(1.62, 1.62, 2.7, 4, 1, true).rotateY(PI / 4)]; beamGeo.forEach((g) => { g.userData.shared = true; });
function waymark(k, col, x, z) {
  const g = new T.Group(), num = /\d/.test(k), c = new T.Color(col);
  const beam = new T.Mesh(beamGeo[num ? 1 : 0], new T.MeshBasicMaterial({ color: c.clone().multiplyScalar(1.5), map: rayTex(), transparent: true, opacity: 0.45, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide })); beam.position.y = 1.36;
  const s = new T.Sprite(new T.SpriteMaterial({ map: glyphTex(k, col), color: new T.Color(1.15, 1.15, 1.15), transparent: true, opacity: 0.92, depthWrite: false })); s.scale.set(1.25, 1.25, 1); s.position.y = 3.15;
  g.add(beam, s); g.position.set(x, 0, z); return g;
}

root.UWU_STAGE = { groundMat, setGround, preload: () => Object.keys(GROUNDS).forEach(groundTex), terrain, height, paintSky, lavaMat, goldWall, motes, waymark };
})(window);
