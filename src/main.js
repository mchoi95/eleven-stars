import * as THREE from 'three'
import { Renderer } from './engine/renderer.js'
import { loadRoom, U, pending, raycast } from './engine/world.js'
const q = { msaa: 4, scale: 1, dpr: 1, vol: 2, dust: 1600, cube: 128, keep: true }
const R = new Renderer(document.getElementById('c'), q); window.R = R; window.THREE = THREE; window.U = U
const name = new URLSearchParams(location.search).get('room') || 'works'
const room = window.room = await loadRoom(name, { sway: ['dip'] }); R.scene.add(room.group); room.enter(); await Promise.all([...pending]); R.capture(new THREE.Vector3(0, 3, -20))
window.beams = []; window.addBeam = (ox, oy, oz, dx, dy, dz) => { const o = new THREE.Vector3(ox, oy, oz), d = new THREE.Vector3(dx, dy, dz).normalize(); const h = raycast(room.shot, o.clone().addScaledVector(d, .3), d); beams.push({ o, d, L: h ? h.t + .3 : 40, k: .042, c: new THREE.Color(1, .93, .80), I: 26, r: .05 }) }
window.shot = (p, l, t = 1) => { R.cam.position.set(...p); R.cam.lookAt(...l); U.uTime.value = t; beams.forEach((b, i) => { U.uBO.value[i].set(b.o.x, b.o.y, b.o.z, b.L); U.uBD.value[i].set(b.d.x, b.d.y, b.d.z, b.k); U.uBC.value[i].set(b.c.r * b.I, b.c.g * b.I, b.c.b * b.I, b.r); const e = b.o.clone().addScaledVector(b.d, b.L - .25); U.uBE.value[i].set(e.x, e.y, e.z, .10) }); U.uNB.value = beams.length; R.setBeams(beams); R.render() }
window.ready = true
