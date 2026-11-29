#!/usr/bin/env python3
"""Cria os textos de narração de um roteiro (campo "say" de cada cena e do "end"), faz push e espera o GitHub Actions gerar os MP3.
Uso: python3 tools/narrar.py roteiros/<id>.json <id>   (rodar dentro do clone do branch shorts)
Depois use "voice_dir": "narracao/<id>" no roteiro para o render.py."""
import json, sys, subprocess, time, os
r = json.load(open(sys.argv[1])); vid = sys.argv[2]
voz = r.get("voz", "en-US-BrianMultilingualNeural"); vel = r.get("vel", "+0%")
files = []
for k, s in enumerate(r["scenes"]):
    if s.get("say"): files.append((f"narracao/{vid}-{k+1:02d}", s["say"]))
if r["end"].get("say"): files.append((f"narracao/{vid}-fim", r["end"]["say"]))
os.makedirs("narracao", exist_ok=True)
for base, txt in files:
    open(base + ".txt", "w").write(f"#voz={voz}\n#vel={vel}\n{txt}\n")
g = ["git", "-c", "user.name=Lumbra Games", "-c", "user.email=lumbragames2026@gmail.com"]
subprocess.run(["git", "add", "narracao"], check=True)
subprocess.run(g + ["commit", "-q", "-m", f"Textos da narração {vid}"], check=True)
subprocess.run(["git", "push", "-q", "origin", "shorts"], check=True)
for i in range(40):
    time.sleep(15)
    subprocess.run(["git", "pull", "-q", "--rebase", "--autostash", "origin", "shorts"], check=False)
    if all(os.path.exists(b + ".mp3") for b, _ in files):
        print("ok", len(files), "áudios"); sys.exit(0)
print("ERRO: áudios não chegaram em 10 min; veja gh api repos/lumbragames/prancheta/actions/runs"); sys.exit(1)
