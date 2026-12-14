"""Compose the bar-counter scene and animation views for the 梵 desktop pet."""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFilter

IMG = r"D:\FanPet\build\fan_images"
P = "PUKEY_GODDESS_SHOT_TRICK_Content_Bacchus_Art_Character_Fam_Texture_"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
VIEWS = os.path.join(OUT, "views")
PREVIEW = r"D:\FanPet\build\bar_preview"

S = 2
W, H = 700, 560
COUNTER_TOP = 418          # 台面上沿
COUNTER_FRONT = 444        # 台面前挡板上沿
CHAR_H = 436
CHAR_BOTTOM = 448          # 角色底边（会被吧台挡住）

CHEERS = "T_FAM_CHEERS_A_TYPEA_T_FAM_CHEERS_A_TYPEA_"
STANDBY_F = "T_FAM_STANDBY_A_TYPEC_02_FRONT_T_FAM_STANDBY_A_TYPEC_02_FRONT_"
STANDBY_B = "T_FAM_STANDBY_A_TYPEC_02_BACK_T_FAM_STANDBY_A_TYPEC_02_BACK_"
WIN_B = "T_FAM_WIN_A_TYPEA_BACK_T_FAM_WIN_A_TYPEA_BACK_"
WIN_F = "T_FAM_WIN_A_TYPEA_FRONT_T_FAM_WIN_A_TYPEA_FRONT_"
RESULT_F = "T_FAM_RESULT_A_TYPEC_01_FRONT_T_FAM_RESULT_A_TYPEC_01_FRONT_"
RESULT_B = "T_FAM_RESULT_A_TYPEC_01_BACK_T_FAM_RESULT_A_TYPEC_01_BACK_"


def load(name):
    im = Image.open(os.path.join(IMG, P + name + ".png")).convert("RGBA")
    r, g, b, a = im.split()
    a = a.point(lambda v: 0 if v <= 10 else v)
    return Image.merge("RGBA", (r, g, b, a))


def premult(im):
    w, h = im.size
    px = im.load()
    out = bytearray(w * h * 4)
    i = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a:
                out[i] = (b * a + 127) // 255
                out[i + 1] = (g * a + 127) // 255
                out[i + 2] = (r * a + 127) // 255
                out[i + 3] = a
            i += 4
    return bytes(out)


def glow(size, center, radius, color, strength=255):
    w, h = size
    layer = Image.new("RGBA", (max(1, w // 4), max(1, h // 4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = center[0] / 4, center[1] / 4, max(2, radius / 4)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (strength,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.5))
    return layer.resize(size, Image.LANCZOS)


def make_backdrop():
    w, h = W * S, H * S
    bg = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(34 - 16 * t), int(23 - 11 * t), int(29 - 13 * t), 255))

    rnd = random.Random(5)
    for x in range(0, w, int(52 * S)):
        d.line([(x, 0), (x, COUNTER_TOP * S)], fill=(19, 13, 17, 110), width=S)
        d.line([(x + 2, 0), (x + 2, COUNTER_TOP * S)], fill=(46, 32, 36, 70), width=1)
    grain = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grain)
    for _ in range(160):
        x = rnd.randrange(0, w)
        gd.line([(x, 0), (x + rnd.randrange(-8, 8), COUNTER_TOP * S)], fill=(104, 72, 66, rnd.randrange(4, 12)), width=1)
    bg.alpha_composite(grain)

    bg.alpha_composite(glow((w, h), (w * 0.5, h * 0.40), w * 0.44, (156, 56, 96), 135))
    bg.alpha_composite(glow((w, h), (w * 0.5, h * 0.02), w * 0.28, (255, 190, 126), 60))

    for side in (-1, 1):
        rack_w = int(w * 0.225)
        x0 = 0 if side < 0 else w - rack_w
        panel = Image.new("RGBA", (rack_w, h), (0, 0, 0, 0))
        pd = ImageDraw.Draw(panel)
        pd.rectangle([0, 0, rack_w, COUNTER_TOP * S], fill=(12, 8, 13, 224))
        panel.alpha_composite(glow((rack_w, h), (rack_w * 0.5, h * 0.34), rack_w * 0.72, (204, 46, 128), 140))
        for row in range(4):
            sy = int(h * (0.075 + row * 0.105))
            pd.rectangle([0, sy, rack_w, sy + int(4 * S)], fill=(28, 17, 23, 255))
            for k in range(5):
                bw = int(rack_w * (0.10 + 0.02 * ((k + row) % 3)))
                bh = int(h * (0.075 + 0.025 * ((k * 2 + row) % 4)))
                bx = int(rack_w * 0.05) + k * int(rack_w * 0.185) + rnd.randrange(-2, 3)
                by = sy - bh
                pd.rounded_rectangle([bx, by + int(bh * 0.16), bx + bw, sy], radius=int(bw * 0.28), fill=(11, 7, 13, 242))
                pd.rounded_rectangle([bx, by, bx + int(bw * 0.42), by + int(bh * 0.30)], radius=int(bw * 0.2), fill=(11, 7, 13, 242))
                pd.rounded_rectangle([bx + 1, by + int(bh * 0.08), bx + bw - 1, by + int(bh * 0.55)],
                                     radius=int(bw * 0.25), fill=(104, 24, 62, 215))
                pd.line([(bx + int(bw * 0.32), by + int(bh * 0.1)), (bx + int(bw * 0.32), by + int(bh * 0.55))],
                        fill=(240, 140, 180, 70), width=1)
                pd.rectangle([bx + bw // 2 - 1, by - int(bh * 0.14), bx + bw // 2 + 1, by + 2], fill=(36, 19, 28, 235))
        fade = Image.new("RGBA", (rack_w, h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fade)
        for i in range(int(rack_w * 0.5)):
            a = int(240 * (1 - i / (rack_w * 0.5)))
            x = i if side > 0 else rack_w - i
            fd.line([(x, 0), (x, h)], fill=(10, 7, 11, a))
        panel.alpha_composite(fade)
        panel = panel.filter(ImageFilter.GaussianBlur(0.5 * S))
        bg.alpha_composite(panel, (x0, 0))
    return bg


def make_counter():
    w, h = W * S, H * S
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top = COUNTER_TOP * S
    front = COUNTER_FRONT * S

    # 台面
    d.polygon([(0, front), (w, front), (w + 50 * S, top), (-50 * S, top)], fill=(74, 52, 54, 255))
    d.line([(-50 * S, top), (w + 50 * S, top)], fill=(186, 138, 124, 245), width=int(2.4 * S))
    d.line([(0, front), (w, front)], fill=(24, 16, 20, 255), width=int(2 * S))

    # 前挡板
    d.rectangle([0, front, w, h], fill=(48, 33, 38, 255))
    for i in range(9):
        x = int(w * i / 9)
        d.line([(x, front), (x, h)], fill=(26, 17, 21, 190), width=int(2 * S))
        d.line([(x + int(3 * S), front), (x + int(3 * S), h)], fill=(72, 50, 52, 80), width=1)
    # 木板横向纹理
    rnd2 = random.Random(9)
    for _ in range(90):
        y = rnd2.randrange(front + 12 * S, h)
        d.line([(0, y), (w, y)], fill=(30, 20, 24, rnd2.randrange(20, 50)) , width=1)
    # 底部铜脚线
    d.rectangle([0, h - int(26 * S), w, h - int(22 * S)], fill=(96, 70, 46, 210))
    # 顶部黄铜压条
    d.rectangle([0, front + int(2 * S), w, front + int(9 * S)], fill=(96, 70, 48, 255))
    d.line([(0, front + int(3 * S)), (w, front + int(3 * S))], fill=(186, 146, 96, 230), width=S)
    # 中部一条暗槽
    d.rectangle([0, front + int(52 * S), w, front + int(54 * S)], fill=(16, 11, 15, 220))
    # 底部压暗
    for i in range(int(70 * S)):
        y = h - i
        d.line([(0, y), (w, y)], fill=(4, 3, 5, int(190 * (1 - i / (70.0 * S)))))
    return layer


def make_props():
    """台面上的酒瓶、杯子和蜡烛。"""
    w, h = W * S, H * S
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    base_y = (COUNTER_TOP + 8) * S

    # 蜡烛（左）
    cx = int(w * 0.07)
    cw, ch = int(5 * S), int(24 * S)
    d.rounded_rectangle([cx - cw, base_y - ch, cx + cw, base_y], radius=int(3 * S), fill=(236, 224, 206, 250))
    d.rectangle([cx - cw, base_y - ch, cx + cw, base_y - ch + int(3 * S)], fill=(255, 250, 236, 255))
    d.ellipse([cx - int(2.8 * S), base_y - ch - int(10 * S), cx + int(2.8 * S), base_y - ch + int(2 * S)],
              fill=(255, 196, 120, 255))
    d.ellipse([cx - int(1.3 * S), base_y - ch - int(6 * S), cx + int(1.3 * S), base_y - ch - int(1 * S)],
              fill=(255, 246, 214, 255))
    layer.alpha_composite(glow((w, h), (cx, base_y - ch - int(4 * S)), int(80 * S), (255, 170, 94), 80))

    # 酒瓶（右）
    bx = int(w * 0.93)
    bw, bh = int(8 * S), int(44 * S)
    d.rounded_rectangle([bx - bw, base_y - bh, bx + bw, base_y], radius=int(6 * S), fill=(28, 15, 24, 248))
    d.rounded_rectangle([bx - int(bw * 0.42), base_y - bh - int(15 * S), bx + int(bw * 0.42), base_y - bh + int(5 * S)],
                        radius=int(2 * S), fill=(24, 13, 20, 248))
    d.rounded_rectangle([bx - bw + 2, base_y - int(bh * 0.60), bx + bw - 2, base_y - int(bh * 0.16)],
                        radius=int(3 * S), fill=(158, 26, 78, 215))
    d.line([(bx - int(bw * 0.45), base_y - int(bh * 0.95)), (bx - int(bw * 0.45), base_y - int(bh * 0.15))],
           fill=(255, 178, 196, 95), width=S)
    layer.alpha_composite(glow((w, h), (bx, base_y - int(bh * 0.45)), int(44 * S), (224, 40, 112), 50))

    # 小酒杯（左中）
    gx = int(w * 0.22)
    gw, gh = int(9 * S), int(15 * S)
    d.polygon([(gx - gw, base_y - gh), (gx + gw, base_y - gh), (gx + int(gw * 0.62), base_y),
               (gx - int(gw * 0.62), base_y)], fill=(232, 214, 222, 70))
    d.polygon([(gx - int(gw * 0.8), base_y - int(gh * 0.62)), (gx + int(gw * 0.8), base_y - int(gh * 0.62)),
               (gx + int(gw * 0.6), base_y - int(gh * 0.05)), (gx - int(gw * 0.6), base_y - int(gh * 0.05))],
              fill=(226, 62, 120, 165))
    d.line([(gx - gw, base_y - gh), (gx + gw, base_y - gh)], fill=(255, 236, 240, 150), width=S)
    layer.alpha_composite(glow((w, h), (gx, base_y - int(gh * 0.4)), int(36 * S), (240, 70, 130), 40))
    return layer


def vignette():
    w, h = W * S, H * S
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 70
    for i in range(steps):
        a = int(140 * (i / steps) ** 1.5)
        inset = int(i * (max(w, h) / (steps * 9)))
        d.rectangle([inset, inset, w - inset - 1, h - inset - 1], outline=(0, 0, 0, a),
                    width=max(1, int(max(w, h) / (steps * 4))))
    return layer


def character(im, crop, height):
    c = im.crop(crop)
    s = height / c.height
    return c.resize((max(1, round(c.width * s)), height), Image.LANCZOS)


def compose(back, counter, props, vig, char_img, char_bottom, dim=0):
    w, h = W * S, H * S
    canvas = back.copy()
    x = (w - char_img.width) // 2 if char_img is not None else 0
    if char_img is not None:
        canvas.alpha_composite(char_img, (x, char_bottom * S - char_img.height))
    canvas.alpha_composite(counter)
    # 台面上的倒影
    if char_img is not None:
        ref = char_img.transpose(Image.FLIP_TOP_BOTTOM)
        ref = ref.crop((0, 0, ref.width, min(ref.height, int(46 * S))))
        ref = ref.filter(ImageFilter.GaussianBlur(3.0 * S))
        mask = Image.new("L", ref.size, 0)
        md = ImageDraw.Draw(mask)
        for i in range(ref.height):
            md.line([(0, i), (ref.width, i)], fill=int(30 * (1 - i / max(1, ref.height))))
        ref.putalpha(Image.composite(ref.split()[3], Image.new("L", ref.size, 0), mask))
        canvas.alpha_composite(ref, (x, COUNTER_TOP * S + int(2 * S)))
    canvas.alpha_composite(props)
    canvas.alpha_composite(vig)
    if dim:
        canvas = Image.alpha_composite(canvas, Image.new("RGBA", canvas.size, (6, 4, 8, dim)))
    canvas = canvas.resize((W, H), Image.LANCZOS)
    # 圆角 + 细边，像一块挂在桌面上的牌子
    radius = 18
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=radius, fill=255)
    canvas.putalpha(Image.composite(canvas.split()[3], Image.new("L", (W, H), 0), mask))
    border = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(border)
    bd.rounded_rectangle([0, 0, W - 1, H - 1], radius=radius, outline=(150, 104, 112, 90), width=2)
    return Image.alpha_composite(canvas, border)




def seq_frames(back_prefix, front_prefix, nums):
    out = []
    for n in nums:
        try:
            back = load(back_prefix + n)
        except FileNotFoundError:
            back = None
        try:
            front = load(front_prefix + n)
        except FileNotFoundError:
            front = None
        if back is not None and front is not None:
            out.append(Image.alpha_composite(back, front))
        else:
            out.append(back or front)
    return [im for im in out if im is not None]


def common_box(ims):
    box = None
    for im in ims:
        bb = im.getbbox()
        box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]),
                                      max(box[2], bb[2]), max(box[3], bb[3]))
    return box


def sway(char, deg, dx=0):
    w = char.width + abs(dx) * 2
    cv = Image.new("RGBA", (w, char.height), (0, 0, 0, 0))
    cv.paste(char, (abs(dx) + dx, 0), char)
    if deg:
        cv = cv.rotate(deg, resample=Image.BICUBIC, expand=True)
    return cv


def main():
    os.makedirs(VIEWS, exist_ok=True)
    os.makedirs(PREVIEW, exist_ok=True)
    back = make_backdrop()
    counter = make_counter()
    props = make_props()
    vig = vignette()

    cheer_ims = [load(CHEERS + n) for n in ("0001", "0004", "0007", "0010", "0012", "0014", "0017")]
    cbox = common_box(cheer_ims)
    print("cheer crop", cbox, "size", (cbox[2] - cbox[0], cbox[3] - cbox[1]))

    standby = [Image.alpha_composite(load(STANDBY_B + n), load(STANDBY_F + n)) for n in ("0001", "0003", "0005")]
    sbox = common_box(standby)

    win = seq_frames(WIN_B, WIN_F, ("0001", "0004", "0007", "0010", "0013"))
    wbox = common_box(win)

    shy = seq_frames(RESULT_B, RESULT_F, ("0001", "0002", "0003", "0004"))
    rbox = common_box(shy)

    base = character(cheer_ims[0], cbox, CHAR_H * S)

    def c_char(im, box, h=None, bottom=CHAR_BOTTOM):
        return compose(back, counter, props, vig, character(im, box, int((h or CHAR_H) * S)), bottom)

    frames = {}

    # 1) 待机
    idle = []
    for sx, sy in ((1.0, 1.0), (0.998, 1.0025), (0.996, 1.005), (0.998, 1.0025)):
        f = base.resize((max(1, round(base.width * sx)), max(1, round(base.height * sy))), Image.LANCZOS)
        idle.append(compose(back, counter, props, vig, f, CHAR_BOTTOM))
    frames["idle"] = (idle, 5.0, True)

    # 2) 小晃（自己发呆时左右歪头）
    fidget = []
    for deg, dx in ((0, 0), (-1.2, -4), (0.8, 3), (0, 0)):
        fidget.append(compose(back, counter, props, vig, sway(base, deg, dx * S), CHAR_BOTTOM))
    frames["fidget"] = (fidget, 6.0, False)

    # 3) 凑近吧台
    lean = []
    for k in (1.0, 1.025, 1.05, 1.06, 1.05, 1.03):
        f = base.resize((max(1, round(base.width * k)), max(1, round(base.height * k))), Image.LANCZOS)
        lean.append(compose(back, counter, props, vig, f, CHAR_BOTTOM))
    frames["lean"] = (lean, 7.0, False)

    # 4) 点头
    nod = []
    for dy in (0, 7, 12, 8, 3, 0):
        nod.append(compose(back, counter, props, vig, base, CHAR_BOTTOM + dy * S))
    frames["nod"] = (nod, 9.0, False)

    # 5) 抿一口（杯子上抬又放下）
    sip = []
    for idx in (0, 2, 4, 2, 0):
        sip.append(c_char(cheer_ims[idx], cbox))
    frames["sip"] = (sip, 7.0, False)

    # 6) 敬你一杯
    frames["cheer"] = ([c_char(im, cbox) for im in cheer_ims], 9.0, False)

    # 7) 转身回眸
    frames["turn"] = ([c_char(im, wbox, CHAR_H * 1.0) for im in win], 5.5, False)

    # 8) 害羞（撑着吧台）
    frames["shy"] = ([c_char(im, rbox, CHAR_H * 1.0, CHAR_BOTTOM + 6) for im in shy], 4.2, False)

    # 9) 欢呼（用户给的一帧，做上下弹跳）
    hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hooray_cut.png")
    if os.path.exists(hp):
        hi = Image.open(hp).convert("RGBA")
        base_ho = character(hi, hi.getbbox(), int(CHAR_H * 1.04 * S))
        ho = []
        for dy, k in ((8, 1.0), (-4, 1.015), (-14, 1.03), (-4, 1.015), (2, 1.0)):
            f = base_ho.resize((max(1, round(base_ho.width * k)), max(1, round(base_ho.height * k))), Image.LANCZOS)
            ho.append(compose(back, counter, props, vig, f, CHAR_BOTTOM + 24 + dy * S))
        frames["hooray"] = (ho, 10.0, False)

    # 10) 打盹
    sleep = [compose(back, counter, props, vig, character(im, sbox, int(CHAR_H * 0.52 * S)),
                     COUNTER_TOP + 30, dim=110) for im in standby]
    frames["sleep"] = (sleep, 1.6, True)

    def save_view(name, ims, fps, loop):
        d = os.path.join(VIEWS, name)
        os.makedirs(d, exist_ok=True)
        files = []
        for i, im in enumerate(ims):
            fn = "f%02d.bin" % i
            with open(os.path.join(d, fn), "wb") as fh:
                fh.write(premult(im))
            files.append("views/%s/%s" % (name, fn))
        return {"frames": files, "w": W, "h": H, "fps": fps, "loop": loop}

    views = {k: save_view(k, v[0], v[1], v[2]) for k, v in frames.items()}

    meta_path = os.path.join(OUT, "meta.json")
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    for old in ("stand", "smug", "cheers"):
        meta["views"].pop(old, None)
    meta["views"] = views
    meta["scene"] = {"bar": True, "w": W, "h": H, "counterTop": COUNTER_TOP}
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    for k, v in frames.items():
        v[0][0].save(os.path.join(PREVIEW, k + ".png"))
        print("%-8s %2d frames %s fps loop=%s" % (k, len(v[0]), v[1], v[2]))


if __name__ == "__main__":
    main()
