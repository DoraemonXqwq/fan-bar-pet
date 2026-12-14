"""Build all animation views (full-body breathing, expression, real flipbooks)."""
import json
import os
import re

from PIL import Image

IMG = r"D:\FanPet\build\fan_images"
PREFIX = "PUKEY_GODDESS_SHOT_TRICK_Content_Bacchus_Art_Character_Fam_Texture_"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
VIEWS = os.path.join(OUT, "views")

STAND1 = "T_FAM_STAND_T_FAM_STAND1_I_TYPEA"
STAND2 = "T_FAM_STAND_T_FAM_STAND2_I_TYPEA"
CHEERS = "T_FAM_CHEERS_A_TYPEA"
STANDBY = "T_FAM_STANDBY_A_TYPEC_02"

FRAME_SCALES = [(1.000, 1.000), (0.998, 1.003), (0.996, 1.006), (0.995, 1.008),
                (0.995, 1.009), (0.996, 1.006), (0.998, 1.003), (1.000, 1.000)]


def load(name):
    return Image.open(os.path.join(IMG, PREFIX + name + ".png")).convert("RGBA")


def premult_bgra(im):
    w, h = im.size
    px = im.load()
    buf = bytearray(w * h * 4)
    i = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a:
                buf[i] = (b * a + 127) // 255
                buf[i + 1] = (g * a + 127) // 255
                buf[i + 2] = (r * a + 127) // 255
                buf[i + 3] = a
            i += 4
    return bytes(buf)


def flipbook(base, height):
    """Composite FRONT over BACK for every frame, crop to a common box, scale."""
    frames = {}
    for f in os.listdir(IMG):
        if not f.endswith(".png") or not f.startswith(PREFIX):
            continue
        short = f[len(PREFIX):-4]
        m = re.match(r"^(?P<stem>.+?)_(?P<num>\d{4})$", short)
        if not m:
            continue
        stem, num = m.group("stem"), int(m.group("num"))
        part = stem.split("_T_FAM_")[0]
        if part.endswith("_FRONT"):
            side, key = "front", part[:-6]
        elif part.endswith("_BACK"):
            side, key = "back", part[:-5]
        elif "_FRONT_" in part:
            side, key = "front", part.split("_FRONT_")[0]
        elif "_BACK_" in part:
            side, key = "back", part.split("_BACK_")[0]
        else:
            side, key = "single", part
        if key != base:
            continue
        frames.setdefault(num, {})[side] = load(short)
    ims = []
    for num in sorted(frames):
        e = frames[num]
        if "back" in e and "front" in e:
            ims.append(Image.alpha_composite(e["back"], e["front"]))
        else:
            ims.append(e.get("front") or e.get("back") or e.get("single"))
    if not ims:
        raise SystemExit("no frames for " + base)
    box = None
    for im in ims:
        bb = im.getbbox()
        if bb:
            box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]),
                                          max(box[2], bb[2]), max(box[3], bb[3]))
    scaled = []
    scale = height / (box[3] - box[1])
    for im in ims:
        c = im.crop(box)
        scaled.append(c.resize((max(1, round(c.width * scale)), max(1, round(c.height * scale))), Image.LANCZOS))
    w = max(s.width for s in scaled)
    h = max(s.height for s in scaled)
    canvas = []
    for s in scaled:
        cv = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        cv.paste(s, ((w - s.width) // 2, 0), s)
        canvas.append(cv)
    return canvas


def breathing(base_image, height):
    """Full-body idle: subtle squash & stretch frames."""
    im = base_image.crop(base_image.getbbox())
    scale = height / im.height
    im = im.resize((max(1, round(im.width * scale)), height), Image.LANCZOS)
    cw = max(round(im.width * sx) for sx, _ in FRAME_SCALES) + 4
    ch = max(round(im.height * sy) for _, sy in FRAME_SCALES) + 4
    out = []
    for sx, sy in FRAME_SCALES:
        f = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.LANCZOS)
        cv = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        cv.paste(f, ((cw - f.width) // 2, ch - f.height), f)
        out.append(cv)
    return out


def save_view(name, frames, fps, loop):
    d = os.path.join(VIEWS, name)
    os.makedirs(d, exist_ok=True)
    files = []
    for i, im in enumerate(frames):
        fn = "f%02d.bin" % i
        with open(os.path.join(d, fn), "wb") as fh:
            fh.write(premult_bgra(im))
        files.append("views/%s/%s" % (name, fn))
    return {"frames": files, "w": frames[0].width, "h": frames[0].height, "fps": fps, "loop": loop}


def main():
    os.makedirs(VIEWS, exist_ok=True)
    views = {}
    stand = load(STAND1)
    smug = load(STAND2)
    views["stand"] = save_view("stand", breathing(stand, 660), 7.5, True)
    views["smug"] = save_view("smug", breathing(smug, 660), 7.5, True)
    views["cheers"] = save_view("cheers", flipbook(CHEERS, 470), 11.0, False)
    views["sleep"] = save_view("sleep", flipbook(STANDBY, 330), 2.2, True)

    meta_path = os.path.join(OUT, "meta.json")
    meta = {}
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
    meta["views"] = views
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    for k, v in views.items():
        print("%-8s %2d frames  %dx%d  %s fps  loop=%s" % (k, len(v["frames"]), v["w"], v["h"], v["fps"], v["loop"]))


if __name__ == "__main__":
    main()
