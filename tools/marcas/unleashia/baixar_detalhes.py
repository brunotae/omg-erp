# Unleashia: baixa galeria + imagens do detalhe da loja oficial coreana e faz OCR (tesseract kor+eng).
# Roda no GitHub Actions. Saída: out/unleashia/p{no}/g###.jpg, d###.jpg e ocr.json (sobe no ramo imagens-tmp).
import json, os, sys, time, urllib.request, urllib.parse, subprocess
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
UA = {"user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/129 Safari/537.36",
      "referer": "https://unleashiacosmetics.com/"}
NOS = sys.argv[1].split(",")
kr = {p["no"]: p for p in json.load(open("tools/marcas/unleashia/dados/kr.json"))["produtos"]}
def get(u):
    u = ("https:" + u) if u.startswith("//") else u
    u = urllib.parse.quote(u, safe=":/%?=&+")
    for t in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except Exception as e:
            if t == 2: print("falhou", u, e); return None
            time.sleep(4)
def salvar(b, cam, larg):
    tmp = cam + ".orig"; open(tmp, "wb").write(b)
    try:
        im = Image.open(tmp); im.load()
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA"); bg = Image.new("RGB", im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[-1]); im = bg
        else: im = im.convert("RGB")
        return im, tmp
    except Exception as e: print("img ruim", cam, e); os.remove(tmp); return None, None
for no in NOS:
    p = kr[no]; d = f"out/unleashia/p{no}"; os.makedirs(d, exist_ok=True); ocr = {}
    for i, u in enumerate(p.get("galeria", [])[:20], 1):
        b = get(u)
        if not b: continue
        im, tmp = salvar(b, f"{d}/g{i:03d}", 1600)
        if im: im.save(f"{d}/g{i:03d}.png"); os.remove(tmp)  # galeria em PNG (pode ter fundo transparente perdido; ok)
    for i, u in enumerate(p.get("detalhe_imgs", []), 1):
        b = get(u)
        if not b: continue
        im, tmp = salvar(b, f"{d}/d{i:03d}", 860)
        if not im: continue
        # OCR em fatias de até 1500 px de altura
        txt = []
        for y in range(0, im.height, 1500):
            fat = im.crop((0, y, im.width, min(im.height, y + 1500))); fat.save("/tmp/f.png")
            r = subprocess.run(["tesseract", "/tmp/f.png", "-", "-l", "kor+eng", "--psm", "6"], capture_output=True, text=True)
            txt.append(r.stdout.strip())
        ocr[f"d{i:03d}"] = {"url": u, "w": im.width, "h": im.height, "texto": "\n".join(txt)}
        if im.width > 860: im = im.resize((860, round(im.height * 860 / im.width)), Image.LANCZOS)
        im.save(f"{d}/d{i:03d}.jpg", quality=82); os.remove(tmp)
    json.dump(ocr, open(f"{d}/ocr.json", "w"), ensure_ascii=False, indent=1)
    print(no, len(ocr), "detalhes")
