import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
src,out=sys.argv[1:3]
rate=22050; fps=30; W,H=1920,1080
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',src,'-f','f32le','-ac','1','-ar',str(rate),'-']),dtype=np.float32)
n=8192; win=np.hanning(n); freq=np.fft.rfftfreq(n,1/rate)
notes=np.arange(21,109); centers=440*2**((notes-69)/12)
bands=[np.where((freq>=f*2**(-1/24))&(freq<f*2**(1/24)))[0] for f in centers]
white=[m for m in notes if m%12 in (0,2,4,5,7,9,11)]
black=[m for m in notes if m not in white]
kw=32; left=(W-len(white)*kw)//2; top=370
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',64)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
smooth=np.zeros(88)
pad=np.pad(audio,(n//2,n//2))
for i in range(int(np.ceil(len(audio)*fps/rate))):
    j=int(i*rate/fps); spec=np.abs(np.fft.rfft(pad[j:j+n]*win))
    a=np.array([spec[k].max() if len(k) else 0 for k in bands])
    a=a/(max(a.max(),12)); a=np.clip((a-.12)/.88,0,1)
    smooth=np.maximum(a,smooth*.76)
    im=Image.new('RGB',(W,H),(12,12,12)); d=ImageDraw.Draw(im)
    d.text((W//2,145),'Gödel Loop',font=font,fill='white',anchor='mm')
    d.text((W//2,220),'P I A N O   V I S U A L I Z E R',font=small,fill=(160,160,160),anchor='mm')
    for k,m in enumerate(white):
        x=left+k*kw; v=smooth[m-21]; c=int(244-105*v); dy=int(18*v)
        d.rounded_rectangle((x,top+dy,x+kw-2,top+390+dy),radius=4,fill=(c,c,c),outline=(65,65,65),width=1)
    for m in black:
        k=sum(w<m for w in white); x=left+k*kw-10; v=smooth[m-21]; c=int(18+90*v); dy=int(12*v)
        d.rounded_rectangle((x,top+dy,x+20,top+235+dy),radius=3,fill=(c,c,c),outline=(85,85,85),width=1)
    d.rectangle((left,850,left+len(white)*kw,853),fill=(60,60,60))
    d.rectangle((left,850,left+int(len(white)*kw*j/len(audio)),853),fill=(230,230,230))
    p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait(): raise SystemExit('Encoding failed')
