import * as THREE from 'three'
import { G, V, clamp, rnd, damp } from './core.js'
import { U, raycast, SURF } from '../engine/world.js'
import { NB } from '../engine/shaders.js'
// Daylight. Every hole is a thin tunnel through thick iron, so the light comes back along the line of the shot.
export const DAY = new THREE.Color(1, .94, .82)
const HOLES = { rivet: { r: .055, k: .046, I: 26 }, pepper: { r: .03, k: .036, I: 15 }, sky: { r: .24, k: .05, I: 34 }, star: { r: .15, k: .014, I: 15 }, flood: { r: .28, k: .036, I: 20 } }
const a = V(), b = V(), c = V()
export function addHole(p, n, d, kind = 'rivet', o = {}) {
  const H = HOLES[kind]; const h = { o: p.clone().addScaledVector(n, .02), n: n.clone(), d: d.clone().normalize(), r: H.r, k: H.k, I0: H.I * (o.dim || 1), I: 0, c: (o.c || DAY).clone(), t: 0, L: 0, base: 0, plug: 0, dead: false, kind, keep: !!o.keep, spin: rnd(6), moths: 0, bounce: .11, offY: 0, flare: o.quiet ? 0 : 1, kid: null, voice: false }
  if (h.d.dot(h.n) < .12) h.d.addScaledVector(h.n, .15 - h.d.dot(h.n)).normalize()
  trace(h); G.holes.push(h); G.stats.holes++
  const cap = G.holeCap || (G.q?.beams || NB) - 1; let live = G.holes.filter(q => !q.dead && !q.parent); while (live.length > cap) { const old = live.find(q => !q.keep); if (!old) break; closeHole(old, .6); live = live.filter(q => q !== old) }
  G.fx?.hole(h); return h
}
export function trace(h) {
  a.copy(h.o).addScaledVector(h.d, .12); const e = raycast(G.room.shot, a, h.d, 90); h.base = e ? e.t + .12 : 90; h.end = e; h.bounce = e ? (e.s === SURF.water ? .05 : e.s === SURF.mirror ? .02 : .11) : 0
  if (h.kid) { h.kid.dead = true; h.kid.I0 = 0; h.kid = null }
  if (e && (e.s === SURF.mirror) && !h.parent2) { const r = h.d.clone().reflect(e.n); const k = { o: e.p.clone().addScaledVector(e.n, .02), n: e.n, d: r, r: h.r + h.k * h.base, k: h.k, I0: h.I0 * .6, I: 0, c: h.c.clone(), t: 0, L: 0, base: 0, dead: false, parent: h, parent2: !!h.parent, spin: 0, keep: true, kind: 'mirror', bounce: .11, flare: 0, plug: 0 }; h.kid = k; trace(k); G.holes.push(k); G.onmirror?.(k) }
}
export function closeHole(h, T = .35) { if (h.dead) return; h.dead = true; h.fade = T; if (h.kid) closeHole(h.kid, T) }
export const live = h => !h.dead && h.I > h.I0 * .25
// is a point inside daylight? returns 0..1
export function lightAt(p, rad = .2) { let s = 0; for (const h of G.holes) { if (!live(h)) continue; a.copy(p).sub(h.o); const t = a.dot(h.d); if (t < 0 || t > h.L + .3) continue; const R = h.r + h.k * t, d = a.addScaledVector(h.d, -t).length(); if (d < R + rad) s = Math.max(s, clamp((R + rad - d) / (rad + .1), 0, 1)) } return s }
// closest approach between a beam and an upright body
export function crosses(h, foot, height, rad) {
  a.copy(h.d); b.set(0, 1, 0); c.copy(h.o).sub(foot); const B = a.y, D = a.dot(c), E = c.y, den = 1 - B * B; let t = den < 1e-4 ? 0 : (B * E - D) / den; let s = clamp(E + B * Math.max(t, 0), 0, height); t = clamp(s * B - D, 0, h.base); const dx = h.o.x + h.d.x * t - foot.x, dy = h.o.y + h.d.y * t - foot.y - s, dz = h.o.z + h.d.z * t - foot.z; const R = h.r + h.k * t; const d = Math.sqrt(dx * dx + dy * dy + dz * dz); return d < R + rad ? { t, d, R } : null
}
export function updateBeams(dt) {
  for (const h of G.holes) { h.t += dt; h.block = h.base; h.blocker = null }
  for (const f of G.foes) { f.exp = 0; if (f.gone) continue; for (const h of G.holes) { if (!live(h)) continue; const x = crosses(h, f.pos, f.h * .96, f.r * .72); if (x && x.t < h.block + .5) { f.exp += h.kind === 'pepper' ? .55 : h.kind === 'sky' ? 1.7 : 1; f.beam = h; if (!f.noBlock && !h.through && x.d < x.R * .5 + f.r * .5 && x.t < h.block && x.R < f.r * 1.7 && h.kind !== 'star') { h.block = x.t + .12; h.blocker = f } } } }
  for (let i = G.holes.length - 1; i >= 0; i--) { const h = G.holes[i]; let I = h.dead ? 0 : h.I0 * (1 - h.plug); if (h.parent) I *= h.parent.blocker || h.parent.dead ? 0 : clamp(h.parent.I / h.parent.I0, 0, 1); h.flare = Math.max(0, h.flare - dt * 2.4); I *= 1 + h.flare * h.flare * 2.2; h.I = h.dead ? Math.max(0, h.I - h.I0 * dt / (h.fade || .3)) : damp(h.I, I, 14, dt); h.L = damp(h.L, h.block, h.block < h.L ? 40 : 16, dt); if (h.dead && h.I <= .01) { G.fx?.unhole(h); G.holes.splice(i, 1) } }
  const L = G.holes, n = Math.min(L.length, G.q?.beams || NB, NB); const far = L.length > n ? L.slice().sort((p, q) => (q.I * (q.w ?? (q.keep ? .8 : 1))) - (p.I * (p.w ?? (p.keep ? .8 : 1)))) : L
  for (let i = 0; i < n; i++) { const h = far[i]; U.uBO.value[i].set(h.o.x, h.o.y, h.o.z, h.L); U.uBD.value[i].set(h.d.x, h.d.y, h.d.z, h.k); U.uBC.value[i].set(h.c.r * h.I, h.c.g * h.I, h.c.b * h.I, h.r); const q = Math.max(h.L - .3, 0); U.uBE.value[i].set(h.o.x + h.d.x * q, h.o.y + h.d.y * q, h.o.z + h.d.z * q, h.blocker ? .03 : h.bounce) } U.uNB.value = n; G.R.setBeams(L)
}
export function clearHoles() { for (const h of G.holes) G.fx?.unhole(h); G.holes.length = 0; U.uNB.value = 0 }
