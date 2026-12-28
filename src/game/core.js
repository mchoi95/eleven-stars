import * as THREE from 'three'
// Shared state and a tiny scene-scripting kit. All waits run on game time, so pausing and testing just work.
export const G = { time: 0, dt: 0, ts: 1, run: 0, foes: [], holes: [], props: [], paused: false, play: false, goal: null, help: 0, deaths: 0, stats: { shots: 0, holes: 0, foes: 0 } }
let waits = []
export const wait = s => new Promise(r => waits.push({ run: G.run, t: G.time + s, r }))
export const until = (f, max = 1e9) => new Promise(r => waits.push({ run: G.run, f, t: G.time + max, r }))
export function tickWaits() { if (!waits.length) return; const w = waits; waits = []; const go = []; for (const x of w) { if (x.run !== G.run) continue; if (x.f ? (x.f() || G.time >= x.t) : G.time >= x.t) go.push(x); else waits.push(x) } for (const x of go) x.r() }
export const newRun = () => { G.run++; waits = []; G.tweens = []; G.each = [] }
G.tweens = []; G.each = []
export const tween = (s, f, ease = t => t * t * (3 - 2 * t)) => new Promise(r => G.tweens.push({ t: 0, s, f, ease, r, run: G.run }))
export function tickTweens(dt) { const L = G.tweens; G.tweens = []; for (const q of L) { if (q.run !== G.run) continue; q.t = Math.min(q.t + dt, q.s); q.f(q.ease(q.t / q.s)); if (q.t < q.s) G.tweens.push(q); else q.r() } }
export const each = f => { G.each.push(f); return () => { G.each = G.each.filter(q => q !== f) } }
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
export const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a)
export const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt))
export const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z)
