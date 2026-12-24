from place import *
import radio,sys,supervisor,core_support,host_power

def place_supply(p,cube,H,which):
    # C300 denotes the two lead lands. The can sits off the copper plane.
    side,x,y=('B',38.5,30.5) if cube else (('F',14,33) if which=='stacked' else ('B',11,71.3))
    if which=='stacked':
        p.near('C300',side,x,y)
    else:
        p.occupied=[o for o in p.occupied if o[-1]!='Reservoir']
        p.put('C300',side,x,y,0 if cube else 90,size=((15,11) if cube else (11,15)))
    sites={'U6':('B',43,16),'U7':('F',42,19),'U8':('F',32,30),'U9':('F',32,11),'U16':('B',14,25)} if cube else {
        'U6':('B',21,H-11),'U7':('F',22,H-17),'U8':('B',8,54),'U9':('F',8,46),'U16':('F',21,40)}
    for ref,loc in sites.items():p.near(ref,*loc)
    for ref,c in [('U9','C320'),('U8','C310')]:
        side,x,y=next((l,x,y) for r,i,n,l,x,y,*_ in p.b.pads if r==ref and i=='12')
        p.near(c,'B' if side else 'F',x,y,False)
    for anchor in sites:
        for ref in sorted(host_power.GROUPS[anchor],key=lambda r:-math.prod(p.size(r)) if r in p.todo else 0):
            if ref in p.todo:p.adjacent(ref,anchor)


def host(which,mods):
    cube=which=='cube'
    W,H=(50,38) if cube else (28,73.3 if which=='stacked' else 90.3)
    b=Board('host-'+which,W,H)
    p=Place(b,mods)
    # Local x right, y down. In cylinders +y points away from lens.
    if cube:
        b.link(False,True,28,21.3,'F')
        p.reserve('F',28,21.3,12,1.8,'J20')
        p.put('U12','F',10.95,25.2,size=(19.9,23.6))
        p.put('U4','F',25,26.4,size=(6.45,5))
        p.put('U13','F',2.1,10.75,270)
        p.put('J1','F',5.7,10.8,270)
        p.put('J4','F',23.25,15.5)
        p.put('U24','B',42.6,6.2,size=(13.2,12))
        if 'U1' in p.todo:p.put('U1','B',8.525,12.925,270,size=(13,13))
        if 'U23' in p.todo:p.put('U23','B',21.75,12.9,270,size=(13,11.5),roundpad=True)
        p.reserve('F',21.75,11.35,7.9,3.7,'Flash via field')
        px,py=38,20.3
        p.reserve('B',38.5,30.5,15,11,'Reservoir')
    else:
        b.link(True,True,14,1,'B')
        p.reserve('B',14,1,26,1.6,'J20')
        p.put('U12','B',14,37.1,size=(19.9,23.6))
        p.put('U4','F',14,35.8,size=(6.45,5))
        p.put('U13','B',26,36)
        p.put('J1','B',19.25,22.4,90)
        p.put('J4','B',2,27.4,0)
        p.put('U24','F',14,H-6.2,180,size=(13.2,12))
        if 'U1' in p.todo:p.put('U1','F',14.025,10.825,size=(13,13))
        if 'U23' in p.todo:p.put('U23','F',14,24.8,size=(11.5,13),roundpad=True)
        p.reserve('B',13.75,21.1,6.9,7.8,'Flash via field')
        px,py=22.75,H-4
        if which=='stacked':
            for x in [1,27]:p.reserve('F',x,25.6,1.7,14,'Bridge')
        else:p.reserve('B',11,71.3,11,15,'Reservoir')
    for i,s in enumerate(['VIN_12V','GND']):
        x=px-1.75+i*3.5
        b.single('W'+str(i+6),x,py,s,2.6,'B','Power lead')
        p.reserve('B',x,py,2.65,2.65,'W'+str(i+6))
    if 'U6' in p.todo:place_supply(p,cube,H,which)
    # Bypass positions referenced to the module lands.
    for j in range(2):
        for i in [0,1,2,3]:
            x,y=((24.,34.) if not j else (12.,10.)) if cube else ((1.7,47) if not j else (6,23))
            p.near('C'+str(209+4*j+i),'F' if cube else 'B',x,y)
    for ref in ['C205','R205']:p.adjacent(ref,'U13')
    for ref in ['C204','R204','R201','R202','R203','C201','C202','C203']:p.adjacent(ref,'U4')
    for ref in ['C206','C207','C208','R206','R207']:p.adjacent(ref,'U24',6.9,0)
    for i in range(208,213):p.adjacent('R'+str(i),'U24',-6,0)
    for num,(net,anchor) in enumerate([('WIFI_BOOT','U24'),('WIFI_TX','U24'),('WIFI_RX','U24'),
        ('USB_SEL','U13'),('PROG_DP','U13'),('PROG_DM','U13'),('MODEM_KEY_N','U12'),('MODEM_RESET_N','U12'),
        ('MODEM_STATUS','U12')],1):
        side,x,y=p.centres[anchor]
        p.test('TP'+str(200+num),net,side,x,y)
    supervisor.populate(p,'F' if cube else 'B',44 if cube else 20,18 if cube else H-14)
    for i,n in enumerate(('CAM_CORE_EN','CAM_AV_EN','CAM_IO_EN','IR_FAULT_N')):
        p.test('TP'+str(250+i),n,'F' if cube else 'B',28 if cube else 14,21 if cube else 3)
    targets={(r,i):('F' if not z else 'B',x,y) for r,i,n,z,x,y,*_ in b.pads if r in ('U1','U23')}
    if cube:p.near('R409','F',15.85,11.6,False)
    for ref in sorted((name for name in core_support.GROUPS if name in p.todo),key=lambda a:(a.startswith('TP'),not a.startswith('Y'),-math.prod(p.size(a)))):
        anchor=core_support.GROUPS[ref]
        side,x,y=targets[anchor,core_support.TARGETS[ref]]
        if ref.startswith('TP'):
            net=p.todo[ref][3]['1']
            p.test(ref,net,side,x,y,p.size(ref)[0])
        else:p.near(ref,side,x,y)
    p.check()
    b.route()
    b.export()

if __name__=='__main__':
    host(sys.argv[1],[radio,core_support,supervisor,host_power])
