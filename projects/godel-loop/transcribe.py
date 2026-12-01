import json, sys
from pathlib import Path
import pretty_midi
from basic_pitch.inference import predict
from piano_transcription_inference import PianoTranscription, load_audio, sample_rate
src=sys.argv[1]; out=Path(sys.argv[2]); out.mkdir(exist_ok=True)
_, midi, _ = predict(src)
midi.write(str(out/'basic-pitch.mid'))
import subprocess, numpy as np
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',src,'-ac','1','-ar',str(sample_rate),'-f','f32le','-']),dtype=np.float32).copy()
PianoTranscription(device='cpu').transcribe(audio,str(out/'piano-model.mid'))
def notes(m):
    return sorted([n for i in m.instruments if not i.is_drum for n in i.notes if 21<=n.pitch<=108],key=lambda n:n.start)
a=notes(midi); b=notes(pretty_midi.PrettyMIDI(str(out/'piano-model.mid')))
used=set(); accepted=[]; disagreements=[]
for n in a:
    candidates=[(abs(n.start-m.start),j,m) for j,m in enumerate(b) if j not in used and n.pitch==m.pitch and abs(n.start-m.start)<=.08 and abs(n.end-m.end)<=max(.15,.2*(n.end-n.start))]
    if candidates:
        _,j,m=min(candidates,key=lambda x:x[0]); used.add(j)
        accepted.append(dict(pitch=n.pitch,start=(n.start+m.start)/2,end=(n.end+m.end)/2,velocity=n.velocity))
    else: disagreements.append(dict(model='basic_pitch',pitch=n.pitch,start=n.start,end=n.end))
for j,m in enumerate(b):
    if j not in used: disagreements.append(dict(model='piano_model',pitch=m.pitch,start=m.start,end=m.end))
result=pretty_midi.PrettyMIDI(); inst=pretty_midi.Instrument(0)
for n in accepted: inst.notes.append(pretty_midi.Note(**n))
result.instruments.append(inst); result.write(str(out/'consensus.mid'))
(out/'agreement.json').write_text(json.dumps(dict(method='same pitch, onset within 80ms, offset within max(150ms,20% duration)',basic_count=len(a),piano_count=len(b),matched=len(accepted),agreement_f1=2*len(accepted)/max(1,len(a)+len(b)),notes=accepted,disagreements=disagreements,limitation='Agreement is not ground truth; mixed instruments may be misidentified.'),indent=2))
if not accepted: raise RuntimeError('No agreed notes; refusing verified animation')
