/* 3D 模型共用的材質掛勾（輪廓光、網點淡出），以及兩個用基本幾何就夠的物件（晶塊、以太炸彈）。
   其他模型是 art/ 用 Blender 產生的 GLB，由 rigs.js 載入後加進 UWU_MODELS。
   模型正面朝 +z（與模擬的 rot = 0 一致）；腳底在 y = 0。 */
(function (root) {
'use strict';
const T = root.THREE;

const RIM = { value: new T.Color(0xffffff) };
// 著色器掛勾：輪廓光（rim）＋網點淡出（材質的 userData.fade.value，1＝完整）
const BAYER = `uniform float uFade;
float bayer2( vec2 a ) { a = floor( a ); return fract( a.x * 0.5 + a.y * a.y * 0.75 ); }
float bayer4( vec2 a ) { return bayer2( 0.5 * a ) * 0.25 + bayer2( a ); }
`;
/** o.rim：輪廓光強度（預設 0.22）。o.swap：'bgr'、'gbr'，貼圖的顏色對調（藍色伊弗利特、黃色迦樓羅分身用同一份貼圖）。 */
function hook(mt, rim, o) {
  const swap = o && o.swap, rimK = (o && o.rim) || 0.22;
  mt.userData.fade = { value: 1 };
  mt.onBeforeCompile = (sh) => {
    sh.uniforms.uFade = mt.userData.fade;
    let f = BAYER + sh.fragmentShader.replace('void main() {', 'void main() {\nif ( uFade < 0.999 && bayer4( gl_FragCoord.xy ) + 0.03 > uFade ) discard;');
    if (mt.side === T.DoubleSide && mt.alphaTest > 0) f = f.replace('#include <normal_fragment_begin>', T.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'));   // 頭髮與臉：背面不翻法線，輪廓邊才不會冒出亮點
    if (mt.alphaToCoverage) f = '#undef OPAQUE\n' + f.replace('#include <alphatest_fragment>', 'diffuseColor.a = saturate( ( diffuseColor.a - 0.5 ) / max( fwidth( diffuseColor.a ), 0.0001 ) + 0.5 ); if ( diffuseColor.a < 0.01 ) discard;');   // 睫毛、眉毛的邊緣用多重取樣抹平
    if (rim) f = f.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ vec3 vv = normalize( vViewPosition ); float nv = dot( normal, vv ); if ( nv < 0.12 ) normal = normalize( normal + vv * ( 0.12 - nv ) ); }');   // 平滑法線在輪廓上會背對鏡頭，反光算出來是一圈白點
    if (rim) { sh.uniforms.uRim = RIM; f = 'uniform vec3 uRim;\n' + f.replace('#include <opaque_fragment>', 'outgoingLight += uRim * pow( 1.0 - saturate( dot( normal, normalize( vViewPosition ) ) ), 3.0 ) * ' + rimK.toFixed(2) + ';\n#include <opaque_fragment>'); }
    if (swap) f = f.replace('#include <map_fragment>', '#include <map_fragment>\n' + (swap === 'gbr' ? 'if ( diffuseColor.g > diffuseColor.r ) ' : '') + 'diffuseColor.rgb = diffuseColor.' + swap + ';').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance = totalEmissiveRadiance.' + swap + ';');
    sh.fragmentShader = f;
  };
  mt.customProgramCacheKey = () => (mt.side === T.DoubleSide && mt.alphaTest > 0 ? 'two' : '') + (rim ? 'rim' + rimK : 'fade') + (swap || '');
  return mt;
}
const glowMat = (color, intensity, o) => hook(new T.MeshStandardMaterial(Object.assign({ color, emissive: color, emissiveIntensity: intensity, roughness: 0.4 }, o || {})), false);

/** 整隻淡出（0～1）：用網點鏤空，不會看到身體裡面的零件，也不用排序。 */
function setFade(m, k) { for (const x of m.fades) x.userData.fade.value = k; }

function shard() {
  const mats = { c: glowMat(0xffd34d, 1.4, { metalness: 0.4 }) };
  const group = new T.Group(), float = new T.Group(), o = new T.Mesh(new T.OctahedronGeometry(0.55), mats.c);
  o.position.y = 1.3; o.castShadow = true; float.add(o); group.add(float);
  return { group, float, mats, kind: 'shard' };
}
/** P5 以太球：先是紫色半透明的泡泡，之後變成黑球、紫色邊（ripe：0～1）。 */
function darkorb() {
  const basic = (o) => new T.MeshBasicMaterial(Object.assign({ transparent: true, depthWrite: false }, o));
  const mats = { bubble: glowMat(0xa060ff, 0.9, { transparent: true, opacity: 0.4, depthWrite: false }), core: basic({ color: 0x07030c, depthWrite: true }), rim: basic({ color: 0xb45cff, side: T.BackSide, blending: T.AdditiveBlending, toneMapped: false }) };
  const group = new T.Group(), float = new T.Group(), ball = new T.SphereGeometry(1, 32, 20); group.add(float);
  const core = new T.Mesh(ball, mats.core), rim = new T.Mesh(ball, mats.rim), bubble = new T.Mesh(ball, mats.bubble); core.scale.setScalar(0.86); rim.scale.setScalar(1.02); bubble.scale.setScalar(0.95);
  float.add(core, rim, bubble); float.position.y = 1.4;
  const ripe = (k) => { mats.core.opacity = k; core.visible = k > 0.02; mats.rim.opacity = k; mats.bubble.opacity = 0.42 * (1 - k * 0.92); };
  return { group, float, mats, ripe, kind: 'darkorb' };
}
/** 以太炸彈：浮空的紫色能量球（外殼半透明）。 */
function orb() {
  const mats = { core: glowMat(0xc27aff, 2.6, { transparent: true, opacity: 0.95 }), shell: glowMat(0x8a4ad8, 0.9, { transparent: true, opacity: 0.3, depthWrite: false }) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  float.add(new T.Mesh(new T.SphereGeometry(0.5, 24, 16), mats.core));
  float.add(new T.Mesh(new T.SphereGeometry(0.95, 32, 20), mats.shell));
  float.position.y = 1.4;
  return { group, float, mats, kind: 'orb' };
}

root.UWU_MODELS = { hook, RIM, setFade, shard, orb, darkorb };
})(window);
