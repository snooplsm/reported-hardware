"""Composite the two 15-second sequences. Requires Pillow, numpy, FFmpeg and Segoe UI."""
from pathlib import Path
import math, os, tempfile, subprocess, sys, time
import numpy as np
from PIL import Image, ImageFont, ImageDraw
base=Path(__file__).resolve().parent
cache=Path(os.environ.get('R20_RENDER_DIR',tempfile.gettempdir()))/'r20-grille-movie'
fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
def font(name,size):
    return ImageFont.truetype(str(fonts/(name+'.ttf')),size)
title=font('segoeuib',45)
small=font('segoeuib',26)
body=font('segoeui',30)
mono=font('consola',31)
ink='#162f3a'
sea='#096d6b'
sub='#4c6571'
w,h=1920,1080
fps=24
n=15*fps
yy,xx=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
glow=np.exp(-1.7*xx**2-1.1*(yy+.32)**2)
rgb=np.array([225,235,239])+(np.array([254,254,252])-np.array([225,235,239]))*glow[:,:,None]
shadow=np.exp(-((yy-.698)/.055)**2-5*xx**2)
rgb-=shadow[:,:,None]*np.array([21,17,15])
back=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
del xx,yy,glow,rgb,shadow
def composite(kind,i,src,poster=False):
    mount=kind=='mount'
    b=back.copy()
    with Image.open(src) as im:
        assert im.size==b.size
        b.paste(im,(0,0),im)
    if poster:return b
    d=ImageDraw.Draw(b)
    d.text((67,67),'R20',fill=sea,font=title,anchor='lm')
    d.line((180,48,180,93),fill='#92a7ae',width=2)
    d.text((209,67),'Grille mount' if mount else 'Camera internals',fill=ink,font=title,anchor='lm')
    t=i/fps
    u=max(0,min(1,(t-2.5)/10.5))
    deg=round(360*(.8*u+.2*u*u*(3-2*u)))
    d.text((1853,70),f'{deg:03}°',fill=ink,font=mono,anchor='rm')
    d.ellipse((1704,49,1748,93),outline='#afc5c8',width=4)
    if deg:d.arc((1704,49,1748,93),-90,deg-90,fill=sea,width=4)
    p=math.radians(deg-90)
    a,b0=1726+20*math.cos(p),71+20*math.sin(p)
    d.ellipse((a-5,b0-5,a+5,b0+5),fill=sea)
    notes=(('Two padded bars','Fixed grille sample','Rear keeper and power lead','Open side rails','60 mm camera')
           if mount else ('60 mm enclosure','Window, IR ring and lens','Heat spreader and power lead','Sensor and main board','Optical barrel'))
    k=0 if t<2.5 else 1 if t<5.7 else 2 if t<8.6 else 3 if t<11.1 else 4 if t<13 else 0
    d.text((67,1006),notes[k],anchor='lm',font=body,fill=ink)
    d.text((1853,1006),'SAMPLE GRILLE    /    FIT UNVERIFIED' if mount else 'PACKAGING STUDY    /    60 MM',font=small,fill=sub,anchor='rm')
    d.rectangle((68,1046,1852,1049),fill='#c4d5da')
    d.rectangle((68,1046,68+int(1784*i/(n-1)),1049),fill=sea)
    return b
def encode(kind):
    dest=base/('R20-exploded.mp4' if kind=='mount' else 'R20-camera.mp4')
    proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s','1920x1080','-framerate',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','6','-preset','medium',
            '-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
            '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE)
    for i in range(n):
        f=cache/kind/f'{i:04}.png'
        deadline=time.time()+360
        while not f.is_file() or (i<n-1 and not (f.parent/f'{i+1:04}.png').is_file()):
            if time.time()>deadline:raise TimeoutError(f)
            time.sleep(.25)
        if i==n-1:time.sleep(.3)
        if kind=='mount' and i in [0,60]:
            composite(kind,i,f,True).save(base/('R20-grille.jpg' if i==0 else 'R20-separated.jpg'),quality=95,subsampling=0)
        pic=composite(kind,i,f)
        proc.stdin.write(pic.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    print(dest,dest.stat().st_size,flush=True)
for kind in sys.argv[1:] or ['mount','camera']:
    encode(kind)
