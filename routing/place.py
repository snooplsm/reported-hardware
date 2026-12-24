"""Clearance-aware placement of small parts around constrained package centres."""
import math
from layout import *
class Place:
    def __init__(self,b,mods):
        self.b=b
        self.todo={}
        for mod in mods:
            for ref,v,key,pins in mod.PARTS:
                assert ref not in self.todo,ref
                self.todo[ref]=v,key,mod.PADS[key],pins
        self.occupied=[]
        self.centres={}
    def reserve(self,side,x,y,w,h,ref):
        self.occupied.append((side,x-w/2,y-h/2,x+w/2,y+h/2,ref))
    def free(self,side,x,y,w,h,margin=.2):
        a=x-w/2;b=y-h/2;c=x+w/2;d=y+h/2
        if self.b.disc:
            if math.hypot(max(abs(a-17.1),abs(c-17.1)),max(abs(b-17.1),abs(d-17.1)))>15.6:return False
        elif min(a,b,self.b.w-c,self.b.h-d)<.44:return False
        return all(side!=z or c+margin<u or a-margin>r or d+margin<v or b-margin>t
                   for z,u,v,r,t,ref in self.occupied)
    def size(self,ref,rot=0):
        _,_,lands,_=self.todo[ref]
        w=max(2*abs(x)+a for _,x,y,a,h in lands);h=max(2*abs(y)+b for _,x,y,a,b in lands)
        return (h,w) if rot%180 else (w,h)
    def put(self,ref,side,x,y,rot=0,**kw):
        width,height=kw.pop('size',self.size(ref,rot))
        v,key,lands,pins=self.todo.pop(ref)
        self.b.add(ref,v,key,lands,pins,x,y,side,rot,**kw)
        self.reserve(side,x,y,width,height,ref)
        self.centres[ref]=side,x,y
    def near(self,ref,side,x,y,alt=True):
        sizes=[self.size(ref,0),self.size(ref,90)]
        best=None
        for ring in range(120):
            if best and best[0]<ring*.35:break
            offsets=[(0,0)] if not ring else [(i,j) for n in range(-ring,ring) for i,j in [(n,-ring),(ring,n),(-n,ring),(-ring,-n)]]
            for u,v in offsets:
                for face in [side,('B' if side=='F' else 'F')] if alt else [side]:
                    score=math.hypot(.35*u,.35*v)+(0 if face==side else 6)
                    if best and score>=best[0]:continue
                    a,b=round(x+.35*u,2),round(y+.35*v,2)
                    for idx,(w,h) in enumerate(sizes):
                        if self.free(face,a,b,w,h):
                            best=(score,face,a,b,idx*90)
                            break
        if not best:raise ValueError(ref)
        self.put(ref,*best[1:])
    def adjacent(self,ref,anchor,dx=0,dy=0,alt=True):
        side,x,y=self.centres[anchor]
        self.near(ref,side,x+dx,y+dy,alt)
    def test(self,ref,net,side,x,y,d=.65):
        self.todo[ref]=('Probe','Probe'+str(d),[('1',0,0,d,d)],{'1':net})
        for n in range(120):
            for u in range(-n,n+1):
                for v in (-n,n) if abs(u)<n else range(-n,n+1):
                    a,b=round(x+u*.4,2),round(y+v*.4,2)
                    if self.free(side,a,b,d,d,.36):
                        self.b.single(ref,a,b,net,d,side);self.reserve(side,a,b,d,d,ref)
                        self.todo.pop(ref)
                        return
        raise ValueError(ref)
    def check(self):
        assert not self.todo,list(self.todo)
        for i,(s,x,y,a,b,r) in enumerate(self.occupied):
            for z,u,v,c,d,q in self.occupied[:i]:
                if z==s and min(a,c)>max(x,u)+.001 and min(b,d)>max(y,v)+.001:
                    print('Envelope overlap:',r,q,round(min(a,c)-max(x,u),3),round(min(b,d)-max(y,v),3))
