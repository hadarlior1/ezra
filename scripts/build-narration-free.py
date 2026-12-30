"""Free temporary narration (Microsoft neural Hebrew voice via edge-tts, no API key, no credits).

Usage:  python scripts/build-narration-free.py [--voice he-IL-AvriNeural | he-IL-HilaNeural] [--only 1.1,1.2]
Reads the scripts straight from src/content/lessons.ts (no `npx tsx`, which can hang) and writes
public/narration/<id>.mp3. Use it until the episode's ElevenLabs voice is chosen; the ElevenLabs
script then overwrites the same files.
Requires: pip install edge-tts
"""

import argparse
import asyncio
import json
import pathlib
import re

import edge_tts

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "narration"

# Spoken forms for abbreviations the voice reads letter by letter (captions keep the screen text).
SPOKEN = {
    "\"ו. תכנון טיפול\"": "\"וָו, תכנון טיפול\"",
    "פרוט": "פירוט",
    "ה.ק.": "הוראת קבע",
    "כ. אשראי": "כרטיס אשראי",
    'מס"ב': "מַסָּב",
    "מס' מנה": "מספר מנה",
    "ה-V": "הווי",
    "מס' ת\"ז": "מספר תעודת זהות",
    'עו"ס': "עוֹ\"ס",
    'מדר"צ': "מַדְרָ\"ץ",
    'יו"ר': "יושב ראש",
    '"EXCEL"': "אקסל",
    "ה\"הערכה": "ההערכה",
    'מת"ס': "מַתָּס",
    'ת"ז': "תעודת זהות",
}


def load_steps() -> list[dict]:
    src = (ROOT / "src" / "content" / "lessons.ts").read_text(encoding="utf-8")
    steps = []
    for m in re.finditer(r'id: "(\d+\.\d+)",.*?script:\s*("(?:[^"\\]|\\.)*")', src, re.S):
        steps.append({"id": m.group(1), "script": json.loads(m.group(2))})
    return steps


def spoken(text: str) -> str:
    for a, b in SPOKEN.items():
        text = text.replace(a, b)
    return text


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="he-IL-AvriNeural")
    ap.add_argument("--rate", default="+0%")
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    only = {s for s in args.only.split(",") if s}
    OUT.mkdir(parents=True, exist_ok=True)
    gate = asyncio.Semaphore(2)

    async def one(step: dict) -> None:
        target = OUT / f"{step['id']}.mp3"
        async with gate:
            for attempt in range(4):  # the free service sometimes returns no audio
                try:
                    await edge_tts.Communicate(spoken(step["script"]), args.voice, rate=args.rate).save(str(target))
                    break
                except edge_tts.exceptions.NoAudioReceived:
                    target.unlink(missing_ok=True)
                    if attempt == 3:
                        raise
                    await asyncio.sleep(3 * (attempt + 1))
        print(f"{step['id']}: {target.stat().st_size // 1024} KB")

    await asyncio.gather(*(one(s) for s in load_steps() if not only or s["id"] in only))


if __name__ == "__main__":
    asyncio.run(main())
