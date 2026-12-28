import * as THREE from 'three'
import { G, V, clamp, rnd } from './core.js'
import { Figure, castGeo } from './figure.js'
import { material, U } from '../engine/world.js'
// People made of wax who only sit there. One frozen figure, drawn many times; they can clap, and they can look at you.
const A = V(), B = V(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(1, 1, 1), UP = new THREE.Vector3(0, 1, 0)
export const SIT = { hips: [-.04, 0, 0], spine: [.04, 0, 0], chest: [.08, 0, 0], neck: [.06, 0, 0], head: [.06, 0, 0], uaL: [.22, -1, .30], faL: [.12, .10, 1], haL: [.0, .15, 1], uaR: [.22, -1, .30], faR: [.12, .10, 1], haR: [.0, .15, 1], th: [.12, -.06, 1], sn: [.02, -1, .02], drop: .50 }
export const SIT2 = { ...SIT, faL: [-.22, .16, 1], haL: [-.30, .3, 1], faR: [-.22, .16, 1], haR: [-.30, .3, 1] }
export function frozen(mesh, pose) {
  const f = new Figure(G.foePack, 'snuffer', mesh); f.noLegs = true; f.jit = 0; for (const k in pose) if (Array.isArray(pose[k])) f.pose[k] = pose[k].slice(); f.tail = 0; f.upper(); if (pose.th) for (const k of ['L', 'R']) { const s = k === 'L' ? 1 : -1; f.aim('th' + k, A.set(pose.th[0] * s, pose.th[1], pose.th[2])); f.aim('sn' + k, A.set(pose.sn[0] * s, pose.sn[1], pose.sn[2])) } f.b.hips.position.y = f.rest.hips.y - (pose.drop || 0); f.root.updateMatrixWorld(true); f.skeleton.update()
  const m = f.meshes[0]; const g = m.geometry, n = g.attributes.position.count, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { A.fromBufferAttribute(g.attributes.position, i); m.applyBoneTransform(i, A); A.toArray(p, i * 3) } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(p, 3)); o.setIndex(g.index); o.setAttribute('uv', g.attributes.uv); o.computeVertexNormals(); return { g: o, head: f.b.head.matrixWorld.clone(), chest: V().setFromMatrixPosition(f.b.chest.matrixWorld) }
}
const cache = {}
export class Crowd {
  constructor(list, o = {}) { // list: [{p, yaw, s}]
    const k = o.kind || 'sit'; const a = cache[k] ||= frozen(o.mesh || 'crowd', o.pose || SIT), b = cache[k + '2'] ||= frozen(o.mesh || 'crowd', o.pose2 || SIT2); if (!a.g.attributes.pos2) a.g.setAttribute('pos2', b.g.attributes.position); this.list = list.map((q, i) => ({ ...q, i, on: true, y: q.yaw, s: q.s || rnd(.94, 1.04), look: rnd(.4, 1) })); const n = list.length; this.clap = { value: 0 }; this.g = new THREE.Group()
    const mk = (g, m) => { const im = new THREE.InstancedMesh(g, m, n); im.frustumCulled = false; this.g.add(im); return im }; this.ms = [mk(a.g, material('blackwax', 'probe', { defines: { CLAP: 1 }, uniforms: { uClap: this.clap, uRough: { value: .34 } } }))]; for (const { g, mat } of castGeo(G.foePack, 'bell')) { const h = g.clone(); h.applyMatrix4(new THREE.Matrix4().makeTranslation(0, -.07, 0)); h.applyMatrix4(a.head); this.ms.push(mk(h, material(mat, 'probe', { side: THREE.DoubleSide }))) } this.head = V().setFromMatrixPosition(a.head)
    // bullets still find them
    const me = this; this.foe = { kind: 'crowd', puppet: true, awake: false, gone: false, pos: V(0, -90, 0), r: .1, h: .1, exp: 0, melt: 0, update() { }, remove() { this.gone = true; const i = G.foes.indexOf(this); if (i >= 0) G.foes.splice(i, 1) }, hitTest(o, d) { let best = null; for (const q of me.list) { if (!q.on) continue; for (const [y, r] of [[.75, .27], [1.12, .26], [1.42, .20]]) { A.set(q.p.x, q.p.y + y * q.s, q.p.z).sub(o); const t = A.dot(d); if (t < 0) continue; const e = A.lengthSq() - t * t; if (e < r * r && (!best || t < best.t)) best = { t: t - Math.sqrt(r * r - e), q, part: 'body' } } } if (best) { best.p = o.clone().addScaledVector(d, best.t); this.last = best.q } return best }, shot(dmg, dir, p) { const q = this.last; q.jolt = 1; me.onhit?.(q); if (dmg > 150) { me.shatter(q, dir); return 'kill' } return 'hard' } }; G.foes.push(this.foe); this.t = 0; this.place(true)
  }
  place(all) { for (const q of this.list) { if (!all && !q.dirty) continue; q.dirty = false; M.compose(A.copy(q.p), Q.setFromAxisAngle(UP, q.y), S.setScalar(q.on ? q.s : 1e-4)); for (const m of this.ms) m.setMatrixAt(q.i, M) } for (const m of this.ms) m.instanceMatrix.needsUpdate = true }
  shatter(q, dir) { q.on = false; q.dirty = true; this.place(); for (const y of [.6, 1.0, 1.4]) G.fx.shards(A.set(q.p.x, q.p.y + y, q.p.z), dir, 9, 4) ; G.au?.at('shatter', q.p, .9) }
  hide(q) { q.on = false; q.dirty = true; this.place() }
  // everyone turns a little, a few at a time, to watch
  update(dt, look) { this.t += dt; if (this.t < 1 / 12) return; const k = this.t; this.t = 0; let any = false; for (const q of this.list) { if (!q.on || Math.random() < .35) continue; let w = q.yaw; if (look) { let d = Math.atan2(look.x - q.p.x, look.z - q.p.z) - q.yaw; d = (d + Math.PI * 3) % (Math.PI * 2) - Math.PI; if (Math.abs(d) < 2.4) w = q.yaw + clamp(d, -.75, .75) * q.look } if (q.jolt) { w += q.jolt * .2; q.jolt = Math.max(0, q.jolt - k * 3) } const e = w - q.y; if (Math.abs(e) > .02) { q.y += clamp(e, -k * 1.6, k * 1.6); q.dirty = any = true } } if (any) this.place() }
  dispose() { for (const m of this.ms) m.dispose(); this.g.removeFromParent(); this.foe.remove() }
}
