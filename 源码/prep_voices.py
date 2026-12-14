"""Pick a small, well-behaved set of 梵 voice clips and convert to WAV for the pet."""
import json
import os
import random
import subprocess

BUILD = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(BUILD, "audio")
ASSETS = os.path.join(BUILD, "assets")
OUT = os.path.join(ASSETS, "voices")
FF = r"D:\FanPet\tools\ff91\ffmpeg-n9.1-latest-win64-gpl-9.1\bin\ffmpeg.exe"

random.seed(7)

# category -> name prefixes (as produced by the game), and how many to keep
RULES = {
    "greet": (["BAR_F_START000", "BAR_F_START010", "BATTLE_WIN_PHASE010"], 6),
    "click": (["BATTLE_B-CONFIRM", "BATTLE_B-CHOICE", "BATTLE_D-TRICK"], 10),
    "cheer": (["BATTLE_CHEERS", "BATTLE_TRICK_PUKEYKISS"], 6),
    "win": (["BATTLE_WIN", "BATTLE_D-HIGH"], 5),
    "talk": (["BAR_TALK_PHASE000", "BAR_TALK_PHASE010", "BAR_TALK_CHALLENGE"], 12),
}
MIN_MS, MAX_MS = 700, 3800


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(AUDIO, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    voices = {k: [] for k in RULES}
    for cat, (prefixes, limit) in RULES.items():
        pool = [e for e in index
                if e["file"].startswith("Voice/")
                and MIN_MS <= e["dur_ms"] <= MAX_MS
                and any(e["file"].split("/", 1)[1].startswith(p) for p in prefixes)]
        random.shuffle(pool)
        for e in pool[:limit]:
            src = os.path.join(AUDIO, e["file"].replace("/", os.sep)) + ".ogg"
            if not os.path.exists(src):
                continue
            name = e["file"].split("/", 1)[1] + ".wav"
            dst = os.path.join(OUT, name)
            if not os.path.exists(dst):
                r = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", src,
                                    "-ac", "1", "-ar", "44100", "-c:a", "pcm_s16le", dst],
                                   capture_output=True, text=True)
                if not os.path.exists(dst):
                    print("fail", name, r.stderr[-160:])
                    continue
            voices[cat].append(name)
        print(cat, len(voices[cat]))

    meta_path = os.path.join(ASSETS, "meta.json")
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    meta["voices"] = voices
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print("total wav:", sum(len(v) for v in voices.values()))


if __name__ == "__main__":
    main()
