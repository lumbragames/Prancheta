#!/usr/bin/env python3
"""Gera uma trilha original (sem direitos autorais) estilo 'hype' para shorts. Uso: music.py saida.wav segundos seed"""
import sys, numpy as np, wave
out, dur, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = np.random.default_rng(seed); SR = 44100
bpm = [112, 118, 124, 128][seed % 4]; beat = 60 / bpm; n = int(SR * dur); t = np.arange(n) / SR
mix = np.zeros(n)
keys = [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]]  # i - VI - VII - v (menor)
root = [45, 47, 43, 48][seed % 4]
def f(m): return 440 * 2 ** ((m - 69) / 12)
def env(L, a=0.005, r=0.2):
    e = np.ones(L); A = int(a*SR); e[:A] = np.linspace(0, 1, A); e *= np.exp(-np.arange(L)/(r*SR)); return e
bar = beat * 4
for k in range(int(dur / beat) + 1):
    s = int(k * beat * SR)
    if s >= n: break
    # kick
    L = min(int(0.35*SR), n-s); tt = np.arange(L)/SR
    mix[s:s+L] += 0.9*np.sin(2*np.pi*(50 + 90*np.exp(-tt*30))*tt)*np.exp(-tt*9)
    # clap no 2 e 4
    if k % 2 == 1:
        L = min(int(0.2*SR), n-s); mix[s:s+L] += 0.28*rng.standard_normal(L)*np.exp(-np.arange(L)/SR*22)
    # hats colcheias
    for h in (0, 0.5):
        hs = int((k+h)*beat*SR); L = min(int(0.05*SR), n-hs)
        if L > 0:
            noise = rng.standard_normal(L); noise = np.diff(noise, prepend=0)
            mix[hs:hs+L] += 0.10*noise*np.exp(-np.arange(L)/SR*80)
# acordes pad + baixo
for b in range(int(dur / bar) + 1):
    s = int(b*bar*SR); L = min(int(bar*SR), n-s)
    if L <= 0: break
    ch = keys[b % 4]; tt = np.arange(L)/SR
    pad = sum(np.sign(np.sin(2*np.pi*f(root+12+c)*tt))*0.5 + np.sin(2*np.pi*f(root+12+c)*1.003*tt) for c in ch)
    e = np.minimum(1, tt/0.3) * np.minimum(1, (L/SR - tt)/0.1)
    mix[s:s+L] += 0.045*pad*e
    for q in range(8):  # baixo em colcheias
        qs = s + int(q*beat/2*SR); QL = min(int(beat/2*SR*0.9), n-qs)
        if QL <= 0: break
        qt = np.arange(QL)/SR
        mix[qs:qs+QL] += 0.22*np.sin(2*np.pi*f(root-12+ch[0])*qt)*env(QL, 0.003, 0.12)
# lead simples a partir do 2º compasso
scale = [0, 2, 3, 5, 7, 8, 10, 12]
for k in range(int(4/0.5), int(dur/beat*2)):
    if rng.random() < 0.45: continue
    s = int(k*beat/2*SR); L = min(int(beat/2*SR), n-s)
    if L <= 0: break
    m = root + 24 + scale[rng.integers(0, 8)]; tt = np.arange(L)/SR
    mix[s:s+L] += 0.05*np.sin(2*np.pi*f(m)*tt)*env(L, 0.01, 0.15)
# fade
fade = int(1.5*SR); mix[-fade:] *= np.linspace(1, 0, fade); mix[:int(0.05*SR)] *= np.linspace(0, 1, int(0.05*SR))
mix = np.tanh(mix*1.2) * 0.6
data = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes()); w.close()
print("ok", out)
