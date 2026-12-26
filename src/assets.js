/* 內嵌的 GLB 模型（art/ 用 Blender 產生）：解析、貼圖、骨架。只支援 art/bake.py 寫出的格式。 */
(function (root) {
'use strict';
const T = root.THREE;
const COMP = { 5120: Int8Array, 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const cache = {}, pending = [], textures = [];

function bytes(name) {
  const el = document.getElementById('asset-' + name), s = atob(el.textContent.trim()), a = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  el.remove();
  return a;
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
