"""Render the original sermon using a stock British English AI voice."""
import json
import shutil
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output'
RATE = 24000
VOICE = 'bm_george'
SPEED = 0.88

def ff(*args, **kwargs):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', *map(str, args)], check=True, **kwargs)

def main():
    OUT.mkdir(exist_ok=True)
    text = (ROOT / 'sermon.txt').read_text(encoding='utf-8').strip()
    if not text:
        raise ValueError('Empty transcript')
    pipeline = KPipeline(lang_code='b', device='cpu')
    raw = ROOT / 'sermon_raw.wav'
    with sf.SoundFile(raw, mode='w', samplerate=RATE, channels=1, subtype='PCM_24') as f:
        for paragraph in text.split('\n\n'):
            if not paragraph.strip():
                continue
            for _, _, audio in pipeline(paragraph, voice=VOICE, speed=SPEED):
                a = np.asarray(audio, dtype=np.float32).reshape(-1)
                if not len(a) or not np.isfinite(a).all():
                    raise ValueError('Invalid speech segment')
                f.write(a)
                f.write(np.zeros(int(RATE * .16), dtype=np.float32))
            f.write(np.zeros(int(RATE * .45), dtype=np.float32))
    base = 'loudnorm=I=-19:TP=-1.5:LRA=7'
    p = ff('-i', raw, '-af', base+':print_format=json', '-f', 'null', '-', capture_output=True, text=True)
    m = json.loads(p.stderr[p.stderr.rfind('{'):p.stderr.rfind('}')+1])
    filt = base + ''.join(f':{k}={m[v]}' for k,v in [('measured_I','input_i'),('measured_TP','input_tp'),('measured_LRA','input_lra'),('measured_thresh','input_thresh'),('offset','target_offset')]) + ':linear=true:print_format=json'
    wav = OUT / 'why_war_doesnt_exist.wav'
    mp3 = OUT / 'why_war_doesnt_exist.mp3'
    ff('-y','-i',raw,'-af',filt,'-ar','48000','-c:a','pcm_s24le',wav)
    ff('-y','-i',wav,'-c:a','libmp3lame','-b:a','192k',mp3)
    info = sf.info(wav)
    if info.duration <= 0 or mp3.stat().st_size == 0:
        raise ValueError('Empty output')
    shutil.copyfile(ROOT/'sermon.txt',OUT/'sermon.txt')
    (OUT/'render-report.json').write_text(json.dumps({'voice':VOICE,'speed':SPEED,'duration_seconds':info.duration,'native_sample_rate':RATE,'master_sample_rate':info.samplerate,'loudness_target_lufs':-19,'original_ai_voice':True},indent=2)+'\n')
    raw.unlink()

if __name__ == '__main__':
    main()
