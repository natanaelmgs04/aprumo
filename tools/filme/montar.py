# junta quadros, narracao e som:  python tools/filme/montar.py PASTA_DOS_QUADROS
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import av, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); Q = sys.argv[1]; S = os.path.join(D, '../../public/filme'); os.makedirs(S, exist_ok=True)
m = json.load(open(os.path.join(Q, 'marcas.json'))); F = json.load(open(os.path.join(D, 'falas.json'), encoding='utf8')); R = 48000; N = m['quadros']; T = int(N / 30 * R)
falta = [i for i in range(N) if not os.path.exists(os.path.join(Q, 'f', f'{i:05d}.jpg'))]
if len(falta) > 3: sys.exit(f'faltam {len(falta)} quadros: grave de novo')
if falta: print('quadros repetidos do vizinho:', falta)
rng = np.random.default_rng(4); voz = np.zeros(T); fundo = np.zeros((T, 2))
for i, t in enumerate(m['marcas']):
    a = np.load(os.path.join(D, f'v{i}.npy')).astype(float); k = 240; a[:k] *= np.linspace(0, 1, k); a[-2400:] *= np.linspace(1, 0, 2400); p = int(t * R); a = a[:T - p]; voz[p:p + len(a)] += a
voz *= 10 ** (-18 / 20) / np.sqrt(np.mean(voz[np.abs(voz) > .01] ** 2))
voz = np.where(np.abs(voz) > .6, np.sign(voz) * (.6 + .25 * np.tanh((np.abs(voz) - .6) / .25)), voz)
# piano macio, quatro acordes, bem baixo
AC = [(41, 60, 64, 67, 72), (38, 57, 60, 65, 69), (43, 59, 62, 65, 69), (36, 55, 59, 64, 67)]; passo = 3.4; t = 0; j = 0
while t < N / 30 - 2.5:
    for z, n in enumerate(AC[j % 4]):
        f = 440 * 2 ** ((n - 69) / 12); d = np.arange(int(4.6 * R)) / R; o = sum(g * np.sin(2 * np.pi * f * h * d + z) * np.exp(-d * (.75 + .9 * h)) for h, g in ((1, 1), (2, .28), (3, .07))) * (1 - np.exp(-d * 90)); p = int((t + z * .11) * R); o = o[:max(0, T - p)] * (.9 if z == 0 else .55); pan = .5 + .12 * (z - 2) / 2; fundo[p:p + len(o), 0] += o * (1 - pan); fundo[p:p + len(o), 1] += o * pan
    t += passo; j += 1
r = np.arange(int(1.8 * R)) / R; L = 1 << int(np.ceil(np.log2(T + len(r))))
for c in (0, 1):
    e = rng.normal(size=len(r)) * np.exp(-r * 3.4); e = np.convolve(e, np.ones(14) / 14, 'same'); e /= np.sqrt(np.sum(e ** 2)); fundo[:, c] = fundo[:, c] * .7 + .5 * np.fft.irfft(np.fft.rfft(fundo[:, c], L) * np.fft.rfft(e, L), L)[:T]
fundo *= 10 ** (-31 / 20) / np.sqrt(np.mean(fundo ** 2))
env = np.convolve(np.abs(voz)[::480], np.ones(30) / 30, 'same'); env = np.interp(np.arange(T), np.arange(len(env)) * 480, np.clip(env / .05, 0, 1)); fundo *= (1.5 - .75 * env)[:, None]
for t in m['toques']:
    d = np.arange(int(.05 * R)) / R; o = .045 * np.sin(2 * np.pi * 1150 * d) * np.exp(-d * 130); p = int(t * R); fundo[p:p + len(o)] += o[:, None]
fim = np.clip((T - np.arange(T)) / (1.6 * R), 0, 1)[:, None]; som = np.clip((fundo + voz[:, None]) * fim, -.89, .89).astype(np.float32)
o = av.open(os.path.join(S, 'aprumo.mp4'), 'w', options={'movflags': '+faststart'}); v = o.add_stream('libx264', rate=30); v.width, v.height, v.pix_fmt = 1920, 1080, 'yuv420p'; v.options = {'crf': '20', 'preset': 'fast', 'profile': 'high'}; cc = v.codec_context; cc.color_primaries = cc.color_trc = cc.colorspace = 1; cc.color_range = 1; cc.thread_count = 0
a = o.add_stream('aac', rate=R, layout='stereo'); a.bit_rate = 160000
def le(i):
    i -= i in falta; f = av.VideoFrame.from_ndarray(np.asarray(Image.open(os.path.join(Q, 'f', f'{i:05d}.jpg')).convert('RGB')), 'rgb24'); return f.reformat(format='yuv420p', dst_colorspace=1, dst_color_range=1)
with ThreadPoolExecutor(4) as ex:
    for b in range(0, N, 24):
        for i, f in enumerate(ex.map(le, range(b, min(N, b + 24))), b):
            f.pts = i
            for p in v.encode(f): o.mux(p)
for p in v.encode(): o.mux(p)
for i in range(0, T, 1024):
    b = som[i:i + 1024]; f = av.AudioFrame.from_ndarray(np.ascontiguousarray(b.T), 'fltp', 'stereo'); f.sample_rate = R; f.pts = i
    for p in a.encode(f): o.mux(p)
for p in a.encode(): o.mux(p)
o.close()
h = lambda s: f'{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{s % 60:06.3f}'
def partes(t, i, d):
    p = [t] if len(t) < 62 else None
    if not p:
        c = [k for k in range(20, len(t) - 12) if t[k - 1] in '.,?' and t[k] == ' '] or [t.rfind(' ', 0, len(t) // 2)]; k = min(c, key=lambda k: abs(k - len(t) / 2)); p = [t[:k], t[k + 1:]]
    for x in p: q = d * len(x) / sum(map(len, p)); yield i, i + q, x; i += q
open(os.path.join(S, 'legenda.vtt'), 'w', encoding='utf8').write('WEBVTT\n\n' + '\n'.join(f'{h(a)} --> {h(b)}\n{x}\n' for f, t in zip(F, m['marcas']) for a, b, x in partes(f['t'], t, f['d'])))
Image.open(os.path.join(Q, 'f', f'{N - 25:05d}.jpg')).convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(S, 'capa.jpg'), quality=86)
print(os.path.getsize(os.path.join(S, 'aprumo.mp4')) / 1e6, 'MB', N / 30, 's pico', float(np.abs(som).max()))
