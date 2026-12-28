/* 判定瞬間的特效（火柱、旋風、岩刺、魔力柱、地面餘燼、龍捲）：形狀與亮度都在著色器裡算，亮的地方會被泛光暈開。 */
(function (root) {
'use strict';
const T = root.THREE;
const PI = Math.PI;
const TIME = { value: 0 };

// deep：暗部；hot：亮部（大於 1 才會泛光）
/** 發光但會互相遮住的混色：越亮的地方越不透明，火焰疊再多層也維持火的顏色，不會加總成一片白。 */
const GLOW = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor };
const FUSE = 'vec4 fuse( vec3 c ) { return vec4( c, clamp( max( c.r, max( c.g, c.b ) ) * 0.62, 0.0, 0.9 ) ); }\n';
const EL = {
  fire: { id: 0, deep: [0.62, 0.075, 0.0], hot: [1.75, 0.6, 0.03] },
  wind: { id: 1, deep: [0.10, 0.42, 0.46], hot: [1.5, 2.5, 2.6] },
  earth: { id: 2, deep: [0.34, 0.15, 0.05], hot: [2.0, 0.85, 0.2] },
  magic: { id: 3, deep: [0.45, 0.04, 0.26], hot: [1.9, 0.5, 1.7] },
  gale: { id: 1, deep: [0.03, 0.42, 0.2], hot: [0.9, 2.5, 1.5] },      // 迦樓羅的翠綠氣流
  spirit: { id: 0, deep: [0.05, 0.22, 0.7], hot: [0.7, 1.7, 2.8] },    // 覺醒後的藍白火
  beam: { id: 3, deep: [0.03, 0.3, 0.45], hot: [0.6, 2.2, 2.8] },      // 究極神兵的青光
  white: { id: 3, deep: [0.5, 0.5, 0.56], hot: [2.6, 2.6, 2.7] },
  gold: { id: 3, deep: [0.5, 0.3, 0.08], hot: [2.6, 2.1, 1.1] },
};
const NOISE = FUSE + `
float vh( vec3 p ) { p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
float vn( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( vh( i ), vh( i + vec3( 1, 0, 0 ) ), f.x ), mix( vh( i + vec3( 0, 1, 0 ) ), vh( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
              mix( mix( vh( i + vec3( 0, 0, 1 ) ), vh( i + vec3( 1, 0, 1 ) ), f.x ), mix( vh( i + vec3( 0, 1, 1 ) ), vh( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
float vf( vec3 p ) { return vn( p ) * 0.57 + vn( p * 2.1 + 7.3 ) * 0.28 + vn( p * 4.3 + 3.1 ) * 0.15; }
`;
/** 預警圖形的距離場：d＝離邊界多遠（內側為正）、s＝離中心的比例。vP 是圖形自己的平面座標。 */
const SHAPE = `varying vec2 vP; uniform int uKind; uniform float uR,uIn,uLen,uW,uHalf;
void shape( out float d, out float s ) {
  float l = length( vP );
  if ( uKind == 0 ) { d = uR - l; s = l / uR; }
  else if ( uKind == 1 ) { d = min( uR - l, l - uIn ); s = 2.0; }
  else if ( uKind == 2 ) { float a = uHalf - abs( atan( vP.y, vP.x ) ); d = min( uLen - l, a > 1.5708 ? l : l * sin( a ) ); s = l / uLen; }
  else { d = min( min( vP.x, uLen - vP.x ), uW * 0.5 - abs( vP.y ) ); s = vP.x / uLen; }
}
`;
const SHAPE_VERT = 'varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }';
const shapeUniforms = (f) => ({ uKind: { value: { circle: 0, ring: 1, cone: 2, rect: 3 }[f.kind] }, uR: { value: f.r || f.len || 0 }, uIn: { value: f.inner || 0 }, uLen: { value: f.len || 0 }, uW: { value: f.w || 0 }, uHalf: { value: f.half || 0 } });
function shapeGeo(f) {
  if (f.kind === 'rect') { const g = new T.PlaneGeometry(f.len, f.w); g.translate(f.len / 2, 0, 0); return g; }
  const R = f.kind === 'cone' ? f.len : f.r; return new T.PlaneGeometry(R * 2, R * 2);
}
const col = (c) => ({ value: new T.Vector3(c[0], c[1], c[2]) });

/** 地面殘留：先是一片熾熱，再冷卻成裂紋／旋紋後消失。uK：0～1。 */
function scorch(f, el) {
  const E = EL[el], g = new T.Group();
  const mt = new T.ShaderMaterial({
    uniforms: Object.assign(shapeUniforms(f), { uK: { value: 0 }, uEl: { value: E.id }, uDeep: col(E.deep), uHot: col(E.hot), uSeed: { value: Math.random() * 50 } }),
    vertexShader: SHAPE_VERT,
    fragmentShader: SHAPE + NOISE + `uniform float uK, uSeed; uniform int uEl; uniform vec3 uDeep, uHot;
    void main() {
      float d, s; shape( d, s ); if ( d < 0.0 ) discard;
      vec2 q = vP;
      if ( uEl == 1 ) { float l = length( q ), a = atan( q.y, q.x ) + l * 0.55 - uK * 5.0; q = vec2( cos( a ), sin( a ) ) * ( 2.0 + l * 0.35 ); }
      float n = vf( vec3( q * ( uEl == 1 ? 1.4 : 0.9 ), uSeed ) );
      float vein = pow( 1.0 - abs( 2.0 * n - 1.0 ), uEl == 1 ? 5.0 : 12.0 );
      float rim = exp( -d * 1.5 ), cool = 1.0 - uK, soft = smoothstep( 0.0, 0.7, d + n * 0.5 - 0.15 );
      float flash = pow( max( 0.0, 1.0 - uK * 3.2 ), 1.5 );
      float eat = smoothstep( uK * 1.15 - 0.25, uK * 1.15, n );   // 由雜訊決定哪裡先熄
      vec3 c = uHot * ( vein * cool * 0.5 * eat + flash * ( 0.03 + 0.34 * rim + 0.12 * n ) ) + uDeep * ( 0.3 * n + 0.45 * rim ) * cool * eat;
      gl_FragColor = fuse( c * soft );
    }`,
    side: T.DoubleSide, ...GLOW });
  const m = new T.Mesh(shapeGeo(f), mt); m.rotation.x = -PI / 2; m.renderOrder = 1; g.add(m);
  g.position.set(f.x, 0.075, f.z); if (f.kind === 'cone' || f.kind === 'rect') g.rotation.y = f.rot - PI / 2;
  return { obj: g, update: (k) => { mt.uniforms.uK.value = k; } };
}

/** 直立的能量柱。r 半徑、h 高度；火往上竄、風斜著轉、魔力是細密的上升光絲。 */
const COLUMN = new T.CylinderGeometry(1, 1, 1, 40, 8, true); COLUMN.translate(0, 0.5, 0); COLUMN.userData.shared = true;
const COL_VERT = `varying vec3 vL; varying float vF; uniform float uK; uniform int uEl;
void main() {
  vL = position; vec3 p = position; float y = p.y;
  p.xz *= uEl == 1 ? 0.72 + 0.5 * y : uEl == 0 ? 1.0 - 0.38 * y : 1.0;
  p.xz *= 1.0 + uK * ( uEl == 1 ? 0.35 : 0.1 );
  vec4 mv = modelViewMatrix * vec4( p, 1.0 );
  vF = abs( dot( normalize( normalMatrix * normal ), normalize( -mv.xyz ) ) );
  gl_Position = projectionMatrix * mv;
}`;
const COL_FRAG = NOISE + `varying vec3 vL; varying float vF; uniform float uK, uT, uA, uSeed, uTall, uRep; uniform int uEl; uniform vec3 uDeep, uHot;
void main() {
  float y = vL.y, a = atan( vL.z, vL.x ), n, al;
  if ( uEl == 1 ) {
    float tw = a + y * 2.6 - uT * 5.0; n = vn( vec3( cos( tw ) * uRep * 0.6, sin( tw ) * uRep * 0.6, y * uTall * 1.7 - uT * 0.8 + uSeed ) ) * 0.6 + vn( vec3( cos( tw ) * uRep * 1.7, sin( tw ) * uRep * 1.7, y * uTall * 3.6 + uSeed ) ) * 0.4;
    al = 0.6 * smoothstep( 0.46, 0.8, n ) * smoothstep( 0.0, 0.08, y ) * ( 1.0 - smoothstep( 0.55, 1.0, y ) );
  } else if ( uEl == 0 ) {
    n = vf( vec3( cos( a ) * uRep, sin( a ) * uRep, y * uTall * 0.55 - uT * 3.4 + uSeed ) );
    al = smoothstep( 0.4, 0.7, n + 0.2 - y * 0.8 );
  } else {
    n = vn( vec3( cos( a ) * uRep * 3.5, sin( a ) * uRep * 3.5, y * uTall * 0.16 - uT * 1.6 + uSeed ) );
    al = smoothstep( 0.42, 0.9, n ) * pow( 1.0 - y, 1.3 ) * 1.3;
  }
  float life = smoothstep( 0.0, 0.08, uK ) * pow( 1.0 - uK, 1.4 );
  float heat = clamp( n * 1.5 - 0.25 - y * 0.45 + ( 1.0 - uK ) * 0.15, 0.0, 1.0 );
  vec3 c = mix( uDeep, uHot, heat * heat ) + uHot * pow( heat, 5.0 ) * ( uEl == 0 ? vec3( 0.5, 1.2, 6.0 ) : vec3( 0.0 ) );
  gl_FragColor = fuse( c * al * life * uA * smoothstep( 0.02, 0.55, vF ) );
}`;
function columnMat(el, r, h) {
  const E = EL[el];
  return new T.ShaderMaterial({ uniforms: { uK: { value: 0 }, uT: TIME, uA: { value: el === 'fire' ? 0.42 : 0.8 }, uSeed: { value: Math.random() * 40 }, uTall: { value: h }, uRep: { value: Math.max(1.2, r * 0.9) }, uEl: { value: E.id }, uDeep: col(E.deep), uHot: col(E.hot) },
    vertexShader: COL_VERT, fragmentShader: COL_FRAG, side: T.DoubleSide, ...GLOW });
}
function column(el, x, z, r, h, bright) {
  const g = new T.Group(), mt = columnMat(el, r, h), a = new T.Mesh(COLUMN, mt), b = new T.Mesh(COLUMN, mt);   // 內外兩層，看起來才有厚度
  if (bright) mt.uniforms.uA.value = bright;
  b.scale.set(0.55, 1.15, 0.55); b.rotation.y = 2; g.add(a, b); g.position.set(x, 0, z); g.renderOrder = 4;
  return { obj: g, update: (k) => { mt.uniforms.uK.value = k; const up = 1 - Math.pow(1 - Math.min(1, k * 4), 3); g.scale.set(r, Math.max(0.01, h * up), r); } };
}

/** 從地面竄出的岩刺：pts＝[{ x, z, s 大小, d 幾成時間後才出現, out 往哪個方向傾斜, tilt 傾斜角度 }]。geo、mat 用場景岩柱的；up：竄出要幾成時間，hold：幾成時間後開始沉下。 */
function spikes(geo, mat, pts, h0, up, hold) {
  const m = new T.InstancedMesh(geo, mat, pts.length), o = new T.Object3D(); m.castShadow = true; m.frustumCulled = false; up = up || 0.12; hold = hold || 0.55;
  const R = pts.map((p) => {
    const e = new T.Euler((Math.random() - 0.5) * (p.tilt ? 0.2 : 0.7), Math.random() * PI * 2, (Math.random() - 0.5) * (p.tilt ? 0.2 : 0.7)), q = new T.Quaternion().setFromEuler(e);
    return p.tilt ? new T.Quaternion().setFromAxisAngle(new T.Vector3(Math.cos(p.out), 0, -Math.sin(p.out)), p.tilt).multiply(q) : q;
  });
  const late = pts.map((p) => (p.d === undefined ? Math.random() * 0.12 : p.d));
  return { obj: m, update: (k) => {
    pts.forEach((p, i) => {
      const u = Math.max(0, Math.min(1, (k - late[i]) / up)), out = Math.max(0, (k - hold) / (1 - hold)), y = (1 - Math.pow(1 - u, 3)) * (1 - out * out);
      o.position.set(p.x, 0, p.z); o.quaternion.copy(R[i]); o.scale.set(p.s, p.s, p.s); o.translateY(-h0 * p.s * (1 - y) - 0.05); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
  } };
}
/** 被震飛的岩塊：從半徑 r0～r1 往上飛、邊飛邊轉，落下前縮小消失。geo、mat 用場景岩柱的（高 h0）。 */
function debris(geo, mat, h0, n, x, z, r0, r1, h) {
  const m = new T.InstancedMesh(geo, mat, n), o = new T.Object3D(); m.castShadow = true; m.frustumCulled = false;
  const P = Array.from({ length: n }, (_, i) => { const a = (i + Math.random() * 0.8) / n * PI * 2, r = r0 + Math.random() * (r1 - r0); return { x: x + Math.cos(a) * r, z: z + Math.sin(a) * r, vx: Math.cos(a) * 2.5, vz: Math.sin(a) * 2.5, s: 0.07 + Math.random() * 0.12, h: h * (0.55 + Math.random() * 0.6), rx: Math.random() * 6, ry: Math.random() * 6, w: 2 + Math.random() * 4 }; });
  return { obj: m, update: (k) => {
    P.forEach((q, i) => { const s = q.s * Math.min(1, k * 8) * Math.min(1, (1 - k) * 4); o.position.set(q.x + q.vx * k, 4 * q.h * k * (1 - k * 0.75), q.z + q.vz * k); o.rotation.set(q.rx + q.w * k, q.ry, q.w * k * 0.7); o.scale.set(Math.max(0.001, s * 1.5), Math.max(0.001, s * 0.75), Math.max(0.001, s * 1.5)); o.translateY(-h0 * s * 0.375); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
    m.instanceMatrix.needsUpdate = true;
  } };
}

/** 直線的風刃／光束：貼著地面往前掃的光流。lift：離地高度，thin：寬度倍率。 */
function lance(f, el, lift, thin) {
  const E = EL[el], len = f.len, w = f.w * (thin || 1), g = new T.Group();
  const mt = new T.ShaderMaterial({ uniforms: { uK: { value: 0 }, uT: TIME, uLen: { value: len }, uDeep: col(E.deep), uHot: col(E.hot) },
    vertexShader: 'varying vec2 vQ; void main() { vQ = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: NOISE + `varying vec2 vQ; uniform float uK, uT, uLen; uniform vec3 uDeep, uHot;
    void main() {
      float x = vQ.x, y = vQ.y * 2.0 - 1.0, n = vf( vec3( x * uLen * 0.28 - uT * 9.0, y * 3.2, uT * 0.7 ) );
      float head = smoothstep( 0.0, 0.12, uK * 3.0 - x ), body = pow( max( 0.0, 1.0 - abs( y ) ), 1.3 );
      float al = head * body * pow( 1.0 - uK, 1.5 ) * smoothstep( 0.25, 0.8, n + body * 0.35 );
      gl_FragColor = fuse( mix( uDeep, uHot, clamp( n * body * 1.9, 0.0, 1.0 ) ) * al );
    }`, side: T.DoubleSide, ...GLOW });
  for (const [ry, y, s] of [[0, 0.5, 1], [0.9, 1.0, 0.55], [-0.9, 1.0, 0.55]]) { const geo = new T.PlaneGeometry(len, w * s); geo.translate(len / 2, 0, 0); const m = new T.Mesh(geo, mt); m.rotation.x = -PI / 2 + ry; m.position.y = y; g.add(m); }
  g.position.set(f.x, lift || 0, f.z); g.rotation.y = f.rot - PI / 2; g.renderOrder = 4;
  return { obj: g, update: (k) => { mt.uniforms.uK.value = k; } };
}

/** 持續存在的龍捲：m.a（0～1）控制濃度。 */
const FUNNEL = (() => { const p = []; for (let i = 0; i <= 24; i++) { const u = i / 24; p.push(new T.Vector2(0.12 + Math.pow(u, 1.5) * 0.88, u)); } const g = new T.LatheGeometry(p, 56); g.userData.shared = true; return g; })();
function funnel(x, z, r, h) {
  const group = new T.Group(), mats = [];
  for (const [k, spd, lo] of [[1, 4.2, 0.4], [0.7, -5.5, 0.46], [1.28, 2.6, 0.5]]) {
    const mt = new T.ShaderMaterial({ uniforms: { uT: TIME, uA: { value: 0 }, uSpd: { value: spd }, uLo: { value: lo } },
      vertexShader: `varying vec3 vL; varying float vF; uniform float uT;
      void main() { vL = position; vec3 p = position; p.x += sin( uT * 1.3 + p.y * 4.0 ) * 0.10 * p.y; p.z += cos( uT * 1.1 + p.y * 3.4 ) * 0.10 * p.y; vec4 mv = modelViewMatrix * vec4( p, 1.0 ); vF = abs( dot( normalize( normalMatrix * normal ), normalize( -mv.xyz ) ) ); gl_Position = projectionMatrix * mv; }`,
      fragmentShader: NOISE + `varying vec3 vL; varying float vF; uniform float uT, uA, uSpd, uLo;
      void main() {
        float y = vL.y, a = atan( vL.z, vL.x ) - uT * uSpd + y * 7.0;
        float n = vn( vec3( cos( a ) * 2.2, sin( a ) * 2.2, y * 9.0 - uT * 1.2 ) ) * 0.6 + vn( vec3( cos( a ) * 5.0, sin( a ) * 5.0, y * 26.0 - uT * 2.0 ) ) * 0.4;
        float al = smoothstep( uLo, uLo + 0.32, n ) * smoothstep( 0.0, 0.05, y ) * ( 1.0 - smoothstep( 0.72, 1.0, y ) ) * smoothstep( 0.0, 0.5, vF );
        gl_FragColor = vec4( mix( vec3( 0.16, 0.42, 0.44 ), vec3( 0.95, 1.35, 1.4 ), n * n ), al * uA * 0.62 );
      }`, transparent: true, depthWrite: false, side: T.DoubleSide });
    const m = new T.Mesh(FUNNEL, mt); m.scale.set(r * k, h * (k > 1 ? 0.7 : 1), r * k); m.renderOrder = 4; group.add(m); mats.push(mt);
  }
  group.position.set(x, 0, z);
  return { group, set a(v) { for (const m of mats) m.uniforms.uA.value = v; } };
}

/** 從嘴巴（或身前）噴出的扇形：貼地一層，再加幾層從嘴巴高度斜到地面的火幕。f：判定範圍；y、fwd：嘴巴的高度與離中心的距離；dur：全長（秒）。0.15 秒噴到底、最後 0.3 秒散掉。
    sweep：火柱從放招者的右邊掃到左邊要幾秒（0＝整片一起噴）。 */
function breath(f, el, y, fwd, dur, sweep) {
  const E = EL[el], g = new T.Group(), mats = [], wind = E.id === 1;
  const mk = (len, half, a, near) => {
    const mt = new T.ShaderMaterial({ uniforms: { uK: { value: 0 }, uT: TIME, uLen: { value: len }, uHalf: { value: half }, uA: { value: a }, uDur: { value: dur }, uSweep: { value: sweep || 0 }, uNear: { value: near }, uWind: { value: wind ? 1 : 0 }, uSeed: { value: Math.random() * 30 }, uDeep: col(E.deep), uHot: col(E.hot) },
      vertexShader: SHAPE_VERT,
      fragmentShader: NOISE + `varying vec2 vP; uniform float uK, uT, uLen, uHalf, uA, uDur, uSweep, uNear, uWind, uSeed; uniform vec3 uDeep, uHot;
      void main() {
        float l = length( vP ), a = atan( vP.y, vP.x ), s = l / uLen, sec = uK * uDur;
        float side = ( uHalf - abs( a ) ) * max( l, 1.0 ); if ( side < 0.0 || s > 1.0 ) discard;
        float n = uWind > 0.5 ? vf( vec3( l * 1.1 - uT * 9.0 - abs( a ) * 1.5, a * 5.0 + l * 0.12, uSeed + uT * 0.6 ) ) : 0.62 * vf( vec3( l * 0.42 - uT * 6.0, a * 4.5, uSeed + uT * 1.3 ) ) + 0.38 * vf( vec3( l * 1.1 - uT * 11.0, a * 13.0, uSeed + 7.0 ) );
        float turn = uSweep * ( a / uHalf * 0.5 + 0.5 ), lit = max( 0.0, sec - turn );      // 這個方向的火從什麼時候開始噴
        float jet = uSweep > 0.0 ? 1.0 + 0.9 * exp( -lit * 5.0 ) - 0.35 * smoothstep( 0.25, 0.7, lit ) : 1.0;      // 火柱正掃過的地方最亮
        float front = 1.0 - smoothstep( 0.0, 0.14, s - lit / 0.15 * 1.14 + 0.14 ), gone = smoothstep( uDur - 0.3, uDur, sec );
        float al = smoothstep( uWind > 0.5 ? 0.34 : 0.38, 0.7, n + 0.17 * ( 1.0 - s ) - gone * 0.8 ) * smoothstep( 0.0, 1.1, side + n * 0.8 - 0.4 ) * ( 1.0 - smoothstep( 0.86, 1.0, s + n * 0.1 ) ) * smoothstep( uNear, uNear + 0.05, s );
        float heat = clamp( n * 2.6 - 0.92 - s * 0.45, 0.0, 1.0 );
        vec3 c = mix( uDeep, uHot, heat ) + uHot * pow( heat, 4.0 ) * ( uWind > 0.5 ? vec3( 0.0 ) : vec3( 0.5, 1.2, 6.0 ) ) + uHot * vec3( 1.0, 1.4, 6.0 ) * ( uWind > 0.5 ? 0.0 : 0.16 ) * pow( max( 0.0, 1.0 - s * 2.6 ), 2.0 );
        gl_FragColor = fuse( c * al * front * ( 1.0 - gone ) * uA * jet );
      }`, side: T.DoubleSide, ...GLOW });
    mats.push(mt); return mt;
  };
  const sheet = (len, half, a, x, h, pitch, near) => { const o = new T.Mesh(new T.PlaneGeometry(len * 2, len * 2), mk(len, half, a, near)), t = new T.Group(); o.rotation.x = -PI / 2; t.add(o); t.position.set(x, h, 0); t.rotation.z = -pitch; g.add(t); };
  sheet(f.len, f.half, wind ? 0.8 : 0.6, 0, 0.3, 0, fwd / f.len * 0.6);
  const L = f.len - fwd, spread = Math.min(1.4, f.half * 1.12);
  for (const [end, a] of wind ? [[0.2, 0.5], [y * 0.55, 0.45]] : [[0.0, 0.5], [y * 0.4, 0.42], [y * 0.85, 0.3]]) sheet(Math.hypot(L, y - end), spread, a, fwd, y, Math.atan2(y - end, L), 0);
  g.position.set(f.x, 0, f.z); g.rotation.y = f.rot - PI / 2; g.renderOrder = 4;
  return { obj: g, update: (k) => { for (const mt of mats) mt.uniforms.uK.value = k; } };
}
/** 爆破岩石落下前：半空閃一下白光，接著一圈黑環往外張開（影片核對 6.4）。t：0～1。 */
function dropCue(f) {
  const g = new T.Group(), H = 5.5, R = f.r * 0.62;
  const flash = ball('white'); flash.position.y = H;
  const ring = new T.Mesh(new T.TorusGeometry(1, 0.09, 10, 56), new T.MeshBasicMaterial({ color: 0x0a0608, transparent: true, opacity: 0, depthWrite: false })); ring.rotation.x = PI / 2; ring.position.y = H;
  const rim = new T.Mesh(new T.TorusGeometry(1.1, 0.03, 8, 56), new T.MeshBasicMaterial({ color: 0xfff2dc, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); rim.rotation.x = PI / 2; rim.position.y = H;
  g.add(flash, ring, rim); g.renderOrder = 4;
  return { obj: g, set: (t) => {
    const up = 1 - Math.pow(1 - Math.min(1, t / 0.55), 3), a = Math.min(1, t * 8), s = Math.max(0.01, R * up);
    flash.scale.setScalar(Math.max(0.01, 1.7 * Math.min(1, t * 6) * (1 - Math.max(0, t - 0.2) / 0.3))); flash.visible = t < 0.5;
    ring.scale.set(s, s, 1 + s); rim.scale.set(s, s, 1); ring.material.opacity = 0.92 * a; rim.material.opacity = 0.55 * a * (1 - t * 0.6);
  } };
}
/** 魔科學激光爆炸前：先是一條很細的白金色直線，再往兩側裂開、中間竄金黃電光（影片核對 6.7）。t：0～1。 */
function crackCue(f) {
  const geo = new T.PlaneGeometry(f.len, f.w); geo.translate(f.len / 2, 0, 0);
  const mt = new T.ShaderMaterial({ uniforms: { uP: { value: 0 }, uT: TIME, uW: { value: f.w }, uLen: { value: f.len }, uSeed: { value: (f.id % 13) * 5.1 } },
    vertexShader: SHAPE_VERT,
    fragmentShader: NOISE + `varying vec2 vP; uniform float uP, uT, uW, uLen, uSeed;
    void main() {
      float open = smoothstep( 0.22, 0.75, uP ), y = abs( vP.y ), n = vf( vec3( vP * 0.55, uSeed ) ), m = vn( vec3( vP * 1.7, uSeed + 4.0 ) );
      float edge = open * uW * ( 0.10 + 0.26 * n ), inside = 1.0 - smoothstep( edge - 0.1, edge + 0.1, y );      // 裂縫的寬度：參差不齊
      float line = exp( -y * mix( 26.0, 9.0, open ) ) * smoothstep( 0.0, 0.1, uP ) * step( vP.x, uLen * smoothstep( 0.0, 0.14, uP ) );
      float vein = pow( 1.0 - abs( 2.0 * vf( vec3( vP * vec2( 0.8, 1.4 ), uSeed + floor( uT * 14.0 ) * 1.7 ) ) - 1.0 ), 14.0 ) * inside * open;      // 電光：每 0.07 秒換一次
      float lip = exp( -abs( y - edge ) * 7.0 ) * open * ( 0.35 + 0.65 * m );
      vec3 c = vec3( 2.2, 1.9, 1.3 ) * line + vec3( 2.5, 1.7, 0.45 ) * vein + vec3( 1.5, 0.95, 0.25 ) * lip;
      float dark = inside * open * 0.72;
      gl_FragColor = vec4( c + vec3( 0.05, 0.03, 0.015 ) * dark, clamp( max( dark, max( c.r, c.g ) * 0.7 ), 0.0, 1.0 ) );
    }`, side: T.DoubleSide, ...GLOW });
  const g = new T.Group(), m = new T.Mesh(geo, mt); m.rotation.x = -PI / 2; m.position.y = 0.09; g.add(m); g.renderOrder = 2;
  return { obj: g, set: (t) => { mt.uniforms.uP.value = t; } };
}
/** 究極神兵縮成光球、光球再出現（影片核對第 4 節）：白光球，外面一層紫藍電光。t：0～1。 */
function warpCue(f) {
  const g = new T.Group(), core = ball('white'), glow = ball('spirit'), grow = f.label === '光球出現'; core.position.y = glow.position.y = 3.6; g.add(glow, core);
  return { obj: g, set: (t) => {
    const s = grow ? 0.4 + 2.8 * t : t < 0.75 ? f.r - (f.r - 1.1) * Math.pow(t / 0.75, 0.6) : 1.1 * (1 - (t - 0.75) / 0.25);
    core.scale.setScalar(Math.max(0.01, s)); glow.scale.setScalar(Math.max(0.01, s * (1.35 + 0.12 * Math.sin(t * 60))));
  } };
}
/** 狂暴時把人抓到半空的光球：先是白光球，約 1 秒後變成橘色的格狀球殼（影片核對第 4 節）。t：0～1，結束時被光束打爆。 */
function cageCue(f) {
  const g = new T.Group(), white = ball('white'), shell = new T.Mesh(new T.IcosahedronGeometry(1, 2), new T.MeshBasicMaterial({ color: 0xffa04a, wireframe: true, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false }));
  const skin = new T.Mesh(new T.SphereGeometry(0.98, 28, 18), new T.MeshBasicMaterial({ color: 0xff8a2a, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false }));
  const beam = new T.Mesh(new T.CylinderGeometry(0.1, 0.1, 9, 12, 1, true), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); beam.position.y = 4.5;
  g.add(white, skin, shell, beam); for (const o of [white, skin, shell]) o.position.y = 3.4; g.renderOrder = 4;
  return { obj: g, set: (t) => {
    const k = Math.max(0, Math.min(1, (t - 0.3) / 0.12)); white.visible = k < 1; white.scale.setScalar(Math.max(0.01, f.r * Math.min(1, t * 9) * (1 - k * 0.5)));
    shell.visible = skin.visible = k > 0; shell.scale.setScalar(f.r); skin.scale.setScalar(f.r); shell.rotation.y = t * 3; shell.material.opacity = 0.75 * k; skin.material.opacity = 0.16 * k; beam.material.opacity = 0.5 * k;
  } };
}
const CUES = { drop: dropCue, crack: crackCue, warp: warpCue, cage: cageCue };
/** 俯衝時罩在頭前面的火焰彈頭：半個拉長的球殼，開口朝後。 */
const SHELL = (() => { const g = new T.SphereGeometry(1, 40, 20, 0, PI * 2, 0, PI * 0.56); g.rotateX(PI / 2); g.scale(2.5, 2.4, 5.2); g.userData.shared = true; return g; })();
function comet(el) {
  const E = EL[el], g = new T.Group();
  const mt = new T.ShaderMaterial({ uniforms: { uT: TIME, uDeep: col(E.deep), uHot: col(E.hot) },
    vertexShader: 'varying vec3 vL; varying float vF; void main() { vL = position; vec4 mv = modelViewMatrix * vec4( position, 1.0 ); vF = abs( dot( normalize( normalMatrix * normal ), normalize( -mv.xyz ) ) ); gl_Position = projectionMatrix * mv; }',
    fragmentShader: NOISE + `varying vec3 vL; varying float vF; uniform float uT; uniform vec3 uDeep, uHot;
    void main() {
      float s = clamp( vL.z / 5.2, -0.2, 1.0 ); vec2 d = vL.xy / max( 0.001, length( vL.xy ) );
      float n = 0.6 * vf( vec3( d * 2.6, vL.z * 0.45 + uT * 7.0 ) ) + 0.4 * vf( vec3( d * 7.0, vL.z * 0.7 + uT * 11.0 ) ), rim = pow( 1.0 - vF, 1.3 );
      float al = smoothstep( 0.42, 0.66, n + s * 0.3 - 0.02 ) * ( 0.2 + 0.8 * rim ) * smoothstep( -0.2, 0.12, s );
      gl_FragColor = fuse( mix( uDeep, uHot * vec3( 1.0, 1.15, 2.5 ), clamp( s * 0.5 + n * 1.6 - 0.75, 0.0, 1.0 ) ) * al );
    }`, side: T.DoubleSide, ...GLOW });
  const a = new T.Mesh(SHELL, mt), b = new T.Mesh(SHELL, mt); b.scale.set(1.18, 1.18, 0.86); b.rotation.z = 1.3; g.add(a, b); g.renderOrder = 4; return g;
}
/** 發光的能量球（半徑 1，用 scale 控制）。 */
const BALL = new T.SphereGeometry(1, 20, 14); BALL.userData.shared = true;
function ball(el) {
  const E = EL[el], mt = new T.ShaderMaterial({ uniforms: { uT: TIME, uDeep: col(E.deep), uHot: col(E.hot) },
    vertexShader: 'varying vec3 vL; varying float vF; void main() { vL = position; vec4 mv = modelViewMatrix * vec4( position, 1.0 ); vF = abs( dot( normalize( normalMatrix * normal ), normalize( -mv.xyz ) ) ); gl_Position = projectionMatrix * mv; }',
    fragmentShader: NOISE + 'varying vec3 vL; varying float vF; uniform float uT; uniform vec3 uDeep, uHot; void main() { float n = vf( vL * 2.4 + vec3( 0.0, uT * 2.0, uT ) ); gl_FragColor = fuse( mix( uDeep, uHot, clamp( pow( vF, 2.5 ) * 1.3 + n * 0.5 - 0.2, 0.0, 1.0 ) ) * pow( vF, 1.3 ) * ( 0.8 + 0.6 * n ) ); }',
    ...GLOW });
  const m = new T.Mesh(BALL, mt); m.renderOrder = 4; return m;
}
/** 從中心往外滾的火牆／氣浪（全體攻擊用）：半徑 r0 → r1，高 h。 */
function wave(el, x, z, r0, r1, h) {
  const g = new T.Group(), a = columnMat(el, 3.6, h), b = columnMat(el, 3.6, h * 0.7); a.uniforms.uA.value *= 0.8; b.uniforms.uA.value *= 0.7;
  const A = new T.Mesh(COLUMN, a), B = new T.Mesh(COLUMN, b); B.scale.set(0.84, 0.8, 0.84); B.rotation.y = 1.7; g.add(A, B); g.position.set(x, 0, z); g.renderOrder = 4;
  return { obj: g, update: (k) => { const r = r0 + (r1 - r0) * (1 - Math.pow(1 - k, 1.7)); g.scale.set(r, h * (0.55 + 0.45 * Math.min(1, k * 6)), r); a.uniforms.uK.value = b.uniforms.uK.value = k * 0.85; } };
}
/** 往目標飛過去的吼聲：直立的圓環，越飛越大。from、to：世界座標。 */
function roar(from, to, delay, color) {
  const m = new T.Mesh(new T.RingGeometry(0.86, 1, 48), new T.MeshBasicMaterial({ color, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, toneMapped: false })); m.position.copy(from); m.lookAt(to); m.renderOrder = 4;
  return { obj: m, update: (k) => { const u = Math.max(0, (k - delay) / (1 - delay)); m.position.lerpVectors(from, to, u); m.scale.setScalar(0.7 + u * 1.9); m.material.opacity = u <= 0 ? 0 : 0.85 * (1 - u * u); } };
}
/** 縮圈後的外圍：暗色岩塊之間流著亮黃綠熔岩。uOn：0＝預告（紅色半透明）、1＝生效。 */
function moat(r0, r1, warn) {
  const mt = new T.ShaderMaterial({ uniforms: { uT: TIME, uOn: { value: 0 }, uR: { value: r0 }, uWarn: { value: new T.Color(warn) } },
    vertexShader: 'varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: NOISE + `varying vec2 vP; uniform float uT, uOn, uR; uniform vec3 uWarn;
    void main() {
      float l = length( vP ), n = vf( vec3( vP * 0.42, uT * 0.05 ) ), m = vf( vec3( vP * 0.9 + 9.0, uT * 0.09 ) );
      float v = pow( 1.0 - abs( 2.0 * n - 1.0 ), 11.0 ) + 0.4 * pow( 1.0 - abs( 2.0 * m - 1.0 ), 18.0 ), rim = exp( -( l - uR ) * 1.6 );
      vec3 lava = vec3( 0.05, 0.047, 0.022 ) * ( 0.35 + 1.3 * m ) + vec3( 0.62, 0.74, 0.07 ) * v * ( 0.75 + 0.25 * sin( uT * 0.8 + n * 9.0 ) ) + vec3( 0.2, 0.24, 0.02 ) * rim;
      gl_FragColor = vec4( mix( uWarn, lava, uOn ), mix( 0.45, 0.96, uOn ) );
    }`, transparent: true, depthWrite: false, toneMapped: false });
  const m = new T.Mesh(new T.RingGeometry(r0, r1, 128, 1), mt); m.rotation.x = -PI / 2; return m;
}

root.UWU_VFX = { TIME, EL, NOISE, SHAPE, SHAPE_VERT, shapeUniforms, shapeGeo, scorch, column, spikes, debris, lance, breath, cue: (f) => CUES[f.tint](f), comet, ball, wave, roar, moat, funnel };
})(window);
