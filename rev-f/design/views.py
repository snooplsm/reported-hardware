"""Draw actual ring nets and produce the self-contained Rev F viewer."""
from ring import *
from small import mini
import json,base64,gzip
import resvg_py
def draw():
    m=Lamp()
    m.build()
    a=['''<svg width="1550" height="1040" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1550 1040">
    <rect width="1550" height="1040" fill="#eef4f3"/><rect width="1550" height="146" fill="#0f303d"/>
    <g font-family="Segoe UI,Arial,sans-serif">''']
    emit=a.append
    def txt(x,y,t,sz=20,col='#173848',wt=500,al='start'):
        emit(f'<text x="{x}" y="{y}" fill="{col}" font-size="{sz}" font-weight="{wt}" text-anchor="{al}">{t}</text>')
    txt(48,52,'REPORTED     /     R20 MINI    +    REV F',20,'#89e6d6',650)
    txt(47,107,'Eight-emitter IR board',45,'white',650)
    txt(1497,57,'Ø34.2 × 0.8 mm     /     2 layers',24,'#b1e9e1',650,'end')
    txt(1497,104,'ENGINEERING REVIEW     ·     HOLD FOR DFM',19,'#ffd28a',650,'end')
    colors={'IR_5V':'#ffbb56','K1':'#80dcff','K2':'#c4aeff','K3':'#f592ac','K4':'#89e9ac'}
    for cx,face,sub in [(395,'F','01    Front   /   LED lands'),(1155,'B','02    Rear   /   current returns')]:
        emit(f'<rect x="{cx-352}" y="180" width="704" height="711" rx="19" fill="white"/>')
        txt(cx-320,235,sub,28,'#102e3c',650)
        sign=1 if face=='F' else -1
        emit(f'<g transform="translate({cx} 560) scale({17.15*sign} -17.15)">')
        emit('<circle r="17.1" fill="#083b40"/><circle r="8.2" fill="#ffffff"/>')
        def poly(g,c):
            xy=' '.join(f'{x:.4f},{y:.4f}' for x,y in g.exterior.coords)
            emit(f'<polygon points="{xy}" fill="{c}"/>')
        for l,n,g,label in m.cu:
            if face==l:
                poly(g,colors.get(n,'#df9850'))
        if face=='F':
            for layer,g in m.aps:
                if layer=='F.Mask':poly(g,'#fff7d2')
            for g in m.marks:poly(g,'#133644')
        else:
            for r in (14.9,8.7):
                emit(f'<circle r="{r}" fill="none" stroke="#88a7a9" stroke-width=".06" stroke-dasharray=".22 .24"/>')
        for x,y in m.holes:emit(f'<circle cx="{x}" cy="{y}" r=".15" fill="#101f29"/>')
        emit('</g>')
        if face=='F':
            for i in range(8):
                x,y=at(18.10,i*45-11.25)
                txt(cx+17.15*x,566-17.15*y,f'D{i+1}',16,'#29475a',700,'middle')
            txt(cx,552,'Ø16.4 mm',28,'#123c46',650,'middle')
            txt(cx,591,'lens opening',20,'#5c7781',500,'middle')
        else:
            txt(cx,545,'Rear view',26,'#123c46',650,'middle')
            txt(cx,582,'W1   to   W5',21,'#5c7781',500,'middle')
            for k,(n,ang) in enumerate(leads,1):
                x,y=at(12.55,ang)
                txt(cx-17.15*x,565-17.15*y,str(k),13,'#103646',750,'middle')
    txt(52,938,'CATHODE',17,'#48626b',650)
    txt(52,977,'Dark dot by pin 1',20)
    txt(410,938,'TOP COPPER',17,'#48626b',650)
    txt(410,977,'Orange links each LED pair',20)
    for k,(n,ang) in enumerate(leads,1):
        x=712+k*132
        emit(f'<rect x="{x}" y="930" width="89" height="7" rx="3" fill="{colors[n]}"/>')
        txt(x,975,f'W{k}   {n.replace("IR_5V","+5V")}',19,'#173848',650)
    emit('</g></svg>')
    s='\n'.join(a)
    (root/'ring.svg').write_text(s,encoding='utf8')
    (root/'ring.png').write_bytes(resvg_py.svg_to_bytes(svg_string=s))
    return 'data:image/svg+xml;base64,'+base64.b64encode(s.encode()).decode()
def viewer():
    img=draw()
    source=root/'design/viewer.template.html'
    wire=(root/'design/connections.svg').read_bytes()
    (root/'connections.png').write_bytes(resvg_py.svg_to_bytes(svg_string=wire.decode()))
    page=source.read_text(encoding='utf8')
    page=page.replace('__LED_IMAGE__',img).replace('__MINI_MESH__',json.dumps(mini(),separators=(',',':')))
    page=page.replace('__WIRE_IMAGE__','data:image/svg+xml;base64,'+base64.b64encode(wire).decode())
    (root/'viewer.html').write_text(page,encoding='utf8')
if __name__=='__main__':viewer()
