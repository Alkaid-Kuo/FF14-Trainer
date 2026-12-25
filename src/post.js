/* 畫面後製：場景先畫到 HDR 畫布，再做泛光、調色，最後疊上名牌等介面圖層。 */
(function (root) {
'use strict';
const T = root.THREE;
const VS = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
const FS_DOWN = `uniform sampler2D tMap; uniform vec2 uPx; uniform float uFirst; varying vec2 vUv;
vec3 tap( vec2 o ) { return min( texture2D( tMap, vUv + o * uPx ).rgb, vec3( 40.0 ) ); }
float lum( vec3 c ) { return dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); }
vec3 karis( vec3 c ) { return c / ( 1.0 + lum( c ) * uFirst ); }
void main() {
  vec3 a = karis( tap( vec2( -1.0, -1.0 ) ) ), b = karis( tap( vec2( 1.0, -1.0 ) ) ), c = karis( tap( vec2( -1.0, 1.0 ) ) ), d = karis( tap( vec2( 1.0, 1.0 ) ) ), e = karis( tap( vec2( 0.0 ) ) );
  vec3 s = ( a + b + c + d ) * 0.2 + e * 0.2;
  if ( uFirst > 0.5 ) { s = s / max( 1.0 - lum( s ), 0.02 ); float l = max( s.r, max( s.g, s.b ) ); s *= smoothstep( 0.85, 2.0, l ); }
  gl_FragColor = vec4( s, 1.0 );
}`;
const FS_UP = `uniform sampler2D tMap; uniform vec2 uPx; uniform float uK; varying vec2 vUv;
void main() {
  vec3 s = texture2D( tMap, vUv ).rgb * 4.0;
  s += ( texture2D( tMap, vUv + vec2( uPx.x, 0.0 ) ).rgb + texture2D( tMap, vUv - vec2( uPx.x, 0.0 ) ).rgb + texture2D( tMap, vUv + vec2( 0.0, uPx.y ) ).rgb + texture2D( tMap, vUv - vec2( 0.0, uPx.y ) ).rgb ) * 2.0;
  s += texture2D( tMap, vUv + uPx ).rgb + texture2D( tMap, vUv - uPx ).rgb + texture2D( tMap, vUv + vec2( uPx.x, -uPx.y ) ).rgb + texture2D( tMap, vUv + vec2( -uPx.x, uPx.y ) ).rgb;
  gl_FragColor = vec4( s / 16.0 * uK, 1.0 );
}`;
// 低亮度幾乎照原色（預警圈、名牌不會變灰），高亮度才壓縮；再做一點對比、飽和與暗角
const FS_OUT = `uniform sampler2D tMap, tBloom; uniform float uBloom, uExposure, uContrast, uSat, uVig; uniform vec3 uShadow, uLight; varying vec2 vUv;
float hash( vec2 p ) { return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
vec3 shoulder( vec3 c ) {
  float p = max( c.r, max( c.g, c.b ) ); const float s = 0.72;
  if ( p < s ) return c;
  float d = 1.0 - s, n = 1.0 - d * d / ( p + d - s ); c *= n / p;
  return mix( c, vec3( n ), 1.0 - 1.0 / ( 0.12 * ( p - n ) + 1.0 ) );
}
void main() {
  vec3 c = texture2D( tMap, vUv ).rgb + texture2D( tBloom, vUv ).rgb * uBloom;
  vec2 q = vUv - 0.5; c *= uExposure * ( 1.0 - uVig * dot( q, q ) * 1.6 );
  c = pow( max( c, 0.0 ) / 0.2, vec3( uContrast ) ) * 0.2;
  float l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) );
  c *= mix( uShadow, uLight, smoothstep( 0.0, 0.6, l ) );
  c = max( mix( vec3( l ), c, uSat ), 0.0 );
  c = shoulder( c );
  c = mix( c * 12.92, 1.055 * pow( c, vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, c ) );
  gl_FragColor = vec4( c + ( hash( gl_FragCoord.xy ) - 0.5 ) / 255.0, 1.0 );
}`;
const UI_LAYER = 1;

class Post {
  constructor(renderer) {
    this.r = renderer; this.levels = [];
    const geo = new T.BufferGeometry();
    geo.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); geo.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
    this.quad = new T.Mesh(geo, null); this.quad.frustumCulled = false; this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const mk = (fs, u, add) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, blending: add ? T.AdditiveBlending : T.NoBlending });
    this.down = mk(FS_DOWN, { tMap: { value: null }, uPx: { value: new T.Vector2() }, uFirst: { value: 0 } });
    this.up = mk(FS_UP, { tMap: { value: null }, uPx: { value: new T.Vector2() }, uK: { value: 0.8 } }, true);
    this.out = mk(FS_OUT, { tMap: { value: null }, tBloom: { value: null }, uBloom: { value: 0.5 }, uExposure: { value: 1 }, uContrast: { value: 1.12 }, uSat: { value: 1.08 }, uVig: { value: 0.35 }, uShadow: { value: new T.Color(1, 1, 1) }, uLight: { value: new T.Color(1, 1, 1) } });
    this.black = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.black.needsUpdate = true;
  }
  /** 依畫布大小重建畫布。samples：反鋸齒取樣數。 */
  resize(w, h, samples, bloom) {
    const key = [w, h, samples, bloom].join(); if (key === this.key) return; this.key = key;
    if (this.main) { this.main.dispose(); for (const l of this.levels) l.dispose(); }
    this.main = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, samples, depthBuffer: true });
    this.levels = [];
    if (bloom) for (let i = 0, a = w >> 1, b = h >> 1; i < 6 && Math.min(a, b) > 8; i++, a >>= 1, b >>= 1) this.levels.push(new T.WebGLRenderTarget(a, b, { type: T.HalfFloatType, depthBuffer: false }));
  }
  pass(mt, target) { this.quad.material = mt; this.r.setRenderTarget(target); this.r.render(this.quad, this.cam); }
  render(scene, camera) {
    const r = this.r, info = r.info; info.autoReset = false; info.reset();
    camera.layers.set(0); r.setRenderTarget(this.main); r.clear(); r.render(scene, camera);
    r.autoClear = false;
    const u = this.out.uniforms;
    if (this.levels.length) {
      let src = this.main;
      this.levels.forEach((l, i) => { const d = this.down.uniforms; d.tMap.value = src.texture; d.uPx.value.set(1 / src.width, 1 / src.height); d.uFirst.value = i === 0 ? 1 : 0; this.pass(this.down, l); src = l; });
      for (let i = this.levels.length - 1; i > 0; i--) { const l = this.levels[i], d = this.up.uniforms; d.tMap.value = l.texture; d.uPx.value.set(1 / l.width, 1 / l.height); this.pass(this.up, this.levels[i - 1]); }
    }
    u.tMap.value = this.main.texture; u.tBloom.value = this.levels.length ? this.levels[0].texture : this.black;   // 畫布太小（還沒排版好）時沒有泛光層
    this.pass(this.out, null);
    // 名牌、頭頂標記：直接畫在最後的畫面上，不受泛光與調色影響
    const auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    camera.layers.set(UI_LAYER); r.render(scene, camera); camera.layers.set(0);
    r.shadowMap.autoUpdate = auto; r.autoClear = true;
  }
}
root.UWU_POST = { Post, UI_LAYER };
})(window);
