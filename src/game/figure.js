import * as THREE from 'three'
import { loadPack, geometry, material } from '../engine/world.js'
// Sculpted figures on simple skeletons. Feet are planted by solving the legs; the rest is posed like stop-motion.
const packs = {}
export async function loadCast(url = 'assets/chars.bin') { return packs[url] ||= await loadPack(url) }
const v = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), T1 = v(), T2 = v(), T3 = v(), Q1 = Q(), Q2 = Q(), UP = new THREE.Vector3(0, 1, 0), EU = new THREE.Euler()
const geoCache = {}
export function castGeo(pack, name) {
  return geoCache[name] ||= pack.head[name].map(r => { const g = geometry(r, pack.A, false); if (r.si) { g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(Uint16Array.from(pack.A(Uint8Array, r.si)), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(pack.A(Uint8Array, r.sw), 4, true)) } if (r.part) { const p = pack.A(Uint8Array, r.part); g.setAttribute('part', new THREE.BufferAttribute(Float32Array.from(p), 1)) } return { g, mat: r.mat } })
}
export function prop(pack, name, over = {}) { const G = new THREE.Group(); for (const { g, mat } of castGeo(pack, name)) { const m = new THREE.Mesh(g, over[mat] || material(mat, 'probe', { side: THREE.DoubleSide, defines: mat === 'brass' ? { BRASSY: 1 } : {} })); G.add(m) } return G }
export class Figure {
  constructor(pack, skel, mesh, o = {}) {
    this.root = new THREE.Group(); const def = pack.head._skel[skel]; this.def = def; this.b = {}; this.rest = {}; const bones = []
    def.forEach((d, i) => { const b = new THREE.Bone(); b.name = d.n; bones.push(b); this.b[d.n] = b; this.rest[d.n] = new THREE.Vector3(...d.at); if (d.p >= 0) { bones[d.p].add(b); b.position.copy(this.rest[d.n]).sub(this.rest[def[d.p].n]) } else { b.position.copy(this.rest[d.n]); this.root.add(b) } })
    this.root.updateMatrixWorld(true); this.skeleton = new THREE.Skeleton(bones); this.mats = []; this.meshes = []
    for (const { g, mat } of castGeo(pack, mesh)) { const uParts = { value: new Array(8).fill(1) }; const m = material(mat, 'probe', { defines: g.attributes.part ? { PARTS: 1 } : {}, uniforms: { uParts } }); const s = new THREE.SkinnedMesh(g, m); s.frustumCulled = false; s.bind(this.skeleton, new THREE.Matrix4()); this.root.add(s); this.mats.push(m); this.meshes.push(s); this.uParts ||= uParts }
    this.wq = {}; def.forEach(d => this.wq[d.n] = Q()); this.dir = {}; for (const k of ['L', 'R']) { this.dir['ua' + k] = this.rest['fa' + k].clone().sub(this.rest['ua' + k]).normalize(); this.dir['fa' + k] = this.rest['ha' + k].clone().sub(this.rest['fa' + k]).normalize(); this.dir['ha' + k] = this.dir['fa' + k].clone(); if (this.rest['th' + k]) { this.dir['th' + k] = this.rest['sn' + k].clone().sub(this.rest['th' + k]); this.dir['sn' + k] = this.rest['ft' + k].clone().sub(this.rest['sn' + k]); this.L1 = this.dir['th' + k].length(); this.L2 = this.dir['sn' + k].length(); this.dir['th' + k].normalize(); this.dir['sn' + k].normalize() } }
    this.hipY = this.rest.hips.y; this.pose = {}; this.tgt = {}; this.feet = { L: { p: v(), a: v(), b: v(), t: 1 }, R: { p: v(), a: v(), b: v(), t: 1 } }; this.stepT = Math.random(); this.vel = v(); this.lastP = v(); this.first = true; this.hipDrop = 0; this.phase = Math.random() * 9; this.jit = 0; this.scale = o.scale || 1; this.root.scale.setScalar(this.scale)
  }
  set(k, val) { for (const m of this.mats) if (m.uniforms[k]) m.uniforms[k].value = val }
  // bone rotation in body space
  rot(n, x = 0, y = 0, z = 0) { const d = this.def.find(q => q.n === n), p = d.p >= 0 ? this.wq[this.def[d.p].n] : null; Q1.setFromEuler(EU.set(x, y, z)); this.b[n].quaternion.copy(Q1); this.wq[n].copy(p ? p : Q2.identity()).multiply(Q1) }
  aim(n, dir, twist) { const d = this.def.find(q => q.n === n), p = this.wq[this.def[d.p].n]; Q1.setFromUnitVectors(this.dir[n], T3.copy(dir).normalize()); if (twist) { Q2.setFromAxisAngle(T3, twist); Q1.premultiply(Q2) } this.wq[n].copy(Q1); this.b[n].quaternion.copy(p).invert().multiply(Q1) }
  ease(P, k) { for (const n in P) { const t = P[n], c = this.pose[n] ||= t.slice(); for (let i = 0; i < t.length; i++) c[i] += (t[i] - c[i]) * k } }
  // upper body from a pose table: rotations for trunk, directions for arms
  upper() {
    const p = this.pose, j = this.jit, r = (n, d = [0, 0, 0]) => { const a = p[n] || d; this.rot(n, a[0] + j * Math.sin(this.phase * 7 + n.length), a[1] + j * Math.sin(this.phase * 5 + n.length * 2), a[2] || 0) }
    r('hips'); r('spine'); r('chest'); r('neck'); r('head'); for (const k of ['L', 'R']) { const s = k === 'L' ? 1 : -1; for (const n of ['ua', 'fa', 'ha']) { const a = p[n + k] || p[n] || [.3, -1, 0]; T1.set(a[0] * s, a[1], a[2]); T1.applyQuaternion(this.wq[n === 'ua' ? 'chest' : 'hips']); this.aim(n + k, T1, a[3] ? a[3] * s : 0) } if (this.b['tl' + k]) { const t = p.tl || [.0, 0, 0]; this.rot('tl' + k, t[0] - this.tail * .9, 0, s * (.04 + this.tail * .1)) } }
  }
  legs(dt, ground) {
    const R = this.root, sc = this.scale, sp = Math.hypot(this.vel.x, this.vel.z); const inv = Q2.copy(R.quaternion).invert(), hy = this.hipY * sc
    for (const k of ['L', 'R']) { const f = this.feet[k], o = this.feet[k === 'L' ? 'R' : 'L'], s = k === 'L' ? 1 : -1; const lead = .20 / (1 + sp * .1); T1.set(s * this.rest.thL.x * sc * 1.15, 0, .02).applyQuaternion(R.quaternion).add(R.position); T1.x += this.vel.x * lead; T1.z += this.vel.z * lead; T1.y = R.position.y
      if (this.first) { f.p.copy(T1); f.t = 1 }
      const e = f.p.distanceTo(T1), thr = .16 + sp * .10; if (f.t >= 1 && o.t >= .55 && e > thr && (e > o.p.distanceTo(T1) - .4)) { f.a.copy(f.p); f.t = 0 }
      if (f.t < 1) { f.t = Math.min(1, f.t + dt * (2.7 + sp * .8)); const q = f.t, q2 = q * q * (3 - 2 * q); f.b.copy(T1); f.p.lerpVectors(f.a, f.b, q2); f.p.y += Math.sin(q * Math.PI) * (.07 + sp * .035); if (q >= 1) this.onstep?.(f.p) } }
    this.first = false; const low = Math.max(Math.abs(this.feet.L.p.distanceTo(this.feet.R.p)) - .35, 0) * .16
    const bob = this.hipDrop + Math.min(low, .2); this.b.hips.position.y = this.rest.hips.y - bob; this.b.hips.position.x = (this.pose.off?.[0] || 0); this.b.hips.position.z = (this.pose.off?.[2] || 0)
    for (const k of ['L', 'R']) { const f = this.feet[k], h = T1.copy(this.rest['th' + k]).sub(this.rest.hips).applyQuaternion(this.wq.hips).add(this.b.hips.position); const t = T2.copy(f.p).sub(R.position).applyQuaternion(inv).multiplyScalar(1 / sc); t.y += this.rest.ftL.y; const d = t.sub(h); let L = d.length(); const mx = (this.L1 + this.L2) * .998; if (L > mx) { d.multiplyScalar(mx / L); L = mx } const c = (this.L1 * this.L1 + L * L - this.L2 * this.L2) / (2 * this.L1 * L), a = Math.acos(THREE.MathUtils.clamp(c, -1, 1)); const dn = d.clone().normalize(), ax = T3.set(1, 0, 0).applyQuaternion(this.wq.hips); const fw = v().crossVectors(ax, dn).normalize().negate(); if (fw.z < 0 && !this.back) fw.negate(); const kd = dn.clone().multiplyScalar(Math.cos(a)).addScaledVector(fw, Math.sin(a)); this.aim('th' + k, kd); const kn = kd.multiplyScalar(this.L1); this.aim('sn' + k, d.clone().sub(kn)); const p = this.wq['sn' + k]; const lift = f.t < 1 ? Math.sin(f.t * Math.PI) * .5 : 0; Q1.setFromEuler(EU.set(lift, 0, 0)); this.b['ft' + k].quaternion.copy(p).invert().multiply(Q1); this.wq['ft' + k].copy(Q1) }
  }
  update(dt, k = 1) {
    if (dt > 0) { T1.copy(this.root.position).sub(this.lastP).multiplyScalar(1 / dt); T1.y = 0; if (this.first || T1.length() > 14) T1.set(0, 0, 0); this.vel.lerp(T1, Math.min(1, dt * 10)) } this.lastP.copy(this.root.position); this.phase += dt; const sp = this.vel.length(); this.tail = THREE.MathUtils.lerp(this.tail || 0, Math.min(sp * .16, .7), Math.min(1, dt * 5))
    this.stepT += dt * 12 * k; if (this.stepT >= 1 || this.fresh === undefined) { this.stepT %= 1; this.fresh = 1; this.jit = (Math.random() - .5) * .022; this.ease(this.tgt, this.quick || .42); this.upper() } if (this.b.thL && !this.noLegs) this.legs(dt)
  }
}
export const POSES = {
  idle: { hips: [.02, 0, 0], spine: [.05, 0, 0], chest: [.10, 0, 0], neck: [.10, 0, 0], head: [.10, 0, 0], uaL: [.22, -1, .05], faL: [.10, -1, .25], haL: [.05, -1, .15], uaR: [.45, -1, .35], faR: [.18, -.25, 1], haR: [.1, -.35, 1] },
  walk: { hips: [.06, 0, 0], spine: [.10, 0, 0], chest: [.16, .08, 0], neck: [.05, 0, 0], head: [-.05, 0, 0], uaL: [.25, -1, -.15], faL: [.12, -1, .35], haL: [.0, -1, .2], uaR: [.5, -1, .4], faR: [.15, -.1, 1], haR: [.1, -.25, 1] },
  snuff: { hips: [-.04, 0, 0], spine: [-.10, 0, 0], chest: [-.12, .25, 0], neck: [-.15, 0, 0], head: [-.25, 0, 0], uaL: [.3, -1, .1], faL: [.2, -.8, .5], haL: [.1, -1, .2], uaR: [.25, .35, 1], faR: [.05, .7, 1], haR: [0, .6, 1] },
  notice: { hips: [0, 0, 0], spine: [-.03, 0, 0], chest: [-.05, 0, 0], neck: [0, 0, .12], head: [-.06, 0, .38], uaL: [.3, -1, 0], faL: [.35, -1, .2], haL: [.3, -.8, .3], uaR: [.5, -1, .2], faR: [.3, -.3, .9], haR: [.1, -.35, 1] },
  reach: { hips: [.10, 0, 0], spine: [.14, 0, 0], chest: [.18, 0, 0], neck: [-.08, 0, 0], head: [-.12, 0, 0], uaL: [.25, -.15, 1], faL: [-.05, .12, 1], haL: [-.05, -.15, 1], uaR: [.25, -.10, 1], faR: [-.05, .10, 1], haR: [-.05, -.2, 1] },
  wind: { hips: [-.04, -.25, 0], spine: [-.12, -.25, 0], chest: [-.16, -.45, 0], neck: [.05, .4, 0], head: [.12, .35, 0], uaL: [.45, -.5, .8], faL: [.1, .1, 1], haL: [0, .1, 1], uaR: [.75, .75, -.35], faR: [.25, 1, .15], haR: [.1, 1, .2] },
  strike: { hips: [.16, .3, 0], spine: [.25, .25, 0], chest: [.32, .5, 0], neck: [-.1, -.3, 0], head: [-.15, -.2, 0], uaL: [.5, -.9, -.4], faL: [.4, -.8, .1], haL: [.2, -1, 0], uaR: [-.05, -.35, 1], faR: [-.25, -.35, 1], haR: [-.2, -.5, 1] },
  hurt: { hips: [-.10, .12, 0], spine: [-.22, .1, .1], chest: [-.30, .2, .1], neck: [-.2, 0, .15], head: [-.3, 0, .25], uaL: [1, -.4, .1], faL: [.8, .2, .4], haL: [.5, .4, .3], uaR: [1, -.3, -.1], faR: [.9, .3, .2], haR: [.6, .4, .3] },
  melt: { hips: [.35, 0, .05], spine: [.35, 0, 0], chest: [.4, .1, .05], neck: [.3, 0, 0], head: [.35, 0, .2], uaL: [.3, -1, .5], faL: [.05, -.9, .5], haL: [0, -1, .2], uaR: [.35, -1, .45], faR: [.1, -.95, .4], haR: [0, -1, .2] },
  waltz: { hips: [0, 0, 0], spine: [-.04, 0, 0], chest: [-.10, .06, .04], neck: [-.04, 0, 0], head: [-.06, .28, 0], uaL: [1, -.05, .55], faL: [.42, .38, .85], haL: [.2, .2, 1], uaR: [.75, -.62, .65], faR: [-.55, -.12, 1], haR: [-.7, 0, .7] },
  waltzL: { hips: [0, 0, 0], spine: [-.08, 0, 0], chest: [-.16, .05, -.04], neck: [-.10, 0, 0], head: [-.16, .35, .06], uaR: [1, -.05, .55], faR: [.42, .42, .85], haR: [.2, .2, 1], uaL: [.55, -.10, 1], faL: [-.12, .30, 1], haL: [-.1, -.3, 1] },
  spin: { hips: [0, 0, 0], spine: [-.05, 0, .05], chest: [-.08, 0, .10], neck: [0, 0, 0], head: [.10, 0, -.12], uaL: [1, .22, .05], faL: [1, .06, .25], haL: [1, -.25, .2], uaR: [1, .02, -.05], faR: [1, -.05, .2], haR: [1, -.3, .2] },
  plug: { hips: [-.05, 0, 0], spine: [-.12, 0, 0], chest: [-.2, 0, 0], neck: [-.2, 0, 0], head: [-.35, 0, 0], uaL: [.15, .55, 1], faL: [-.05, .8, .8], haL: [-.1, .8, .5], uaR: [.15, .6, 1], faR: [-.05, .85, .8], haR: [-.1, .8, .5] },
}
