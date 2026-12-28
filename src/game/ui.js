import { G, clamp } from './core.js'
import { GUNS } from './player.js'
import CREDITS from '../credits.json'
const $ = id => document.getElementById(id), el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h !== undefined) e.innerHTML = h; return e }
const WHO = { hanne: ['Hanne', '#f0c27a'], teo: ['Teo', '#e9a08a'], mother: ['Mum', '#cfe3f2'], chandler: ['The Chandler', '#c9b0d8'], elder: ['Linnet', '#bfe0c0'] }
export class UI {
  constructor() {
    this.sp = $('sub'); this.pt = $('prompt'); this.hudE = $('hud'); this.am = $('ammo'); this.hm = $('hitm'); this.cr = $('cross'); this.ch = $('chg'); this.hu = $('hurt'); this.pn = $('panel'); this.ti = $('title'); this.wd = $('word'); this.hi = $('hint'); this.tu = $('tuse'); this.word('ELEVEN'); this.mn = $('menu'); this.ft = $('foot'); this.shown = {}
  }
  word(w) { this.wd.innerHTML = [w, 'STARS'].map((q, i) => `<span class="l${i + 1}">` + [...q].map(c => `<s>${c}</s>`).join('') + '</span>').join(''); this.wd.setAttribute('aria-label', w[0] + w.slice(1).toLowerCase() + ' Stars'); this.L = [...this.wd.querySelectorAll('s')] }
  letters(n) { this.L.forEach((s, i) => s.classList.toggle('on', i < n)) }
  title(on) { this.ti.classList.toggle('off', !on) }
  menu(items, foot) { this.mn.innerHTML = ''; for (const [t, f] of items) { if (!f) { this.mn.append(el('span', 'wait', t)); continue } const b = el('button', '', t); b.onclick = e => { e.stopPropagation(); b.blur(); f() }; this.mn.append(b) } if (foot !== undefined) this.ft.textContent = foot; if (!G.input?.touch) this.mn.querySelector('button')?.focus({ preventScroll: true }) }
  hud(on) { this.hudE.hidden = !on; $('touch').hidden = !(on && G.input.touch) }
  sub(who, text) { if (!text || G.opts?.subs === false) { this.sp.innerHTML = ''; return } const [n, c] = WHO[who] || ['', '']; const nm = G.names?.[who] ?? n; this.sp.innerHTML = ''; const p = el('p'); const s = el('span'); s.textContent = nm; s.style.setProperty('--who', c); p.append(s, document.createTextNode(text)); this.sp.append(p) }
  prompt(t, key = 'E') { if (this.pr === t) return; this.pr = t; const tch = G.input.touch; if (tch) { this.tu.classList.toggle('gone', !t); if (t) this.tu.textContent = t; this.pt.classList.remove('on') } else { this.pt.classList.toggle('on', !!t); if (t) { this.pt.innerHTML = `<kbd>${key}</kbd>`; this.pt.append(t) } } }
  hint(k, t, touchT, T = 6) { if (this.shown[k]) return; this.shown[k] = 1; const s = G.input.touch ? touchT : t; if (!s) return; const p = el('p', '', s); this.hi.replaceChildren(p); requestAnimationFrame(() => requestAnimationFrame(() => p.classList.add('on'))); this.hk = k; clearTimeout(this.ht); this.ht = setTimeout(() => this.unhint(k), T * 1000) }
  unhint(k) { if (this.hk !== k) return; this.hk = null; const p = this.hi.firstChild; if (p) { p.classList.remove('on'); setTimeout(() => p.remove(), 600) } }
  gun(i) { this.gi = i; this.am.innerHTML = ''; if (i < 0) return; for (let k = 0; k < GUNS[i].mag; k++) this.am.append(el('b')); this.lastA = -1 }
  tick() {
    const p = G.pl; if (!p) return; const on = p.gi >= 0 && p.canFire; this.am.style.opacity = on ? 1 : 0; this.cr.style.opacity = on ? 1 : .0; if (p.gi >= 0) { if (this.gi !== p.gi) this.gun(p.gi); const a = p.ammo[p.gi]; if (a !== this.lastA) { this.lastA = a;[...this.am.children].forEach((b, i) => b.classList.toggle('on', i < a)) } this.am.classList.toggle('lit', p.lit > .4); this.am.classList.toggle('load', p.rl > 0); const s = (.72 + p.kick * .7 + (p.gi === 1 ? .55 : 0)).toFixed(2); if (s !== this.cs) { this.cs = s; this.cr.style.setProperty('--s', s) } } const c = p.charge.toFixed(2); if (c !== this.cc) { this.cc = c; this.ch.style.setProperty('--c', c) } const so = !!p.aimSoft; if (so !== this.so) { this.so = so; this.cr.classList.toggle('soft', so) }
    $('tswap').classList.toggle('gone', p.guns.length < 2); $('tfire').classList.toggle('gone', !on); $('tdash').classList.toggle('gone', !p.canMove || p.gi < 0)
  }
  mark(k) { this.hm.className = ''; void this.hm.offsetWidth; this.hm.className = k + ' go'; if (k === 'kill') G.au?.play('killtick', .5) }
  hurtDir(a) { const i = el('i'); i.style.transform = `rotate(${-a * 57.3 + 180}deg)`; this.hu.append(i); setTimeout(() => i.remove(), 950) }
  esc() { if (this.pn.hidden) { if (G.play) this.pause(true) } else this.back?.() }
  open(node, back) { this.pn.hidden = false; this.pn.replaceChildren(node); this.back = back; if (!G.input.touch) node.querySelector('button.m')?.focus({ preventScroll: true }) }
  close() { this.pn.hidden = true; this.pn.replaceChildren(); this.back = null }
  btn(t, f) { const b = el('button', 'm', t); b.onclick = e => { e.stopPropagation(); f() }; return b }
  pause(on) {
    if (on === G.paused && !this.pn.hidden) return; if (on && !G.play) return; G.paused = on; G.au?.quiet(on); if (!on) { this.close(); G.input.lock(); return } document.exitPointerLock?.(); const m = el('div', 'pm'); m.append(el('h2', '', 'Paused')); const b = el('div', 'btns'); b.append(this.btn('Go on', () => this.pause(false)), this.btn('Try this part again', () => { this.pause(false); G.retry() }), this.btn('Settings', () => this.settings(() => { G.paused = false; this.pause(true) })), this.btn('Leave (your place is kept)', () => { G.paused = false; G.au?.quiet(false); this.close(); G.toTitle() })); m.append(b); this.open(m, () => this.pause(false))
  }
  settings(back) {
    const o = G.opts, m = el('div', 'pm'); m.append(el('h2', '', 'Settings')); const save = () => G.saveOpts(); const range = (t, k, a, b, s = .05) => { const r = el('label', 'row'); r.append(t); const i = el('input'); i.type = 'range'; i.min = a; i.max = b; i.step = s; i.value = o[k]; i.oninput = () => { o[k] = +i.value; save() }; r.append(i); m.append(r) }; const seg = (t, k, L) => { const r = el('div', 'row'); r.append(t); const g = el('div', 'seg'); for (const [n, v] of L) { const b = el('button', o[k] === v ? 'on' : '', n); b.onclick = () => { o[k] = v; save();[...g.children].forEach(q => q.classList.toggle('on', q === b)) }; g.append(b) } r.append(g); m.append(r) }
    range('Look speed', 'sens', .2, 3); range('Music', 'mus', 0, 1.4); range('Sounds', 'sfx', 0, 1.4); range('Voices', 'vo', 0, 1.4); seg('Words on screen', 'subs', [['On', true], ['Off', false]]); seg('Camera', 'calm', [['Lively', false], ['Calm, no shaking', true]]); seg('Look up and down', 'inv', [['Normal', false], ['Flipped', true]]); seg('Picture', 'q', [['Automatic', 'auto'], ['Best', 'high'], ['Middle', 'med'], ['Fastest', 'low']]); m.append(el('p', 'note', 'A change of picture takes hold the next time you open the game.')); const b = el('div', 'btns'); b.append(this.btn('Done', back)); m.append(b); this.open(m, back)
  }
  roll(st) { return new Promise(ok => { const o = this.rl = el('div'), t = el('div'); o.id = 'roll'; t.append(el('h2', '', 'Twelve Stars')); const mn = Math.max(1, Math.round((st?.t || 0) / 60)); t.append(el('p', 'st', `You opened ${st?.holes || 0} holes in the sky, in ${mn} minute${mn === 1 ? '' : 's'}.`)); for (const s of CREDITS) { t.append(el('h3', '', s.h)); for (const l of s.l) t.append(el('p', '', l)) } t.append(el('p', 'end', 'Good night.')); o.append(t); document.body.append(o); const T = 46; t.style.animationDuration = T + 's'; let d = false; const fin = () => { if (d) return; d = true; o.classList.add('off'); setTimeout(() => { this.rollStop(); ok() }, 900) }; this.rf = fin; setTimeout(fin, T * 1000); setTimeout(() => { if (this.rl === o) { const b = el('button', '', 'Skip'); b.onclick = fin; o.append(b) } }, 3000) }) }
  rollStop() { this.rl?.remove(); this.rl = null }
  credits(back) { const m = el('div', 'pm'); m.append(el('h2', '', 'Who and what made this')); const t = el('div', 'txt'); for (const s of CREDITS) { t.append(el('h3', '', s.h)); for (const l of s.l) t.append(el('p', '', l)) } m.append(t); const b = el('div', 'btns'); b.append(this.btn('Back', back)); m.append(b); this.open(m, back) }
}
