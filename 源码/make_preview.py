"""Create preview images for the deliverable."""
import os

from PIL import Image, ImageDraw

BUILD = os.path.dirname(os.path.abspath(__file__))
DEST = r"C:\Users\mpleq\Documents\deepseek-harness\default-workspace\梵桌宠"
PREVIEW = os.path.join(DEST, "预览")
ALL = os.path.join(DEST, "素材", "全部图片")


def contact_sheet():
    files = sorted(f for f in os.listdir(ALL) if f.lower().endswith(".png"))
    cols, thumb = 10, 220
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb, rows * thumb), (28, 24, 32))
    for i, f in enumerate(files):
        try:
            im = Image.open(os.path.join(ALL, f)).convert("RGBA")
            im.thumbnail((thumb - 8, thumb - 8), Image.LANCZOS)
        except Exception:
            continue
        bg = Image.new("RGBA", (thumb - 8, thumb - 8), (28, 24, 32, 255))
        bg.alpha_composite(im, ((thumb - 8 - im.width) // 2, (thumb - 8 - im.height) // 2))
        sheet.paste(bg.convert("RGB"), ((i % cols) * thumb + 4, (i // cols) * thumb + 4))
    out = os.path.join(PREVIEW, "素材总览.png")
    sheet.save(out)
    print(out, sheet.size)


def hero():
    src = os.path.join(BUILD, "pet_exe2.png")
    if os.path.exists(src):
        Image.open(src).save(os.path.join(PREVIEW, "桌宠效果.png"))
        print("hero saved")


def portrait():
    src = os.path.join(ALL, "T_FAM_STAND_T_FAM_STAND1_I_TYPEA.png")
    im = Image.open(src).convert("RGBA")
    bg = Image.new("RGBA", im.size, (24, 20, 28, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(PREVIEW, "立绘预览.png"))


if __name__ == "__main__":
    hero()
    portrait()
    contact_sheet()
