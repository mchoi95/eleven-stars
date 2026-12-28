import * as THREE from 'three'
import { G, V, wait, until, tween, tickWaits, tickTweens, newRun, damp, clamp, flat } from './core.js'
import { Renderer } from '../engine/renderer.js'
import { loadRoom, U, pending, material } from '../engine/world.js'
import { Audio, allLines } from '../engine/audio.js'
import { loadCast } from './figure.js'
import { Fx } from './fx.js'
import { Nav } from './nav.js'
import { Input } from './input.js'
import { Player, GUNS } from './player.js'
import { UI } from './ui.js'
import { updateBeams, clearHoles } from './beams.js'
import { Snuffer, Taper, Sexton, updateGlobs, updateProps, updateRings, clearLoose, clearRings } from './foes.js'
import { ROOMS, ORDER } from '../rooms/index.js'
// ------------------------------------------------------------------ settings and saved place
const KEY = 'eleven-stars-1', read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {} } catch { return {} } }, save = o => { try { localStorage.setItem(KEY, JSON.stringify({ ...read(), ...o })) } catch { } }
export const TIERS = { high: { msaa: 4, scale: 1, dpr: 1.5, vol: 2, dust: 1600, cube: 128, beams: 18, refl: 2 }, med: { msaa: 2, scale: 1, dpr: 1.15, vol: 3, dust: 900, cube: 96, beams: 14, refl: 3 }, low: { msaa: 0, scale: .85, dpr: 1, vol: 4, dust: 350, cube: 64, beams: 9, refl: 0 } }
function guess() { const c = document.createElement('canvas').getContext('webgl2'); if (!c) return null; const e = c.getExtension('WEBGL_debug_renderer_info'), n = String(e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : c.getParameter(c.RENDERER)); c.getExtension('WEBGL_lose_context')?.loseContext(); const t = matchMedia('(pointer: coarse)').matches; if (/swiftshader|llvmpipe|software/i.test(n)) return 'low'; if (t) return /Apple/i.test(n) || /Adreno.*(6[5-9]\d|7\d\d|8\d\d)/i.test(n) || /Mali-G(7[1-9]|[1-9]\d\d)/i.test(n) ? 'med' : 'low'; if (/NVIDIA|Radeon (RX|Pro)|Apple M|Apple GPU|GeForce|Arc/i.test(n)) return 'high'; return 'med' }
const par = new URLSearchParams(location.search)
export async function boot() {
  const s = read(); G.opts = { sens: 1, mus: 1, sfx: 1, vo: 1, subs: true, calm: matchMedia('(prefers-reduced-motion: reduce)').matches, inv: false, q: 'auto', ...(s.opts || {}) }; G.saveOpts = () => { save({ opts: G.opts }); G.au.apply() }; G.save = save; G.read = read; G.test = par.has('test')
  const auto = guess(); if (!auto) { document.getElementById('foot').textContent = 'This game needs a newer browser (WebGL 2). Chrome, Edge, Safari 16 or Firefox will all do.'; return }
  const tier = par.get('q') || (G.opts.q === 'auto' ? auto : G.opts.q); G.q = { ...TIERS[tier], keep: G.test }; G.tier = tier; if (par.has('msaa')) G.q.msaa = +par.get('msaa'); if (par.has('dpr')) G.q.dpr = +par.get('dpr')
  const R = G.R = new Renderer(document.getElementById('c'), G.q); G.scene = R.scene; G.cam = R.cam; addEventListener('resize', () => R.size()); G.fin = R.fin.uniforms; G.fin.uFade.value = 1; G.ts = 1; G.hitstop = 0
  G.input = new Input(R.r.domElement); G.au = new Audio(); G.ui = new UI(); G.fx = new Fx(R.scene); G.floorAt = p => G.nav ? G.nav.floor(p) : 0; G.uses = []; if (G.input.touch) document.body.classList.add('touch')
  if (G.input.touch) R.r.domElement.addEventListener('webglcontextlost', () => location.reload())
  let n = 0; const up = () => G.ui.letters(++n); G.ui.menu([['Lighting the candles…']], ''); up()
  const [foes, people, guns, chand] = await Promise.all(['foes', 'people', 'guns', 'chandler'].map(k => loadCast(`assets/${k}.bin`).then(p => { up(); return p }))); G.foePack = foes; G.people = people; G.gunPack = guns; G.chandPack = chand; G.pl = new Player(); up()
  G.up = up; G.prog = () => n; await enter('roof', 'title', true); while (n < 11) up(); G.booted = true; if (!G.test) loop(); titleMenu()
}
// ------------------------------------------------------------------ the title screen lives on the roof
function titleMenu() {
  const s = read(), L = []; G.play = false; G.ui.title(true); G.ui.hud(false); if (s.ch && !(s.ch === 'roof')) L.push(['Go on from ' + ROOMS[s.ch].title, () => begin(s.ch, s.cp)]); L.push([L.length ? 'Start again' : 'Begin', () => begin('roof', 'start')], ['Settings', () => G.ui.settings(() => { G.ui.close(); titleMenu() })], ['Credits', () => G.ui.credits(() => { G.ui.close(); titleMenu() })]); G.ui.menu(L, G.input.touch ? 'Best with headphones. About half an hour.' : 'Best with headphones and a mouse. About half an hour.')
  if (s.done) { G.ui.word('TWELVE'); G.ui.letters(11) }
}
async function begin(ch, cp) { if (G.starting) return; G.starting = true; G.au.start(); G.input.lock(); if (G.input.touch) { try { await document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape') } catch { } } G.ui.title(false); G.stats = { shots: 0, holes: 0, foes: 0, t: 0, ...(ch !== 'roof' ? read().stats : {}) }; G.starting = false; if (ch === 'roof') { save({ ch: 'roof', cp: 'start' }); G.play = true; G.ui.hud(true); newRun(); G.each = []; G.def.start('start').catch(err) } else { await fade(1, .6); await enter(ch, cp) } }
G.toTitle = async () => { G.play = false; await fade(1, .4); G.ui.hud(false); await enter('roof', 'title', true); titleMenu() }
const err = e => { console.error(e) }
// ------------------------------------------------------------------ rooms
const cache = {}
export const preload = n => { const d = ROOMS[n]; if (!d) return; return cache[n] ||= loadRoom(n, d.load || {}) }
G.preload = preload
export function leave() { G.def?.stop?.(); newRun(); clearLoose(); clearRings(); clearHoles(); G.fx.clear(); G.uses = []; G.onhole = G.onkill = G.onplug = G.onshot = G.onhit = G.oncloth = G.onmirror = G.onlit = null; G.au.hush(); G.au.stopLoops(); G.R.plane = null; G.scroll = 0; G.holeCap = 0; U.uPlat.value = 0; U.uPtP.value.w = 0; G.boss?.remove?.(); G.boss = null; for (const v of U.uRip.value) v.w = 0; G.day = false; G.ts = 1; G.say_q = Promise.resolve(); G.ui.sub(); G.ui.prompt(null) }
let loading = false
export async function enter(name, cp, quiet) {
  if (loading) return; loading = true; leave(); const d = ROOMS[name]; const fresh = G.room?.name !== name; const busy = document.getElementById('busy'); if (fresh && !quiet) busy.classList.add('on')
  if (fresh) { if (G.room) { R().scene.remove(G.room.group); const o = G.room; G.room = null; delete cache[o.name]; o.dispose() } G.room = await preload(d.name||name); G.scene.add(G.room.group); for (const m of G.room.meshes) m.updateMatrix() }
  const r = G.room; G.def = d; for (const s of U.uSnuff.value) s.set(0, 0, 0, 0); U.uCandle.value = 1; U.uSkyU.value.setRGB(0, 0, 0); U.uSkyD.value.setRGB(0, 0, 0); U.uSun.value.w = 0; U.uSunC.value.setRGB(0, 0, 0); U.uProjF.value = 0; U.uNO.value = 0; U.uFogC.value.setRGB(...(d.fog || [.020, .014, .010])); U.uFogD.value = d.fogD ?? .010; G.fin.uExp.value = d.exp ?? 1.7; G.fin.uSat.value = 1.04; G.R.bm.material.uniforms.uVol.value = d.vol ?? .062; G.R.dust.material.uniforms.uDust.value = d.dust ?? 1; G.fin.uBloom.value = d.bloom ?? .55; U.uEnv.value = d.envK ?? 1; G.baseFov = d.fov || 62; G.R.cam.far = d.far || 400; G.R.cam.updateProjectionMatrix(); G.R.clear = d.clear || 0
  r.enter(); const p = G.pl; p.hp = 100; p.hurtT = 9; p.canMove = p.canFire = p.canLook = true; p.wade = false; p.noclip = false; p.speed = 5; p.duck = 0; p.lan = d.lan ?? 1; p.cover = 0; p.hold(null); p.vm.visible = true; p.inv = 0; p.guns = []; p.rl = 0; p.equip(-1); for (const g of d.guns || []) p.give(g, true); if (d.guns?.length) p.equip(Math.max(...d.guns)); G.nav = d.nav === null ? null : (r.nav ||= new Nav(r, d.nav)); G.au.space(...(d.reverb || [1.8, .4, 5000]))
  await d.setup?.(r, cp); G.scene.updateMatrixWorld(true); if (fresh) { await Promise.all([...pending]); warm(d); if (d.env !== null) G.R.capture(V(...(d.env || [0, 3, -10])), d.cube) } if (quiet && G.up && G.prog() < 11) G.up()
  if (!quiet) { const s = read(); if (s.cp !== cp || s.ch !== name) { G.help = Math.max(0, G.help - .34); G.deaths = 0 } if (cp !== 'epilogue') save({ ch: name, cp, stats: G.stats }); G.cp = cp; G.play = true; G.ui.hud(true) } busy.classList.remove('on'); loading = false; G.dead = false; d.start(cp).catch(err)
  if (quiet) G.fin.uFade.value = 0; const i = ORDER.indexOf(name); if (!quiet && ORDER[i + 1] && cp !== 'epilogue') setTimeout(() => preload(ORDER[i + 1]), 6000)
}
const R = () => G.R
function warm(d) { const t = []; const q = V(0, -60, 0); try { const nv = G.nav; for (const k of d.warm || []) { if (k === 'snuffer') t.push(new Snuffer(q, { mute: true, awake: true }), new Snuffer(q, { lady: true }), new Snuffer(q, { crowd: true })); if (k === 'taper') t.push(new Taper(q)); if (k === 'sexton') t.push(new Sexton(q)) } G.scene.traverse(o => { if (o.isSkinnedMesh) o.skeleton.update() }); G.R.r.compile(G.scene, G.cam) } catch (e) { console.warn('warm', e) } for (const f of t) f.remove() }
G.checkpoint = cp => { G.cp = cp; G.help = Math.max(0, G.help - .34); save({ ch: G.room.name, cp, stats: G.stats }) }
G.next = async (n, T = 1.1) => { await fade(1, T); G.pl.canMove = false; await enter(n, 'start') }
G.retry = () => { G.dead = true; fade(1, .25).then(() => enter(G.room.name, G.cp)) }
G.die = async () => { if (G.dead) return; G.dead = true; G.deaths++; G.help = Math.min(1, G.help + .34); G.pl.canMove = G.pl.canFire = false; G.au.play('death', .9); G.au.hush(); G.ts = .35; const p = G.pl; tween(1.0, k => { p.duck = k * .9 }); await fade(1, 1.05, 'die'); await wait(.12); const n = G.room.name, c = G.cp; await enter(n, c) }
// ------------------------------------------------------------------ small kit for the room scripts
export function fade(to, s = 1, k) { const f = G.fin.uFade, a = f.value; if (k !== 'white') G.fin.uFadeC.value.setRGB(0, 0, 0); return new Promise(r => { G.fd = { a, to, s: Math.max(s, .01), t: 0, r } }) }
G.fade = fade
export const RM = { fresh: true }
// lines queue up and never talk over each other
G.say_q = Promise.resolve()
G.say = (id, o = {}) => { const run = G.run; const p = G.say_q.then(async () => { if (run !== G.run) return new Promise(() => { }); const [who, text] = allLines[id]; let b = null; if (!G.test || G.vox) b = await Promise.race([G.au.say(id), new Promise(r => setTimeout(() => r(null), 1500))]); if (run !== G.run) return new Promise(() => { }); const T = b ? b.duration : .5 + text.length * .058; const pos = typeof o.at === 'function' ? o.at() : o.at?.o || o.at?.p || o.at; G.log2?.push([+G.time.toFixed(1), id]); G.ui.sub(who, text); G.au.speak(b, { pos, v: o.v }); G.talk = who; await waitR(T + (o.gap ?? .22)); if (run === G.run) { G.ui.sub(); G.talk = null } }); G.say_q = p; return p }
G.chat = async (...ids) => { for (const i of ids) { if (typeof i === 'number') await wait(i); else await G.say(i) } }
let rw = []; const waitR = s => new Promise(r => rw.push({ t: G.rt + s, r, run: G.run })); G.waitR = waitR; G.rt = 0
let rip = 0; G.ripple = (x, z, a = 1) => U.uRip.value[rip = (rip + 1) % 12].set(x, z, G.time % 3600, a)
G.slow = (ts, T) => { G.ts = ts; G.slowT = T }
// ------------------------------------------------------------------ one tick
const occ = []
export function step(rdt) {
  G.rt += rdt; { const w = rw; rw = []; for (const q of w) if (q.run !== G.run) continue; else if (G.rt >= q.t) q.r(); else rw.push(q) }
  if (G.fd) { const f = G.fd; f.t += rdt; const k = clamp(f.t / f.s, 0, 1); G.fin.uFade.value = f.a + (f.to - f.a) * k * k * (3 - 2 * k); if (k >= 1) { G.fd = null; f.r() } }
  if (G.slowT > 0) { G.slowT -= rdt; if (G.slowT <= 0) G.tsTo = 1 } if (G.tsTo) { G.ts = damp(G.ts, 1, 3, rdt); if (G.ts > .985) { G.ts = 1; G.tsTo = 0 } }
  let dt = rdt * G.ts; if (G.hitstop > 0) { G.hitstop -= rdt; dt *= .06 } G.dt = dt; G.time += dt; if (G.play) G.stats.t = (G.stats.t || 0) + rdt; U.uTime.value = G.time % 3600; tickWaits(); tickTweens(dt); if (!G.room || !G.def) return
  const p = G.pl; if (G.play && !loading) { p.update(dt, G.input); uses() } else G.ui.prompt(null); G.nav?.update(dt, p.pos)
  if (!loading) { for (const f of G.foes.slice()) if (!f.gone) f.update(dt); updateBeams(dt); updateGlobs(dt); updateRings(dt); updateProps(dt); for (const f of G.each.slice()) f(dt); G.def.update?.(dt); unstick(dt) } G.input.end(); G.fx.update(dt); softAim(dt)
  occ.length = 0; for (const f of G.foes) if (f.kind === 'boss') continue; else if (f.kind !== 'taper') occ.push([f.pos, f.r * 1.25]); else if (f.n.y > .7) occ.push([f.pos, .34]); for (const o of G.shade || []) occ.push(o); occ.sort((a, b) => a[0].distanceToSquared(p.pos) - b[0].distanceToSquared(p.pos)); const n = Math.min(occ.length, 10); for (let i = 0; i < n; i++) U.uOcc.value[i].set(occ[i][0].x, occ[i][0].y, occ[i][0].z, occ[i][1]); U.uNO.value = n
  const hz = clamp((55 - p.hp) / 55, 0, 1) * (G.play ? 1 : 0); G.fin.uHurt.value = damp(G.fin.uHurt.value, clamp(hz * .75 + (p.flashH || 0) * .55, 0, 1), 10, rdt); G.ui.tick(); G.au.listen(G.cam)
}
// nobody may stay stuck behind a chair: after a few seconds without getting anywhere they turn up somewhere sensible
function unstick(dt) { const p = G.pl.pos; for (const f of G.foes) { if (f.gone || !f.awake || f.puppet || f.ghost || f.st !== 'hunt' || f.kind === 'taper' || !G.nav) { f.sT = 0; continue } if (!f.sP) f.sP = f.pos.clone(); if (flat(f.pos, f.sP) > .9 || flat(f.pos, p) < 3.2) { f.sP.copy(f.pos); f.sT = 0; continue } f.sT = (f.sT || 0) + dt * (G.nav.dist(f.pos) > 1e4 ? 3 : 1); if (f.sT < 8) continue; f.sT = 0; for (let i = 0; i < 60; i++) { const a = Math.random() * 6.283, r = 5 + Math.random() * 6, x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r; if (!G.nav.walk(x, z)) continue; SA.set(x, 0, z); if (G.nav.dist(SA) > 60) continue; if (i < 45 && SB.set(x - p.x, 0, z - p.z).normalize().dot(G.cam.getWorldDirection(SA)) > .2) continue; f.pos.set(x, G.nav.floor({ x, z }), z); f.sP.copy(f.pos); G.au.at('land', f.pos, .5); break } } }
const SA = V(), SB = V(); let sat = 0
function softAim(dt) { sat -= dt; if (sat > 0) return; sat = .08; const p = G.pl; p.aimSoft = false; if (!G.play || p.gi < 0) return; p.dir(SA); for (const f of G.foes) { if (f.gone || f.ghost) continue; SB.copy(f.kind === 'taper' ? f.g.position : f.pos); if (f.kind !== 'taper') SB.y += f.h * .6; SB.sub(G.cam.position); const L = SB.length(); SB.divideScalar(L); const a = Math.acos(clamp(SB.dot(SA), -1, 1)); if (a < Math.atan((f.kind === 'taper' ? .35 : .55) / L) * 1.3 && (f.melt > .2 || (f.exp > 0 && f.awake))) { p.aimSoft = true; break } } }
function uses() { let b = null, bd = 1e9; const c = G.cam.position, d = G.pl.dir(SA); for (const u of G.uses) { if (u.off) continue; const q = SB.copy(u.p).sub(c), L = q.length(); if (flat(u.p, G.pl.pos) > (u.r || 2)) continue; const k = q.dot(d) / L; if (k < (u.k ?? .55)) continue; const s = L - k * 2; if (s < bd) { bd = s; b = u } } G.ui.prompt(b ? b.t : null); if (b && G.input.use) { G.au.play('use', .4); if (!b.keep) G.uses = G.uses.filter(q => q !== b); b.f() } }
// ------------------------------------------------------------------ keep it smooth on any machine
let last = 0, acc = 0, cnt = 0, bad = {}, calm = 0
let lowM = 0, lowS = 1, same = 0 // a browser held at 30 frames a second gets no faster by blurring the picture, so stop trying
function loop(t = 0) { requestAnimationFrame(loop); const raw = (t - last) / 1000; last = t; if (document.hidden) return; const dt = clamp(raw, .001, .05); if (!G.paused) { step(dt); R().render() } else return; if (raw < .2) { acc += raw; cnt++ } if (cnt >= 45) { const m = acc / cnt; acc = cnt = 0; G.ms = m * 1000; const r = R(); if (G.opts.q === 'auto' || G.tier === 'low') { if (m > .0215 && r.scale > .5 && !G.capped) { if (m < .037 && lowM && m > lowM * .96) { if (++same > 1) { G.capped = 1; r.scale = lowS; r.size(); return } } else { same = 0; lowS = r.scale } lowM = m; bad[r.scale.toFixed(2)] = (bad[r.scale.toFixed(2)] || 0) + 1; r.scale = Math.max(.5, r.scale * (m > .03 ? .8 : .9)); r.size(); calm = 0 } else if (m < .0176 && r.scale < G.q.scale) { if (++calm > 5) { const n = Math.min(G.q.scale, r.scale / .9); if (!(bad[n.toFixed(2)] > 1)) { r.scale = n; r.size() } calm = 0 } } } } }
G.mk = (x, z, o, p = 'idle') => { const f = new Snuffer(V(x, 0, z), o); f.st = 'script'; f.awake = true; f.pose(p, .5); return f }; G.mkT = (x, y, z) => new Taper(V(x, y, z)); G.mkS = (x, z) => new Sexton(V(x, 0, z))
Object.assign(G, { step, enter, THREE, U, GUNS, begin, titleMenu })
