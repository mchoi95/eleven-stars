import * as THREE from 'three'
import * as S from './shaders.js'
import { U } from './world.js'
// HDR picture chain: scene -> daylight shafts (half size) -> bloom -> grade
export class Renderer {
  constructor(canvas, q) {
    this.q = q; const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance', stencil: false, depth: false, preserveDrawingBuffer: !!q.keep })
    r.autoClear = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(74, 1, .05, 900); this.fx = new THREE.Scene(); this.gunFov = 52
    const hf = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }
    this.main = new THREE.WebGLRenderTarget(4, 4, { ...hf, depthBuffer: true, samples: q.msaa }); this.main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType)
    this.vol = new THREE.WebGLRenderTarget(4, 4, hf); this.bl = Array.from({ length: 5 }, () => new THREE.WebGLRenderTarget(4, 4, hf))
    const qg = new THREE.PlaneGeometry(2, 2), sm = (f, u) => new THREE.ShaderMaterial({ vertexShader: S.QUAD_V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false })
    this.down = sm(S.DOWN_F, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } }); this.up = sm(S.UP_F, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } }); this.up.blending = THREE.AdditiveBlending; this.up.transparent = true
    this.fin = sm(S.FINAL_F, { t: { value: this.main.texture }, tB: { value: this.bl[0].texture }, tV: { value: this.vol.texture }, uExp: { value: 1.7 }, uTime: U.uTime, px: { value: new THREE.Vector2() }, uHurt: { value: 0 }, uFade: { value: 0 }, uFadeC: { value: new THREE.Color(0, 0, 0) }, uWarp: { value: 1 }, uGrain: { value: .035 }, uFx: { value: q.msaa ? 0 : 1 }, uBloom: { value: .55 }, uSat: { value: 1.04 } })
    this.quad = new THREE.Mesh(qg, this.fin); this.quad.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.quad); this.oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
    // beams
    const bx = new THREE.BoxGeometry(1, 1, 1), ig = new THREE.InstancedBufferGeometry(); ig.index = bx.index; ig.setAttribute('position', bx.attributes.position); this.MB = 48
    for (const k of ['iO', 'iD', 'iC']) { const a = new THREE.InstancedBufferAttribute(new Float32Array(this.MB * 4), 4); a.setUsage(THREE.DynamicDrawUsage); ig.setAttribute(k, a) } ig.instanceCount = 0; this.bg = ig
    this.bm = new THREE.Mesh(ig, new THREE.ShaderMaterial({ vertexShader: S.BEAM_V, fragmentShader: S.BEAM_F, uniforms: { tD: { value: this.main.depthTexture }, uRes: { value: new THREE.Vector2() }, uNear: { value: .05 }, uFar: { value: 900 }, uTime: U.uTime, uVol: { value: .085 }, uCam: { value: new THREE.Vector3() }, uFwd: { value: new THREE.Vector3() } }, side: THREE.BackSide, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, transparent: true })); this.bm.frustumCulled = false; this.vs = new THREE.Scene(); this.vs.add(this.bm)
    // dust
    const n = q.dust, dg = new THREE.BufferGeometry(), p = new Float32Array(n * 3), sd = new Float32Array(n); for (let i = 0; i < n; i++) { p[i * 3] = Math.random(); p[i * 3 + 1] = Math.random(); p[i * 3 + 2] = Math.random(); sd[i] = Math.random() } dg.setAttribute('position', new THREE.BufferAttribute(p, 3)); dg.setAttribute('seed', new THREE.BufferAttribute(sd, 1))
    this.dust = new THREE.Points(dg, new THREE.ShaderMaterial({ vertexShader: S.DUST_V, fragmentShader: S.DUST_F, uniforms: { ...U, uCam: this.bm.material.uniforms.uCam, uSize: { value: 5 }, uDust: { value: 1 } }, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); this.dust.frustumCulled = false; this.dust.renderOrder = 9; this.scene.add(this.dust)
    this.cube = new THREE.WebGLCubeRenderTarget(q.cube, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cc = new THREE.CubeCamera(.1, 400, this.cube)
    this.blankCube = new THREE.WebGLCubeRenderTarget(1, { type: THREE.HalfFloatType }); U.tEnv.value = this.blankCube.texture
    if (q.refl) { this.rt = new THREE.WebGLRenderTarget(4, 4, { ...hf, depthBuffer: true }); U.tRefl.value = this.rt.texture; this.rc = new THREE.PerspectiveCamera() } this.plane = null
    this.scale = q.scale; this.size()
  }
  size() {
    const w = innerWidth, h = innerHeight, k = Math.min(devicePixelRatio || 1, this.q.dpr) * this.scale, W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k)); if (W === this.W && H === this.H) return
    this.W = W; this.H = H; this.r.setPixelRatio(1); this.r.setSize(W, H, false); this.main.setSize(W, H); this.rt?.setSize(Math.ceil(W / this.q.refl), Math.ceil(H / this.q.refl)); const vd = this.q.vol; this.vol.setSize(Math.ceil(W / vd), Math.ceil(H / vd)); let a = W / 2, b = H / 2; for (const t of this.bl) { t.setSize(Math.max(2, Math.ceil(a)), Math.max(2, Math.ceil(b))); a /= 2; b /= 2 }
    this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.fin.uniforms.px.value.set(1 / W, 1 / H); this.bm.material.uniforms.uRes.value.set(this.vol.width, this.vol.height); this.dust.material.uniforms.uSize.value = H * .006
    const g = new THREE.PerspectiveCamera(this.gunFov, w / h, .01, 20); U.uGunProj.value.copy(g.projectionMatrix)
  }
  capture(p, big) { const want = big && this.q.refl ? big : this.q.cube; if (this.cube.width !== want) this.cube.setSize(want, want); const pl = this.plane; this.plane = null; const v = this.dust.visible; this.dust.visible = false; U.tEnv.value = this.blankCube.texture; this.cc.position.copy(p); const nb = U.uNB.value; this.cc.update(this.r, this.scene); U.uNB.value = nb; U.tEnv.value = this.cube.texture; U.envC.value.copy(p); this.dust.visible = v; this.plane = pl }
  // still water: the room again, seen from underneath
  reflect() {
    const P = this.plane, c = this.cam, v = this.rc, y = P.y; const p = new THREE.Vector3().setFromMatrixPosition(c.matrixWorld), d = c.getWorldDirection(new THREE.Vector3()), up = new THREE.Vector3(0, 1, 0).applyQuaternion(c.getWorldQuaternion(new THREE.Quaternion())); if (p.y < y) return
    v.position.set(p.x, 2 * y - p.y, p.z); v.up.set(up.x, -up.y, up.z); v.lookAt(p.x + d.x, 2 * y - p.y - d.y, p.z + d.z); v.near = c.near; v.far = c.far; v.updateMatrixWorld(); v.projectionMatrix.copy(c.projectionMatrix)
    U.uReflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse)
    const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), -y - .004).applyMatrix4(v.matrixWorldInverse), cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), m = v.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(cp.x) + m[8]) / m[0], (Math.sign(cp.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]); cp.multiplyScalar(2 / cp.dot(q)); m[2] = cp.x; m[6] = cp.y; m[10] = cp.z + 1; m[14] = cp.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert()
    const hid = [...P.hide, this.dust].filter(o => o.visible); for (const o of hid) o.visible = false; this.r.setRenderTarget(this.rt); this.r.setClearColor(0, 1); this.r.clear(); this.r.render(this.scene, v); for (const o of hid) o.visible = true
  }
  pass(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qs, this.oc) }
  setBeams(list) { const g = this.bg, n = Math.min(list.length, this.MB); for (let i = 0; i < n; i++) { const b = list[i]; g.attributes.iO.array.set([b.o.x, b.o.y, b.o.z, b.L], i * 4); g.attributes.iD.array.set([b.d.x, b.d.y, b.d.z, b.k], i * 4); g.attributes.iC.array.set([b.c.r * b.I, b.c.g * b.I, b.c.b * b.I, b.r], i * 4) } g.instanceCount = n; for (const k of ['iO', 'iD', 'iC']) g.attributes[k].needsUpdate = true }
  render() {
    const r = this.r, c = this.cam; r.info.reset(); c.updateMatrixWorld(); const b = this.bm.material.uniforms; b.uCam.value.setFromMatrixPosition(c.matrixWorld); c.getWorldDirection(b.uFwd.value); b.uNear.value = c.near; b.uFar.value = c.far
    this.pre?.(); if (this.plane && this.rt) this.reflect(); r.setRenderTarget(this.main); r.setClearColor(this.clear ?? 0x000000, 1); r.clear(); r.render(this.scene, c)
    r.setRenderTarget(this.vol); r.setClearColor(0, 1); r.clear(); if (this.bg.instanceCount) r.render(this.vs, c)
    const d = this.down.uniforms; let src = this.main.texture, w = this.W, h = this.H; for (let i = 0; i < 5; i++) { d.t.value = src; d.px.value.set(.75 / w, .75 / h); d.first.value = i ? 0 : 1; this.pass(this.down, this.bl[i]); src = this.bl[i].texture; w = this.bl[i].width; h = this.bl[i].height }
    const u = this.up.uniforms; for (let i = 4; i > 0; i--) { u.t.value = this.bl[i].texture; u.px.value.set(.5 / this.bl[i].width, .5 / this.bl[i].height); u.k.value = .85; this.pass(this.up, this.bl[i - 1]) }
    this.pass(this.fin, null)
  }
}
