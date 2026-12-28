import { G, V, wait, until, tween, each, rnd, U, THREE, Snuffer, Taper, Sexton, near, alive, darken, relight, resetSnuff, getUp, drapes, nearestHole, heat, live, flat } from './kit.js'
import { Crowd } from '../game/crowd.js'
import { tex, material } from '../engine/world.js'
import { prop } from '../game/figure.js'
export default {
  name: 'theatre', title: 'the Theatre', guns: [0], env: [0, 3.4, -15], reverb: [2.0, .34, 4600], fog: [.022, .012, .009], fogD: .011, warm: ['snuffer', 'taper', 'sexton'],
  nav: { top: 3.4, maxStep: 1.5, ok: p => p.y < .3 || p.y > 1.12 || (Math.abs(Math.abs(p.x) - 5.4) < .9 && p.z > -12.1) },
  load: { solid: [[-10.05, 4, -4.6, .5, 9, 9.4, 3], [10.05, 4, -4.6, .5, 9, 9.4, 3]], inst: { curtL: { CURT: 1 }, curtR: { CURT: 1 } }, mat: m => m === 'canvas' ? { defines: { TEX: 1 }, uniforms: { tC: { value: tex('assets/tex/backdrop.webp', true) } } } : {} },
  setup(r, cp) {
    resetSnuff(); this.r = r; const m = r.marks; this.look = null; this.cur = drapes(r, 'curtL', 'curtR'); this.cur(cp === 'start' ? 0 : 1); this.crowd?.dispose()
    let s = 7; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const list = []; m.seats.forEach((p, i) => { const row = Math.round((-p.z - 13.4) / 1.5), ais = Math.abs(p.x) < 1.8; if (rn() < (row < 5 ? .52 : .30) || (ais && row < 4)) list.push({ p: V(p.x, p.y, p.z + .03), yaw: 0, row, ais }) }); for (const p of m.boxes) for (const d of [-.45, .5]) if (rn() < .75) list.push({ p: V(p.x, p.y, p.z + d), yaw: p.x < 0 ? .9 : -.9, row: 99 })
    if (!r.legs) r.legs = [-1, 1].map(sd => { const g = new THREE.PlaneGeometry(9.2, 5.5, 92, 1), q = g.attributes.position; for (let i = 0; i < q.count; i++) q.setZ(i, .10 * Math.sin(q.getX(i) * 7.3) + .05 * Math.sin(q.getX(i) * 17 + 1)); g.computeVertexNormals(); g.rotateY(-sd * Math.PI / 2); g.translate(sd * 9.70, 3.9, -4.6); const m = new THREE.Mesh(g, material('velvet', 'probe', { side: THREE.DoubleSide })); r.group.add(m); return m })
    const mx = G.q?.crowd || 80; while (list.length > mx) list.splice(8 + Math.floor(rn() * (list.length - 8)), 1); this.crowd = new Crowd(list); r.group.add(this.crowd.g)
  },
  update(dt) { this.crowd.update(dt, this.look) },
  stop() { this.crowd?.dispose(); this.crowd = null },
  seat(f) { const P = G.pl.pos, L = this.crowd.list.filter(q => q.on && q.row < 9 && f(q)).sort((a, b) => a.p.distanceTo(P) - b.p.distanceTo(P)); return L[0] },
  up(n, f, o = {}) { const q = this.seat(q => q.p.distanceTo(G.pl.pos) > 3.2 && (!f || f(q))) || this.seat(() => true); if (q) getUp(this.crowd, q, { role: n, speed: rnd(1.9, 2.4), ...o }); return !!q },
  async start(cp) {
    const m = this.r.marks, p = G.pl, au = G.au, H = m.horn, C = this.crowd; au.loop('theatre_bed', .5); const lights = (T = 1.4) => { m.ch.forEach(c => darken(c, 7.5, T)); darken(V(0, 3, -29), 11, T) }
    if (cp === 'start') {
      p.place(m.start, -.95, 0); G.fade(0, 1.4); au.play('land', .4); au.music('theatre', { a: 0 }); const gate = each(() => { if (p.pos.z < -7.75) { p.pos.z = -7.75 } })
      const gun = this.r.gun ||= (() => { const g = new THREE.Group(); for (const n of ['colander', 'colander_pump', 'colander_vial']) g.add(prop(G.gunPack, n)); this.r.group.add(g); return g })(); gun.visible = true; gun.position.copy(m.gun).y += .04; gun.rotation.set(0, .5, Math.PI / 2 - .12); const gl = each(() => { if (Math.random() < G.dt * 2.5) G.fx.spr.add({ p: gun.position.clone().add(V(rnd(-.3, .3), rnd(0, .15), rnd(-.2, .2))), s: .10, T: .7, k: 1, c: [1.8, 1.3, .7] }) })
      let seen = false; until(() => { const d = G.cam.getWorldDirection(V()); return d.z > .82 }).then(() => { if (!seen) { seen = true; G.say('t9') } }); wait(7).then(() => { if (gun.visible) G.ui.hint('col', 'Something is on the prop table', 'Something is on the prop table', 8) })
      await new Promise(ok => G.uses.push({ p: gun.position.clone(), r: 2.0, k: .3, t: 'Take the colander', f: ok })); gl(); G.ui.unhint('col'); gun.visible = false; p.give(1); au.play('pickup', .8); seen = true; await wait(.5); await G.say('t5'); G.ui.hint('sw', '<kbd>1</kbd><kbd>2</kbd> or wheel to change tools', 'Tap the tool to change it', 9); await wait(.5); await G.say('t8'); await wait(.5)
      // the curtain
      await G.say('t1', { at: H }); C.clap.value = 0; au.play('curtain', .9); const cl = tween(3.0, k => this.cur(k)); await wait(1.0); gate(); C.clap.value = 1; au.play('applause', .9); au.mix({ a: .9 }, .6); await cl; await wait(1.6); C.clap.value = .5; await wait(1.1); C.clap.value = .15; await wait(.7); C.clap.value = 0; this.look = p.pos; await wait(.8); await G.say('t3'); await wait(.5); G.checkpoint('fight'); await G.say('t4', { at: H })
    } else if (cp === 'fight') { p.guns.length || p.give(0, true); p.give(1, true); p.equip(1); p.place(V(0, m.start.y, -6.8), 0, -.05); this.look = p.pos; au.music('theatre', { a: .9 }); await G.fade(0, .5); await wait(.3) }
    if (cp === 'start' || cp === 'fight') { lights(); au.play('snuffout', .6); await this.fight() } else { p.give(1, true); p.place(V(0, 0, -11.4), 0, .02); lights(.05); this.look = p.pos; for (let i = 0; i < 10; i++) { const q = this.seat(q => q.row < 4); q && C.hide(q) } au.music('theatre', { a: 1, b: .5 }); await G.fade(0, .5) }
    if (cp !== 'after') await this.big(); await this.after()
  },
  async fight() {
    const p = G.pl; G.au.play('stand', .9); const stop = heat('theatre'); await wait(.5); for (const s of [1, -1, 1, -1]) { this.up(s > 0 ? 'hunt' : 'mend', q => q.row < 4 && q.p.x * s > 0); await wait(.35) } await wait(5); await until(() => alive() <= 2, 28); this.up('hunt', q => q.row < 6); this.up('hunt', q => q.row < 6 && q.p.x < 0); await wait(2.5); await until(() => alive() <= 2, 26)
    // from above
    const P = p.pos; for (const [x, z] of [[-3, -3.4], [3.4, -2.2], [0, -6]]) { const q = new Taper(V(P.x + x, 9.5, Math.max(-28, Math.min(-3, P.z + z))), V(0, 1, 0), { awake: true }); q.fall = true; q.cool = rnd(1.4, 3); await wait(.28) } G.say('t6'); await wait(3); await until(() => alive() <= 1, 30); if (G.help < .6) { this.up('hunt'); this.up('mend'); await wait(1.5) } await until(() => alive() === 0); stop(); G.au.mix({ a: .5, b: 0, c: 0 }); await wait(1.2); G.checkpoint('big')
  },
  async big() {
    const p = G.pl, au = G.au, D = this.r.marks.door; au.at('doorbig', D, 1); G.fx.bump(.3); const stop = heat('theatre', { c: .7, b: 1 }); await wait(.6); const s = new Sexton(V(0, 0, -30.2), { awake: true }); s.yaw = 0; await wait(.9); G.say('t7'); until(() => s.st === 'lift' || s.gone).then(() => { if (!s.gone) G.say('t7b') }); let t = 9; const add = each(dt => { t -= dt; if (t < 0 && !s.gone && alive() < (G.help > .5 ? 2 : 4)) { t = 8 + G.help * 6; this.up(Math.random() < .5 ? 'mend' : 'hunt') } }); await until(() => s.gone); add(); au.mix({ a: .4, b: 0, c: 0 }); for (const f of G.foes.slice()) if (f.awake && !f.puppet && f.kind !== 'crowd') { f.dieMelt ? f.dieMelt() : f.shatter(V(0, 1, 0)) } stop()
  },
  async after() {
    const m = this.r.marks, p = G.pl, au = G.au, C = this.crowd; G.checkpoint('after'); await wait(1.8); for (let i = 0; i < 5; i++) relight(i, 3); await wait(1.4); C.clap.value = 1; au.play('applause', .7); au.music('theatre', { a: .8, b: 0, c: 0 }); await wait(1.2); await G.say('t2', { at: m.horn }); wait(6).then(() => { C.clap.value = .25 }); G.uses.push({ p: V(0, 1.3, m.door.z - .6), r: 2.3, t: 'Leave the theatre', f: async () => { p.canMove = p.canFire = false; au.play('doorbig', .8); await G.next('ballroom', 1.4) } }); G.ui.hint('door', 'The doors are at the back of the house', 'The doors are at the back of the house', 8); this.glow = each(() => { if (Math.random() < G.dt * 4) G.fx.spr.add({ p: V(rnd(-1.2, 1.2), rnd(.2, 3), m.door.z - .4), v: V(0, .3, 0), s: .05, T: 1.6, k: 2, c: [2.4, 1.5, .6] }) })
  },
}
