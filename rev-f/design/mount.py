"""Optional lined split saddle. Blind assembly review only."""
from solid import *
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'cad'
out.mkdir(exist_ok=True)
seq=[]
for s in (1,-1):
    y0,y1=sorted([s*.6,s*25])
    e0,e1=sorted([s*.6,s*3.6])
    ring=ann(22.5,19.5,31,45)
    half=BRepAlgoAPI_Common(ring,block(-24,y0,30,24,y1,46)).Shape()
    liner=BRepAlgoAPI_Common(ann(19.5,18.75,31,45),block(-22,y0,30,22,y1,46)).Shape()
    for x in (-27.5,27.5):
        half=diff(union(half,block(x-7,e0,31,x+7,e1,45)),tube(2.25,-5,5,x,38,AY))
    for p in (half,liner):verify(p,1)
    seq.extend([half,liner])
for a,b in combinations(seq+[tube(18.75,0,53)],2):
    assert abs(volume(BRepAlgoAPI_Common(a,b).Shape()))<1e-5
step(pack(seq),out/'optional-saddle',4)
print('Saddle and liner pairs plus 37.5 mm nose cylinder checked, nominal solids only.')
