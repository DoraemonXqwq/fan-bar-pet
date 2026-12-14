"""Build a single-file 梵 desktop-pet EXE with PyInstaller."""
import os
import subprocess
import sys

BUILD = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BUILD, "fanpet.pyw")
DIST = os.path.join(BUILD, "dist")


def make_icon():
    from PIL import Image
    src = os.path.join(
        BUILD, "fan_images",
        "PUKEY_GODDESS_SHOT_TRICK_Content_Bacchus_Art_Character_Fam_Texture_T_FAM_STAND_T_FAM_STAND1_I_TYPEA.png")
    im = Image.open(src).convert("RGBA")
    bbox = im.getbbox()
    im = im.crop(bbox)
    # head area: top ~34% of the figure
    head = im.crop((0, 0, im.width, int(im.height * 0.34)))
    side = max(head.width, head.height)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(head, ((side - head.width) // 2, 0), head)
    icon = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fan.ico")
    canvas.resize((256, 256), Image.LANCZOS).save(
        icon, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    return icon


def main():
    icon = make_icon()
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile", "--windowed",
        "--name", "FanPet",
        "--icon", icon,
        "--add-data", os.path.join(BUILD, "assets") + ";assets",
        SRC,
    ]
    print(" ".join(cmd))
    r = subprocess.run(cmd, cwd=BUILD)
    print("exit", r.returncode)
    exe = os.path.join(DIST, "FanPet.exe")
    final = os.path.join(DIST, "梵桌宠.exe")
    if os.path.exists(final):
        os.remove(final)
    if os.path.exists(exe):
        os.replace(exe, final)
    print("exe:", final, os.path.exists(final), os.path.getsize(final) if os.path.exists(final) else 0)


if __name__ == "__main__":
    main()
