"""Create machine-transcribed English captions, requiring human review."""
from pathlib import Path
from faster_whisper import WhisperModel
import json
import re
from difflib import SequenceMatcher

def stamp(seconds):
    n = max(0, round(seconds * 1000))
    h, n = divmod(n, 3600000)
    m, n = divmod(n, 60000)
    s, ms = divmod(n, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=3)
segments, info = model.transcribe("source/why_war_doesnt_exist.wav", language="en", beam_size=3, vad_filter=True)
rows = []
texts = []
for seg in segments:
    text = " ".join(seg.text.split())
    if not text or seg.end <= seg.start:
        continue
    rows.append(f"{len(rows)+1}\n{stamp(seg.start)} --> {stamp(seg.end)}\n{text}\n")
    texts.append(text)
if not rows:
    raise RuntimeError("No captions were generated")
Path("video-output/english.srt").write_text("\n".join(rows), encoding="utf-8")
words = lambda s: re.findall(r"[a-z0-9]+", s.lower())
reference = words(Path("source/sermon.txt").read_text())
hypothesis = words(" ".join(texts))
similarity = SequenceMatcher(None, reference, hypothesis, autojunk=False).ratio()
Path("video-output/caption-report.json").write_text(json.dumps({"engine":"faster-whisper base.en","segments":len(rows),"word_sequence_similarity":round(similarity,4),"human_review_required":True,"language":"en"}, indent=2)+"\n")
if similarity < .65:
    raise RuntimeError("Caption transcript diverges from the original; review before rendering")
