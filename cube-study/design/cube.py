"""Self-contained barrel. Nominal packaging exercise in mm, no routed data."""
from solid import *
import json
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
ROOT=Path(__file__).resolve().parents[1]
def bounds(s):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(s,b)
    return b.CornerMin().Coord()+b.CornerMax().Coord()
def contact(a,b):
    return all(min(a[k+3],b[k+3])-max(a[k],b[k])>1e-6 for k in range(3))
from OCP.gp import gp_Ax1, gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from shapely.geometry import Point,box
from shapely.affinity import rotate
def rotate_z(s,a):
    t=gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(*AZ)),math.radians(a))
    return BRepBuilderAPI_Transform(s,t,True).Shape()
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopAbs import TopAbs_EDGE
def rounded(width,r,z0,z1):
    half=width/2
    body=block(-half,-half,z0,half,half,z1)
    f=BRepFilletAPI_MakeFillet(body)
    exp=TopExp_Explorer(body,TopAbs_EDGE)
    while exp.More():
        e=TopoDS.Edge(exp.Current())
        b=bounds(e)
        if b[5]-b[2]>0.1: f.Add(r,e)
        exp.Next()
    f.Build()
    return f.Shape()
def cube(D):
    assert D in (58,60)
    A=D/2; B=A-2
    parts=[]
    def put(label,s,col,dz=0,pcb=False):
        verify(s,1)
        parts.append((label,s,col,dz,pcb,bounds(s)))
    nose=diff(tube(18.75,0,34),tube(17.85,-1,2.5),tube(16.6,-1,6.55),tube(17.5,6.55,35))
    put("01 Optical barrel",nose,"1c3340",-50)
    # Flat antenna faces on a rounded PC square. Pot the gap around the barrel.
    outer=diff(rounded(D,4,0,D-2.25),rounded(D-4,2,2,D+1),tube(18.95,-1,3))
    put("02 Square shell",outer,"294853",-32)
    put("05 Front seal",ann(18.95,18.75,0,2),"167168",-32)
    px,py=13,-.3
    cap=diff(union(rounded(D,4,D-2,D),tube(5.35,D-1,D+3,px,py)),tube(3.6,D-3,D+4,px,py),block(-24.9,-1.3,D-3,-8.1,15.5,D+1))
    put('25 Rear cover',cap,'2f5264',54)
    put('05 Rear bond',diff(rounded(D-.2,3.9,D-2.25,D-2),rounded(D-3.8,2.1,D-3,D)),'288577',50)
    put('09 Heat path',block(-24.7,-1.1,D-2,-8.3,15.3,D),'83a0ab',54)
    put('05 Spreader seal',diff(block(-24.9,-1.3,D-2,-8.1,15.5,D),block(-24.7,-1.1,D-3,-8.3,15.3,D+1)),'267067',54)
    put('09 Heat path',block(-22.25,1.35,43.35,-10.75,12.85,D-2),'86a0ab',32)
    put('09 Heat path',block(-22.25,1.35,42.65,-10.75,12.85,43.35),'e9a943',26)
    put('05 Camera ledge',ann(17.40,15.85,29.9,33.3),'63838a',5)
    put('05 Retainer bond',ann(17.5,17.40,29.9,33.3),'2a8077',5)
    put('03 Window',tube(17.7,.25,2.25),'83c9d7',-113)
    put('04 Optical separator',ann(7.95,7.3,2.25,14),'171e2a',-47)
    put('05 Insulating shoulder',ann(17.05,16.45,6.55,6.8),'79bcac',-33)
    put('05 Window bond',ann(17.65,16.7,2.25,2.5),'288577',-103)
    put('06 M12 seat',ann(8.0,6.18,14,28.5),'233040',-16)
    put('07 Lens',union(tube(7,4.1,12),tube(6,11.5,20.48)),'15212e',-26)
    put('07 Front element',tube(5.6,3.82,4.1),'397693',-26)
    put('07 Pupil',tube(3.4,3.78,3.82),'132433',-26)
    board=tube(17.1,28.5,29.7)
    ring=ann(17.1,8.2,6.8,7.6)
    put('08 Camera PCB',board,'0c7163',0,True)

    put('10 Potted exit',ann(3.6,2.75,D-2,D+3,px,py),'167168',60)
    put('10 Strain relief',union(ann(5.1,2.75,D+3,D+6,px,py),ann(4.15,2.75,D+5,D+10,px,py)),'182c3a',60)
    for i in [7,8.5]:
        put('10 Strain relief',ann(4.6,4.15,D+i,D+i+.7,px,py),'253d49',60)
    put('11 Power jacket',tube(2.75,D-4,D+17,px,py),'304657',60)
    for x,label,color in [(px-1.12,'26 Fused 12 V','d9463f'),(px+1.12,'27 Return','162637')]:
        put(label,tube(.99,42.2,D-4,x,py),color,35)
        put(label,tube(.99,D+17,D+22,x,py),color,60)
        put(label,tube(.51,D+22,D+24,x,py),'d89353',60)
    put('12 Sensor envelope',block(-3,-2.5,27,3,2.5,28.5),'162637',-7,True)
    put('12 Sensor area',block(-1.948,-1.2265,26.98,1.948,1.2265,27),'4a9fb5',-7,True)
    put('13 Camera supply',block(-5.5,1.5,29.7,-.5,6.5,30.9),'1c2c37',9,True)

    main=block(-25,-18,40,25,20,41.2)
    put("28 Transverse carrier",main,"057264",20,True)
    for sign in [-1,1]:
        lo,hi=sorted([25.2*sign,B*sign])
        for y in [-13,11]:
            put("42 Guide rails",block(lo,y,39,hi,y+4,42.2),"55778a",20)
    def zone(name,x,y,w,h,d,back=1,c='28857e'):
        z=41.2 if back else 40-d
        put(name,block(x,y,z,x+w,y+h,z+d),c,20,True)
    zone('29 RV1106G3',-23,.6,13,13,1.45,1,'193645')
    zone('30 16 GB eMMC',-9,.6,11.5,13,1.5,1,'25414f')
    zone('31 LTE and GPS',-24,-17,19.9,23.6,2.6,0,'9bb4bd')
    zone('32 Soldered SIM',-22.3,14.2,6,5,1.35,1,'d8ae58')
    zone('33 Wi-Fi and BLE',11,8,13.2,12,2.4,1,'91a9ae')
    zone('34 Wi-Fi antenna',11,20,13.2,4.6,.95,1,'f3b643')
    # Rotate the 57 by 14 mm LTE antenna in the X-Z plane.
    axis=gp_Ax1(gp_Pnt(0,0,A),gp_Dir(*AY))
    tr=gp_Trsf()
    tr.SetRotation(axis,math.pi*.25)
    lte=BRepBuilderAPI_Transform(block(-28.5,-B,A-7,28.5,-B+.25,A+7),tr,True).Shape()
    put("35 LTE on floor",lte,"ea8f3a",4,True)
    put("36 GPS at top",block(-20,B-.3,14,-7,B,27),"1599cc",4,True)
    for x,y in ((.4,-15.6),(4.9,-.8)):
        put("37 RF jacks",tube(1.35,41.2,42.8,x,y),'b8873d',20,True)
    put("38 Capacitor",tube(5,6.5,20.5,46.9,-10.5,AX),'e76d3c',20,True)
    for x in (7.5,17.5):
        put("43 Cap supports",diff(block(x,-15,41.2,x+2,-6,44),tube(5,x-1,x+3,46.9,-10.5,AX)),"e4a353",20,True)
    for x,y,w,h,d,b in [(-24,-17,22,17,3.7,1),(-3,-17,20,12,3.1,0),(12.4,-4.4,12,10,2.8,0)]:
        zone('39 Power zones',x,y,w,h,d,b,'3f7a90')
    logic=[(-24,8.3,20,9.5,3.2,0),(-3,8.3,20,9.5,3.2,0),
        (-1.4,-13.2,6.5,10,2.2,1),(-2.6,14.2,13,5,2.2,1),(2.8,.3,9,7.3,2.2,0),(18.4,-17.4,6,10.9,2.2,0),
        (3.1,2.8,7,9.3,1.7,1),(17.7,-5.4,5.5,11.9,1.7,1),(-15.7,14.2,12.5,5.2,1.7,1),(17.6,6.2,5,13,1.7,0)]
    for args in logic:zone("40 Support zones",*args)
    for limit,area in [(3.2,380),(2.2,260),(1.7,260)]:assert sum(w*h for x,y,w,h,d,b in logic if d==limit)>=area
    zone('41 Power pads',9,-2.8,8,5,1,1,'b58342')
    zone('44 Camera joint',-3,-2.2,12,1.8,10.3,0,'d3ac57')
    put('14 IR ring PCB',ring,'14615e',-31,True)
    put('05 Camera seat adhesive',ann(17,15.95,29.7,29.9),'288577',8)
    put('05 Ring thermal bond',ann(17,15,7.6,7.8),'288577',-28)
    put('05 Ring heat spreader',ann(17.38,14.9,7.8,9.5),'506775',-24)
    put('05 Spreader bond',ann(17.5,17.38,7.8,9.5),'288577',-24)
    courtyards=[]
    available=Point(0,0).buffer(17.1,quad_segs=128).difference(Point(0,0).buffer(8.2,quad_segs=128))
    for a in range(0,360,45):
        a-=11.25
        envelope=rotate(box(10.7,-2.25,15.2,2.25),a,origin=(0,0))
        assert available.contains(envelope)
        courtyards.append(envelope)
        put('15 IR emitters',rotate_z(block(11.55,-1.75,4.8,14.35,1.75,6.8),a),'eee8df',-38,True)
        put('15 Domes',rotate_z(tube(1.28,3,4.8,12.95,0),a),'915340',-38,True)
    # Axial five-wire link between front ring and the disc. Bond and strain relief require samples.
    for idx,ang in enumerate([75,82.5,90,97.5,105]):
        x,y=12.55*math.cos(math.radians(ang)),12.55*math.sin(math.radians(ang))
        for z in (7.6,28.45):put('17 Lead lands',tube(.575,z,z+.05,x,y),'efc170',-12,True)
        put('18 Five-wire link',tube(.32,7.65,28.45,x,y),'f09c60' if idx==2 else '7eabb9',-12)
    # Local reservations with XY allowance. Check land pattern and routing before PCB release.
    driver=[('19 U19 sinks',-3,9,4,4,1.2),('20 U20 translator',1.25,9,3.5,3.5,1.6),
            ('21 U21 timing',4.55,3.2,7.2,6,1.8),('22 U22 interlock',5.6,9,4,4,1.7),
            ('23 Q19 power gate',-7.65,8.85,4,4,1.4),('24 Timing network',9.95,5.8,3.1,8.5,1.6),
            ('24 Timing network',-7.65,3.25,3.6,6,1.6)]
    zones=[('16 Power and I/O',-8,-5,4.5,5,1.8),('16 Power and I/O',8,-5,4.5,5,1.8),
           ('16 Power and I/O',0,-6,8,5,2.1),('16 Power and I/O',0,-11.8,9.5,4.4,2.9)]
    for name,x,y,w,h,z in driver+zones:
        assert math.hypot(abs(x)+w/2,abs(y)+h/2)<15.8
        put(name,block(x-w/2,y-h/2,29.7,x+w/2,y+h/2,29.7+z),'28868a' if name.startswith('16') else '263954',0,True)

    lines=[f'Outside {D} x {D} x {D} mm, {D/25.4:.3f} in per side, depth through boot {D+10} mm / {(D+10)/25.4:.3f} in',
           f'2 mm walls. LTE flat projection {(57+14)/math.sqrt(2):.3f} mm per dimension. Margin {B-(57+14)/math.sqrt(8):.3f} mm to flat edges before retention.',
           f'Rear bond starts at z={D-2.25}. Minimum axial LTE setback to that plane {B-(57+14)/math.sqrt(8)-.25:.3f} mm.',
           f'Wi-Fi edge gap to plastic {B-24.6:.2f} mm. Capacitor to lid {D-2-51.9:.2f} mm. Main board side gap {B-25:.2f} mm.',
           'Transverse 50 x 38 x 1.2 mm carrier. Disc and ring retained. Interposer and power termination are space reservations.',
           'Ground clearance, connector and coax, seal joints, tolerances, PCB routing, supports, heat rejection and IR require verification. No physical or electrical qualification.']
    pairs=0
    for s,t in combinations(parts,2):
        pairs+=1
        if contact(s[5],t[5]):
            v=volume(BRepAlgoAPI_Common(s[1],t[1]).Shape())
            assert abs(v)<1e-5,(s[0],t[0],v)

    for label,shape,color,dz,in_board,b in parts:
        assert min(b[0],b[1]) >= -A-1e-5 and max(b[3],b[4]) <= A+1e-5 and b[2]>=-1e-5,(label,b)
        if label[:2]=='25':assert b[5]<=D+3+1e-5
        elif label[:2] not in ('10','11','26','27'):assert b[5]<=D+1e-5,(label,b)
        if in_board and label[:2] not in ('35','36'):assert b[0]>=-B-1e-5 and b[1]>=-B-1e-5 and b[3]<=B+1e-5 and b[4]<=B+1e-5 and b[5]<=D-2+1e-5,(label,b)
    lines.append('Body bounds and internal board bounding boxes passed. Straight cable cutaway excluded from body length.')
    lines.append(f'{len(parts)} model solids. {pairs} nominal pairs checked. No common volume above 0.00001 mm3.')
    dest=ROOT/'cad'
    dest.mkdir(exist_ok=True)
    for name,seq in [('assembly',[p[1] for p in parts]),('boards',[p[1] for p in parts if p[4]]),('case',[outer]),('lid',[cap])]:
        step(pack(seq),dest/f'R20-{D}-{name}',len(seq))
        lines.append(f'{D} mm {name} STEP read-back and volume checks passed')
    (ROOT/f'fit-{D}.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(lines[0],lines[6])
    return [dict(name=n,tri=np.concatenate(list(mesh(s))).round(4).flatten().tolist(),color='#'+c,shift=[0,0,z],opacity=.17 if n[:2]=='03' else 1) for n,s,c,z,*_ in parts]

if __name__=='__main__':
    for d in (58,60):cube(d)
