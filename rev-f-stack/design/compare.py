"""Draw two side projections to the same scale. Omit minor support items for clarity."""
from pathlib import Path
import resvg_py
out=Path(__file__).resolve().parents[1]
def draw():
    s=['''<svg width="960" height="1060" viewBox="0 0 960 1060" xmlns="http://www.w3.org/2000/svg">
    <defs>
    <linearGradient id="dark" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#467083"/><stop offset=".45" stop-color="#244455"/><stop offset="1" stop-color="#122737"/></linearGradient>
    <linearGradient id="orange" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#bf4324"/><stop offset=".32" stop-color="#ff9d61"/><stop offset=".75" stop-color="#e86130"/><stop offset="1" stop-color="#b54019"/></linearGradient>
    <pattern id="h" patternUnits="userSpaceOnUse" width="1" height="1"><path d="M0 1L1 0" stroke="#b3c9ce" stroke-width=".18"/></pattern>
    </defs>
    <rect width="960" height="1060" fill="#f5f9f9"/><g font-family="Segoe UI,Arial,sans-serif" fill="#112f41">
    <path fill="#102f3e" d="M0 0H960V146H0Z"/>
    <text x="48" y="48" font-size="21" fill="#99dfd6" letter-spacing="2.1" font-weight="650">R20    /    PACKAGING STUDY</text>
    <text x="46" y="109" font-size="48" fill="white" font-weight="680">Same diameter, 0.59″ shorter</text>''']
    def rect(x,y,w,h,col,r=0):s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col}"/>')
    def txt(x,y,t,size=24,col='#153748',weight=600,anchor='start'):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{t}</text>')
    def path(d,col='#3b6274',w=2):
        s.append(f'<path d="{d}" stroke="{col}" fill="none" stroke-width="{w}" stroke-linejoin="round"/>')
    x0=57
    k=5.75
    for compact,c in [(False,375),(True,746)]:
        off=15 if compact else 0
        nose=50.5 if compact else 53
        end=141-off
        rect(24,c-204,912,359,'white',18)
        txt(54,c-153,'02    Stacked study' if compact else '01    Original Rev F',32,'#007364' if compact else '#223d50',670)
        txt(898,c-153,'4.96″' if compact else '5.55″',38,'#007364' if compact else '#223d50',700,'end')
        s.append(f'<g transform="translate({x0} {c}) scale({k})">')
        rect(0,-18.75,nose,37.5,'#e1ecef',.25)
        rect(nose,-18.75,131-off-nose,37.5,'#eff6f6')
        for y in (-18.75,17.50): rect(0,y,nose,1.25,'#274958')
        for y in (-18.75,16.75):rect(nose,y,128-off-nose,2,'#46757f')
        rect(128-off,-18.75,3,37.5,'#46757f')
        rect(.25,-17.5,2,35,'#69abb9')
        rect(2.25,-8,26.25,16,'url(#dark)',.5)
        s.append('<ellipse cx="5" cy="0" rx="1.9" ry="6.1" fill="#56859b"/>')
        for y in (-17.1,8.2):rect(6.8,y,.8,8.9,'#006f62')
        for y in (-12.95,12.95):
            rect(4.5,y-1.8,2.3,3.6,'#c38438',.25)
            s.append(f'<circle cx="4.35" cy="{y}" r="1.3" fill="#f2bc83"/>')
        rect(28.5,-17.1,1.2,34.2,'#006f62')
        rect(29.7,.35,(103 if compact else 120)-29.7,1.2,'#006f62')
        rect(34.5,-17.45,12,15.65,'#668394')
        rect(34.5,-17.45,12,15.65,'url(#h)')
        rect(34,-1.1,13,1.45,'#173546')
        rect(48,-1.15,13,1.5,'#172d3c')
        rect(63,-1,5,1.35,'#bb903b')
        rect(35,1.55,17,3.7,'#4d7988')
        rect(55,1.55,23.6,2.6,'#8ba0ab')
        rect(72,-16.8,13,2.1,'#1689b6')
        rect(53 if compact else 56,14.75,57,2.1,'#dd9e36')
        rect(106-off,-2.05,12,2.4,'#839eaa')
        rect(118-off,-.7,4.6,1.05,'#e5aa25')
        if compact:
            rect(79.25,1.55,10,3.1,'#497286')
            rect(89.75,1.55,6,2.8,'#497286')
            rect(68.7,-1.35,10.55,1.7,'#218a83')
            rect(79.75,-2.85,10.75,3.2,'#218a83')
            for z in (49.75,58.75):rect(z,-5.9,2,3.15,'#d29a4e')
            rect(48.25,-13.75,14,10,'url(#orange)',.55)
            path('M62.25 -8.75H64Q66 -8.75 66 -6.75V.25','#ac6633',.57)
            path('M100 2.15 C105 2.15 105 9 110 9H115','#91372e',1.9)
        else:
            rect(80,1.55,12,3.1,'#497286')
            rect(70,-1.35,13,1.7,'#218a83')
            rect(84,-2.85,19,3.2,'#218a83')
            rect(94,2,14,10,'url(#orange)',.55)
        rect(128-off,3.65,6,10.7,'#376273')
        rect(134-off,4,7,10,'url(#dark)',1.2)
        rect(141-off,6.25,8,5.5,'#263846')
        s.append('</g>')
        e=x0+k*end
        path(f'M{x0} {c+118}v14m0 -7H{e}m0 -7v14','#54798a',2.3)
        if compact:
            path(f'M{e} {c+118}v14m0 -7h{15*k}m0 -7v14','#e96e39',3)
            txt((e+x0+k*141)/2,c+107,'15 mm',20,'#b04b26',680,'middle')
    rect(48,928,27,27,'#e86d38',6)
    txt(91,950,'The capacitor sits above the storage chip.',30,'#153748',660)
    txt(48,995,'Ø 1.48″  ·  Both lengths include the rear strain relief.',25,'#264d5e',500)
    txt(48,1032,'Same scale. Cable shortened for clarity. CAD study only.',23,'#496674',440)
    s.append('</g></svg>')
    svg='\n'.join(s)
    (out/'comparison.svg').write_text(svg,encoding='utf8')
    (out/'comparison.png').write_bytes(resvg_py.svg_to_bytes(svg_string=svg))
    return svg
if __name__=='__main__':draw()
