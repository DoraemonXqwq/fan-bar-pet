"""Assemble the final 梵桌宠 deliverable folder."""
import csv
import json
import os
import shutil

from PIL import Image

BUILD = os.path.dirname(os.path.abspath(__file__))
DEST = r"C:\Users\mpleq\Documents\deepseek-harness\default-workspace\梵桌宠"
IMG = os.path.join(BUILD, "fan_images")
AUDIO = os.path.join(BUILD, "audio")
PREFIX = "PUKEY_GODDESS_SHOT_TRICK_Content_Bacchus_Art_Character_Fam_Texture_"

ART = {
    "立绘_梵_标准.png": "T_FAM_STAND_T_FAM_STAND1_I_TYPEA",
    "立绘_梵_另一套.png": "T_FAM_STAND_T_FAM_STAND2_I_TYPEA",
}


def find(name):
    for root, _, files in os.walk(IMG):
        for f in files:
            if f.endswith(".png") and f.endswith(name + ".png"):
                return os.path.join(root, f)
    return None


def compose(front, back):
    b = Image.open(back).convert("RGBA")
    f = Image.open(front).convert("RGBA")
    return Image.alpha_composite(b, f)


def make_gif(frames, out, duration=90):
    frames = [fr.convert("RGBA") for fr in frames]
    # crop to common bbox so the character fills the frame
    box = None
    for fr in frames:
        bb = fr.getbbox()
        if bb:
            box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]),
                                          max(box[2], bb[2]), max(box[3], bb[3]))
    if not box:
        return False
    frames = [fr.crop(box) for fr in frames]
    w, h = frames[0].size
    scale = min(1.0, 720 / max(w, h))
    if scale < 1.0:
        frames = [fr.resize((max(1, int(fr.width * scale)), max(1, int(fr.height * scale))), Image.LANCZOS)
                  for fr in frames]
    # composite onto a light background so GIF matte looks clean
    bg = Image.new("RGBA", frames[0].size, (255, 255, 255, 255))
    flat = [Image.alpha_composite(bg, fr).convert("RGB") for fr in frames]
    flat[0].save(out, save_all=True, append_images=flat[1:], duration=duration, loop=0, optimize=True)
    return True


def main():
    for sub in ["预览", r"素材\图片", r"素材\全部图片", r"素材\语音", r"素材\音乐", r"素材\音效", r"源码\assets"]:
        os.makedirs(os.path.join(DEST, sub), exist_ok=True)

    # 1) app (onedir build: exe + _internal)
    app_dir = os.path.join(BUILD, "dist", "FanPetApp")
    if not os.path.isdir(app_dir):
        raise SystemExit("build onedir first: dist/FanPetApp")
    shutil.copytree(app_dir, DEST, dirs_exist_ok=True)
    old_exe = os.path.join(DEST, "FanPetApp.exe")
    new_exe = os.path.join(DEST, "梵桌宠.exe")
    if os.path.exists(old_exe):
        if os.path.exists(new_exe):
            os.remove(new_exe)
        os.replace(old_exe, new_exe)

    # 2) app sources for the curious
    shutil.copy2(os.path.join(BUILD, "fanpet.pyw"), os.path.join(DEST, "源码", "fanpet.pyw"))
    shutil.copytree(os.path.join(BUILD, "assets"), os.path.join(DEST, "源码", "assets"), dirs_exist_ok=True)

    # 3) curated art
    for dst_name, stem in ART.items():
        src = find(stem)
        if src:
            Image.open(src).convert("RGBA").save(os.path.join(DEST, "素材", "图片", dst_name))

    # 4) animated gifs from front/back frame pairs
    seqs = {
        "动作_胜利.gif": ("T_FAM_WIN_A_TYPEA_FRONT_T_FAM_WIN_A_TYPEA_FRONT_", "T_FAM_WIN_A_TYPEA_BACK_T_FAM_WIN_A_TYPEA_BACK_"),
        "动作_待机.gif": ("T_FAM_STANDBY_A_TYPEC_02_FRONT_T_FAM_STANDBY_A_TYPEC_02_FRONT_", "T_FAM_STANDBY_A_TYPEC_02_BACK_T_FAM_STANDBY_A_TYPEC_02_BACK_"),
        "动作_结算C.gif": ("T_FAM_RESULT_A_TYPEC_01_FRONT_T_FAM_RESULT_A_TYPEC_01_FRONT_", "T_FAM_RESULT_A_TYPEC_01_BACK_T_FAM_RESULT_A_TYPEC_01_BACK_"),
    }
    for gif_name, (fp, bp) in seqs.items():
        fr_dir = {}
        for f in os.listdir(IMG):
            if f.startswith(PREFIX) and f.endswith(".png"):
                short = f[len(PREFIX):-4]
                if short.startswith(fp):
                    fr_dir.setdefault(short[len(fp):], {})["front"] = os.path.join(IMG, f)
                elif short.startswith(bp):
                    fr_dir.setdefault(short[len(bp):], {})["back"] = os.path.join(IMG, f)
        keys = sorted(fr_dir)
        frames = []
        for k in keys:
            e = fr_dir[k]
            if "front" in e and "back" in e:
                frames.append(compose(e["front"], e["back"]))
            elif "front" in e:
                frames.append(Image.open(e["front"]).convert("RGBA"))
            elif "back" in e:
                frames.append(Image.open(e["back"]).convert("RGBA"))
        if frames:
            ok = make_gif(frames, os.path.join(DEST, "素材", "图片", gif_name), 110)
            print(gif_name, len(frames), ok)

    # 4b) single-layer flipbooks
    single_seqs = {
        "动作_敬酒.gif": ("T_FAM_CHEERS_A_TYPEA_T_FAM_CHEERS_A_TYPEA_", 100),
        "动作_打盹.gif": ("T_FAM_STANDBY_A_TYPEC_02_FRONT_T_FAM_STANDBY_A_TYPEC_02_FRONT_", 420),
    }
    for gif_name, (prefix, dur_ms) in single_seqs.items():
        frs = []
        for f in sorted(os.listdir(IMG)):
            if f.startswith(PREFIX) and f.endswith(".png"):
                short = f[len(PREFIX):-4]
                if not short.startswith(prefix):
                    continue
                im = Image.open(os.path.join(IMG, f)).convert("RGBA")
                back_name = f.replace(prefix, prefix.replace("_FRONT_", "_BACK_"))
                if os.path.exists(back_name):
                    im = Image.alpha_composite(Image.open(back_name).convert("RGBA"), im)
                frs.append(im)
        if frs:
            ok = make_gif(frs, os.path.join(DEST, "素材", "图片", gif_name), dur_ms)
            print(gif_name, len(frs), ok)

    # 5) all images with short names (safe subset: 立绘 / 胜负 / 待机 / 欢呼 / 结算画面)
    KEEP = ("T_FAM_STAND", "T_FAM_WIN", "T_FAM_STANDBY", "T_FAM_CHEERS", "T_FAM_RESULT")
    entries = []
    for f in sorted(os.listdir(IMG)):
        if not f.endswith(".png"):
            continue
        short = f[len(PREFIX):-4] if f.startswith(PREFIX) else f.replace("PUKEY_GODDESS_SHOT_TRICK_Content_Bacchus_", "")
        short = short.replace("/", "_")
        if not short.startswith(KEEP):
            continue
        dst = os.path.join(DEST, "素材", "全部图片", short + ".png")
        shutil.copy2(os.path.join(IMG, f), dst)
        entries.append((short + ".png", f))

    # 6) audio
    with open(os.path.join(AUDIO, "index.json"), encoding="utf-8") as fh:
        index = json.load(fh)
    dur = {e["file"]: e["dur_ms"] for e in index}
    rows = []
    for sub, target in (("Voice", "语音"), ("BGM", "音乐"), ("SE", "音效")):
        src_dir = os.path.join(AUDIO, sub)
        for name in sorted(os.listdir(src_dir)):
            if not name.endswith(".ogg"):
                continue
            shutil.copy2(os.path.join(src_dir, name), os.path.join(DEST, "素材", target, name))
            key = sub + "/" + name[:-4]
            rows.append((target, name, dur.get(key, "")))
    with open(os.path.join(DEST, "素材", "音频索引.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["分类", "文件名", "时长(毫秒)"])
        w.writerows(rows)

    with open(os.path.join(DEST, "素材", "图片索引.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["文件名", "原始资源名"])
        w.writerows(entries)

    print("images", len(entries), "audio", len(rows))
    print("dest", DEST)


if __name__ == "__main__":
    main()
