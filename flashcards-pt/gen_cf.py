#!/usr/bin/env python3
"""
Рисует недостающие картинки через Cloudflare Workers AI (FLUX.2 klein 4b) —
замена Grok, когда у него нет подписки. Бесплатно: 10 000 нейронов в день,
одна картинка 1024×768 ≈ 80 нейронов, то есть до ~120 картинок в день.

Запросы идут через свой воркер cartoes-img (../cartoes-img-worker), ключ —
~/.claude/secrets/cartoes-img.env (IMG_KEY). Пишет img/gen_<id>.png, дальше
как обычно: make_jobs.py → pack_images.py → contact_sheet.py → build_portu.py.

    python gen_cf.py                 # все карточки со сценой, у которых нет картинки
    python gen_cf.py --src extra17   # только одна партия
"""
import base64, io, json, os, sys, time, urllib.error, urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
D = lambda *p: os.path.join(ROOT, *p)
URL = "https://cartoes-img.assist-13b1e5.workers.dev"
PARTS = ["scenes_v2_nouns.json", "scenes_v2_adj.json", "scenes_v2_verbs.json", "scenes_v2_rest.json"]

# те же правила, что в промпте Grok (regen_all.py), но одной строкой перед сценой
RULES = ("Photorealistic photograph, natural lighting, sharp focus. Show only what is described; "
         "the subject fills most of the frame against a simple, uncluttered background. "
         "No text, letters, captions, logos or watermarks anywhere. ")


def key():
    p = os.path.expanduser(r"~\.claude\secrets\cartoes-img.env")
    for line in open(p, encoding="utf-8"):
        if line.startswith("IMG_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("нет IMG_KEY в " + p)


def scenes():
    out = {}
    for p in PARTS:
        d = json.load(open(D("data", p), encoding="utf-8"))
        d.pop("_comment", None)
        out.update(d)
    return out


def draw(prompt, k, tries=4):
    body = json.dumps({"prompt": prompt, "width": 1024, "height": 768}).encode()
    for t in range(tries):
        req = urllib.request.Request(URL, data=body, headers={
            "x-key": k, "content-type": "application/json", "user-agent": "cartoes-img-client"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=180))
            if d.get("image"):
                return base64.b64decode(d["image"])
            err = d
        except urllib.error.HTTPError as e:
            err = f"{e.code} {e.read()[:300]!r}"
        except Exception as e:
            err = repr(e)
        print(f"    попытка {t+1}: {err}")
        time.sleep(10 * (t + 1))
    return None


def main():
    src = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else None
    sc, k = scenes(), key()
    cards = json.load(open(D("data", "words.json"), encoding="utf-8"))
    todo = [c for c in cards if c["pt"] in sc and not c.get("rude")
            and (src is None or src in c.get("sources", []))
            and not (os.path.exists(D("img", f"gen_{c['id']}.png")) and os.path.getsize(D("img", f"gen_{c['id']}.png")) > 0)]
    print(f"к генерации: {len(todo)}")
    ok, t0 = 0, time.time()
    for i, c in enumerate(todo, 1):
        raw = draw(RULES + sc[c["pt"]], k)
        if not raw:
            print(f"[{i}/{len(todo)}] {c['pt']}: не вышло"); continue
        Image.open(io.BytesIO(raw)).convert("RGB").save(D("img", f"gen_{c['id']}.png"))
        ok += 1
        print(f"[{i}/{len(todo)}] {c['pt']}: ok")
    print(f"\nготово {ok} из {len(todo)} за {(time.time()-t0)/60:.1f} мин")


if __name__ == "__main__":
    main()
