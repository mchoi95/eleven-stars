# Easy, hard, and not good yet

An honest account. **PLACEHOLDER – VERIFY** marks any number I haven't been able to measure on a real machine with a real person.

## What was easy
- **The idea.** "Every bullet hole lets in daylight" gave each room its own trick, the weapon, the healing, the fear and the ending. Nothing had to be bolted on.
- **Dialogue.** About 110 short lines. Short lines are cheap to change and nobody has to read a wall of text.
- **Materials.** Free scans from Poly Haven, repainted, look expensive straight away.
- **Saving, settings, subtitles, phone buttons.** Well understood; they mostly worked first time.

## What was hard
- **Candlelight that looks real and still runs on a phone.** Every room is lit by a proper film renderer beforehand and the result is stored. One change to a room means minutes of re-rendering.
- **Beams of light.** Fog, dust, shadows from enemies, bounces off mirrors and wet floors, all live. This is most of what the graphics card does.
- **Moving wax people without an animator.** I posed them by hand in code, twelve poses a second, like stop-motion. It turned a weakness into a style, but it took many tries before they looked menacing rather than broken.
- **The boss.** The first version lasted twelve seconds. The next was unfair. The current one is about three minutes for a robot.
- **Brightness.** Daylight against candlelight is a huge range. One room was eight times too bright until the last full check.
- **Gaps in walls.** Test robots found two places where you could walk out of the world. A person would have found them on day one.

## What still isn't good
- **Nobody human has played it yet.** Every fight was tuned with a robot that aims well and never panics.
- **Voices are computer-made.** Clear, but the big emotional lines (Mum in the meadow, the Chandler letting go) would be better with three real actors. This is the single best upgrade you could buy.
- **Music and sound were built without ears.** I checked levels, lengths and tuning by measurement. I can't tell whether it moves anyone.
- **Hands and faces are simple.** Scarves and shadows hide a lot.
- **Thick light can still hide enemies.** I made beams fainter near you, which fixed the worst of it. With six or more beams crossing in one room you can still lose someone in the glow. It's partly the point, but watch whether it annoys people.
- **No remapping of keys, no controller support, and English only.**
- **No colour-blind check.** "Verdigris green can be holed" is backed up by the rivet pattern, but it hasn't been tested with anyone.

## Numbers
| What | Value | Trust it? |
|---|---|---|
| Whole download | about 37 MB, room by room as you go | measured |
| Robot, start to finish | about 15 minutes | measured |
| First-time player | about half an hour | **PLACEHOLDER – VERIFY** |
| Speed on an ordinary laptop | aims for 60 pictures a second, lowers sharpness if it can't | **PLACEHOLDER – VERIFY** |
| Speed on a four-year-old phone | aims for 60, probably 30 to 60 at reduced sharpness | **PLACEHOLDER – VERIFY** |
| Aim help on phones | bends shots up to about 5 degrees toward soft wax | set by me, feel not tested |
| Damage, healing, boss health | tuned so a robot rarely dies | **PLACEHOLDER – VERIFY** with people |

## What not to trust in a real product
- The difficulty, until five people who rarely play games have finished it while you watch without helping.
- Phone performance, until it has run on real phones. All my testing was on a simulated one.
- The save system across versions. It is one small note in the browser; clearing browser data erases it.
- The accessibility. There are subtitles, calm camera, slower looking and automatic help, but no expert has checked it.
- The licences, if money is involved. Everything is listed in `CREDITS.md` and is free to use as far as I can tell, but I'm not a lawyer.
