"""Gera uma trilha instrumental original (sem direito autoral de terceiros) e um
efeito de passagem. Uso: python trilha.py <pasta_saida> [bpm]"""
import sys, wave, numpy as np
out = sys.argv[1]; bpm = float(sys.argv[2]) if len(sys.argv) > 2 else 104
sr = 48000; beat = 60 / bpm; bars = 16; n = int(sr * beat * 4 * bars)
t = np.arange(n) / sr
rng = np.random.default_rng(7)
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y
def poe(mix, som, ini):
    i = int(ini * sr); f = min(len(mix), i + len(som))
    if f > i: mix[i:f] += som[: f - i]
prog = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]  # Am7 Fmaj7 Cmaj7 G7
L = np.zeros(n); Rr = np.zeros(n)
# pad: ondas suaves desafinadas, entrando devagar em cada acorde
for b in range(bars):
    ac = prog[b % 4]; d = beat * 4; m = int(sr * d); tt = np.arange(m) / sr
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (d - tt) / 0.5)
    for k, nt in enumerate(ac):
        f = nota(nt)
        s = sum(np.sin(2 * np.pi * f * (1 + dt) * tt + ph) + 0.35 * np.sin(4 * np.pi * f * (1 + dt) * tt) for dt, ph in ((-0.003, 0), (0.003, 1.3)))
        poe(L, 0.045 * env * s * (0.8 if k % 2 else 1.1), b * d); poe(Rr, 0.045 * env * s * (1.1 if k % 2 else 0.8), b * d)
    # baixo: tônica em colcheias pontuadas
    fb = nota(ac[0] - 12)
    for st in (0, 1.5, 2.5, 3.5):
        dd = beat * 0.9; mm = int(sr * dd); t2 = np.arange(mm) / sr
        sb = np.sin(2 * np.pi * fb * t2) * np.exp(-t2 * 3.2) * np.minimum(1, t2 / 0.008)
        poe(L, 0.30 * sb, b * d + st * beat); poe(Rr, 0.30 * sb, b * d + st * beat)
    # arpejo com eco
    if b >= 4:
        for q in range(8):
            f = nota(ac[[0, 2, 1, 3, 2, 1, 3, 2][q]] + 12); dd = 0.42; mm = int(sr * dd); t2 = np.arange(mm) / sr
            pl = (np.sin(2 * np.pi * f * t2) + 0.4 * np.sin(4 * np.pi * f * t2)) * np.exp(-t2 * 9) * np.minimum(1, t2 / 0.004)
            for eco, g in ((0, 1.0), (0.75 * beat, 0.42), (1.5 * beat, 0.18)):
                pan = 0.5 + 0.35 * np.sin(q + eco)
                poe(L, 0.075 * g * pl * (1 - pan) * 2, b * d + q * beat / 2 + eco); poe(Rr, 0.075 * g * pl * pan * 2, b * d + q * beat / 2 + eco)
# bateria: entra no compasso 2
kick_t = np.arange(int(sr * 0.32)) / sr
kick = np.sin(2 * np.pi * (48 * kick_t + 62 * (1 - np.exp(-kick_t * 28)) / 28 * 1.0) + 0) * np.exp(-kick_t * 9)
kick = np.sin(2 * np.pi * np.cumsum(45 + 95 * np.exp(-kick_t * 30)) / sr) * np.exp(-kick_t * 8.5)
ruido = rng.standard_normal(int(sr * 0.22))
cx_t = np.arange(len(ruido)) / sr
caixa = (ruido - lp(ruido, 0.12)) * np.exp(-cx_t * 22) * 0.5 + np.sin(2 * np.pi * 190 * cx_t) * np.exp(-cx_t * 30) * 0.3
hr = rng.standard_normal(int(sr * 0.06)); hat = (hr - lp(hr, 0.5)) * np.exp(-np.arange(len(hr)) / sr * 75)
duck = np.ones(n)
for b in range(2, bars):
    for q in range(4):
        ini = (b * 4 + q) * beat
        if q in (0, 2) or (q == 3 and b % 4 == 3):
            poe(L, 0.55 * kick, ini); poe(Rr, 0.55 * kick, ini)
            i = int(ini * sr); m = int(sr * 0.22); f = min(n, i + m); duck[i:f] = np.minimum(duck[i:f], 0.55 + 0.45 * np.linspace(0, 1, m)[: f - i])
        if q in (1, 3):
            poe(L, 0.20 * caixa, ini); poe(Rr, 0.20 * caixa, ini)
        for h in (0, 0.5):
            g = 0.055 if h == 0 else 0.085
            poe(L, g * hat * 0.8, ini + h * beat); poe(Rr, g * hat * 1.2, ini + h * beat)
st = np.stack([L, Rr], 1)
pico = np.abs(st).max(); st = np.tanh(st / pico * 1.6) * 0.85
def grava(nome, x):
    with wave.open(f"{out}/{nome}", "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes())
grava("trilha-4core.wav", st)
# passagem: sopro de ruído filtrado que sobe e some
m = int(sr * 0.55); tt = np.arange(m) / sr; r = rng.standard_normal(m)
env = np.sin(np.pi * tt / 0.55) ** 2
sopro = np.zeros(m); acc = 0.0
for i in range(m):
    a = 0.02 + 0.5 * (i / m) ** 2; acc += a * (r[i] - acc); sopro[i] = acc
sopro = sopro * env; sopro = sopro / np.abs(sopro).max() * 0.6
grava("passagem.wav", np.stack([sopro * np.linspace(1, 0.4, m), sopro * np.linspace(0.4, 1, m)], 1))
print("ok", round(n / sr, 1), "s")
