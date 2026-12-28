import { G, clamp } from './core.js'
// Mouse and keyboard, or two thumbs.
export class Input {
  constructor(el) {
    this.el = el; this.k = {}; this.dx = 0; this.dy = 0; this.mx = 0; this.my = 0; this.fire = false; this.alt = false; this.dash = false; this.use = false; this.useHeld = false; this.reload = false; this.sw = 0; this.pick = -1; this.touch = matchMedia('(pointer: coarse)').matches && !matchMedia('(pointer: fine)').matches; this.locked = false
    addEventListener('keydown', e => { if (e.repeat) return; const c = e.code; this.k[c] = true; if (c === 'Space' || c === 'ShiftLeft' || c === 'ShiftRight') { this.dash = true; e.preventDefault() } if (c === 'KeyE' || c === 'KeyF') { this.use = true; this.useHeld = true } if (c === 'KeyR') this.reload = true; if (c === 'KeyQ') this.sw = 1; if (/^Digit[1-3]$/.test(c)) this.pick = +c[5] - 1; if (c === 'Tab') e.preventDefault(); if ((c === 'Escape' || c === 'KeyP') && !this.locked) G.ui?.esc(); this.onkey?.(c) })
    addEventListener('keyup', e => { this.k[e.code] = false; if (e.code === 'KeyE' || e.code === 'KeyF') this.useHeld = false })
    addEventListener('blur', () => { this.k = {}; this.fire = false; this.useHeld = false })
    document.addEventListener('pointerlockchange', () => { const l = document.pointerLockElement === el; if (this.locked && !l && G.play) G.ui?.pause(true); this.locked = l; this.fire = false; this.useHeld = false })
    addEventListener('mousemove', e => { if (this.locked) { if (Math.abs(e.movementX) > 400 || Math.abs(e.movementY) > 400) return; this.dx += e.movementX; this.dy += e.movementY } })
    addEventListener('mousedown', e => { if (!this.locked) { if (G.play && !G.paused && e.target === el) this.lock(); return } if (e.button === 0) this.fire = true; if (e.button === 2) { this.dash = true } })
    addEventListener('mouseup', e => { if (e.button === 0) this.fire = false }); addEventListener('contextmenu', e => e.preventDefault()); addEventListener('wheel', e => { if (this.locked && Math.abs(e.deltaY) > 3) { const n = performance.now(); if (n - (this.wt || 0) > 180) { this.sw = Math.sign(e.deltaY); this.wt = n } } }, { passive: true })
    this.bindTouch()
  }
  // browsers refuse the mouse for a second after Esc, so ask once more
  lock(again) { if (this.touch) return; try { const p = this.el.requestPointerLock?.(); p?.catch?.(() => { if (!again) setTimeout(() => { if (G.play && !G.paused && !this.locked) this.lock(1) }, 1350) }) } catch { } }
  bindTouch() {
    const $ = id => document.getElementById(id), pad = $('touch'), stick = $('stick'), nub = $('nub'); if (!pad) return; let L = null, R = null; const ids = {}
    const on = (id, f, g) => { const b = $(id); if (!b) return; b.addEventListener('touchstart', e => { e.preventDefault(); e.stopPropagation(); b.classList.add('on'); f(e) }, { passive: false }); const up = e => { e.preventDefault(); b.classList.remove('on'); g?.(e) }; b.addEventListener('touchend', up); b.addEventListener('touchcancel', up) }
    // the fire button also looks around, so one thumb can do both
    const fb = $('tfire'); let ft = null; fb.addEventListener('touchstart', e => { e.preventDefault(); e.stopPropagation(); const t = e.changedTouches[0]; ft = { id: t.identifier, x: t.clientX, y: t.clientY }; this.fire = true; fb.classList.add('on') }, { passive: false }); fb.addEventListener('touchmove', e => { e.preventDefault(); for (const t of e.changedTouches) if (ft && t.identifier === ft.id) { this.look(t.clientX - ft.x, t.clientY - ft.y); ft.x = t.clientX; ft.y = t.clientY } }, { passive: false }); const fu = e => { for (const t of e.changedTouches) if (ft && t.identifier === ft.id) { ft = null; this.fire = false; fb.classList.remove('on') } }; fb.addEventListener('touchend', fu); fb.addEventListener('touchcancel', fu)
    on('tdash', () => this.dash = true); on('tswap', () => this.sw = 1); on('tuse', () => { this.use = true; this.useHeld = true }, () => this.useHeld = false); on('tpause', () => G.ui?.pause(true))
    pad.addEventListener('touchstart', e => { this.touch = true; document.body.classList.add('touch'); e.preventDefault(); for (const t of e.changedTouches) { if (t.clientX < innerWidth * .42 && !L) { L = { id: t.identifier, x: t.clientX, y: t.clientY }; stick.style.opacity = 1; stick.style.transform = `translate(${t.clientX}px,${t.clientY}px)`; nub.style.transform = '' } else if (!R) R = { id: t.identifier, x: t.clientX, y: t.clientY } } }, { passive: false })
    pad.addEventListener('touchmove', e => { e.preventDefault(); for (const t of e.changedTouches) { if (L && t.identifier === L.id) { let x = (t.clientX - L.x) / 52, y = (t.clientY - L.y) / 52; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l } this.mx = x; this.my = y; nub.style.transform = `translate(${x * 40}px,${y * 40}px)` } if (R && t.identifier === R.id) { this.look(t.clientX - R.x, t.clientY - R.y); R.x = t.clientX; R.y = t.clientY } } }, { passive: false })
    const up = e => { for (const t of e.changedTouches) { if (L && t.identifier === L.id) { L = null; this.mx = this.my = 0; stick.style.opacity = 0 } if (R && t.identifier === R.id) R = null } }; pad.addEventListener('touchend', up); pad.addEventListener('touchcancel', up)
  }
  look(x, y) { const k = 844 / Math.max(innerWidth, 600) * 2.3; this.dx += x * k; this.dy += y * k }
  axes() { const k = this.k; let x = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), y = (k.KeyS || k.ArrowDown ? 1 : 0) - (k.KeyW || k.ArrowUp ? 1 : 0); if (x || y) { const l = Math.hypot(x, y); return [x / l, y / l] } return [this.mx, this.my] }
  end() { this.dx = this.dy = 0; this.dash = this.use = this.reload = false; this.sw = 0; this.pick = -1 }
}
