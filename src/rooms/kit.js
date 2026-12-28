import * as THREE from 'three'
import { G, V, wait, until, tween, each, rnd, clamp, flat, damp } from '../game/core.js'
import { U, raycast } from '../engine/world.js'
import { Snuffer, Taper, Sexton } from '../game/foes.js'
import { live } from '../game/beams.js'
// Small scene helpers shared by the rooms
export const near = (p, d) => flat(G.pl.pos, p) < d
export const alive = () => G.foes.filter(f => !f.gone && f.awake && !f.puppet && !f.ghost).length
let si = 0
export const resetSnuff = () => { si = 0 }
// the dark grows from a point (x, y, z) to radius r
export function darken(p, r, T = 1.2, i = si++ % 5) { const s = U.uSnuff.value[i]; s.set(p.x, p.y, p.z, .01); return tween(T, k => { s.w = Math.max(.01, r * k) }) }
export function relight(i, T = 1) { const s = U.uSnuff.value[i], w = s.w; return tween(T, k => { s.w = w * (1 - k) }) }
// step to the nearest walkable cell from a point, along a direction
export function footing(p, d, r0, r1 = 5) { const o = V(); for (let r = r0; r < r1; r += .25) { o.copy(p).addScaledVector(d, r); if (G.nav.walk(o.x, o.z)) { o.y = G.nav.floor(o); return o } } return null }
// a wax man climbs out of a vat
export function rise(c, o = {}) {
  const top = c.y, f = new Snuffer(V(c.x, top - 2.3, c.z), { awake: true, ...o }); f.st = 'script'; f.ghost = true; f.pose('melt', .3); const to = V().copy(G.pl.pos).sub(c).setY(0).normalize(); let e = null; for (const a of [0, .5, -.5, 1, -1, 1.6, -1.6, 2.4, -2.4, 3.1]) { e = footing(c, to.clone().applyAxisAngle(V(0, 1, 0), a), 2.35, 3.8); if (e) break } e ||= V(c.x, 0, c.z + 2.6); f.yaw = Math.atan2(e.x - c.x, e.z - c.z); G.au.at('rise', c, .9); const run = G.run
  ; (async () => { const y0 = f.pos.y; let t = 0; const st = each(dt => { if (Math.random() < dt * 14) G.fx.spr.add({ p: V(c.x + rnd(-.5, .5), top + .1, c.z + rnd(-.5, .5)), v: V(0, rnd(.3, .9), 0), s: .3, grow: .8, T: rnd(.6, 1.2), k: 0, c: [.42, .34, .22], al: .5 }) }); await tween(1.7, k => { f.pos.y = y0 + (top - .55 - y0) * k }); f.pose('reach', .3); await wait(.25); st(); f.ghost = false; const a = f.pos.clone(); G.au.at('step_wax', a, .7); await tween(.62, k => { f.pos.lerpVectors(a, e, k); f.pos.y = a.y + (e.y - a.y) * k + Math.sin(k * Math.PI) * .95 }, t => t); G.au.at('land', e, .8); G.fx.shards(e, V(0, 1, 0), 5, 1.6); f.stag = .12; f.go('hunt') })(); return f
}
// one of the seated ones gets up, steps over whatever is in the way, and comes
export async function getUp(crowd, q, o = {}) {
  crowd.hide(q); const f = new Snuffer(V(q.p.x, q.p.y - .42, q.p.z), { crowd: true, awake: true, yaw: q.y, pole: false, ...o }); f.st = 'script'; f.ghost = true; f.pose('melt', 1); const y0 = f.pos.y; G.au.at('stand', q.p, .5, { rate: rnd(1.3, 1.7), gap: .1 }); await tween(.8, k => { f.pos.y = y0 + .42 * k }); f.pose('notice', .4); await wait(o.wait ?? rnd(.3, .9)); if (f.gone) return f
  const to = V().copy(o.to || G.pl.pos).sub(f.pos).setY(0).normalize(); let e = null; for (const a of [0, .6, -.6, 1.2, -1.2, 1.9, -1.9, 2.6, -2.6, 3.1]) { const c = footing(f.pos, to.clone().applyAxisAngle(V(0, 1, 0), a), .4, 6); if (c && Math.abs(c.y - q.p.y) < .35 && (!e || c.distanceTo(f.pos) < e.distanceTo(f.pos))) e = c } if (e) { const L = e.distanceTo(f.pos), a = f.pos.clone(), T = clamp(L * .32, .35, 1.3); f.yaw = Math.atan2(e.x - a.x, e.z - a.z); f.pose('walk', .5); await tween(T, k => { f.pos.lerpVectors(a, e, k); f.pos.y = a.y + (e.y - a.y) * k + Math.sin(k * Math.PI) * (.45 + L * .12) }, t => t); G.au.at('land', e, .5) } f.ghost = false; f.go('hunt'); return f
}
// someone jumps in from a ledge
export async function leapIn(from, to, o = {}) { const f = new Snuffer(from, { awake: true, yaw: Math.atan2(to.x - from.x, to.z - from.z), ...o }); f.st = 'script'; f.ghost = true; f.pose('notice', .5); const st = each(dt => { if (G.scroll) f.pos.y -= G.scroll * dt }); G.au.at('notice', from, .5); await wait(.55); f.pose('melt', .7); await wait(.22); st(); if (f.gone) return f; const a = f.pos.clone(), L = a.distanceTo(to), T = clamp(L * .15, .45, 1); f.pose('reach', .8); G.au.at('swing', a, .5, { rate: .7 }); await tween(T, k => { f.pos.lerpVectors(a, to, k); f.pos.y = a.y + (to.y - a.y) * k + Math.sin(k * Math.PI) * 1.1 }, t => t); if (f.gone) return f; G.au.at('land', to, .9); G.fx.bump(.08); G.fx.shards(to, V(0, 1, 0), 4, 1.5); f.ghost = false; f.stag = .1; f.go('hunt'); return f }
// two halves of a curtain
export function drapes(r, L, R, w) { const C = new THREE.Matrix4(), T = new THREE.Matrix4(); return k => { const s = 1 - .84 * k; for (const n of [L, R]) { const it = r.inst[n]; it.base.forEach((b, i) => { C.copy(b).multiply(T.makeScale(s, 1, 1 + k * 1.1)); for (const m of it.meshes) { m.setMatrixAt(i, C); m.instanceMatrix.needsUpdate = true } }) } } }
// walk a scripted figure somewhere
export async function go(f, p, sp = 1.3) { f.st = 'script'; f.pose('walk', .4); let ok = false; const stop = each(dt => { if (ok || f.gone) return; const dx = p.x - f.pos.x, dz = p.z - f.pos.z, L = Math.hypot(dx, dz); if (L < .12) { ok = true; return } const k = Math.min(L, sp * dt) / L; f.pos.x += dx * k; f.pos.z += dz * k; const y = Math.atan2(dx, dz); let d = (y - f.yaw + Math.PI * 3) % (Math.PI * 2) - Math.PI; f.yaw += clamp(d, -4 * dt, 4 * dt) }); await until(() => ok || f.gone || f.st !== 'script'); stop(); return ok }
export async function turnTo(f, p, T = .6) { const y = Math.atan2(p.x - f.pos.x, p.z - f.pos.z), a = f.yaw; let d = (y - a + Math.PI * 3) % (Math.PI * 2) - Math.PI; await tween(T, k => { f.yaw = a + d * k }) }
export const nearestHole = p => G.holes.filter(h => live(h) && !h.parent).sort((a, b) => a.o.distanceTo(p) - b.o.distanceTo(p))[0]
// music follows the danger
export function heat(name, base = {}) { let h = 0; return each(dt => { const n = alive(); h = damp(h, n ? clamp(.45 + n * .16, 0, 1) : 0, n ? 1.2 : .5, dt); if ((G.tick = (G.tick || 0) + dt) < .25) return; G.tick = 0; if (G.au.mus?.name === name) G.au.mix({ a: 1, b: clamp(h * 1.7, 0, 1), c: clamp((h - .5) * 2.2, 0, 1), ...base }, .7) }) }
export { G, V, wait, until, tween, each, rnd, clamp, flat, damp, U, raycast, THREE, Snuffer, Taper, Sexton, live }
