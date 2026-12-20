"""BIS в мультиках: сборка серий и озвучка через ElevenLabs.

python3 build.py data        -> site/episodes.json (с длительностями из готовых mp3)
python3 build.py tts N|all   -> озвучить серию N или все (пропускает уже готовые mp3)
python3 build.py chars       -> сколько символов (кредитов) уйдёт на озвучку

Ключ: Network secret для api.elevenlabs.io (header xi-api-key) в настройках проекта,
или переменная окружения ELEVEN_API_KEY.
"""
import json, os, sys, subprocess, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import EPISODES

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ROOT)  # корень репозитория: index.html, episodes.json, audio/
AUDIO = os.path.join(SITE, "audio")
VOICES = {"PROF": "JBFqnCBsd6RMkjVDRZzb",  # George
          "SAM": "cgSgspJ2msm6clMCkdW9"}   # Jessica
MODEL = "eleven_multilingual_v2"


def lines(ep):
    k = 0
    for sc in ep["scenes"]:
        for who, text in sc["l"]:
            k += 1
            yield f"M{ep['n']:02d}-{k:02d}", who, text


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return round(float(out), 3)


def data():
    out = []
    for ep in EPISODES:
        scenes, it = [], lines(ep)
        for sc in ep["scenes"]:
            ls = []
            for _ in sc["l"]:
                lid, who, text = next(it)
                l = {"id": lid, "who": who, "text": text}
                mp3 = os.path.join(AUDIO, lid + ".mp3")
                if os.path.exists(mp3):
                    l["src"] = f"audio/{lid}.mp3"
                    l["dur"] = duration(mp3)
                ls.append(l)
            scenes.append({"h": sc["h"], "v": sc["v"], "l": ls})
        out.append({"n": ep["n"], "h": ep["h"], "en": ep["en"], "scenes": scenes})
    os.makedirs(SITE, exist_ok=True)
    with open(os.path.join(SITE, "episodes.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("episodes.json:", len(out), "серий")


def tts(which):
    os.makedirs(AUDIO, exist_ok=True)
    key = os.environ.get("ELEVEN_API_KEY")
    for ep in EPISODES:
        if which != "all" and ep["n"] != int(which):
            continue
        for lid, who, text in lines(ep):
            mp3 = os.path.join(AUDIO, lid + ".mp3")
            if os.path.exists(mp3):
                continue
            body = json.dumps({"text": text, "model_id": MODEL,
                               "voice_settings": {"stability": 0.45, "similarity_boost": 0.8}}).encode()
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_64",
                data=body, method="POST",
                headers={"Content-Type": "application/json", "Accept": "audio/mpeg",
                         **({"xi-api-key": key} if key else {})})
            with urllib.request.urlopen(req, timeout=120) as r, open(mp3, "wb") as f:
                f.write(r.read())
            print("ok", lid, len(text), "симв.")
    data()


def chars():
    total = 0
    for ep in EPISODES:
        c = sum(len(t) for _, _, t in lines(ep))
        total += c
        print(f"Серия {ep['n']}: {c} симв., ~{c / 14 / 60:.1f} мин")
    print("Всего:", total)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "chars"
    {"data": data, "chars": chars}.get(cmd, lambda: tts(sys.argv[2]))()
