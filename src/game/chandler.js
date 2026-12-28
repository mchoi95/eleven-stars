import * as THREE from 'three'
import { G, V, clamp, rnd, damp } from './core.js'
import { Figure, prop } from './figure.js'
import { flames, U, material } from '../engine/world.js'
import { live } from './beams.js'
import { throwWax, spit, ring } from './foes.js'
// The man who keeps the dark. Half candle, half chandelier, hung in the well under the stars.
const A = V(), B = V(), C = V(), UP = V(0, 1, 0), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), S = 4.2, SB = 3.4
const turn = (a, b, k) => { const d = (b - a + Math.PI * 3) % (Math.PI * 2) - Math.PI; return a + clamp(d, -k, k) }
const P = {
  hang: { hips: [.02, 0, 0], spine: [.04, 0, 0], chest: [.06, 0, 0], neck: [.12, 0, 0], head: [.16, 0, 0], uaL: [1, -.55, .25], faL: [.55, -.55, .75], haL: [.2, -.8, .6], uaR: [1, -.55, .25], faR: [.55, -.55, .75], haR: [.2, -.8, .6] },
  low: { hips: [.10, 0, 0], spine: [.22, 0, 0], chest: [.26, 0, 0], neck: [.35, 0, 0], head: [.42, 0, .08], uaL: [.45, -1, .2], faL: [.15, -1, .25], haL: [.05, -1, .1], uaR: [.45, -1, .2], faR: [.15, -1, .25], haR: [.05, -1, .1] },
  up: { hips: [-.05, 0, 0], spine: [-.12, 0, 0], chest: [-.15, 0, 0], neck: [-.35, 0, 0], head: [-.50, 0, 0], uaL: [.9, -.6, .3], faL: [.5, -.4, .8], haL: [.2, -.3, 1], uaR: [.9, -.6, .3], faR: [.5, -.4, .8], haR: [.2, -.3, 1] },
  raise: { hips: [-.12, 0, 0], spine: [-.20, 0, 0], chest: [-.22, 0, 0], neck: [.1, 0, 0], head: [.25, 0, 0], uaL: [.45, 1, .1], faL: [.0, 1, .15], haL: [-.1, .8, .6], uaR: [.45, 1, .1], faR: [.0, 1, .15], haR: [-.1, .8, .6] },
  slam: { hips: [.42, 0, 0], spine: [.38, 0, 0], chest: [.34, 0, 0], neck: [-.35, 0, 0], head: [-.45, 0, 0], uaL: [.15, -.62, 1], faL: [-.05, -.66, 1], haL: [0, -.4, 1], uaR: [.15, -.62, 1], faR: [-.05, -.66, 1], haR: [0, -.4, 1] },
  wind: { hips: [.10, .5, 0], spine: [.10, .3, .05], chest: [.12, .3, .05], neck: [0, -.4, 0], head: [0, -.5, 0], uaL: [.9, -.5, .2], faL: [.5, -.6, .7], haL: [.2, -.6, .8], uaR: [1, .05, -.35], faR: [1, .0, -.2], haR: [1, -.1, 0] },
  sweep: { hips: [.18, 0, -.12], spine: [.18, 0, -.14], chest: [.16, 0, -.14], neck: [-.1, .3, .1], head: [-.05, .4, .1], uaL: [.9, -.3, .2], faL: [.6, -.3, .7], haL: [.2, -.4, .9], uaR: [1, -.38, .12], faR: [1, -.40, .06], haR: [1, -.12, .1] },
  burn: { hips: [-.10, .1, 0], spine: [-.22, .1, .08], chest: [-.28, .15, .1], neck: [-.2, 0, .1], head: [-.25, .2, .2], uaL: [.5, .15, 1], faL: [-.65, .75, .5], haL: [-.7, .6, .1], uaR: [.6, .25, 1], faR: [-.6, .8, .45], haR: [-.7, .6, .1] },
  rain: { hips: [-.08, 0, 0], spine: [-.12, 0, 0], chest: [-.15, 0, 0], neck: [-.2, 0, 0], head: [-.3, 0, 0], uaL: [1, .45, .2], faL: [.7, 1, .1], haL: [.4, .8, .4], uaR: [1, .45, .2], faR: [.7, 1, .1], haR: [.4, .8, .4] },
}
export class Chandler {
  constructor(room) {
    this.kind = 'boss'; this.pos = V(0, -11, 0); this.vel = V(); this.r = 1.5; this.h = 5.7; this.melt = 0; this.exp = 0; this.awake = true; this.puppet = true; this.noBlock = true; this.hp = 1; this.t = 0; this.yaw = 0; this.hit = 0; this.st = 'script'; this.stT = 0; this.id = Math.random(); this.lean = 0; this.toY = -11; this.look = null; this.cool = 3; this.plugC = 2; this.phase = 1; this.k = 1; this.lev = 1
    this.f = new Figure(G.chandPack, 'chandler', 'chandler', { scale: S }); this.f.noLegs = true; this.f.quick = .22; this.pose('low'); this.base = prop(G.chandPack, 'chandbase'); this.base.scale.setScalar(SB)
    const rh = this.f.rest.head, cr = prop(G.chandPack, 'crown'); const cg = this.crown = new THREE.Group(); cg.add(cr); cg.position.set(-rh.x, 1.335 - rh.y, .02 - rh.z); this.f.b.head.add(cg); this.fc = flames(G.chandPack.head._crown.map(p => [...p, .55]), S); cg.add(this.fc); this.fb = flames(G.chandPack.head._base.map(p => [...p, .62]), SB); this.base.add(this.fb)
    const lg = new THREE.TorusGeometry(.10, .024, 6, 12); lg.scale(.62, 1.25, 1); this.chain = new THREE.InstancedMesh(lg, material('ironrib', 'probe'), 90); this.chain.frustumCulled = false; this.g = new THREE.Group(); this.g.add(this.f.root, this.base, this.chain); G.scene.add(this.g); this.top = room.marks.apex.y; G.foes.push(this); this.chainY = 99; const self = (o, k) => o.traverse(q => { if (q.isMesh && q.material.defines && !q.material.defines.LOOSE) { q.material.defines.SELF = k; q.material.needsUpdate = true } }); self(this.f.root, 9); self(cr, 14); self(this.base, 40); this.update(.001)
  }
  pose(n, q) { this.f.tgt = P[n]; this.pn = n; if (q) this.f.quick = q }
  go(s) { this.st = s; this.stT = 0; this.did = false }
  get soft() { return this.melt > .2 }
  hand(k, o = V()) { return o.setFromMatrixPosition(this.f.b['ha' + k].matrixWorld) }
  head(o = V()) { return o.setFromMatrixPosition(this.f.b.head.matrixWorld) }
  // which way to point an arm so that it reaches for a spot in the room
  point(k, p) { const s = k === 'L' ? 1 : -1, sh = A.setFromMatrixPosition(this.f.b['ua' + k].matrixWorld); B.copy(p).sub(sh).normalize().applyAxisAngle(UP, -this.yaw); const t = { ...P.up }; for (const n of ['ua', 'fa', 'ha']) t[n + k] = [B.x * s + (n === 'ua' ? .12 : 0), B.y, B.z]; this.f.tgt = t; this.pn = 'point' }
  update(dt) {
    this.t += dt; this.stT += dt; this.hit = Math.max(0, this.hit - dt * 5); const f = this.f, Pl = G.pl, P0 = Pl?.pos || V(0, 0, 5)
    // daylight
    if (this.exp > 0 && !this.numb) { this.melt = Math.min(1, this.melt + Math.min(this.exp, 2) * dt * .62); if (!this.siz) { this.siz = true; G.au?.at('sizzle', this.head(C), .9, { ch: 'sizB', ref: 7 }) } for (let i = 0; i < 2; i++) if (Math.random() < dt * 22) G.fx.spr.add({ p: C.set(rnd(-1.4, 1.4), this.pos.y + rnd(2, 5.4), rnd(-1.4, 1.4)), v: V(0, rnd(.6, 1.5), 0), s: .4, grow: 1.4, T: rnd(.7, 1.5), k: 0, c: [.42, .36, .30], al: .55 }) } else { this.siz = false; if (!this.keepSoft) this.melt = Math.max(0, this.melt - dt * .30) }
    this.pos.y = damp(this.pos.y, this.toY, this.rate || 1.1, dt); this.brain(dt, P0)
    const w = this.look || P0; if (this.turnK !== 0) this.yaw = turn(this.yaw, Math.atan2(w.x - this.pos.x, w.z - this.pos.z), (this.turnK ?? 1.5) * dt)
    this.lean = damp(this.lean, this.leanTo || 0, 5, dt); const sw = Math.sin(this.t * .55) * .10; f.root.position.set(Math.sin(this.yaw) * this.lean + sw, this.pos.y + Math.sin(this.t * .8) * .07, Math.cos(this.yaw) * this.lean + sw * .6); f.root.rotation.set(0, this.yaw, Math.sin(this.t * .55 + 1) * .015); this.base.position.set(sw * .7, f.root.position.y, sw * .4); this.base.rotation.set(Math.cos(this.t * .6) * .012, this.t * .02, Math.sin(this.t * .5) * .012)
    f.set('uMelt', clamp(this.melt, 0, 1) * .75); f.set('uGlow', clamp(this.exp * .35, 0, .6) + this.melt * .25); f.set('uHit', this.hit); f.update(dt); if (dt > .002) this.g.updateMatrixWorld(true)
    const y0 = this.base.position.y + 1.88 * SB; if (Math.abs(y0 - this.chainY) > .01) { this.chainY = y0; const n = Math.min(90, Math.max(0, Math.ceil((this.top - y0) / .2))); for (let i = 0; i < 90; i++) this.chain.setMatrixAt(i, i < n ? M.compose(A.set(0, y0 + i * .2, 0), Q.setFromAxisAngle(UP, i % 2 ? 1.57 : 0), B.set(1, 1, 1)) : M.makeScale(0, 0, 0)); this.chain.instanceMatrix.needsUpdate = true }
    this.lev = damp(this.lev, this.levTo ?? 1, 1.2, dt); this.fc.material.uniforms.uK.value = this.lev; this.fb.material.uniforms.uK.value = this.levB ?? this.lev; U.uPtP.value.set(f.root.position.x + Math.sin(this.yaw) * .8, this.pos.y + 6.6, f.root.position.z + Math.cos(this.yaw) * .8, (this.lev * (.93 + .07 * Math.sin(this.t * 9) * Math.sin(this.t * 5.7)) * (13 + 9 * (this.levB ?? this.lev))) * clamp(1 + (this.pos.y + 1) / 5, 0, 1))
  }
  brain(dt, P0) {
    const f = this.f, Pl = G.pl; if (this.st === 'script') return; const H = G.help || 0, R = Math.hypot(P0.x, P0.z); this.cool -= dt; this.plugC -= dt
    switch (this.st) {
      case 'hang': this.turnK = 1.5; this.leanTo = 0; this.look = null; if (this.pn !== 'hang') this.pose('hang', .22)
        if (this.exp > 0 && this.melt > .22 && this.burnt < this.t) { this.burnt = this.t + 7; this.go('burn'); G.au?.at('groan', this.head(C), 1, { ref: 8, rate: .8 }); this.onburn?.(); break }
        if (this.cool < 0 && this.melt < .8) { const c = this.last, L = this.phase === 1 ? ['slam', 'slam', 'rain'] : ['slam', 'sweep', 'rain', 'sweep']; let n = L[Math.floor(Math.random() * L.length)]; if (n === c) n = L[Math.floor(Math.random() * L.length)]; if (R > 8.2 && n === 'slam') n = 'rain'; this.last = n; this.go(n); break }
        if (this.plugC < 0) { const s = this.pick?.(); if (s) { this.tar = s; this.go('plug'); break } this.plugC = 1.5 } break
      case 'burn': this.turnK = .3; this.leanTo = -.4; if (this.pn !== 'burn') this.pose('burn', .55); if (this.stT > 2.5 + H) { this.plugC = Math.min(this.plugC, .1 + H * .8); this.cool = 1.6 + H; this.go('hang') } break
      case 'plug': { const s = this.tar; if (!s?.hole || s.hole.dead) { this.plugC = .8; this.go('hang'); break } this.look = s.p; this.turnK = 3; this.f.quick = .35; const side = ((s.p.x) * Math.cos(this.yaw) - s.p.z * Math.sin(this.yaw)) > 0 ? 'L' : 'R'; if (this.stT < .95) this.point(side, s.p); if (!this.did && this.stT > .85) { this.did = true; const h = this.hand(side); throwWax(h, s.hole, 2.4); G.au?.at('throw', h, .9, { ref: 7 }) } if (this.stT > 1.25) { this.plugC = this.plugT || 5; this.cool = Math.max(this.cool, .5); this.go('hang') } break }
      case 'slam': if (this.stT < 1.0 + H * .3) { if (this.pn !== 'raise') { this.pose('raise', .26); G.au?.at('chain', this.head(C), .8, { ref: 8 }); this.warn?.() } this.turnK = 2.0; this.leanTo = -.3 } else { this.turnK = 0; this.leanTo = .85; if (this.pn !== 'slam') this.pose('slam', .85); if (!this.did && this.stT > 1.24 + H * .3) { this.did = true; const r = 5.9, q = V(Math.sin(this.yaw) * r, 0, Math.cos(this.yaw) * r); G.au?.at('bigslam', q, 1, { ref: 7 }); G.au?.at('toll', q, .7, { ref: 7 }); G.fx.bump(.8); G.fx.spk.burst(q, UP, 34, 8, [1, .6, .2], 1, .7); G.fx.puff(q, UP, [.3, .26, .22], .5, 6); ring(q, 9, 7.6); if (Math.hypot(P0.x - q.x, P0.z - q.z) < 2.0) Pl.hurt(26, q) } if (this.stT > 2.4) { this.cool = this.rest(); this.go('hang') } } break
      case 'sweep': { const T0 = 1.05 + H * .3, T1 = 1.7; if (this.stT < T0) { if (this.pn !== 'wind') { this.pose('wind', .28); G.au?.at('groan', this.head(C), .9, { ref: 8, rate: 1.15 }); this.warn?.(); this.sd = Math.random() < .5 ? 1 : -1 } this.turnK = 2.2; this.leanTo = 0; this.y0 = this.yaw } else { if (this.pn !== 'sweep') { this.pose('sweep', .7); G.au?.at('dash', this.head(C), 1, { ref: 8, rate: .5 }) } this.turnK = 0; this.leanTo = .2; const k = clamp((this.stT - T0) / T1, 0, 1), e = k * k * (3 - 2 * k); this.yaw = this.y0 + Math.PI * .1 + e * Math.PI * 1.75; const h = this.hand('R', C), a = Math.atan2(h.x, h.z), pa = Math.atan2(P0.x, P0.z); const d = Math.abs((pa - a + Math.PI * 3) % (Math.PI * 2) - Math.PI); const rr = Math.hypot(h.x, h.z); if (Math.random() < dt * 40) G.fx.spk.burst(V(h.x, Math.max(h.y - .5, .2), h.z), UP, 2, 3, [1, .5, .15]); if (k > .04 && k < .97 && d * R < .85 && R < rr + 1.0 && !(Pl.inv > 0)) Pl.hurt(22, h.clone().setY(0)); if (k >= 1) { this.cool = this.rest(); this.go('hang') } } break }
      case 'rain': if (this.pn !== 'rain') { this.pose('rain', .3); G.au?.at('meltdown', this.head(C), .7, { ref: 8 }); this.n = 0 } this.turnK = 1; if (this.stT > .9 + this.n * .22 && this.n < (this.phase > 1 ? 10 : 7) - H * 3) { this.n++; const h = this.hand(this.n % 2 ? 'L' : 'R'); const v = Pl.vel || V(), q = this.n % 3 ? V(P0.x + v.x * .8 + rnd(-1.6, 1.6), 0, P0.z + v.z * .8 + rnd(-1.6, 1.6)) : V(P0.x, 0, P0.z); spit(h, q); G.au?.at('spit', h, .6, { ref: 6 }) } if (this.stT > 3.4) { this.cool = this.rest(); this.go('hang') } break
    }
  }
  rest() { return rnd(1.5, 2.6) * (this.phase === 1 ? 1.25 : this.phase === 2 ? 1 : .85) * (1 + (G.help || 0) * .8) }
  hitTest(o, d) { let best = null; const s = (p, r, part) => { C.copy(p).sub(o); const t = C.dot(d), q = C.lengthSq() - t * t; if (q > r * r || t < 0) return; const k = t - Math.sqrt(r * r - q); if (!best || k < best.t) best = { t: k, p: o.clone().addScaledVector(d, k), part } }; const b = this.f.b, w = (n, y = 0) => A.setFromMatrixPosition(b[n].matrixWorld).add(B.set(0, y, 0)); s(w('head', .75), .82, 'head'); s(w('chest', .2), 1.0, 'body'); s(w('spine', .2), .95, 'body'); s(w('hips', 0), 1.0, 'body'); for (const k of 'LR') { s(w('fa' + k), .42, 'arm'); s(w('ha' + k), .42, 'arm'); s(w('ua' + k), .5, 'arm') } return best }
  shot(dmg, dir, p, part) {
    this.hit = 1; if (this.numb) return 'hard'; if (!this.soft) { G.fx.shards(p, dir.clone().negate(), 2, 3, 'pale', .7); this.onhard?.(); return 'hard' } const n = Math.min(dmg, 130) * (part === 'head' ? 1.5 : part === 'arm' ? .7 : 1); this.hp = Math.max(this.hp - n, this.floor || 0); G.fx.shards(p, dir.clone().negate(), 7, 4.5, 'pale', 1.3); G.fx.spk.burst(p, dir.clone().negate(), 8, 5, [1, .6, .2]); if (this.hp <= 0 && !this.down) { this.down = true; this.ondown?.() } return 'soft'
  }
  remove() { this.gone = true; G.scene.remove(this.g); const i = G.foes.indexOf(this); if (i >= 0) G.foes.splice(i, 1); U.uPtP.value.w = 0; G.au?.stop('sizB') }
}
