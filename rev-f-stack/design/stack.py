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
def mini():
    parts=[]
    def put(label,s,col,dz=0,pcb=False):
        verify(s,1)
        parts.append((label,s,col,dz,pcb,bounds(s)))
    # Front window shoulder. Both boards insert from the rear.
    shell=diff(tube(18.75,0,50.5),tube(17.85,-1,2.5),tube(16.6,-1,6.55),tube(17.5,6.55,54))
    put('01 Aluminum nose',shell,'203844',-98)
    # Bonded nonmetallic radio chamber with two flat antenna ledges inside.
    rear=ann(18.75,16.75,50.75,112.75)
    def inside(r,y0,z0,y1,z1,w):
        return BRepAlgoAPI_Common(tube(r,z0,z1),block(-w,y0,z0,w,y1,z1)).Shape()
    rear=union(rear,inside(17.0,-17,52,-15,111,7.2),inside(17.0,15,71,17,86,6.9))
    put('02 RF sleeve',rear,'2b4755',100)
    px,py=8,-9
    lid=diff(union(tube(18.75,113,116),tube(5.35,115,119,px,py)),tube(3.6,112,120,px,py))
    put('25 Rear cap',lid,'264553',125)
    put('05 Camera ledge',ann(17.40,15.85,29.9,33.3),'63838a',5)
    put('05 Retainer bond',ann(17.5,17.40,29.9,33.3),'2a8077',5)
    put('03 Window',tube(17.7,.25,2.25),'83c9d7',-113)
    put('04 Optical separator',ann(7.95,7.3,2.25,14),'171e2a',-47)
    put('05 Insulating shoulder',ann(17.05,16.45,6.55,6.8),'79bcac',-33)
    put('05 Bond lines',ann(18.65,17.6,50.5,50.75),'288577',70)
    put('05 Cap bond',ann(18.65,16.85,112.75,113),'288577',118)
    put('05 Window bond',ann(17.65,16.7,2.25,2.5),'288577',-103)
    put('06 M12 seat',ann(8.0,6.18,14,28.5),'233040',-16)
    put('07 Lens',union(tube(7,4.1,12),tube(6,11.5,20.48)),'15212e',-26)
    put('07 Front element',tube(5.6,3.82,4.1),'397693',-26)
    put('07 Pupil',tube(3.4,3.78,3.82),'132433',-26)
    board=tube(17.1,28.5,29.7)
    ring=ann(17.1,8.2,6.8,7.6)
    put('08 Camera PCB',board,'0c7163',0,True)
    put('09 SoC interface',block(-5.5,1.1,35,5.5,1.8,46),'efb667',6)
    put('09 SoC heat saddle',inside(17.35,1.8,34.5,17.35,46.5,6),'839ca2',6)
    heat=diff(inside(17.5,1.8,34.5,17.5,46.5,6),tube(17.35,34,47))
    put('09 Saddle bond',heat,'21897a',6)
    put('10 Potting',ann(3.6,2.75,113,119,px,py),'167168',138)
    put('10 Rear flex boot',union(ann(5.1,2.75,119,122,px,py),ann(4.15,2.75,121,126,px,py)),'182c3a',138)
    put('10 Flex ridges',ann(4.6,4.15,123,123.7,px,py),'253d49',138)
    put('10 Flex ridges',ann(4.6,4.15,124.5,125.2,px,py),'253d49',138)
    # Two-core power only. Cut back layers to illustrate construction.
    put('11 Power jacket',tube(2.75,110,138,px,py),'253540',138)
    for x,label,col in [(px-1.12,'26 Fused 12 V','d9463f'),(px+1.12,'27 Return','16232c')]:
        put(label,tube(.99,138,149,x,py),col,138)
        put(label,tube(.51,149,153,x,py),'d89353',138)
    put('12 Sensor envelope',block(-3,-2.5,27,3,2.5,28.5),'162637',-7,True)
    put('12 Sensor area',block(-1.948,-1.2265,26.98,1.948,1.2265,27),'4a9fb5',-7,True)
    put('13 Camera supply',block(-5.5,1.5,29.7,-.5,6.5,30.9),'1c2c37',9,True)
    # Perpendicular carrier enters a clear solder strip on the rear of the camera disc.
    main=block(-14,-1.55,29.7,14,-.35,103)
    put('28 Main board',main,'056353',12,True)
    put('29 RV1106G3',block(-6.5,-.35,34,6.5,1.1,47),'21303f',12,True)
    put('30 Soldered eMMC',block(-5.75,-.35,48,5.75,1.15,61),'293745',12,True)
    put('31 LTE and GPS',block(-9.95,-4.15,55,9.95,-1.55,78.6),'adbfc6',12,True)
    put('32 Soldered SIM',block(-3,-.35,63,3,1.0,68),'e9b955',12,True)
    put('33 Wi-Fi 6 and BLE',block(-6.6,-.35,91,6.6,2.05,103),'b3cbd1',12,True)
    put('34 Wi-Fi antenna',block(-6.6,-.35,103,6.6,.7,107.6),'efac56',12,True)
    put('35 LTE flex antenna',block(-7,-15,53,7,-14.75,110),'ef9d4c',18,True)
    put('36 GPS flex antenna',block(-6.5,14.7,72,6.5,15,85),'60b9ee',18,True)
    for x in (-11.8,11.8):
        put('37 Internal RF jacks',tube(1.35,-3.05,-1.55,x,71,AY),'dba451',12,True)
    # Overlap the capacitor with the memory in side view. The supports land on the
    # edges of the carrier. No mechanical load should be carried by the eMMC.
    put('38 Raised capacitor',tube(5,48.25,62.25,0,8.75),'e76638',12,True)
    for z in (49.75,58.75):
        a=block(-13.55,2.75,z,13.55,5.9,z+2)
        for x in (-13.55,12.35):
            a=union(a,block(x,-.35,z,x+1.2,3.25,z+2))
        cradle=diff(a,tube(5.10,z-1,z+3,0,8.75))
        put('43 Insulating bridges',cradle,'edad63',12,True)
        pad=BRepAlgoAPI_Common(ann(5.10,5,z,z+2,0,8.75),block(-6,2.9,z-1,6,5.9,z+3)).Shape()
        put('44 Bond to cradle',pad,'40887c',12,True)
    # Preliminary lead volumes with rounded joints. Final bend geometry and
    # pin spacing require an actual automotive capacitor drawing.
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
    def link(a,b,r):
        v=[u-t for t,u in zip(a,b)]
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*a),gp_Dir(*v)),r,math.dist(a,b)).Shape()
    def wire(pts,r):
        segs=[link(a,b,r) for a,b in zip(pts,pts[1:])]
        for q in pts[1:-1]:segs.append(BRepPrimAPI_MakeSphere(gp_Pnt(*q),r).Shape())
        return union(*segs)
    for s in (-1,1):
        x=4.65*s
        put('45 Capacitor lands',tube(.88,-.35,-.25,x,66,AY),'dfa453',12,True)
        v=wire([(s*2.5,8.75,62.25),(s*2.5,8.75,63.15),(x,8.75,65.3),(x,8.75,66),(x,-.25,66)],.31)
        put('46 Formed leads',v,'bc8053',12,True)
    powers=[(-11,11,35,52,3.7),(-12,12,79.25,89.25,3.1),(-10,10,89.75,95.75,2.8)]
    logic=[(-12,-7,36,62,2.2),(7,12,36,62,2.2),(-12.4,12.4,68.7,79.25,1.7),
           (-12.4,12.4,79.75,90.5,3.2),(-12.35,-6.25,62.6,68.25,3.2),(6.25,12.35,62.6,68.25,3.2),
           (-12.25,-7.25,91.25,95.8,3.2),(7.25,12.25,91.25,95.8,3.2)]
    for x0,x1,z0,z1,h in powers:
        put('39 Power and protection',block(x0,-1.55-h,z0,x1,-1.55,z1),'43878b',12,True)
    for x0,x1,z0,z1,h in logic:
        put('40 Logic and support',block(x0,-.35,z0,x1,h-.35,z1),'2a7180',12,True)
    # Check retained allowance at EACH original height. Area alone does not prove routability.
    summary=[]
    for title,items,goals in [('power',powers,{3.7:374,3.1:240,2.8:120}),('logic',logic,{2.2:260,1.7:260,3.2:380})]:
        for height,goal in goals.items():
            area=sum((b-a)*(d-c) for a,b,c,d,h in items if h==height)
            assert area>=goal-.0001
            summary.append(f'{title} {height:g} mm height / {area:.2f} mm2 vs {goal} mm2 previous')
    for x in [7,10.5]:
        put('41 Power terminals',tube(1.3,-1.62,-1.55,x,100,AY),'d5a34d',12,True)
    # Two equal, opposite arcs in the plane through each power core and its
    # destination land. A fraction of the last arc is stripped for termination.
    from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
    from OCP.GC import GC_MakeArcOfCircle
    from OCP.gp import gp_Circ
    from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,
                                    BRepBuilderAPI_MakeFace)
    for x0,x1,col in [(px-1.12,7,'d9463f'),(px+1.12,10.5,'192935')]:
        H=math.hypot(x1-x0,6.87)
        L=10
        radius=(L*L+H*H)/(4*H)
        angle=2*math.atan(H/L)
        def trace(t):
            a=min(t,2-t)*angle
            h,d=radius*(1-math.cos(a)),radius*math.sin(a)
            if t>1:h,d=H-h,L-d
            return (x0+(x1-x0)*h/H, -9+6.87*h/H,110-d)
        def sweep(t0,t1,r):
            end=trace(t0)
            a=min(t0,2-t0)*angle
            normal=gp_Dir((x1-x0)*math.sin(a)/H,6.87*math.sin(a)/H,-math.cos(a))
            circ=gp_Circ(gp_Ax2(gp_Pnt(*end),normal),r)
            section=BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circ).Edge()).Wire()).Face()
            spine=BRepBuilderAPI_MakeWire()
            ts=[t0,1,t1] if t0<1<t1 else [t0,t1]
            for ta,tb in zip(ts,ts[1:]):
                arc=GC_MakeArcOfCircle(*[gp_Pnt(*trace(t)) for t in (ta,(ta+tb)/2,tb)]).Value()
                spine.Add(BRepBuilderAPI_MakeEdge(arc).Edge())
            return BRepOffsetAPI_MakePipe(spine.Wire(),section).Shape()
        put('47 Internal power pair',sweep(0,1.56,.99),col,12,True)
        put('48 Stripped ends',sweep(1.56,2,.51),'c68656',12,True)
        summary.append(f'Power to x={x1:g} mm centreline bend R{radius:.3f} mm. Vendor minimum and solder fillet pending.')
    # Nonconductive support ledges are fixed to the inside of the plastic sleeve.
    for side in [-1,1]:
        x0,x1=sorted((side*13,side*17.2))
        for z0,z1 in [(62,67),(89,94)]:
            rail=BRepAlgoAPI_Common(block(x0,-2.45,z0,x1,1,z1),tube(17,z0-1,z1+1)).Shape()
            rail=diff(rail,block(-14.25,-1.70,z0-1,14.25,-.20,z1+1))
            # Sized to the inner radius, printed as separate nominal supports.
            rail=BRepAlgoAPI_Common(rail,tube(16.75,z0-1,z1+1)).Shape()
            put('42 Board guides',rail,'567485',100)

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
    import csv
    with (ROOT/'disc-zones.csv').open('w',newline='') as f:
        wri=csv.writer(f)
        wri.writerow('block x_mm y_mm w_mm h_mm height_mm'.split())
        wri.writerows(driver+zones)
    lines=[f'Local IR driver and timing reservations {sum(w*h for n,x,y,w,h,z in driver):.2f} mm2. No final land spacing or track proof on camera disc.']
    for name,exc,expected in [('Sealed body including collar',('10','11','26','27'),119),('With boot',('11','26','27'),126),('Cutaway cable example',(),153)]:
        bb=[p[-1] for p in parts if p[0][:2] not in exc]
        dims=[round(max(b[k+3] for b in bb)-min(b[k] for b in bb),4) for k in range(3)]
        assert dims==[37.5,37.5,expected],dims
        lines.append(name+' / '+' x '.join(f'{v:g}' for v in dims)+' mm / '+' x '.join(f'{v/25.4:.3f}' for v in dims)+' in')
    lines+=summary+[
        'Cap can to eMMC 2.60 mm. Bridge underside to eMMC 1.60 mm. Cradle bond 0.10 mm nominal.',
        'Cap can to thermal saddle axial gap 1.75 mm. Antenna ledge aft to sleeve end 1.75 mm.',
        'Guide slot 1.50 mm for 1.20 mm nominal board. Actual fit allowance pending.',
        'Carrier ends at 103 mm. Wi-Fi radiator Z103 to 107.6 mm, 5.40 mm to lid inside.',
        'Stack study only. The power solder joints, coax paths, clamp, radio tuning, thermal performance and PCB routing need review.']
    pairs=0
    for s,t in combinations(parts,2):
        pairs+=1
        if contact(s[5],t[5]):
            v=volume(BRepAlgoAPI_Common(s[1],t[1]).Shape())
            assert abs(v)<1e-5,(s[0],t[0],v)
    g=min(a.distance(b) for a,b in combinations(courtyards,2))
    assert g>0
    lines.extend([f'IR ring / 8 square 4.5 mm allowances. Minimum gap between allowances {g:.3f} mm. Minimum radial edge margin {min(available.boundary.distance(q) for q in courtyards):.3f} mm.',
        f'{len(parts)} nominal solids. {pairs} pairs tested by bounding boxes then Boolean intersection. No common volume above 0.00001 mm3.',
        f'Machined aluminum at 2.70 g/cm3 / shell {volume(shell)*.0027:.1f} g and PC rear tube with lid at 1.2 g/cm3 {(volume(rear)+volume(lid))*.0012:.1f} g. Electronics, heat saddle and other parts excluded.',
        'CAD envelopes only. Internal wire terminations and bends, support details, tolerances, tapped thread form, attachment, adhesive paths, creepage and optical performance unverified. No vehicle or lab test.'])
    dest=ROOT/'cad'
    dest.mkdir(exist_ok=True)
    for name,seq in [('R20-F-stack-study',[p[1] for p in parts]),('board-stack',[p[1] for p in parts if p[4]]),('ring-blank',[ring]),('disc-blank',[board]),('main-blank',[main]),('rear-cap',[lid]),('rf-tube',[rear]),('nose',[shell])]:
        step(pack(seq),dest/name,len(seq))
        lines.append(f'{name}.step / {len(seq)} solid(s) passed STEP read-back and volume checks.')
    (ROOT/'fit-checks.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(*lines,sep='\n')
    return [dict(name=n,tri=np.concatenate(list(mesh(s))).round(4).flatten().tolist(),color='#'+c,shift=[0,0,z],opacity=.17 if n[:2]=='03' else 1) for n,s,c,z,*_ in parts]
if __name__=='__main__':mini()
