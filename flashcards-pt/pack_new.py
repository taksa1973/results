#!/usr/bin/env python3
"""
Пакует картинки ОДНОЙ партии: img/gen_<id>.png → ../cartoes-img/«перевод — слово.webp»
и прописывает пути в data/words.json. В отличие от pack_images.py не трогает
остальную колоду. Повторный запуск перезаписывает те же файлы.

    python pack_new.py extra18
    python pack_new.py extra18 --tar out.tgz   # ещё и архив для сервера (index.html + картинки партии)
"""
import json, os, sys, tarfile

from PIL import Image

import make_jobs, pack_images

ROOT = os.path.dirname(os.path.abspath(__file__))
D = lambda *p: os.path.join(ROOT, *p)
OUT = pack_images.OUT_DIR
PUBLIC = os.path.abspath(os.path.join(ROOT, "..", "portu-server", "public"))


def main():
    src = sys.argv[1]
    cards = json.load(open(D("data", "words.json"), encoding="utf-8"))
    batch = [c for c in cards if src in c.get("sources", []) and not c.get("rude")]

    if "--tar" in sys.argv:
        out = sys.argv[sys.argv.index("--tar") + 1]
        with tarfile.open(out, "w:gz", format=tarfile.PAX_FORMAT) as t:
            t.add(os.path.join(PUBLIC, "index.html"), arcname="public/index.html")
            for c in batch:
                t.add(os.path.join(OUT, os.path.basename(c["image"])), arcname="public/" + c["image"])
        print(f"архив: {len(batch)} картинок, {os.path.getsize(out)//1024} КБ")
        return

    busy = {os.path.basename(c["image"]).lower() for c in cards if c.get("image") and c not in batch}
    n = 0
    for c in batch:
        png = D("img", f"gen_{c['id']}.png")
        if not os.path.exists(png) or not os.path.getsize(png):
            print("  ! нет картинки:", c["pt"]); continue
        name = os.path.splitext(make_jobs.filename(c))[0] + ".webp"
        if name.lower() in busy:
            name = f"{name[:-5]} ({c['id']}).webp"
        im = Image.open(png).convert("RGB")
        h = round(im.height * pack_images.WIDTH / im.width)
        im.resize((pack_images.WIDTH, h), Image.LANCZOS).save(
            os.path.join(OUT, name), "WEBP", quality=pack_images.QUALITY, method=6)
        c["image"] = "cartoes-img/" + name
        c["credit"] = {"author": "", "url": "", "source": "FLUX.2 klein (Cloudflare Workers AI)",
                       "license": "сгенерировано ИИ"}
        n += 1
    json.dump(cards, open(D("data", "words.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"упаковано {n} из {len(batch)}")


if __name__ == "__main__":
    main()
