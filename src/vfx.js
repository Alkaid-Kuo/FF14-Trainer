/* 判定瞬間的特效（火柱、旋風、岩刺、魔力柱、地面餘燼、龍捲）：形狀與亮度都在著色器裡算，亮的地方會被泛光暈開。 */
(function (root) {
'use strict';
const T = root.THREE;
const PI = Math.PI;
const TIME = { value: 0 };

// deep：暗部；hot：亮部（大於 1 才會泛光）
const EL = {
  fire: { id: 0, deep: [0.7, 0.11, 0.0], hot: [2.6, 1.2, 0.08] },
  wind: { id: 1, deep: [0.10, 0.42, 0.46], hot: [1.5, 2.5, 2.6] },
  earth: { id: 2, deep: [0.34, 0.17, 0.07], hot: [2.6, 1.25, 0.4] },
  magic: { id: 3, deep: [0.45, 0.04, 0.26], hot: [1.9, 0.5, 1.7] },
};
const NOISE = `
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
      gl_FragColor = vec4( c * soft, 1.0 );
    }`,
    transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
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
    al = smoothstep( 0.18, 0.55, n + 0.45 - y * 1.05 );
  } else {
    n = vn( vec3( cos( a ) * uRep * 3.5, sin( a ) * uRep * 3.5, y * uTall * 0.16 - uT * 1.6 + uSeed ) );
    al = smoothstep( 0.42, 0.9, n ) * pow( 1.0 - y, 1.3 ) * 1.3;
  }
  float life = smoothstep( 0.0, 0.08, uK ) * pow( 1.0 - uK, 1.4 );
  float heat = clamp( n * 1.5 - 0.25 - y * 0.45 + ( 1.0 - uK ) * 0.15, 0.0, 1.0 );
  vec3 c = mix( uDeep, uHot, heat * heat );
  gl_FragColor = vec4( c * al * life * uA * smoothstep( 0.02, 0.55, vF ), 1.0 );
}`;
function columnMat(el, r, h) {
  const E = EL[el];
  return new T.ShaderMaterial({ uniforms: { uK: { value: 0 }, uT: TIME, uA: { value: el === 'fire' ? 0.42 : 0.8 }, uSeed: { value: Math.random() * 40 }, uTall: { value: h }, uRep: { value: Math.max(1.2, r * 0.9) }, uEl: { value: E.id }, uDeep: col(E.deep), uHot: col(E.hot) },
    vertexShader: COL_VERT, fragmentShader: COL_FRAG, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
}
function column(el, x, z, r, h) {
  const g = new T.Group(), mt = columnMat(el, r, h), a = new T.Mesh(COLUMN, mt), b = new T.Mesh(COLUMN, mt);   // 內外兩層，看起來才有厚度
  b.scale.set(0.55, 1.15, 0.55); b.rotation.y = 2; g.add(a, b); g.position.set(x, 0, z); g.renderOrder = 4;
  return { obj: g, update: (k) => { mt.uniforms.uK.value = k; const up = 1 - Math.pow(1 - Math.min(1, k * 4), 3); g.scale.set(r, Math.max(0.01, h * up), r); } };
}

/** 從地面竄出的岩刺：pts＝[[x, z, 大小]…]。geo、mat 用場景岩柱的。 */
function spikes(geo, mat, pts, h0) {
  const m = new T.InstancedMesh(geo, mat, pts.length), o = new T.Object3D(); m.castShadow = true; m.frustumCulled = false;
  const R = pts.map(() => [Math.random() * 0.12, (Math.random() - 0.5) * 0.7, Math.random() * PI * 2, (Math.random() - 0.5) * 0.7]);
  return { obj: m, update: (k) => {
    pts.forEach(([x, z, s], i) => {
      const [d, rx, ry, rz] = R[i], u = Math.max(0, Math.min(1, (k - d) / 0.12)), out = Math.max(0, (k - 0.55) / 0.45);
      const y = (1 - Math.pow(1 - u, 3)) * (1 - out * out);
      o.position.set(x, -h0 * s * (1 - y) - 0.05, z); o.rotation.set(rx, ry, rz); o.scale.set(s, s, s); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
  } };
}

/** 直線的風刃／光束：貼著地面往前掃的光流。 */
function lance(f, el) {
  const E = EL[el], len = f.len, w = f.w, g = new T.Group();
  const mt = new T.ShaderMaterial({ uniforms: { uK: { value: 0 }, uT: TIME, uLen: { value: len }, uDeep: col(E.deep), uHot: col(E.hot) },
    vertexShader: 'varying vec2 vQ; void main() { vQ = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: NOISE + `varying vec2 vQ; uniform float uK, uT, uLen; uniform vec3 uDeep, uHot;
    void main() {
      float x = vQ.x, y = vQ.y * 2.0 - 1.0, n = vf( vec3( x * uLen * 0.28 - uT * 9.0, y * 3.2, uT * 0.7 ) );
      float head = smoothstep( 0.0, 0.12, uK * 3.0 - x ), body = pow( max( 0.0, 1.0 - abs( y ) ), 1.3 );
      float al = head * body * pow( 1.0 - uK, 1.5 ) * smoothstep( 0.25, 0.8, n + body * 0.35 );
      gl_FragColor = vec4( mix( uDeep, uHot, clamp( n * body * 1.9, 0.0, 1.0 ) ) * al, 1.0 );
    }`, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
  for (const [ry, y, s] of [[0, 0.5, 1], [0.9, 1.0, 0.55], [-0.9, 1.0, 0.55]]) { const geo = new T.PlaneGeometry(len, w * s); geo.translate(len / 2, 0, 0); const m = new T.Mesh(geo, mt); m.rotation.x = -PI / 2 + ry; m.position.y = y; g.add(m); }
  g.position.set(f.x, 0, f.z); g.rotation.y = f.rot - PI / 2; g.renderOrder = 4;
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

root.UWU_VFX = { TIME, EL, NOISE, SHAPE, SHAPE_VERT, shapeUniforms, shapeGeo, scorch, column, spikes, lance, funnel };
})(window);
