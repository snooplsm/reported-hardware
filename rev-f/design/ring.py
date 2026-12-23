"""R20F lamp board. Coordinates in mm, +Y up as viewed through the front window."""
from pathlib import Path
from math import cos,sin,tan,radians,pi,ceil,hypot
from itertools import combinations
import uuid, csv
from shapely import Point,Polygon,box,LineString
from shapely.affinity import scale,rotate
from shapely.ops import unary_union

from kiutils.board import Board
root=Path(__file__).resolve().parents[1]
names=['IR_5V']+[f'MID{i}' for i in range(1,5)]+[f'K{i}' for i in range(1,5)]
leads=[('K1',75),('K4',82.5),('IR_5V',90),('K3',97.5),('K2',105)]
def point(x,y,angle):
    t=radians(angle)
    return (x*cos(t)-y*sin(t),x*sin(t)+y*cos(t))
def at(r,a):return point(r,0,a)
def turn(s,a):return rotate(s,a,origin=(0,0))
def ring(r):return Point(0,0).buffer(r,quad_segs=512)
def pos(p,o=(0,0)):return f'{p[0]-o[0]:.6f} {o[1]-p[1]:.6f}'
def boardpos(p):return pos(p,(-100,100))
def pts(poly,off):
    return '(pts '+' '.join('(xy '+pos(x,off)+')' for x in list(poly.exterior.coords)[:-1])+')'
def nid(n):return names.index(n)+1
def uid(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,'R20F/'+str(n)))
def arc(r,a,b):
    # Explicit endpoints at every junction, rather than an approximate tap on the curve.
    n=max(1,ceil(abs(b-a)/3))
    return [at(r,a+i*(b-a)/n) for i in range(n+1)]
def sector():
    # Same land geometry as the Rev D screen. Allow < 0.003 mm for arc polygonization.
    s=(ring(16.594)-ring(8.706)) & Polygon([(0,0),(22,0),(22,22*tan(pi/8))]).buffer(-.125)
    s=s-box(11.60,0,14.30,.66)-box(12.69,0,13.21,2.05)
    return [(s & b).simplify(.002) for b in (box(0,0,12.825,20),box(13.075,0,20,20))]
class Lamp:
    def __init__(self):
        self.cu=[];self.paths=[];self.holes=[];self.aps=[];self.circuits=[];self.land=[];self.marks=[]
        self.lines=[Board.create_new().to_sexpr().split('(net 0')[0].replace('(thickness 1.6)','(thickness 0.8)'),'(net 0 "")']
        self.lines.extend(f'(net {nid(n)} "{n}")' for n in names)
        for r in (17.1,8.2):
            self.lines.append(f'(gr_circle (center 100 100)(end {100+r} 100)(layer "Edge.Cuts")(width 0.05)(fill none))')
    def shape(self,layer,net,g,label):
        assert g.is_valid and g.geom_type=='Polygon',label
        self.cu.append((layer,net,g,label))
    def route(self,l,n,points,w=.28):
        for a,b in zip(points,points[1:]):
            if Point(a).distance(Point(b))<1e-5:continue
            self.lines.append(f'(segment (start {boardpos(a)})(end {boardpos(b)})(width {w})(layer "{l}.Cu")(net {nid(n)}))')
        self.paths.append((l,n,points,w))
        self.shape(l,n,LineString(points).buffer(w/2),'Trace'+str(len(self.paths)))
    def via(self,n,x):
        self.holes.append(x)
        self.lines.append(f'(via (at {boardpos(x)})(size 0.60)(drill 0.30)(layers "F.Cu" "B.Cu")(net {nid(n)}))')
        for l in ('F','B'):self.shape(l,n,Point(x).buffer(.3),'V'+str(len(self.holes)))
    def led(self,k):
        j=k//2+1
        anode,cathode=('IR_5V',f'MID{j}') if k%2==0 else (f'MID{j}',f'K{j}')
        a=k*45-11.25
        center=at(12.95,a)
        ref=f'D{k+1}'
        rows=[]
        h=self.lines.append
        h(f'(footprint "R20F:SFH4258B_{k+1}"(layer "F.Cu")(tstamp {uid(ref)})(at {boardpos(center)})(attr smd)')
        h(f'(fp_text reference "{ref}"(at 0 0)(layer "F.Fab")(effects(font(size 0.65 0.65)(thickness 0.1))))')
        h('(fp_text value "SFH 4258B"(at 0 0)(layer "F.Fab") hide (effects(font(size 0.50 0.50)(thickness 0.1))))')
        # Top view, package rotated +90 degrees at the 3 o'clock position. Pin 1 is cathode.
        region=sector()
        for num,s,ix in [(1,1,0),(2,1,1),(3,-1,1),(4,-1,0)]:
            n=cathode if num==1 else anode
            loc=point(12.20+1.50*ix,s*1.30,a)
            copper=turn(scale(region[ix],1,s,origin=(0,0)),a)
            self.land.append(copper)
            self.shape('F',n,copper,f'{ref}.{num}')
            h(f'(pad "{num}" smd custom (at {pos(loc,center)})(size 0.24 0.24)(layers "F.Cu")(net {nid(n)} "{n}")(options (clearance outline)(anchor rect))(primitives(gr_poly {pts(copper,loc)} (width 0)(fill yes))))')
            # Independent solder mask and paste windows keep the rest of each heat spreader covered.
            for l,w,ht in [('F.Mask',.8,1.1),('F.Paste',.7,1.0)]:
                r=12.2+ix*1.50
                g=turn(box(r-w/2,s*1.30-ht/2,r+w/2,s*1.30+ht/2),a)
                assert copper.contains(g) and copper.boundary.distance(g)>.085
                self.aps.append((l,g))
                h(f'(fp_poly {pts(g,center)}(layer "{l}")(width 0)(fill solid))')
            rows.append((ref,num,n,*[round(v,5) for v in loc],round(copper.area,4)))
        mark=Point(point(11.05,1.50,a)).buffer(.24)
        self.marks.append(mark)
        h(f'(fp_poly {pts(mark,center)}(layer "F.SilkS")(width 0)(fill solid))')
        h(')')
        self.circuits+=rows
        self.route('F',anode,[point(14.5,y,a) for y in (-1.25,1.25)])
        self.route('F',anode,[point(x,-2.75,a) for x in (12.0,13.80)])
        if k%2==0:
            self.route('F',cathode,arc(11.30,a+17.5,a+27.5))
            self.via(anode,at(14.35,a+15))
        else:
            self.via(cathode,at(10.75,a+11.25))
    def back(self):
        h=self.lines.append
        for ix,(n,a) in enumerate(leads,1):
            loc=at(12.55,a)
            # Circular solder points for a short, strain-relieved internal five-wire link.
            label='W'+str(ix)
            h(f'(footprint "R20F:Lead_{ix}"(layer "B.Cu")(tstamp {uid(label)})(at {boardpos(loc)})(attr smd exclude_from_bom exclude_from_pos_files)')
            h(f'(fp_text reference "{label}"(at 0 0)(layer "B.Fab")(effects(font(size 0.55 0.55)(thickness 0.10))(justify mirror)))')
            h(f'(fp_text value "{n}"(at 0 0)(layer "B.Fab") hide (effects(font(size 0.55 0.55)(thickness 0.10))(justify mirror)))')
            h(f'(pad "1" smd circle (at 0 0)(size 1.15 1.15)(layers "B.Cu" "B.Mask")(net {nid(n)} "{n}")))')
            self.shape('B',n,Point(loc).buffer(.575),label)
            self.circuits.append((label,1,n,*[round(v,5) for v in loc],''))
        # End the supply bus at the final tap. Avoid a return around the whole circumference.
        cuts=[3.75,90,93.75,183.75,273.75]
        for a,b in zip(cuts,cuts[1:]):self.route('B','IR_5V',arc(14.35,a,b),.42)
        self.route('B','IR_5V',[at(12.55,90),at(14.35,90)],.42)
        for n,r,start,end in [('K1',11.07,45,75),('K2',11.07,135,105),('K3',9.55,225,97.5),('K4',9.55,-45,82.5)]:
            self.route('B',n,[at(10.75,start)]+arc(r,start,end)+[at(12.55,end)])
    def check(self):
        roots=list(range(len(self.cu)))
        def join(i,j):
            src,dst=roots[i],roots[j]
            for k in range(len(roots)):
                if roots[k]==src:roots[k]=dst
        safe=[];b=ring(17.1)-ring(8.2)
        for i,j in combinations(range(len(self.cu)),2):
            l,n,g,p=self.cu[i];ll,nn,gg,pp=self.cu[j]
            if l!=ll:
                if p==pp and p.startswith('V'):join(i,j)
                continue
            dist=g.distance(gg)
            if n!=nn:safe.append((dist,p,pp))
            elif dist<1e-6:join(i,j)
        for l,n,g,p in self.cu:assert b.contains(g),p
        edge=min(b.boundary.distance(row[2]) for row in self.cu)
        assert min(safe)[0]>.22,min(safe)
        assert edge>=.50,edge
        cc=[[i for i,r in enumerate(roots) if r==v] for v in set(roots)]
        assert len(cc)==len(names),[[self.cu[i][3] for i in c] for c in cc]
        assert all(len(set(self.cu[i][1] for i in c))==1 for c in cc)
        assert len(self.land)==32 and min(q.area for q in self.land)>16
        assert len(self.holes)==8 and len(self.aps)==64
        assert min(Point(p).distance(g) for l,g in self.aps for p in self.holes)>.5
        assert min(m.distance(g) for m in self.marks for l,g in self.aps)>.25
        for k in range(4):
            n=[q[2] for q in self.circuits if q[0] in (f'D{2*k+1}',f'D{2*k+2}')]
            assert n==[f'MID{k+1}']+['IR_5V']*3+[f'K{k+1}']+[f'MID{k+1}']*3
        return [f'{len(cc)} connected nets. Four two-LED series strings with a common high side and independent cathode returns.',
                f'{len(self.land)} copper regions. Smallest area {min(q.area for q in self.land):.3f} mm2.',
                f'Minimum nominal edge gap {edge:.3f} mm. Minimum unrelated copper gap {min(safe)[0]:.3f} mm.',
                f'{len(self.holes)} plated vias, 0.30 mm drill and 0.60 mm pad. 32 mask and 32 stencil openings on front.']
    def build(self):
        for i in range(8):self.led(i)
        self.back()
        result=self.check()
        self.lines.append('(gr_text "R20 E   LED STUDY   /   HOLD FOR DFM" (at 100 79)(layer "Dwgs.User")(effects(font(size 1 1)(thickness 0.16))))')
        self.lines.append(')')
        path=root/'R20-F-ring.kicad_pcb'
        path.write_text('\n'.join(self.lines),encoding='utf8')
        parsed=Board().from_file(str(path))
        assert len(parsed.footprints)==13 and len(parsed.nets)==10
        assert sum(len(s.pads) for s in parsed.footprints)==37
        assert sum(len(s.graphicItems) for s in parsed.footprints)>=72
        with (root/'ring-pins.csv').open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['item','pin','net','front_x_mm','front_y_mm','land_mm2'])
            w.writerows(self.circuits)
        result+=[f'Kiutils re-read {len(parsed.footprints)} footprints, 37 terminals, {len(parsed.traceItems)} tracks and vias combined.',
                 'Connectivity and spacing checks used the generator geometry. Native KiCad DRC, mask/stencil, manufacturer review, temperature and light tests remain open.']
        (root/'ring-checks.txt').write_text('\n'.join(result)+'\n')
        print(*result,sep='\n')
if __name__=='__main__':Lamp().build()
