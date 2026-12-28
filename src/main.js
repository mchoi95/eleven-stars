import { boot } from './game/game.js'
import { G } from './game/core.js'
// ?test hands the clock to the test harness: run(seconds), draw(), look(), act()
if (new URLSearchParams(location.search).has('test') || __DEV__) {
  window.G = G; const flush = async () => { for (let i = 0; i < 12; i++) await null }
  window.run = async (s, h = 1 / 30, f) => { const n = Math.round(s / h); for (let i = 0; i < n; i++) { f?.(i * h); G.step(h); await flush(); if (i % 60 === 59) await new Promise(r => setTimeout(r)) } }
  window.draw = () => { G.R.render() }
  window.say = () => G.ui.sp.textContent
}
boot().then(() => { window.ready = true })
