import { G, V, wait, until, tween, each, rnd, clamp, U, THREE, Snuffer, Taper, near, alive, darken, relight, resetSnuff, nearestHole, heat, live, flat } from './kit.js'
import { tex } from '../engine/world.js'
import { addHole } from '../game/beams.js'
const M4 = new THREE.Matrix4(), R4 = new THREE.Matrix4(), HORN = V(0, 7.5, 0), WY = .16
export default {
  name: 'ballroom', title: 'the Ballroom', guns: [0, 1], env: [0, 2.6, 4], cube: 384, reverb: [3.4, .42, 5200], fog: [.010, .012, .020], fogD: .010, warm: ['snuffer', 'taper'], nav: { top: 3.2, maxStep: .4 },
  load: { mat: (m) => m === 'water' ? { defines: { WATER: 1, ...(G.q.refl ? { REFL: 1 } : {}) }, uniforms: { tC: { value: tex('assets/tex/checker_c.webp', true) } } } : m === 'mirror' ? { defines: { MIRROR: 1 } } : {} },
  setup(r, cp) {
    resetSnuff(); this.r = r; this.t = 0; this.w = cp === 'start' ? 1 : 0; this.dr = cp === 'after' ? 1 : 0; this.bumps = 0; this.stopped = cp !== 'start'; G.R.plane = { y: WY, hide: [r.meshes.find(m => m.name === 'water'), G.pl.vm] }; G.pl.wade = true
    this.pairs = []; if (cp !== 'after') for (let i = 0; i < 8; i++) { const inn = i < 3; const o = { mute: true, pole: false, puppet: true }; const a = new Snuffer(V(), { ...o, role: i % 3 === 0 ? 'mend' : 'hunt' }), b = new Snuffer(V(), { ...o, lady: true }); for (const f of [a, b]) { f.puppet = true; f.bump = true; f.onhurt = () => this.knock(q) } a.pose('waltz', 1); b.pose('waltzL', 1); const q = { a, b, R: inn ? 4.5 : 8.0, th: (inn ? i / 3 : (i - 3) / 5 + .1) * 6.283, ph: rnd(6), sp: inn ? .21 : -.135, jolt: 0, st: 0, on: true, bt: rnd(1) }; this.pairs.push(q); this.place(q, 0) }
    for (const n of ['doorL', 'doorR']) this.door(n, this.dr); this.lev = cp === 'start' ? 0 : 1
  },
  place(q, dt) { const w = this.w * (1 - q.jolt * .9); q.th += q.sp * dt * w; q.ph += 1.7 * dt * w * Math.sign(q.sp); q.jolt = Math.max(0, q.jolt - dt * .7); const x = Math.sin(q.th) * q.R, z = Math.cos(q.th) * q.R, y = .04 * Math.max(0, Math.sin(this.t * 6.0)) * w; q.x = x; q.z = z; const sx = Math.sin(q.ph) * .43, sz = Math.cos(q.ph) * .43; q.a.pos.set(x + sx, y, z + sz); q.b.pos.set(x - sx, y, z - sz); if (!q.look) { q.a.yaw = q.ph + Math.PI; q.b.yaw = q.ph } q.bt -= dt * w; if (q.bt < 0) { q.bt = 1.05; G.ripple(x, z, .8) } },
  // shut doors stay shut; open ones lead only as far as the porch
  fence(p) { const z = this.dr > .6 ? -15.2 : -12.3; if (p.z < z) p.z = z; if (p.z < -12.6) p.x = Math.max(-1.05, Math.min(1.05, p.x)) },
  door(n, k) { const it = this.r.inst[n]; for (const m of it.meshes) { it.base.forEach((b, i) => m.setMatrixAt(i, M4.copy(b).multiply(R4.makeRotationY((n === 'doorL' ? 1 : -1) * 1.75 * k)))); m.instanceMatrix.needsUpdate = true } },
  spin(n, a, ax = 'y') { const it = this.r.inst[n]; for (const m of it.meshes) { it.base.forEach((b, i) => m.setMatrixAt(i, M4.copy(b).multiply(ax === 'y' ? R4.makeRotationY(a) : ax === 'z' ? R4.makeRotationZ(a) : R4.makeRotationX(a)))); m.instanceMatrix.needsUpdate = true } },
  update(dt) {
    this.t += dt * this.w; for (const q of this.pairs) if (q.on) this.place(q, dt); this.spin('drum', this.t * .35); this.spin('topper', -this.t * .8); this.spin('gear0', this.t * .5, 'z'); this.spin('gear1', -this.t * .78, 'z'); this.spin('gear2', -this.t * .86, 'z'); this.spin('lever', (this.lev || 0) * 1.1 - .55, 'z')
    // don't bump them
    const p = G.pl.pos; if (G.play) for (const q of this.pairs) if (q.on) { const dx = p.x - q.x, dz = p.z - q.z, L = Math.hypot(dx, dz); if (L < 1.02) { const k = (1.02 - L) / Math.max(L, .01); p.x += dx * k; p.z += dz * k; if (q.jolt < .2 && this.w > .5) this.knock(q, true) } }
  },
  knock(q, body) { if (q.jolt > .5) return; q.jolt = 1; G.au.at('clang', q.a.pos, .5, { rate: .8 }); G.ripple(q.x, q.z, 2); if (this.stopped) return; q.a.pose('notice', .5); q.b.pose('notice', .5); wait(1.2).then(() => { if (q.on && !this.stopped) { q.a.pose('waltz', .3); q.b.pose('waltzL', .3) } }); if (!this.b3) { this.b3 = 1; G.say('b3') } },
  stop() { this.pairs = []; G.pl.wade = false },
  // a couple lets go of each other
  async split(q, o = {}) { if (!q || !q.on) return; q.on = false; G.au.at('stand', q.a.pos, .7, { rate: 1.2 }); for (const f of [q.a, q.b]) { f.look = null; f.st = 'script'; f.awake = true; f.puppet = false; f.onhurt = null; f.o.mute = false; f.speed = rnd(1.9, 2.4); f.cool = rnd(1.2, 2.6); f.pose('notice', .5); const s = f.f.onstep; f.f.onstep = p => { s?.(p); G.ripple(p.x, p.z, .8) } } const d = V(q.a.pos.x - q.b.pos.x, 0, q.a.pos.z - q.b.pos.z).normalize(); await tween(.8, k => { q.a.pos.addScaledVector(d, G.dt * .7); q.b.pos.addScaledVector(d, -G.dt * .7) }); for (const f of [q.a, q.b]) if (!f.gone) f.go('hunt') },
  next(n) { const L = this.pairs.filter(q => q.on).sort((a, b) => Math.abs(Math.hypot(a.x - G.pl.pos.x, a.z - G.pl.pos.z) - 6) - Math.abs(Math.hypot(b.x - G.pl.pos.x, b.z - G.pl.pos.z) - 6)); L.slice(0, n).forEach((q, i) => wait(i * .7).then(() => this.split(q))) },
  async start(cp) {
    const m = this.r.marks, p = G.pl, au = G.au; au.loop('ball_bed', .5); this.b3 = 0
    if (cp === 'start') {
      p.place(m.start, 0, .06); G.fade(0, 1.8); au.music('ballroom', { a: 0 }); await wait(.1); au.mix({ a: .85 }, 2.5); await wait(2.4); await G.say('b1'); await wait(.6); await G.say('b2', { at: HORN }); if (!this.b3) { this.b3 = 1; G.say('b3') }
      let tried = false; const lever = () => new Promise(ok => { G.uses.push({ p: m.lever.clone(), r: 1.9, k: .4, t: 'Stop the music', f: ok }) })
      const door = new Promise(ok => { G.uses.push({ p: m.door.clone().setY(1.4), r: 2.2, t: 'Try the doors', f: ok }) }); door.then(async () => { if (this.stopped) return; tried = true; au.at('doorbig', m.door, .5, { rate: 1.5 }); G.fx.bump(.12); await wait(.7); await G.say('b4') }); wait(26).then(() => { if (!this.stopped && !tried) G.ui.hint('bd', 'The doors are on the far side', 'The doors are on the far side', 7) }); wait(50).then(() => { if (!this.stopped) G.ui.hint('bd', 'Something in the middle is keeping time', 'Something in the middle is keeping time', 7) })
      await lever(); G.uses = []; if (!tried) await G.say('b4'); this.stopped = true; p.canFire = false; au.play('use', .8); tween(.35, k => { this.lev = k }); au.at('winddown', V(0, 1.4, 0), 1); au.mix({ a: 0 }, .7); await tween(2.8, k => { this.w = 1 - k }); await wait(1.4); await G.say('b5'); await wait(.9); G.checkpoint('fight'); p.canFire = true
      // every head turns
      const L = this.pairs.slice().sort((a, b) => Math.hypot(a.x - p.pos.x, a.z - p.pos.z) - Math.hypot(b.x - p.pos.x, b.z - p.pos.z)); for (const q of L) { q.look = true; for (const f of [q.a, q.b]) { f.pose('notice', .35); const y0 = f.yaw, y1 = Math.atan2(p.pos.x - f.pos.x, p.pos.z - f.pos.z), d = (y1 - y0 + Math.PI * 3) % (Math.PI * 2) - Math.PI; tween(.5, k => { f.yaw = y0 + d * k * .85 }) } au.at('step_wax', q.a.pos, .6, { rate: .7 }); await wait(.16) } await wait(.6)
    } else if (cp === 'fight') { p.place(V(0, 0, 3.4), 0, .04); for (const q of this.pairs) { q.look = true; for (const f of [q.a, q.b]) { f.pose('notice', 1); f.yaw = Math.atan2(p.pos.x - f.pos.x, p.pos.z - f.pos.z) } } await G.fade(0, .5) }
    if (cp !== 'after') await this.fight(); else { p.place(V(0, 0, -6), 0, .04); darken(V(0, 8.8, 0), 6.5, .05); G.fade(0, .6) }
    await this.after(cp)
  },
  async fight() {
    const p = G.pl, au = G.au; let told = false, mir = false; const mirror = () => { if (!mir) { mir = true; G.say('b7') } }; G.onmirror = () => wait(.5).then(mirror)
    G.onhole = h => { if (told) return; told = true; (async () => { await wait(.6); await G.say('m5', { at: h }); await G.say('b6'); await wait(.5); await G.say('c6', { at: HORN }) })() }
    au.play('lightsout', .7); darken(V(0, 9, 0), 5.5, 1.2); darken(V(0, .5, -9), 6, 1.6); au.music('ballroom', { a: .1, b: 1, c: .4 }); const stop = heat('ballroom', { a: .15, b: .95 })
    this.next(2); await wait(5); await until(() => alive() <= 1, 40); if (!mir) wait(1).then(mirror)
    this.next(2); await wait(1); for (const [x, z] of [[-3.5, 3], [3.5, -3]]) { const q = new Taper(V(clamp(p.pos.x + x, -6, 6), 12, clamp(p.pos.z + z, -6, 6)), V(0, 1, 0), { awake: true }); q.fall = true; q.cool = rnd(2, 3.5); await wait(.4) } await wait(4); await until(() => alive() <= 2, 45); G.checkpoint2 = 1
    while (this.pairs.some(q => q.on)) { this.next(1); await wait(3.2); await until(() => alive() <= (G.help > .5 ? 1 : 3), 30) } await until(() => alive() === 0, 60); for (const f of G.foes.slice()) if (f.awake && !f.puppet) f.dieMelt ? f.dieMelt() : f.shatter(V(0, 1, 0)); stop(); au.mix({ a: 0, b: 0, c: 0 }, 1.2); G.slow(.4, .7); await wait(1.4); G.checkpoint('after')
  },
  async after(cp) {
    const m = this.r.marks, p = G.pl, au = G.au; await wait(1.6); if (!nearestHole(p.pos)) { G.ui.hint('voice', 'Make a hole, so she can hear you', 'Make a hole, so she can hear you', 12); await until(() => nearestHole(p.pos)); G.ui.unhint('voice'); await wait(.8) }
    await G.say('b8'); await wait(1.5); const h = nearestHole(p.pos) || { o: V(0, 9, 0) }; await G.say('m6', { at: h }); await wait(1.6); relight(0, 4)
    // the lock runs down, and the doors swing in on daylight
    this.w = 0; const g = each(dt => { this.t += dt * .9 }); au.at('groan', m.door, .7); await wait(1.0); au.at('doorbig', m.door, 1); G.fx.bump(.2); addHole(V(0, 3.9, -15.7), V(0, 0, 1), V(0, -.24, 1), 'star', { keep: true, quiet: true, c: new THREE.Color(.86, .94, 1), dim: 1.1 }); const H = G.holes[G.holes.length - 1]; H.r = .16; H.k = .045; await tween(2.6, k => { this.dr = k; this.door('doorL', k); this.door('doorR', k) }); g()
    G.uses.push({ p: V(0, 1.4, m.door.z - .2), r: 1.9, t: 'Go through', f: async () => { p.canMove = p.canFire = false; au.play('day', .5); await G.next('camera', 1.5) } })
  },
}
