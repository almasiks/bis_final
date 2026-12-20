# BIS в мультиках

Подготовка к файналу по Basics of Information Systems (KBTU, Fall 2026): 15 коротких серий, по одной на каждую неделю курса. Профессор объясняет, Сэм задаёт вопросы и попадается в ловушки с мидтерма и эндтерма. Объяснения на русском, термины на английском.

Смотреть: https://almasiks.github.io/bis_final/

## Что внутри

- `index.html` — плеер
- `episodes.json` — сцены, реплики и схемы всех серий
- `audio/` — озвучка (ElevenLabs, голоса George и Jessica)
- `tools/scripts.py` — сценарии
- `tools/build.py` — озвучка и сборка `episodes.json`

## Озвучка

```
cd tools
ELEVEN_API_KEY=... python3 build.py tts all   # озвучить все серии (пропускает готовые)
python3 build.py chars                        # сколько символов уйдёт
```
