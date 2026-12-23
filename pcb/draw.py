"""Orthographic placement diagrams from the published R20 mesh envelopes.
Run python pcb/draw.py in a checkout with the project's resvg-py installed.
No copper is inferred. Ring graphics use the original fabrication study artwork.
"""
from pathlib import Path
from html import escape
import csv, json
import resvg_py

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def read(folder, prefix):
    page=(ROOT/folder/'viewer.html').read_text(encoding='utf8')
    return json.JSONDecoder().raw_decode(page.split(prefix,1)[1])[0]

original=read('rev-f','const meshes=')
cube=read('cube-study','const master=')
base=read('rev-f-stack','const base=')
delta=read('rev-f-stack','const meshes=stackMode?(')
stack=[base[i] if isinstance(i,int) else i for i in delta]
cube58=[cube[i] if isinstance(i,int) else i for i in read('cube-study','const meshes=is58?(')]
assert [m for m in cube58 if m['name'][:2] in ('28','29','30','31','32','33','34','38','39','40','41','44')]==[m for m in cube if m['name'][:2] in ('28','29','30','31','32','33','34','38','39','40','41','44')]

def bounds(m):
    v=m['tri']
    return [min(v[i::3]) for i in range(3)]+[max(v[i::3]) for i in range(3)]
def items(scene, ids):
    return [(int(m['name'][:2]),bounds(m)) for m in scene if int(m['name'][:2]) in ids]
def boxnum(n,scene=cube):
    return items(scene,[n])[0][1]

# Sizes below are drawing units. XY is viewed from the lens. A flip preserves +Y.
ink='#0e3042'
white='#f8fcfc'
gold='#ffcf75'
teal='#65e4cc'
board='#0c4847'
gray='#286365'
blue='#add9f9'
def txt(x,y,t,sz=22,c=white,w=600,align='middle',rot=0):
    return f'<text transform="translate({x:g} {y:g}) rotate({rot})" x="0" y="{sz*.34:g}" font-size="{sz}" font-weight="{w}" text-anchor="{align}" fill="{c}">{escape(t)}</text>'
def rect(x,y,w,h,c,edge='none',r=4,sw=1.5):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{c}" stroke="{edge}" stroke-width="{sw:g}"/>'
def circle(x,y,r,c,edge='none',sw=1.5):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{c}" stroke="{edge}" stroke-width="{sw:g}"/>'
def line(x,y,xx,yy,c='#527688',w=1.7):
    return f'<path d="M{x:g} {y:g}L{xx:g} {yy:g}" fill="none" stroke="{c}" stroke-width="{w:g}"/>'
def wrap(body,w=760,h=648):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g font-family="Segoe UI,Arial,sans-serif">{body}</g></svg>'
def save(name,body):
    (HERE/f'{name}.svg').write_text(wrap(body),encoding='utf8')
    return body
def part(x,y,w,h,fill,lines,fs=22,fg=ink,edge='none'):
    result=rect(x,y,w,h,fill,edge,min(w*.075,h*.075,5))
    for i,t in enumerate(lines):
        n=fs if i==0 else fs*.83
        result+=txt(x+w/2,y+h/2+(i-(len(lines)-1)*.5)*fs*1.15,t,n,fg,650 if i==0 else 500)
    return result

def carrier(scene,back,mode):
    flat=mode=='cube'
    b=boxnum(28,scene)
    # In cylinders the longitudinal Z axis runs from lens to cable, +X up on top.
    if flat:
        k=13.55
        def xy(a,u,z):return 380+(-a if back else a)*k,370+(1-u)*k
        axis=2
    else:
        k=7.04 if mode=='original' else 8.36
        def xy(a,u,z):return 36+(z-29.7)*k,315+(a if back else -a)*k
        axis=1
    def proj(v):
        l,t=xy(*v[:3]);r,u=xy(*v[3:])
        return min(l,r),min(t,u),abs(r-l),abs(u-t)
    x,y,w,h=proj(b)
    s=rect(0,0,760,648,'#fff')
    if flat:
        s+=rect(x,y,w,h,board,'#04383c',1,3)
        s+=txt(40,35,'REAR   /   CABLE SIDE' if back else 'FRONT   /   CAMERA SIDE',23,ink,650,'start')
        s+=txt(719,35,'50 × 38 mm',23,'#376474',550,'end')
        if not back:s+=txt(380,84,'View toward the rear cover',22,'#53717b',450)
    else:
        s+=txt(36,51,'UNDERSIDE' if back else 'PROCESSOR SIDE',25,ink,650,'start')
        s+=txt(724,51,f'{b[5]-b[2]:.1f} × 28 mm',25,'#376474',550,'end')
        s+=txt(36,124,'←   Lens',23,'#376474',500,'start')+txt(724,124,'Power lead   →',23,'#376474',500,'end')
        s+=rect(x,y,w,h,board,'#04383c',1,3)
    extras=''
    for n,v in items(scene,{29,30,31,32,33,34,37,38,39,40,41,44} if flat else {29,30,31,32,33,34,37,38,39,40,41}):
        # Camera-facing parts lie on the lower Z face. In the cylinders, bottom is -Y.
        lower=(v[axis]+v[axis+3])<(b[axis]+b[axis+3])
        if lower!=(not back if flat else back):continue
        x,y,w,h=proj(v)
        if n==40:
            s+=rect(x,y,w,h,gray,'#589194')
        if n==39:
            s+=rect(x,y,w,h,'#225373','#72a8cc')
            if w>66 and h>42:s+=txt(x+w/2,y+h/2,'Power',23 if flat else 17,'#deeffc')
            elif not flat:s+=txt(x+w/2,y+h/2,'Power',17,'#deeffc',600,'middle',-90)
        if n==29:s+=part(x,y,w,h,'#182b3b',['RV1106G3','AI processor'] if flat else ['RV1106','G3'],26 if flat else 17,white,'#92bfbe')
        if n==30:s+=part(x,y,w,h,white,['16 GB','eMMC'],26 if flat else 17)
        if n==31:s+=part(x,y,w,h,blue,['Quectel','EG915Q-NA','LTE + GPS'] if flat else ['EG915Q-NA','LTE + GPS'],31 if flat else 21)
        if n==32:s+=part(x,y,w,h,gold,['SIM'],22 if flat else 12)
        if n==33:s+=part(x,y,w,h,teal,['ESP32-C6','Wi-Fi + BLE'] if flat else ['Wi-Fi','+ BLE'],24 if flat else 17)
        if n==34:
            s+=rect(x,y,w,h,gold,ink,1)
            s+=txt(x+w/2,y+h/2,'Antenna' if flat else 'ANT',21 if flat else 14,ink,650,'middle',0 if flat else -90)
        if n==37:s+=circle(x+w/2,y+h/2,w/2,gold,'#fef3cb')+circle(x+w/2,y+h/2,w*.19,ink)
        if n==41:
            if flat:s+=part(x,y,w,h,gold,['12 V in'],21)
            else:s+=circle(x+w/2,y+h/2,w/2,gold)
        if n==44:s+=part(x,y,w,h,gold,['Camera link'],18)
        if n==38:
            if mode=='stacked':
                extras+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" stroke-width="3" stroke="#ff8c60" stroke-dasharray="7 4" fill="none"/>'
                extras+=line(x+w/2,y+h,x+w/2,487,'#d2512b',2.3)+txt(x+w/2,515,'Capacitor above eMMC',21,'#983d22',650)
            else:s+=part(x,y,w,h,'#fd9d70',['Capacitor'],23 if flat else 15)
    if not flat:
        s+=txt(380,602,'Gold rings mark RF sockets. Solid gold dots mark power pads.' if back else 'The antenna extends past the rear edge of the board.',21,'#406372',450)
    return save(mode+('-back' if back else '-front'),s+extras)

def disc(back, axial=False):
    k=15.55
    cx,cy=380,355
    def xy(x,y):return cx+(-1 if back else 1)*k*x,cy-k*y
    s=rect(0,0,760,648,'#fff')
    s+=txt(40,35,'REAR   /   IR DRIVER' if back else 'FRONT   /   SENSOR',23,ink,650,'start')
    s+=txt(719,35,'Ø34.2 mm',23,'#376474',550,'end')
    s+=circle(cx,cy,17.1*k,board,'#04383c',3)
    if not back:
        # The lens seat is removable in this drawing so the active sensor is visible.
        s+=f'<circle cx="{cx}" cy="{cy}" r="{8*k}" stroke="#8fb9b2" stroke-dasharray="9 8" fill="none" stroke-width="2"/>'
        s+=txt(cx,cy+93,'M12 seat',21,'#bcddd8',450)
        for index,(_,v) in enumerate(items(cube,[12])):
            x,y=xy(v[0],v[4])
            s+=rect(x,y,(v[3]-v[0])*k,(v[4]-v[1])*k,teal if index else '#101d32',white,2)
        s+=txt(cx,cy-73,'OV9284',27)
        s+=txt(cx,cy+167,'Global shutter',25)+txt(cx,cy+202,'1280 × 800',23,'#b2dfd7',450)
        colors=['#80dcff','#89e9ac',gold,'#f592ac','#c4aeff']
        with (ROOT/'rev-f/ring-pins.csv').open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                if row['item'].startswith('W'):
                    i=int(row['item'][1:])
                    x,y=xy(float(row['front_x_mm']),float(row['front_y_mm']))
                    s+=circle(x,y,.575*k,colors[i-1])
        s+=txt(cx,cy-148,'W5   ←   IR leads   →   W1',20,'#bcebe2')
    else:
        for n,v in items(cube,[13,16,19,20,21,22,23,24,44]):
            x,y=xy(v[3],v[4])
            w,h=(v[3]-v[0])*k,(v[4]-v[1])*k
            if n in [13,16]:
                s+=part(x,y,w,h,'#225373',['LDO' if n==13 else 'I/O' if w<90 else 'Power + I/O'],19,white,'#72a8cc')
            elif n==24:s+=rect(x,y,w,h,gray,'#75b7ad')+txt(x+w/2,y+h/2,'Timing',18,white,500,'middle',-90)
            elif n==44:
                if axial:
                    xb,yb=xy(14,-.35)
                    s+=part(xb,yb,28*k,1.2*k,gold,['Carrier edge'],15)
                else:s+=part(x,y,w,h,gold,['Camera link'],19)
            else:s+=part(x,y,w,h,teal,[{19:'U19',20:'U20',21:'U21',22:'U22',23:'Q19'}[n]],21)
    return save('camera-cylinder' if axial else 'camera-'+('back' if back else 'front'),s)

def ring():
    raw=(ROOT/'rev-f/ring.svg').read_text(encoding='utf8')
    panels=raw.split('<rect x="43" y="180"',1)[1].split('<rect x="803" y="180"')
    for i,v in enumerate(panels):
        v=v.split('<text x="52" y="938"')[0]
        art=v[v.index('<g transform='):]
        heading='REAR   /   CURRENT RETURNS' if i else 'FRONT   /   LED LANDS'
        body=rect(0,0,760,648,'#fff')+txt(40,35,heading,23,ink,650,'start')+txt(719,35,'Ø34.2 mm',23,'#376474',550,'end')
        body+=f'<g transform="translate(380 355) scale(.885) translate({-1155 if i else -395} -560)">{art}</g>'
        save('ir-'+('back' if i else 'front'),body)

for name,m in [('cube',cube),('stacked',stack),('original',original)]:
    for side in (False,True):carrier(m,side,name)
disc(False)
disc(True)
disc(True,True)
ring()

# A single printable overview, using the same art as the individual mobile panels.
def overview():
    width,height=1600,2488
    s=rect(0,0,width,height,'#e9f0f1',r=0)+rect(0,0,width,162,'#0d3040',r=0)
    s+=txt(44,46,'REPORTED    /    R20                                      58 + 60 mm CUBES',23,'#8edccb',600,'start')
    s+=txt(41,111,'PCB layout diagrams',54,white,680,'start')
    s+=txt(1555,102,'Engineering study',28,gold,600,'end')
    for idx,(boardname,heading,tag,foot) in enumerate([
            ('cube','Main board','Placement only','Gold rings are RF sockets. Blue regions reserve power circuitry. Green outlines reserve support circuitry.'),
            ('camera','Camera board','Placement only','The sensor faces the lens. The reverse carries the IR driver, timing, power and camera link.'),
            ('ir','Infrared ring','Routed study','W1   K1        W2   K4        W3   +5 V        W4   K3        W5   K2       ·       KiCad design-rule review pending.')]):
        y=162+idx*775
        s+=txt(40,y+40,'0'+str(idx+1),30,'#097469',700,'start')
        s+=txt(109,y+40,heading,34,ink,670,'start')
        s+=txt(1556,y+40,tag,26,'#087466' if idx==2 else '#7c501b',640,'end')
        for col,side in enumerate(['front','back']):
            body=(HERE/f'{boardname}-{side}.svg').read_text(encoding='utf8').split('>',1)[1].rsplit('</svg>',1)[0]
            s+=f'<g transform="translate({32+col*776} {y+74})">{body}</g>'
        s+=txt(42,y+749,foot,24,'#305261',500,'start')
    (HERE/'R20-boards.png').write_bytes(resvg_py.svg_to_bytes(svg_string=wrap(s,width,height)))
overview()
