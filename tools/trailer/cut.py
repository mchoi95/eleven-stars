"""Cuts the trailer from filmed scenes. usage: cut.py film_dir sound_dir out.mp4 edit.json"""
import sys, json, subprocess, numpy as np, soundfile as sf
F, T, OUT, E = sys.argv[1:5]; E = json.load(open(E)); SR = 44100; FPS = 30; BAR = 4 * 60 / 132
db = lambda x: 10 ** (x / 20)
N = int((E['end'] + .1) * SR); mix = np.zeros((N, 2)); duck = np.zeros(N)
def env(n, fi, fo):
    e = np.ones(n); a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] *= np.linspace(0, 1, a) ** 1.5
    if b: e[-b:] *= np.linspace(1, 0, b) ** 1.5
    return e
def read(p, a=0, d=None): x, r = sf.read(p, start=int(a * SR), frames=-1 if d is None else int(d * SR), always_2d=True); assert r == SR, p; return np.repeat(x, 2, 1) if x.shape[1] == 1 else x
def put(x, at, g=0): i = int(at * SR); m = min(len(x), N - i); mix[i:i + m] += x[:m] * db(g)
# pictures: list of [clip, from, start, length]
P = []
for s in E['shots']:
    st = s.get('at', E['c'] + s.get('bar', 0) * BAR); d = s.get('dur', s.get('bars', 0) * BAR); P.append((s, st, d))
for s, st, d in P: put(read(f"{F}/{s['clip']}_900.wav", s['in'], d) * env(int(d * SR), s.get('fi', .015), s.get('fo', .04))[:, None][:len(read(f"{F}/{s['clip']}_900.wav", s['in'], d))], st, s.get('g', 0))
VO = [(v, read(f"{T}/{v['id']}.wav") * db(v.get('g', 0))) for v in E['voice']]
for v, x in VO: i = int(v['at'] * SR); duck[i:i + len(x)] = 1
k = np.hanning(int(.5 * SR)); k /= k.sum(); duck = np.convolve(duck, k, 'same')
for m in E['music']:
    x = read(f"{T}/{m['id']}.wav", m['in'], m['dur']); at = m.get('at', E['c'] + m.get('bar', 0) * BAR); x = x * env(len(x), m.get('fi', .01), m.get('fo', .02))[:, None]; i = int(at * SR); n = min(len(x), N - i); mix[i:i + n] += x[:n] * db(m['g']) * (1 - duck[i:i + n, None] * (1 - db(-m.get('duck', 6))))
for m in E['sfx']: put(read(f"{T}/{m['id']}.wav"), m['at'], m.get('g', 0))
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
for v, x in VO:
    i = int(v['at'] * SR); print(v['id'], 'voice above everything else by', round(rms(x) - rms(mix[i:i + len(x)]), 1), 'dB'); put(x, v['at'])
print('loudness by 4 s:', [round(rms(mix[i:i + 4 * SR])) for i in range(0, N, 4 * SR)], 'peak', round(float(abs(mix).max()), 2))
sf.write(OUT + '.wav', np.tanh(mix * .9) / .9 * .97, SR)
if 'sound' in sys.argv[5:]: sys.exit()
# picture
inp, fl = [], []
def add(p, *o): inp.extend([*o, '-i', p]); return inp.count('-i') - 1
fl.append(f"color=black:s=1600x900:r={FPS}:d={E['end']}[v0]"); last = 'v0'
for j, (s, st, d) in enumerate(P):
    a = round(s['in'] * FPS); n = round((st + d) * FPS) - round(st * FPS); i = add(f"{F}/{s['clip']}_900.mp4"); f = f"[{i}:v]trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS"
    if s.get('zoom'): z = s['zoom']; f += f",scale={int(1600 * z) // 2 * 2}:{int(900 * z) // 2 * 2},crop=1600:900:{s.get('zx', .5)}*(iw-1600):{s.get('zy', .5)}*(ih-900)"
    if s.get('vi'): f += f",fade=in:st=0:d={s['vi']}"
    if s.get('vo'): f += f",fade=out:st={n / FPS - s['vo']:.3f}:d={s['vo']}"
    fl.append(f + f",setpts=PTS+{round(st * FPS)}/{FPS}/TB[p{j}]"); fl.append(f"[{last}][p{j}]overlay=eof_action=pass[q{j}]"); last = f'q{j}'
for k, (img, at, d) in enumerate(E['cards']):
    i = add(f"{T}/{img}.png", '-loop', '1', '-framerate', str(FPS), '-t', str(E['end'])); fl.append(f"[{i}:v]format=rgba,fade=in:st={at}:d={d}:alpha=1[t{k}]"); fl.append(f"[{last}][t{k}]overlay=eof_action=pass[u{k}]"); last = f'u{k}'
fl.append(f"[{last}]fade=out:st={E['end'] - 1.6}:d=1.4,format=yuv420p[out]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-i', OUT + '.wav', '-filter_complex', ';'.join(fl), '-map', '[out]', '-map', f"{inp.count('-i')}:a", '-t', str(E['end']), '-r', str(FPS), '-c:v', 'libx264', '-crf', E.get('crf', '19'), '-preset', 'medium', '-maxrate', '7M', '-bufsize', '14M', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=14', '-ar', '44100', '-movflags', '+faststart', OUT], check=True)
