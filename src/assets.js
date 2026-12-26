/* 內嵌的 GLB 模型（art/ 用 Blender 產生）：解析、貼圖、骨架。只支援 art/bake.py 寫出的格式。 */
(function (root) {
'use strict';
const T = root.THREE;
const COMP = { 5120: Int8Array, 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const cache = {}, pending = [], textures = [];

/** 解壓縮（RFC 1951 deflate）：src 從第 at 個位元組開始，解出剛好 size 個位元組。 */
const LEN = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LEN_X = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const DIST = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
function inflate(src, at, size) {
  const out = new Uint8Array(size); let k = 0, acc = 0, have = 0, last = 0;
  const bits = (n) => { while (have < n) { acc |= src[at++] << have; have += 8; } const v = acc & ((1 << n) - 1); acc >>>= n; have -= n; return v; };
  // 霍夫曼表：直接用接下來的 15 個位元查（值 << 4 | 碼長）
  const table = (lens) => {
    const count = new Uint16Array(16), next = new Uint16Array(16), t = new Uint16Array(32768);
    for (const l of lens) count[l]++;
    count[0] = 0; for (let i = 1, c = 0; i < 16; i++) { c = (c + count[i - 1]) << 1; next[i] = c; }
    lens.forEach((l, s) => { if (!l) return; let c = next[l]++, r = 0; for (let i = 0; i < l; i++) { r = r << 1 | c & 1; c >>= 1; } for (let i = r; i < 32768; i += 1 << l) t[i] = s << 4 | l; });
    return t;
  };
  const sym = (t) => { while (have < 15) { acc |= src[at++] << have; have += 8; } const e = t[acc & 32767]; acc >>>= e & 15; have -= e & 15; return e >> 4; };
  while (!last) {
    last = bits(1); const kind = bits(2);
    if (kind === 0) { at -= have >> 3; acc = have = 0; const n = src[at] | src[at + 1] << 8; out.set(src.subarray(at + 4, at + 4 + n), k); at += 4 + n; k += n; continue; }
    let lit, dist;
    if (kind === 1) { lit = table(Array.from({ length: 288 }, (_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8)); dist = table(new Array(30).fill(5)); }
    else {
      const nl = bits(5) + 257, nd = bits(5) + 1, nc = bits(4) + 4, cl = new Array(19).fill(0), all = [];
      for (let i = 0; i < nc; i++) cl[ORDER[i]] = bits(3);
      const ct = table(cl);
      while (all.length < nl + nd) { const s = sym(ct); if (s < 16) all.push(s); else for (let v = s === 16 ? all[all.length - 1] : 0, n = s === 16 ? 3 + bits(2) : s === 17 ? 3 + bits(3) : 11 + bits(7); n > 0; n--) all.push(v); }
      lit = table(all.slice(0, nl)); dist = table(all.slice(nl));
    }
    for (let s = sym(lit); s !== 256; s = sym(lit)) {
      if (s < 256) { out[k++] = s; continue; }
      const n = LEN[s - 257] + bits(LEN_X[s - 257]), d = sym(dist), from = DIST[d] + bits(d < 4 ? 0 : (d >> 1) - 1);
      for (let i = 0; i < n; i++, k++) out[k] = out[k - from];
    }
  }
  if (k !== size) throw new Error('素材解壓縮長度不符：' + k + ' / ' + size);
  return out;
}
/** build.py 的 pack()：每個字元 7 個位元；¡¢£¤ 代表空字元、換行、歸位、<。開頭 4 個位元組是原始長度，後面是壓縮內容。 */
const SAFE = { 0xA1: 0, 0xA2: 10, 0xA3: 13, 0xA4: 60 };
function bytes(name) {
  const el = document.getElementById('asset-' + name), s = el.textContent, n = s.length, a = new Uint8Array(Math.floor(n * 7 / 8));
  for (let i = 0, k = 0, acc = 0, have = 0; i < n; i++) {
    const c = s.charCodeAt(i); acc = (acc << 7 | (c < 128 ? c : SAFE[c])) & 0x3FFF; have += 7;
    if (have >= 8) { have -= 8; a[k++] = acc >> have; }
  }
  el.remove();
  return inflate(a, 4, a[0] | a[1] << 8 | a[2] << 16 | a[3] << 24);
}
/** WebP → 貼圖。圖片非同步解碼，解好之前先用一個灰點。 */
function image(data, srgb, repeat) {
  const t = new T.Texture(); t.flipY = false; t.anisotropy = 8;
  if (srgb) t.colorSpace = T.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping;
  textures.push(t);
  pending.push(createImageBitmap(new Blob([data], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).then((b) => { t.image = b; t.needsUpdate = true; }));
  return t;
}
function load(name) {
  if (cache[name]) return cache[name];
  const b = bytes(name), dv = new DataView(b.buffer), jl = dv.getUint32(12, true);
  const g = JSON.parse(new TextDecoder().decode(b.subarray(20, 20 + jl))), base = 28 + jl;
  const view = (i) => { const v = g.bufferViews[i]; return b.subarray(base + v.byteOffset, base + v.byteOffset + v.byteLength); };
  const attr = (i) => {
    const a = g.accessors[i], v = g.bufferViews[a.bufferView], C = COMP[a.componentType], n = SIZE[a.type], src = view(a.bufferView);
    const arr = new C(src.slice().buffer);
    if (v.byteStride && v.byteStride !== n * C.BYTES_PER_ELEMENT) return new T.InterleavedBufferAttribute(new T.InterleavedBuffer(arr, v.byteStride / C.BYTES_PER_ELEMENT), n, 0, !!a.normalized);
    return new T.BufferAttribute(arr, n, !!a.normalized);
  };
  const texs = {};
  const tex = (ref, srgb) => { const i = g.textures[ref.index].extensions.EXT_texture_webp.source; return texs[i] || (texs[i] = image(view(g.images[i].bufferView), srgb)); };
  const mats = (g.materials || []).map((m) => {
    const p = m.pbrMetallicRoughness, orm = tex(p.metallicRoughnessTexture), o = { map: tex(p.baseColorTexture, true), roughnessMap: orm, metalnessMap: orm, aoMap: orm, roughness: 1, metalness: 1, normalMap: tex(m.normalTexture), normalScale: new T.Vector2(1, -1) };
    if (m.emissiveTexture) { o.emissiveMap = tex(m.emissiveTexture, true); o.emissive = new T.Color(0xffffff); }
    if (m.doubleSided) o.side = T.DoubleSide;
    if (m.alphaMode === 'MASK') { o.alphaTest = 0.5; o.alphaToCoverage = true; }
    return { name: m.name, o };
  });
  const meshes = {};
  g.meshes.forEach((me, k) => {
    const node = g.nodes.find((n) => n.mesh === k);
    meshes[node.name] = me.primitives.map((p) => {
      const geo = new T.BufferGeometry(); geo.userData.shared = true;
      const set = (n, k2) => { if (p.attributes[k2] !== undefined) geo.setAttribute(n, attr(p.attributes[k2])); };
      set('position', 'POSITION'); set('normal', 'NORMAL'); set('uv', 'TEXCOORD_0'); set('skinIndex', 'JOINTS_0'); set('skinWeight', 'WEIGHTS_0');
      geo.setIndex(attr(p.indices)); geo.computeBoundingSphere();
      return { geo, mat: mats[p.material] };
    });
  });
  const joints = g.skins ? g.skins[0].joints.map((i) => ({ name: g.nodes[i].name, pos: g.nodes[i].translation, kids: g.nodes[i].children || [], node: i })) : [];
  return (cache[name] = { meshes, joints });
}
/** 建一份可動的模型：{ mesh, bones: { 名稱: Bone } }。材質由呼叫端決定。 */
function rigged(name, makeMat) {
  const a = load(name), prims = Object.values(a.meshes)[0], byNode = {}, bones = {}, list = [];
  for (const j of a.joints) { const b = new T.Bone(); b.name = j.name; b.position.fromArray(j.pos); bones[j.name] = b; byNode[j.node] = b; list.push(b); }
  for (const j of a.joints) for (const k of j.kids) byNode[j.node].add(byNode[k]);
  const root_ = list[0]; root_.updateMatrixWorld(true);
  const skel = new T.Skeleton(list), group = new T.Group(); group.add(root_);
  const mats = [];
  for (const p of prims) {
    const mt = makeMat(p.mat), m = new T.SkinnedMesh(p.geo, mt); mats.push(mt);
    m.bind(skel, new T.Matrix4()); m.castShadow = true; m.receiveShadow = true;
    m.boundingSphere = p.geo.boundingSphere.clone(); m.boundingSphere.radius *= 1.6;   // 動作會超出靜止時的範圍
    group.add(m);
  }
  return { group, bones, mats, skel };
}
/** 不會動的景物：n 份實例共用一次繪圖。 */
function instanced(name, n, makeMat) {
  const p = Object.values(load(name).meshes)[0][0], geo = p.geo.clone(); geo.deleteAttribute('skinIndex'); geo.deleteAttribute('skinWeight'); geo.userData.shared = true;
  return new T.InstancedMesh(geo, makeMat(p.mat), n);
}
/** 一次讀完所有模型與貼圖並等解碼完成（之後才建立的 Boss 不會拿到還沒解碼的黑貼圖）。 */
function ready() {
  for (const el of document.querySelectorAll('script[id^="asset-"]')) if (!el.id.startsWith('asset-g_')) load(el.id.slice(6));
  return Promise.all(pending);
}
root.UWU_ASSETS = { load, rigged, instanced, image, bytes, ready, textures, has: (n) => !!cache[n] || !!document.getElementById('asset-' + n) };
})(window);
