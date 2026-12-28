import { G, V, wait, until, tween, each, rnd, clamp, U, THREE, near, damp } from './kit.js'
import { tex } from '../engine/world.js'
import { addHole } from '../game/beams.js'
// A dark room with a small hole in it is a camera. She has to put out every light to see.
const WH = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); WH.needsUpdate = true
const M4 = new THREE.Matrix4(), R4 = new THREE.Matrix4()
export default {
  name: 'camera', title: 'Linnet’s room', guns: [0, 1], env: [0, 1.7, 0], reverb: [.9, .22, 6000], fog: [.010, .010, .012], fogD: .004, dust: .7, warm: [], nav: null, exp: 1.6,
  load: { sway: ['bird'], defs: { PROJ: 1 }, mat: (m, k) => m === 'print' ? { defines: { TEX: 1 }, uniforms: { tC: { value: tex('assets/tex/drawings.webp', true) }, uRough: { value: .95 } } } : m === 'linen' ? { uniforms: { tC: { value: WH }, uCol: { value: new THREE.Color(.74, .72, .66) } } } : m === 'plaster' ? { uniforms: { tC: { value: WH }, uCol: { value: k === 'vc' ? new THREE.Color(.34, .32, .28) : new THREE.Color(.80, .77, .70) } } } : {} },
  setup(r) { this.r = r; const m = r.marks; U.tProj.value = tex('assets/tex/pinhole.webp'); U.tProj.value.wrapS = U.tProj.value.wrapT = THREE.ClampToEdgeWrapping; U.uProjO.value.set(m.hole.x, m.hole.y, m.hole.z, 0); U.uProjD.value.set(1, 0, 0); U.uProjK.value = .5; this.see = .10; this.k = 0; this.pass = 1; this.jib(0); G.pl.equip(-1); G.pl.canFire = false },
  jib(k) { const it = this.r.inst.jib; for (const m of it.meshes) { it.base.forEach((b, i) => m.setMatrixAt(i, M4.copy(b).multiply(R4.makeTranslation(.58, 0, 0)).multiply(new THREE.Matrix4().makeRotationY(-1.5 * k)).multiply(new THREE.Matrix4().makeTranslation(-.58, 0, 0)))); m.instanceMatrix.needsUpdate = true } },
  update(dt) {
    // the eye opens as the room goes dark
    const p = G.pl; const lit = U.uCandle.value * .92 + (1 - p.coverT) * .55; const want = this.see * clamp(1.12 - lit, .09, 1.12); this.k = damp(this.k, want, want > this.k ? .9 : 5, dt); const f = this.k * this.pass; U.uProjF.value = f * .52; U.uSkyU.value.setRGB(.05 * f, .09 * f, .07 * f); U.uSkyD.value.setRGB(.04 * f, .07 * f, .10 * f); U.uProjP.value.set(p.pos.x, p.pos.y, p.pos.z, 1); G.fin.uExp.value = damp(G.fin.uExp.value, 1.6 + .45 * clamp(this.k, 0, 1), 1.2, dt); this.h && (this.h.I0 = 2.2 * f)
  },
  stop() { U.uProjF.value = 0; U.uProjP.value.y = -99; G.pl.cover = 0; this.h = null },
  async start(cp) {
    const m = this.r.marks, p = G.pl, au = G.au; au.loop('camera_bed', .5); p.place(m.start, 0, .02); G.fade(0, 1.8); p.speed = 3.6; addHole(m.hole, V(1, 0, 0), V(1, 0, 0), 'star', { keep: true, quiet: true, c: new THREE.Color(.9, 1, .95) }); this.h = G.holes[G.holes.length - 1]; this.h.r = .012; this.h.k = .34; this.h.I0 = .2
    await wait(2.2); await G.say('u1', { at: V(0, 4.6, 0) }); this.see = .16
    let out = false; wait(22).then(() => { if (!out) G.ui.hint('ca', 'It says to put out the light', 'It says to put out the light', 8) }); await new Promise(ok => G.uses.push({ p: m.candle.clone(), r: 1.9, k: .5, t: 'Blow out the candle', f: ok })); out = true; G.ui.unhint('ca')
    au.at('snuffout', m.candle, .8); G.fx.puff(m.candle.clone().add(V(0, .12, 0)), V(0, 1, 0), [.4, .4, .42], .12, 5); tween(.35, k => { U.uCandle.value = 1 - k }); this.see = .85; au.stopLoops?.(1.5); await wait(1.6); au.loop('camera_bed', .3); au.music('camera', { a: .35 }); await until(() => { const d = G.cam.getWorldDirection(V()); return d.x > .35 }, 7); await G.say('u2'); await wait(.5)
    // her own lantern is the last light in the room
    await new Promise(ok => { const off = each(() => { G.ui.prompt('Cover your lantern'); if (G.input.use || G.input.fire) { off(); G.ui.prompt(null); ok() } }) }); p.cover = 1; au.play('hood', .7); this.see = 1; au.mix({ a: 1 }, 3); await wait(3.2); await G.say('u3'); await wait(1.4); await G.say('u4'); await wait(2.2)
    await G.say('m7', { at: m.hole }); await wait(1.2); await G.say('m8', { at: m.hole }); await wait(2.4); await G.say('u5', { at: V(0, 4.6, 0) }); await wait(1.0); await G.say('u6', { at: V(0, 4.6, 0) }); await wait(3.0)
    // it goes dark. Twice.
    for (let i = 0; i < 2; i++) { au.at('passby', m.hole, .55, { rate: 1 + i * .06, gap: 0 }); await tween(.16, k => { this.pass = 1 - k * .97 }); await wait(.55); await tween(.2, k => { this.pass = .03 + k * .97 }); await wait(.5) }
    await wait(1.1); await G.say('u7'); await wait(.8); await G.say('u8', { at: V(0, 4.6, 0) }); await wait(1.6)
    G.ui.hint('jib', 'There is a door behind the picture', 'There is a door behind the picture', 9); await new Promise(ok => G.uses.push({ p: m.exit.clone().setY(1.2), r: 1.8, k: .4, t: 'Go on up', f: ok })); p.canMove = false; au.at('groan', m.exit, .4, { rate: 1.6 }); await tween(1.0, k => this.jib(k)); await G.next('ascent', 1.2)
  },
}
