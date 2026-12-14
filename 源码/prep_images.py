"""Build runtime assets for the Fan desktop pet (frames + speech bubbles)."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

SRC = r"D:\FanPet\build\fan_images"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
STAND = os.path.join(
    SRC,
    "PUKEY_GODDESS_SHOT_TRICK_Content_Bacchus_Art_Character_Fam_Texture_T_FAM_STAND_T_FAM_STAND1_I_TYPEA.png",
)
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]

TARGET_H = 660
FRAME_SCALES = [
    (1.000, 1.000),
    (0.998, 1.003),
    (0.996, 1.006),
    (0.995, 1.008),
    (0.995, 1.009),
    (0.996, 1.006),
    (0.998, 1.003),
    (1.000, 1.000),
]

LINES = [
    "叫我干嘛呀？",
    "今天也要一起喝一杯吗？",
    "哼，看什么看。",
    "我可不是好惹的哦。",
    "有点无聊……陪我玩会儿？",
    "喂，别一直戳我啦。",
    "这瓶，我要了。",
    "你手气不错嘛。",
    "嘿嘿，被我发现了吧。",
    "别走那么快，等我一下。",
    "下次还敢不敢赌？",
    "唔……今天状态不太好。",
    "再来一局怎么样？",
    "我可是很擅长这个的。",
]


def premult_bgra(im):
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    buf = bytearray(w * h * 4)
    i = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                i += 4
                continue
            buf[i] = (b * a + 127) // 255
            buf[i + 1] = (g * a + 127) // 255
            buf[i + 2] = (r * a + 127) // 255
            buf[i + 3] = a
            i += 4
    return bytes(buf)


def main():
    os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "bubbles"), exist_ok=True)

    base = Image.open(STAND).convert("RGBA")
    bbox = base.getbbox()
    base = base.crop(bbox)
    w0, h0 = base.size
    scale = TARGET_H / h0
    base = base.resize((max(1, round(w0 * scale)), TARGET_H), Image.LANCZOS)

    frames = []
    cw = max(round(base.width * sx) for sx, _ in FRAME_SCALES) + 4
    ch = max(round(base.height * sy) for _, sy in FRAME_SCALES) + 4
    for idx, (sx, sy) in enumerate(FRAME_SCALES):
        im = base.resize((max(1, round(base.width * sx)), max(1, round(base.height * sy))), Image.LANCZOS)
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        canvas.paste(im, ((cw - im.width) // 2, ch - im.height), im)
        with open(os.path.join(OUT, "frames", "f%d.bin" % idx), "wb") as f:
            f.write(premult_bgra(canvas))
        frames.append({"file": "frames/f%d.bin" % idx, "w": cw, "h": ch})
    print("frames:", len(frames), "canvas", cw, ch)

    font_path = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
    bubbles = []
    for idx, line in enumerate(LINES):
        fs = 30
        font = ImageFont.truetype(font_path, fs) if font_path else ImageFont.load_default()
        pad_x, pad_y = 22, 16
        tmp = Image.new("RGBA", (10, 10))
        d = ImageDraw.Draw(tmp)
        tb = d.textbbox((0, 0), line, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        bw, bh = tw + pad_x * 2, th + pad_y * 2
        tail = 16
        W, H = bw, bh + tail
        im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        r = 22
        dd.rounded_rectangle([2, 2, W * 2 - 2, bh * 2 - 2], radius=r * 2,
                             fill=(255, 250, 252, 245), outline=(214, 106, 148, 255), width=4)
        cx = W
        dd.polygon([(cx - 14, bh * 2 - 6), (cx + 14, bh * 2 - 6), (cx, H * 2 - 4)],
                   fill=(255, 250, 252, 245), outline=(214, 106, 148, 255))
        dd.text((pad_x * 2, pad_y * 2 - tb[1]), line, font=font, fill=(72, 40, 56, 255))
        im = im.resize((W, H), Image.LANCZOS)
        with open(os.path.join(OUT, "bubbles", "b%d.bin" % idx), "wb") as f:
            f.write(premult_bgra(im))
        bubbles.append({"text": line, "file": "bubbles/b%d.bin" % idx, "w": W, "h": H})
    print("bubbles:", len(bubbles))

    meta_path = os.path.join(OUT, "meta.json")
    voices = {}
    if os.path.exists(meta_path):
        try:
            with open(meta_path, encoding="utf-8") as f:
                voices = json.load(f).get("voices", {})
        except Exception:
            voices = {}
    meta = {"char": {"w": cw, "h": ch, "frames": frames}, "bubbles": bubbles, "voices": voices}
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
