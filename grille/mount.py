"""R20 grille clamp A and B. Nominal mm, bench study only. Run before view.py and film.py."""
from pathlib import Path
import sys,json
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'cube-study'/'design'))
from cube import bounds, contact, rotate_z
from solid import *
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf,gp_Vec

cad=out/'cad'
cad.mkdir(exist_ok=True)
P=25.4/16
D=20.0   # generic grille depth
C=P+4+1 # front of camera
F=-D-P-3.175
partlist=[]
def add(label,s,color,dz=0,variant='both'):
    verify(s,1)
    partlist.append((label,s,color,dz,variant,bounds(s)))
    return s
def rounded(x,y,w,h,z1,z2,r):
    body=block(x-w/2,y-h/2,z1,x+w/2,y+h/2,z2)
    op=BRepFilletAPI_MakeFillet(body)
    it=TopExp_Explorer(body,TopAbs_EDGE)
    while it.More():
        edge=TopoDS.Edge(it.Current())
        b=bounds(edge)
        if b[5]-b[2]>.01:op.Add(r,edge)
        it.Next()
    op.Build()
    return op.Shape()
def slots(body,x):
    for lo,hi in [(-22,-10),(10,22)]:
        body=diff(body,block(x-2.4,lo,-40,x+2.4,hi,12),
                  tube(2.4,-40,12,x,lo),tube(2.4,-40,12,x,hi))
    return body
def shift(s,x=0,y=0,z=0):
    t=gp_Trsf()
    t.SetTranslation(gp_Vec(x,y,z))
    return BRepBuilderAPI_Transform(s,t,True).Shape()
def screw(x,y,z,L,direction=1):
    head=tube(3.9,z-2.9,z,x,y) if direction==1 else tube(3.9,z,z+2.9,x,y)
    a,b=sorted((z-3*direction,z-1.75*direction))
    head=diff(head,block(x-.52,y-2.5,a,x+.52,y+2.5,b),block(x-2.5,y-.52,a,x+2.5,y+.52,b))
    a,b=sorted((z,z+direction*L))
    return union(head,tube(2,a,b,x,y))
def nut(x,y,z):
    s=ann(4.1,2.1,z,z+5)
    for a in range(0,360,60):
        s=diff(s,rotate_z(block(3.5,-6,z-1,7,6,z+6),a))
    return shift(s,x,y)

# Fixed sample ribs surround a 60 x 56 opening. Neither pattern is a scan.
for v in 'AB':
    ribs=[block(-78,y-4,-D,78,y+4,0) for y in [-32,32]]
    for sign in (-1,1):
        ribs.append(block(33*sign-3,-28,-D,33*sign+3,28,0))
        ribs.append(block(75*sign-3,-28,-D,75*sign+3,28,0))
        lo,hi=sorted([36*sign,72*sign])
        ribs.append(block(lo,-4,-D,hi,4,0))
        if v=='B':
            for xx in (38,58):
                ribs.append(block(xx*sign-2,-28,-D,xx*sign+2,28,0))
    add('01 Sample grille',union(*ribs),'404c57',-25,v)
body=diff(rounded(0,0,122,70,P,P+4,4),tube(23,0,9))
back=rounded(0,-17,80,12,C+61,C+65,2.5)
for sign in (-1,1):
    x=48*sign
    body=slots(body,x)
    left,right=sorted([31*sign,35*sign])
    lo,hi=sorted([21*sign,35*sign])
    s=block(left,-35,P+4,right,35,C+61)
    for yy in (-33,33):
        s=union(s,block(lo,yy-2,P+4,hi,yy+2,C+61))
    s=diff(s,block(left-1,-23,C+7,right+1,23,C+38))
    a,b=sorted([31*sign,39*sign])
    s=union(s,block(a,-25,C+44,b,-9,C+61))
    # Nominal thread envelopes only. Bench tapping pilot is 3.3 mm before tapping.
    s=diff(s,tube(2.01,C+45,C+63,35*sign,-17))
    body=union(body,s)
    back=diff(back,tube(2.2,C+60,C+66,35*sign,-17))
    add('08 Keeper screws',screw(35*sign,-17,C+65,16,-1),'a6b5c1',150)
    add('02 Outer bars',slots(rounded(x,0,25.4,64,F,-D-P,2),x),'bdc8cf',-62,'A')
    add('03 Outer pads',slots(rounded(x,0,25.4,64,-D-P,-D,2),x),'192932',-43,'A')
    add('04 Inner pads',slots(rounded(x,0,25.4,64,0,P,2),x),'192932',-12)
    for y in (-16,16):
        for label,a,b,color,delta in [('02 Square tabs',F,-D-P,'bdc8cf',-62),('03 Outer pads',-D-P,-D,'192932',-43)]:
            add(label,diff(rounded(x,y,25.4,25.4,a,b,2),tube(2.4,a-1,b+1,x,y)),color,delta,'B')
        add('09 Clamp screws',screw(x,y,F-.8,40),'92a4b2',-120)
        add('10 Washers',ann(6,2.15,F-.8,F,x,y),'687d8b',-75)
        add('10 Washers',ann(6,2.15,P+4,P+4.8,x,y),'687d8b',14)
        add('11 Locknuts',nut(x,y,P+4.8),'a5b3bc',30)

add('05 Cradle',body,'127b79')
add('07 Rear keeper',back,'138583',125)
def export(s,name):
    step(s,cad/name,1)
    BRepMesh_IncrementalMesh(s,.05,False,.12,True)
    assert StlAPI_Writer().Write(s,str(cad/(name+'.stl')))
export(body,'R20-cradle')
export(back,'R20-keeper')
reader=STEPControl_Reader()
assert reader.ReadFile(str(out.parent/'cube-study/cad/R20-60-assembly.step'))==IFSelect_RetDone
reader.TransferRoots()
device=shift(reader.OneShape(),z=C)
verify(device,114)
lines=[f'Bench models only. Millimetres. Camera z={C}, boot end z={C+70} from rear of grille.',
       f'Cradle {volume(body)/1000:.2f} cm3, keeper {volume(back)/1000:.2f} cm3.',
       f'Solid equivalent at 1.13 g/cm3 = {(volume(body)+volume(back))*.00113:.1f} g printed parts.',
       'No allowance for support, shims, threads, tolerances, thermal expansion, aiming or elastic deformation.',
       'Nominal metal threads represented as envelopes, drive recesses symbolic. STL units mm.']
for v in 'AB':
    chosen=[p for p in partlist if p[4] in (v,'both')]
    checks=chosen+[('R20',device,None,None,None,bounds(device))]
    for p,q in combinations(checks,2):
        if contact(p[5],q[5]):
            common=BRepAlgoAPI_Common(p[1],q[1])
            assert common.IsDone()
            overlap=abs(volume(common.Shape()))
            assert overlap<1e-5,(p[0],q[0],overlap)
    n=len(chosen)+114
    step(pack([s[1] for s in checks]),cad/('R20-clamp-'+v),n)
    metal=sum(volume(p[1]) for p in chosen if p[0][:2]=='02')
    lines.append(f'{v} with reference cube and generic grille, {n} solids. STEP readback count, validity and volume passed.')
    lines.append(f'{v} nominal pairs incl. camera as one group {len(checks)*(len(checks)-1)//2}. No intersection above 1e-5 mm3. Outer aluminum {metal*.00270:.1f} g at 2.70 g/cm3.')
(out/'checks.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
parts=[dict(name=n,tri=np.concatenate(list(mesh(s))).round(4).flatten().tolist(),
            color='#'+col,shift=[0,0,z],opacity=1,variant=v) for n,s,col,z,v,_ in partlist]
# Reuse the same tessellated camera and retain subassembly tags for the animation.
src=(out.parent/'cube-study/viewer.html').read_text(encoding='utf-8').split('const master=',1)[1]
cam=json.JSONDecoder().raw_decode(src)[0]
assert len(cam)==114
for p in cam:
    p['tri'][2::3]=[round(z+C,4) for z in p['tri'][2::3]]
    p.update(original=p['name'],name='06 R20 camera',shift=[0,0,88],variant='both')
(out/'meshes.json').write_text(json.dumps(parts+cam,separators=(',',':')),encoding='utf8')
print('\n'.join(lines))
