import { G, V, wait, until, tween, each, rnd, U, THREE, Snuffer, near, alive, darken, resetSnuff, rise, go, turnTo, nearestHole, heat, live, flat } from './kit.js'
import { trace } from '../game/beams.js'
const HORN = V(0, 6.5, -21), M4 = new THREE.Matrix4(), R4 = new THREE.Matrix4()
export default {
  name: 'works', title: 'the Candleworks', load: { sway: ['dip'] }, warm: ['snuffer'], guns: [0], env: [0, 3, -20], reverb: [2.8, .42, 4200], fog: [.026, .017, .010], fogD: .012, nav: {},
  setup(r) { resetSnuff(); this.r = r; this.a = 0 },
  update(dt) { const c = this.r.inst.carousel; this.a += dt * .22; for (const m of c.meshes) { c.base.forEach((b, i) => m.setMatrixAt(i, M4.copy(b).multiply(R4.makeRotationY(this.a * (i % 2 ? -1 : 1) + i)))); m.instanceMatrix.needsUpdate = true } },
  async start(cp) {
    const m = this.r.marks, p = G.pl, au = G.au; let heard = false; au.loop('works_bed', .5); au.music('works', { a: 1 })
    G.onplug = () => { if (cp !== 'x' && !this.pl) { this.pl = true; wait(.7).then(() => G.say('w9')) } }; G.onlit = () => { if (heard && !this.li && p.ammo[0] < 6) { this.li = true; G.say('w9b') } }; this.pl = this.li = false
    // the far end is already dark
    darken(V(-3, 4, -40), 13, .1)
    if (cp === 'start') {
      // it crosses the doorway, then puts out the candles on the table by the iron wall
      p.place(m.start, 0, .03); G.fade(0, 1.6); const s = new Snuffer(V(-6.3, 0, -8.4), { yaw: Math.PI / 2, awake: false, role: 'hunt', speed: 1.45 }); s.st = 'script'; let hard = 0, met = false; const tb = V(5.6, 1.1, -6.6)
      const work = (async () => { s.pose('idle', .4); await until(() => p.pos.z < 5.4 || met, 7); await wait(.3); if (met) return; await go(s, V(-1.2, 0, -5.2), 1.7); if (met) return; await go(s, V(4.3, 0, -5.9), 1.7); if (met) return; await turnTo(s, tb); for (let i = 0; i < 3 && !met; i++) { s.pose('snuff', .35); await wait(1.2); if (met) return; au.at('snuffout', tb, .8); G.fx.puff(V(5.6, 1.3, -6.6), V(.1, 1, 0), [.3, .28, .26], .18, 3); if (i === 1) darken(tb, 1.5, .8); await wait(.7); s.pose('idle', .4); await wait(.5) } if (met) return; await go(s, V(5.2, 0, -8.3), 1.3); if (met) return; await turnTo(s, m.lampsR[1]); s.pose('snuff', .35); await wait(1.4); if (met) return; au.at('snuffout', m.lampsR[1], .8); darken(m.lampsR[1], 4.6, .9); await wait(1.2); s.wake() })()
      s.update = (u => function (dt) { u.call(this, dt) })(s.update); s.wake = function () { if (!met) meet() }
      const meet = () => { if (met) return; met = true; s.awake = true; s.go('notice'); au.at('notice', s.pos, .9); if (!heard) G.say('w3') }
      G.onshot = r => { if (r === 'hard') { hard++; if (hard === 1 && !heard) G.say('w4') } if (r !== 'hole') meet() }
      const first = new Promise(ok => { G.onhole = h => { if (!heard) { heard = true; ok(h) } } })
      wait(.7).then(() => G.say('w1')); until(() => p.pos.z < 2.5).then(async () => { await until(() => s.pos.x > 0 || met, 8); if (!met) G.say('w2') }); until(() => !heard && !met && !s.gone && flat(p.pos, s.pos) < 4.2).then(() => { if (!heard) meet() })
      until(() => met && !heard && (hard >= 3 || flat(p.pos, s.pos) < 4.5 || s.stT > 9)).then(async () => { if (heard) return; await G.say('w5'); if (!heard) G.ui.hint('iron', 'Shoot the green iron wall', 'Shoot the green iron wall', 20) })
      const h = await first; G.ui.unhint('iron'); G.onshot = null; met = true; s.awake = true
      // the first daylight anyone here has seen
      if (!s.gone) { const c = V(s.pos.x, s.pos.y + 1.25, s.pos.z).sub(h.o); const L = c.length(); c.divideScalar(L); if (c.dot(h.d) > .74 && c.dot(h.n) > .1) { h.d.copy(c); trace(h) } s.st = 'script'; s.pose('notice', .3); s.pause = true }
      h.keep = true; h.through = true; s.maxMelt = .8; wait(6).then(() => { h.through = false }); wait(16).then(() => { s.maxMelt = 1.25 }); G.slow(.22, 2.6); au.music('works', { a: .25 }); au.play('reveal', 1, { keep: true }); G.fx.glow(h.o, 3, [3, 2.7, 2.2], .8); await G.waitR(1.5); await G.say('m1', { at: h }); await G.say('w6'); if (!s.gone) { until(() => s.gone || s.exp > 0, 4).then(() => { if (!s.gone) G.say('w7') }); s.go('hunt'); s.brave = 1.2; s.speed = 1.2 }
      await until(() => s.gone, 40); if (!s.gone) s.dieMelt(); await wait(1.1); await G.say('m2', { at: h }); await wait(.5); await G.say('c3', { at: HORN }); await wait(.3); G.checkpoint('fight'); await G.say('c4', { at: HORN })
    } else { heard = true; p.place(V(0, 0, -6), 0, 0); for (let i = 4; i > 2; i--) darken(m.lamps[i], 5.6, .1); await G.fade(0, .5) }
    // three rise
    if (cp !== 'fight2') await this.fight(); else await this.after()
  },
  async fight() {
    const m = this.r.marks, p = G.pl, au = G.au;    const stop = heat('works'); au.music('works', { a: 1, b: .6 }); G.onhole = null; const v = i => m.vats[i]; const order = m.vats.map((q, i) => i).sort((a, b) => flat(m.vats[a], p.pos) - flat(m.vats[b], p.pos)); const near3 = order.slice(0, 3); rise(v(near3[1]), { role: 'hunt' }); wait(.9).then(() => rise(v(near3[0]), { role: 'hunt' })); wait(1.8).then(() => rise(v(near3[2]), { role: 'mend' })); wait(.8).then(() => G.say('w8')); await wait(4)
    await until(() => alive() <= 1, 45); au.at('bellcall', HORN, .5); for (const [i, r] of [[2, 'hunt'], [3, 'mend'], [1, 'hunt'], [0, 'hunt']]) { rise(v(i), { role: r }); await wait(1.1) } await wait(2)
    await until(() => alive() <= 2, 50); if (G.help < .6) { for (const i of [3, 2, 1]) { rise(v(i), { role: 'hunt', speed: 2.5 }); await wait(.7) } await wait(2) } await until(() => alive() === 0); stop()
    await this.after()
  },
  async after() {
    const m = this.r.marks, p = G.pl, au = G.au; G.checkpoint('fight2'); au.music('works', { a: .8, b: 0, c: 0 }); await wait(1.6); await G.say('m3', { at: () => nearestHole(p.pos) || HORN }); await wait(.6); await G.say('c5', { at: HORN }); G.uses.push({ p: V(m.lift.x, m.lift.y + 1.4, m.lift.z), r: 2.1, t: 'Take the candle lift', f: () => this.leave() }); this.glow = true; au.at('liftbell', m.lift, .9); const li = m.lift; each(() => { if (Math.random() < G.dt * 5) G.fx.spr.add({ p: V(li.x + rnd(-1, 1), li.y + rnd(.2, 3), li.z + rnd(-1, 1)), v: V(0, .3, 0), s: .05, T: 1.6, k: 2, c: [2.4, 1.5, .6] }) }); G.say('w10')
  },
  async leave() { const p = G.pl; p.canMove = false; p.canFire = false; G.au.play('lift', .9); G.fx.bump(.3); const y = p.eye; const a = p.pos.clone(), b = V(this.r.marks.lift.x, this.r.marks.lift.y, this.r.marks.lift.z); p.noclip = true; tween(.8, k => { p.pos.lerpVectors(a, b, k); p.vel.set(0, 0, 0) }); await wait(.9); G.preload('theatre'); tween(3, k => { p.pos.set(b.x, b.y + k * 3, b.z); p.vel.set(0, 0, 0) }, t => t * t); await wait(1); await G.next('theatre', 1.6) },
}
