"""R20 disc study. U2 land data outstanding. Test access requires optics off."""
from place import *
import sys,disc_parts

def camera(which):
    cube=which=='cube'
    b=Board('camera-'+which,34.2,34.2,True)
    p=Place(b,[disc_parts])
    with open('../rev-f/ring-pins.csv') as f:
        for row in csv.DictReader(f):
            ref=row['item']
            if not ref.startswith('W'):continue
            x,y=17.1+float(row['front_x_mm']),17.1-float(row['front_y_mm'])
            b.single(ref,x,y,row['net'],1.15,'F','Ring wire')
            p.reserve('F',x,y,1.2,1.2,ref)
    x,y=(20.10,18.40) if cube else (17.10,18.05)
    b.link(not cube,False,x,y,'B')
    p.reserve('B',x,y,13 if cube else 26,3.2 if cube else 1.3,'J20')
    p.reserve('F',17.1,17.1,16,16,'Lens seat')
    b.keep.append((0,17.1,17.1,7,6))
    b.box(17.1,17.1,7,6)
    b.label('U2 HOLD',17.1,17.1,.65)
    # Fixture targets around the withheld CSP. These are NOT a sensor footprint.
    for j,row in enumerate([
        ['GND','CAM_D0_P','CAM_D0_N','GND','CAM_CLK_P','CAM_CLK_N','GND','CAM_D1_P','CAM_D1_N','GND'],
        ['CAM_XCLK','GND','CAM_RESET_N','CAM_SCL','CAM_SDA','CAM_STROBE','CAM_1V2','CAM_1V8','CAM_2V8','GND']]):
        for i,net in enumerate(row):
            b.single('TP'+str(301+j*10+i),(20.10+(i-6.5)*.825) if cube and not j else 17.1+(i-4.5)*.9,21.3 if not j else 12.9,net,.50,'F','Fixture only')
    for ref,x,y in [('U21',22,9.9),('U19',13,7),('U20',16.5,10),('Q19',9.1,10.3),
                    ('U22',26.5,13),('U11',8,22),('U10',13,21),('U14',20,23),('U15',16,24),('U5',24,23)]:
        p.near(ref,'B',x,y,False)
    for ref in sorted(p.todo,key=lambda r:-math.prod(p.size(r))):
        signals={s for s in p.todo[ref][-1].values() if s and s not in ('SYS_5V','SYS_3V3','IR_ARM_5V','GND')}
        anchor=next((name for name,i,n,*_ in b.pads if name in p.centres and n in signals and name.startswith(('U','Q'))),'U21')
        p.adjacent(ref,anchor)
    p.check()
    b.route()
    b.export()

if __name__=='__main__':camera(sys.argv[1])
