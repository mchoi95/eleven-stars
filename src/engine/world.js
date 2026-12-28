import * as THREE from 'three'
import { MeshBVH } from 'three-mesh-bvh'
import { gunzipSync } from 'fflate'
import MATS from '../materials.json'
import * as S from './shaders.js'
export const SURF = { stone: 0, shell: 1, wood: 2, cloth: 3, metal: 4, mirror: 5, water: 6, glass: 7, wax: 8, plaster: 9, ground: 10 }
const V4 = n => Array.from({ length: n }, () => new THREE.Vector4())
const px = (r, g, b, a = 255) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t }
const t3 = () => { const t = new THREE.Data3DTexture(new Uint8Array([0, 0, 0, 255]), 1, 1, 1); t.needsUpdate = true; return t }
// uniforms shared by every surface (one object, updated once a frame)
export const U = {
  uBO: { value: V4(S.NB) }, uBD: { value: V4(S.NB) }, uBC: { value: V4(S.NB) }, uBE: { value: V4(S.NB) }, uNB: { value: 0 },
  uSnuff: { value: V4(S.NS) }, uCandle: { value: 1 }, uTime: { value: 0 },
  uFlashP: { value: new THREE.Vector4() }, uFlashC: { value: new THREE.Color(1, .75, .45) }, uLanP: { value: new THREE.Vector4() }, uPtP: { value: new THREE.Vector4() }, uLanC: { value: new THREE.Color(1, .6, .28) },
  uOcc: { value: V4(S.NO) }, uNO: { value: 0 }, uFogC: { value: new THREE.Color(.020, .014, .010) }, uFogD: { value: .010 },
  uSkyU: { value: new THREE.Color(0, 0, 0) }, uSkyD: { value: new THREE.Color(0, 0, 0) }, uSun: { value: new THREE.Vector4(0, 1, 0, 0) }, uSunC: { value: new THREE.Color(0, 0, 0) },
  probeA: { value: t3() }, probeD: { value: t3() }, probeLo: { value: new THREE.Vector3() }, probeHi: { value: new THREE.Vector3(1, 1, 1) },
  tEnv: { value: null }, envLo: { value: new THREE.Vector3(-50, -50, -50) }, envHi: { value: new THREE.Vector3(50, 50, 50) }, envC: { value: new THREE.Vector3() }, uEnv: { value: 1 },
  uPlat: { value: 0 }, uRip: { value: V4(12) }, tRefl: { value: null }, uReflM: { value: new THREE.Matrix4() },
  uKick: { value: new THREE.Vector4(0, 0, 0, 0) }, uGunProj: { value: new THREE.Matrix4() }, uTime2: { value: 0 },
  tProj: { value: px(0, 0, 0) }, uProjO: { value: new THREE.Vector4() }, uProjD: { value: new THREE.Vector3(0, 0, 1) }, uProjK: { value: .4 }, uProjF: { value: 0 }, uProjP: { value: new THREE.Vector4(0, -99, 0, 0) },
}
const TL = new THREE.TextureLoader(), TC = {}
export const pending = new Set()
export function tex(url, srgb) {
  if (TC[url]) return TC[url]
  const p = new Promise(r => { TC[url] = TL.load(url, () => r(), undefined, () => { console.warn('missing texture', url); r() }) }); pending.add(p); p.then(() => pending.delete(p))
  const t = TC[url]; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t
}
const WHITE = px(255, 255, 255), FLATN = px(128, 128, 255)
export function material(name, kind = 'probe', o = {}) {
  const m = MATS[name]; if (!m) throw new Error('no material ' + name)
  const def = { ENVMAP: 1, ...(o.defines || {}) }; if (kind === 'lm') def.LM = 1; if (kind === 'vc') def.VC = 1
  const u = { ...U, tC: { value: WHITE }, tN: { value: FLATN }, uCol: { value: new THREE.Color(1, 1, 1) }, uRough: { value: m.rough ?? 1 }, uMetal: { value: m.metal ?? 0 }, uEmit: { value: new THREE.Color(...(m.emit || [0, 0, 0])).multiplyScalar(m.emitBake || 1) }, uUV: { value: 1 }, uAlpha: { value: 1 }, tLM: { value: o.lm || null } }
  if (m.tex) { def.TEX = 1; u.tC.value = tex('assets/tex/' + m.tex + '_c.webp', true); u.tN.value = tex('assets/tex/' + m.tex + '_n.webp'); if (m.metal) u.uMetal.value = m.metal }
  else u.uCol.value.setRGB(...m.color)
  if (m.cloth) def.CLOTH = 1; if (m.wax === 1) def.CANDLEWAX = 1; if (m.wax === 2) { def.WAX = 1; u.uMelt = { value: 0 }; u.uGlow = { value: 0 }; u.uHit = { value: 0 } } if (m.emit) def.FLICK = 1; if (m.pup) def.PUP = m.pup
  if (o.uniforms) Object.assign(u, o.uniforms)
  const mat = new THREE.ShaderMaterial({ uniforms: u, vertexShader: S.VERT, fragmentShader: S.FRAG, defines: def, side: o.side ?? (m.cloth ? THREE.DoubleSide : THREE.FrontSide), transparent: !!o.transparent, depthWrite: o.depthWrite ?? true })
  mat.name = name; return mat
}
const toWorld = p => new THREE.Vector3(p[0], p[2], -p[1])
export { toWorld }
async function fetchBuf(url, onp) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = new Uint8Array(await r.arrayBuffer()); return b[0] === 0x1f && b[1] === 0x8b ? gunzipSync(b) : b }
export async function loadPack(url) {
  const b = await fetchBuf(url); const dv = new DataView(b.buffer, b.byteOffset); const n = dv.getUint32(4, true); const head = JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + n))); const base = b.byteOffset + 8 + n
  const A = (T, [o, c]) => { const bytes = T.BYTES_PER_ELEMENT * c; return new T(b.buffer.slice(base + o, base + o + bytes)) }
  return { head, A }
}
function halfToFloat(a) { const f = new Float32Array(a.length); for (let i = 0; i < a.length; i++) f[i] = THREE.DataUtils.fromHalfFloat(a[i]); return f }
export function geometry(g, A, zup = true) {
  const q = A(Uint16Array, g.pos), n = g.n, p = new Float32Array(n * 3), nr = A(Int8Array, g.nrm), N = new Float32Array(n * 3)
  for (let i = 0; i < n; i++) { const x = g.lo[0] + q[i * 4] / 65535 * g.ext[0], y = g.lo[1] + q[i * 4 + 1] / 65535 * g.ext[1], z = g.lo[2] + q[i * 4 + 2] / 65535 * g.ext[2]; if (zup) { p[i * 3] = x; p[i * 3 + 1] = z; p[i * 3 + 2] = -y; N[i * 3] = nr[i * 4] / 127; N[i * 3 + 1] = nr[i * 4 + 2] / 127; N[i * 3 + 2] = -nr[i * 4 + 1] / 127 } else { p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z; for (let k = 0; k < 3; k++) N[i * 3 + k] = nr[i * 4 + k] / 127 } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(N, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(halfToFloat(A(Uint16Array, g.uv)), 2))
  if (g.uv1) geo.setAttribute('uv1', new THREE.BufferAttribute(A(Uint16Array, g.uv1), 2, true))
  if (g.col) { const c = A(Uint8Array, g.col), k = new Uint8Array(n * 3); for (let i = 0; i < n; i++) { k[i * 3] = c[i * 4]; k[i * 3 + 1] = c[i * 4 + 1]; k[i * 3 + 2] = c[i * 4 + 2] } geo.setAttribute('col', new THREE.BufferAttribute(k, 3, true)) }
  geo.setIndex(new THREE.BufferAttribute(A(g.i32 ? Uint32Array : Uint16Array, g.idx), 1)); return geo
}
export async function loadRoom(name, opt = {}) {
  const [{ head, A }, lm] = await Promise.all([loadPack('assets/rooms/' + name + '.bin'), opt.nolm ? null : new Promise(r => TL.load('assets/rooms/' + name + '.webp', r, undefined, () => r(null)))])
  const g = new THREE.Group(); g.name = name; const room = { name, group: g, marks: {}, flames: [], inst: {}, head, meshes: [] }
  if (lm) { lm.flipY = true; lm.generateMipmaps = false; lm.minFilter = THREE.LinearFilter; lm.needsUpdate = true }
  const cache = {}, mk = (m, k) => { const o = opt.mat?.(m, k) || {}; return cache[m + k] ||= material(m, k, { lm, ...o, defines: { ...opt.defs, ...o.defines } }) }
  for (const r of head.meshes) { const me = new THREE.Mesh(geometry(r, A), opt.special?.(r.mat, room) || mk(r.mat, r.kind === 'none' ? 'probe' : r.kind)); me.matrixAutoUpdate = false; me.frustumCulled = false; me.name = r.mat; g.add(me); room.meshes.push(me) }
  const M = new THREE.Matrix4(), C = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1), Ci = C.clone().invert()
  for (const it of head.inst) {
    const f = A(Float32Array, it.m), list = []
    for (let i = 0; i < it.count; i++) { M.set(...f.subarray(i * 12, i * 12 + 12), 0, 0, 0, 1); list.push(C.clone().multiply(M).multiply(Ci)) }
    const ms = it.geo.map(r => { const oo = opt.mat?.(r.mat, 'probe') || {}, mat = material(r.mat, 'probe', { ...oo, defines: { ...opt.defs, ...oo.defines, ...(opt.sway?.includes(it.name) ? { SWAY: 1 } : opt.inst?.[it.name] || {}) } }); const im = new THREE.InstancedMesh(geometry(r, A), mat, it.count); list.forEach((q, i) => im.setMatrixAt(i, q)); im.frustumCulled = false; im.name = it.name; g.add(im); return im })
    room.inst[it.name] = { meshes: ms, base: list }
  }
  for (const [k, v] of Object.entries(head.marks)) room.marks[k] = Array.isArray(v[0]) ? v.map(toWorld) : toWorld(v)
  room.lights = head.lights.map(l => ({ p: toWorld(l), w: l[3] }))
  if (head.flames.length) {
    const ig = new THREE.InstancedBufferGeometry(); ig.index = new THREE.BufferAttribute(new Uint16Array([0, 1, 2, 0, 2, 3]), 1); ig.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3))
    const f = new Float32Array(head.flames.length * 4); head.flames.forEach((q, i) => f.set([q[0], q[2], -q[1], q[3]], i * 4)); ig.setAttribute('iF', new THREE.InstancedBufferAttribute(f, 4)); ig.instanceCount = head.flames.length
    const fm = new THREE.Mesh(ig, new THREE.ShaderMaterial({ uniforms: U, vertexShader: S.FLAME_V, fragmentShader: S.FLAME_F, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, side: THREE.DoubleSide })); fm.frustumCulled = false; fm.renderOrder = 5; g.add(fm); room.flameMesh = fm
  }
  const pr = head.probe, D3 = o => { const t = new THREE.Data3DTexture(A(Uint8Array, o), ...pr.dim); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t }
  room.probe = { a: D3(pr.a), d: D3(pr.d), lo: new THREE.Vector3(...pr.lo), hi: new THREE.Vector3(...pr.hi) }
  // collision: bullets and bodies can see different things
  const cv = A(Float32Array, head.col.v), cs = A(Uint8Array, head.col.s); const sets = { shot: [[], []], move: [[], []] }
  for (let i = 0; i < cs.length; i++) { const who = cs[i] & 96, s = cs[i] & 31; for (const [k, bad] of [['shot', 64], ['move', 32]]) { if (who === bad) continue; for (let j = 0; j < 3; j++) { const o = i * 9 + j * 3; sets[k][0].push(cv[o], cv[o + 2], -cv[o + 1]) } sets[k][1].push(s) } }
  // extra solid boxes a room script asks for: [x, y, z, width, height, depth, surface]
  for (const [x, y, z, w, h, d, su = 2] of opt.solid || []) { const b = new THREE.BoxGeometry(w, h, d).toNonIndexed().translate(x, y, z), q = b.attributes.position.array; for (const k of ['shot', 'move']) { for (const v of q) sets[k][0].push(v); for (let i = 0; i < 12; i++) sets[k][1].push(su) } b.dispose() }
  for (const k of ['shot', 'move']) { const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(new Float32Array(sets[k][0]), 3)); const tri = Uint8Array.from(sets[k][1]); const bvh = new MeshBVH(ge, { indirect: true }); room[k] = { bvh, tri } }
  room.enter = () => { U.probeA.value = room.probe.a; U.probeD.value = room.probe.d; U.probeLo.value.copy(room.probe.lo); U.probeHi.value.copy(room.probe.hi); const lo = toWorld([pr.lo[0], pr.hi[1], pr.lo[2]]), hi = toWorld([pr.hi[0], pr.lo[1], pr.hi[2]]); U.envLo.value.copy(lo); U.envHi.value.copy(hi) }
  room.dispose = () => { g.traverse(o => { o.geometry?.dispose(); if (o.material) o.material.dispose() }); lm?.dispose(); room.probe.a.dispose(); room.probe.d.dispose() }
  return room
}
const _r = new THREE.Ray()
export function raycast(col, o, d, far = 200) { _r.origin.copy(o); _r.direction.copy(d); const h = col.bvh.raycastFirst(_r, THREE.DoubleSide, 0, far); if (!h) return null; const n = h.face.normal.clone(); if (n.dot(d) > 0) n.negate(); return { p: h.point.clone(), n, t: h.distance, s: col.tri[h.faceIndex] } }
const _t = new THREE.Vector3(), _c = new THREE.Vector3(), _b = new THREE.Box3(), _seg = new THREE.Line3()
// push a standing capsule out of walls; returns true when resting on something
export function capsule(col, pos, r, h, push) {
  _seg.start.set(pos.x, pos.y + r, pos.z); _seg.end.set(pos.x, pos.y + h - r, pos.z); let ground = false
  _b.setFromPoints([_seg.start, _seg.end]).expandByScalar(r)
  col.bvh.shapecast({ intersectsBounds: b => b.intersectsBox(_b), intersectsTriangle: tri => { const d = tri.closestPointToSegment(_seg, _t, _c); if (d < r) { const dep = r - d, n = _c.sub(_t); if (n.lengthSq() < 1e-10) return; n.normalize(); if (n.y > .55) { ground = true; const k = dep / n.y; _seg.start.y += k; _seg.end.y += k } else { n.y = 0; if (n.lengthSq() < 1e-6) return; n.normalize(); _seg.start.addScaledVector(n, dep); _seg.end.addScaledVector(n, dep); push?.add(n) } } } })
  pos.set(_seg.start.x, _seg.start.y - r, _seg.start.z); return ground
}

// loose candle flames that ride on something that moves: list of [x, y, z, size]
export function flames(list, sc = 1) { const ig = new THREE.InstancedBufferGeometry(); ig.index = new THREE.BufferAttribute(new Uint16Array([0, 1, 2, 0, 2, 3]), 1); ig.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); ig.setAttribute('iF', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(q => [q[0], q[1], q[2], q[3] * sc])), 4)); ig.instanceCount = list.length; const m = new THREE.Mesh(ig, new THREE.ShaderMaterial({ uniforms: { ...U, uK: { value: 1 } }, defines: { LOOSE: 1 }, vertexShader: S.FLAME_V, fragmentShader: S.FLAME_F, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, side: THREE.DoubleSide })); m.frustumCulled = false; m.renderOrder = 5; return m }
