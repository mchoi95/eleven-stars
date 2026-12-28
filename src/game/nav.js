import * as THREE from 'three'
import { G, V, clamp } from './core.js'
import { raycast } from '../engine/world.js'
// A floor map per room, measured from the collision shapes, and a flow field that always leads to the player.
const D = V(0, -1, 0), O = V()
export class Nav {
  constructor(room, o = {}) {
    const b = new THREE.Box3().setFromBufferAttribute(room.move.bvh.geometry.attributes.position); this.c = o.cell || .55; this.x0 = b.min.x; this.z0 = b.min.z; this.w = Math.ceil((b.max.x - b.min.x) / this.c); this.h = Math.ceil((b.max.z - b.min.z) / this.c); const n = this.w * this.h; this.y = new Float32Array(n).fill(-999); this.ok = new Uint8Array(n); this.d = new Float32Array(n); const top = o.top ?? 2.3, base = o.base ?? 0
    for (let j = 0; j < this.h; j++) for (let i = 0; i < this.w; i++) { O.set(this.x0 + (i + .5) * this.c, base + top, this.z0 + (j + .5) * this.c); const h = raycast(room.move, O, D, top + 6); if (!h) continue; const k = j * this.w + i; this.y[k] = h.p.y; if (h.n.y > .6 && h.p.y < base + (o.maxStep ?? 1.35) && (!o.ok || o.ok(h.p))) { let clear = true; for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = raycast(room.move, V(O.x, h.p.y + .7, O.z), V(a, 0, c), .42); if (q) { clear = false; break } } this.ok[k] = clear ? 1 : 0 } }
    this.t = 0; this.tx = -1
  }
  idx(x, z) { const i = Math.floor((x - this.x0) / this.c), j = Math.floor((z - this.z0) / this.c); return i < 0 || j < 0 || i >= this.w || j >= this.h ? -1 : j * this.w + i }
  floor(p) { const k = this.idx(p.x, p.z); return k < 0 || this.y[k] < -900 ? 0 : this.y[k] }
  walk(x, z) { const k = this.idx(x, z); return k >= 0 && this.ok[k] === 1 }
  near(x, z) { let k = this.idx(x, z); if (k >= 0 && this.ok[k]) return k; const i0 = Math.floor((x - this.x0) / this.c), j0 = Math.floor((z - this.z0) / this.c); for (let r = 1; r < 9; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue; const a = i0 + i, b = j0 + j; if (a >= 0 && b >= 0 && a < this.w && b < this.h && this.ok[b * this.w + a]) return b * this.w + a } return -1 }
  field(p, d = this.d) { const s = this.near(p.x, p.z); d.fill(1e6); if (s < 0) return d; const q = [s]; d[s] = 0; for (let a = 0; a < q.length; a++) { const k = q[a], i = k % this.w, j = (k / this.w) | 0; for (const [x, z, c] of NB8) { const u = i + x, v = j + z; if (u < 0 || v < 0 || u >= this.w || v >= this.h) continue; const m = v * this.w + u; if (!this.ok[m] || Math.abs(this.y[m] - this.y[k]) > .5) continue; if (x && z && (!this.ok[j * this.w + u] || !this.ok[v * this.w + i])) continue; if (d[k] + c < d[m] - 1e-4) { d[m] = d[k] + c; q.push(m) } } } return d }
  update(dt, p) { this.t -= dt; if (this.t <= 0) { this.t = .35; this.field(p) } }
  dir(p, out, d = this.d) { const k = this.near(p.x, p.z); if (k < 0) return null; const i = k % this.w, j = (k / this.w) | 0; let bx = 0, bz = 0, best = d[k]; for (const [x, z] of NB8) { const u = i + x, v = j + z; if (u < 0 || v < 0 || u >= this.w || v >= this.h) continue; const m = v * this.w + u; if (!this.ok[m] || (x && z && (!this.ok[j * this.w + u] || !this.ok[v * this.w + i]))) continue; const e = d[m]; if (e < best - 1e-3) { best = e; bx = x; bz = z } } if (!bx && !bz) return null; const cx = this.x0 + (i + bx + .5) * this.c, cz = this.z0 + (j + bz + .5) * this.c; return out.set(cx - p.x, 0, cz - p.z).normalize() }
  dist(p) { const k = this.near(p.x, p.z); return k < 0 ? 1e6 : this.d[k] * this.c }
}
const NB8 = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]]
