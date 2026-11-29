#!/usr/bin/env python3
"""Renderiza um short vertical 1080x1920 do Prancheta a partir de um roteiro JSON.
Uso: python3 render.py roteiro.json saida.mp4
Roteiro: {"hook": "...", "scenes": [{"img": "shots/x.png", "from": [x,y,w,h], "to": [x,y,w,h],
          "tag": "NOVIDADE", "title": "Texto grande", "caption": "texto menor", "dur": 6}],
          "end": {"title": "...", "caption": "..."}, "seed": 1}
Coordenadas de crop no espaço da captura 1920x1080."""
import json, sys, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size)
GREEN = (52, 211, 130); WHITE = (245, 248, 246); GREY = (170, 185, 178)

def ease(t): return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, t)))

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0]-1, im.size[1]-1], r, fill=255)
    out = Image.new("RGBA", im.size); out.paste(im, (0, 0), m); return out

def text_block(draw, y, lines, fnt, fill, alpha=255, shadow=True):
    for ln in lines:
        w = draw.textlength(ln, font=fnt); x = (W - w) / 2
        if shadow: draw.text((x+3, y+4), ln, font=fnt, fill=(0, 0, 0, int(alpha*0.6)))
        draw.text((x, y), ln, font=fnt, fill=fill + (alpha,))
        y += int(fnt.size * 1.12)
    return y

def make_bg(seed):
    g = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    g[..., 0] = 6 + 6*yy; g[..., 1] = 22 + 18*(1-yy); g[..., 2] = 16 + 8*yy
    return g

def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    import os
    def alen(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode().strip())
    vdir = spec.get("voice_dir")
    if vdir:
        for k, s_ in enumerate(spec["scenes"]):
            f = f"{vdir}-{k+1:02d}.mp3"
            if os.path.exists(f): s_["voice"] = f; s_["dur"] = max(s_.get("dur", 4), alen(f) + 0.6)
        f = f"{vdir}-fim.mp3"
        if os.path.exists(f): spec["end"]["voice"] = f; spec["end"]["dur"] = max(spec["end"].get("dur", 4), alen(f) + 0.8)
    random.seed(spec.get("seed", 1))
    base = make_bg(0)
    imgs = {s["img"]: Image.open(s["img"]).convert("RGB") for s in spec["scenes"]}
    fh, fh2, ft, fc = font("InterDisplay-BlackItalic.otf", 96), font("InterDisplay-BlackItalic.otf", 78), font("Inter-ExtraBold.otf", 34), font("Inter-SemiBoldItalic.otf", 46) if False else font("Inter-ExtraBold.otf", 44)
    flogo = font("InterDisplay-BlackItalic.otf", 54)
    scenes = spec["scenes"]; end = spec["end"]; hook = spec["hook"]
    total = sum(s["dur"] for s in scenes) + end.get("dur", 5)
    nfr = int(total * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", out + ".v.mp4"], stdin=subprocess.PIPE)
    bgimg = Image.fromarray(base.astype(np.uint8))
    # brilho de fundo
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([-300, 500, 1380, 1500], fill=(40, 200, 120, 60)); glow = glow.filter(ImageFilter.GaussianBlur(160))
    bgimg = Image.alpha_composite(bgimg.convert("RGBA"), glow)
    starts = []; t0 = 0
    for s in scenes: starts.append(t0); t0 += s["dur"]
    PW, PH = 1000, 900; PX, PY = (W-PW)//2, 540
    blur_cache = {}
    for fi in range(nfr):
        t = fi / FPS
        frame = bgimg.copy(); d = ImageDraw.Draw(frame)
        # logo topo
        d.text((60, 70), "PRAN", font=flogo, fill=WHITE + (255,)); lw = d.textlength("PRAN", font=flogo)
        d.text((60+lw, 70), "CHETA", font=flogo, fill=GREEN + (255,))
        d.text((W-60-d.textlength("LUMBRA GAMES", font=ft), 86), "LUMBRA GAMES", font=ft, fill=GREY + (255,))
        if t < starts[-1] + scenes[-1]["dur"]:
            i = max(k for k, st in enumerate(starts) if st <= t); s = scenes[i]; lt = (t - starts[i]) / s["dur"]
            im = imgs[s["img"]]
            a, b = s["from"], s["to"]; e = ease(lt)
            x, y, w, h = [a[j] + (b[j]-a[j])*e for j in range(4)]
            # ajusta proporção do painel
            ar = PW / PH
            if w / h > ar: nw = h*ar; x += (w-nw)/2; w = nw
            else: nh = w/ar; y += (h-nh)/2; h = nh
            IW, IH = im.size
            if w > IW: w = IW; h = w/ar
            if h > IH: h = IH; w = h*ar
            x = max(0, min(x, IW-w)); y = max(0, min(y, IH-h))
            crop = im.resize((PW, PH), Image.LANCZOS, box=(x, y, x+w, y+h))
            # entrada
            ina = min(1, (t - starts[i]) / 0.35); outa = min(1, (starts[i] + s["dur"] - t) / 0.25)
            alpha = min(ina, outa); slide = int((1-ease(ina))*60)
            panel = rounded(crop, 34)
            sh = Image.new("RGBA", (PW+80, PH+80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 50, PW+40, PH+50], 34, fill=(0, 0, 0, 170))
            sh = sh.filter(ImageFilter.GaussianBlur(22))
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            layer.alpha_composite(sh, (PX-40, PY-40+slide)); layer.alpha_composite(panel, (PX, PY+slide))
            ImageDraw.Draw(layer).rounded_rectangle([PX, PY+slide, PX+PW-1, PY+PH-1+slide], 34, outline=GREEN + (200,), width=4)
            if alpha < 1:
                arr = np.array(layer); arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8); layer = Image.fromarray(arr)
            frame.alpha_composite(layer)
            d = ImageDraw.Draw(frame)
            # gancho fixo nos 3 primeiros segundos, depois título da cena
            A = int(255*alpha)
            if s.get("tag"):
                tw = d.textlength(s["tag"], font=ft) + 44; tx = (W - tw) / 2
                d.rounded_rectangle([tx, 200, tx+tw, 258], 29, fill=GREEN + (A,)); d.text((tx+22, 208), s["tag"], font=ft, fill=(4, 30, 18, A))
            title = hook if (i == 0 and t < 2.8 and hook) else s["title"]
            fnt = fh if len(title) < 28 else fh2
            text_block(d, 290, wrap(d, title.upper(), fnt, W-100)[:3], fnt, WHITE, A)
            if s.get("caption"):
                text_block(d, PY+PH+70, wrap(d, s["caption"], fc, W-140)[:4], fc, GREY, A, shadow=False)
            # barra de progresso
            prog = t / total; d.rounded_rectangle([60, H-90, W-60, H-80], 5, fill=(255, 255, 255, 40))
            d.rounded_rectangle([60, H-90, 60+(W-120)*prog, H-80], 5, fill=GREEN + (255,))
        else:
            et = t - (starts[-1] + scenes[-1]["dur"]); A = int(255*min(1, et/0.4))
            yy = 620
            for k, ln in enumerate(wrap(d, end["title"].upper(), fh, W-100)):
                w = d.textlength(ln, font=fh); d.text(((W-w)/2, yy), ln, font=fh, fill=(GREEN if k else WHITE) + (A,)); yy += 110
            yy += 40
            for ln in wrap(d, end.get("caption", ""), fc, W-140):
                w = d.textlength(ln, font=fc); d.text(((W-w)/2, yy), ln, font=fc, fill=GREY + (A,)); yy += 60
            btn = end.get("button", "BAIXE GRÁTIS · LINK NA BIO"); bw = d.textlength(btn, font=ft) + 90; bx = (W-bw)/2
            pulse = 1 + 0.03*math.sin(et*6)
            d.rounded_rectangle([bx, yy+60, bx+bw, yy+60+96*pulse], 48, fill=GREEN + (A,)); d.text((bx+45, yy+87), btn, font=ft, fill=(4, 30, 18, A))
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    # áudio: música (abaixada quando tem voz) + vozes no início de cada cena
    music = spec.get("music", "music.wav")
    ins = ["-i", out + ".v.mp4", "-i", music]; filt = []; labels = []
    voices = [(starts[k] + 0.25, sc["voice"]) for k, sc in enumerate(scenes) if sc.get("voice")]
    if end.get("voice"): voices.append((starts[-1] + scenes[-1]["dur"] + 0.3, end["voice"]))
    for j, (st, f) in enumerate(voices):
        ins += ["-i", f]; ms = int(st * 1000)
        filt.append(f"[{j+2}:a]adelay={ms}|{ms},volume=1.6[v{j}]"); labels.append(f"[v{j}]")
    mv = "0.28" if voices else "0.9"
    filt.append(f"[1:a]atrim=0:{total},volume={mv}[m]")
    filt.append("[m]" + "".join(labels) + f"amix=inputs={len(labels)+1}:duration=first:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{total}", "-movflags", "+faststart", out], check=True)
    os.remove(out + ".v.mp4")
    print("ok", out, f"{total:.1f}s")

if __name__ == "__main__": main()
