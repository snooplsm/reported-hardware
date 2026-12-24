"""U3 fixture control, isolation and programming. See radio-notes.md."""
from radio import PADS as passives
PADS={'RF8':[(str(n),x,(i-1.5)*.65,.85,.35) for i in range(4) for n,x in [(i+1,-1.45),(8-i,1.45)]],
      '0402':passives['0402']}
PARTS=[('U3','PIC16F15313-E/RF','RF8',{'1':'AON_3V3','2':'MAIN_EN','3':'PWR_GOOD','4':'PIC_MCLR',
            '5':'IR_ALLOW','6':'PIC_CLK','7':'PIC_DATA','8':'GND'})]
for ref,v,a,b in [('C390','100n','AON_3V3','GND'),('R390','10k','PIC_MCLR','AON_3V3'),
                    ('R391','47k','IR_ALLOW','GND'),('R392','47k','MAIN_EN','GND')]:
    PARTS.append((ref,v,'0402',{'1':a,'2':b}))
def populate(p,side,x,y):
    p.near('U3',side,x,y)
    for name,*_ in PARTS[1:]:p.adjacent(name,'U3')
    for j,n in enumerate(['PIC_CLK','PIC_DATA','PIC_MCLR','AON_3V3','GND','PWR_GOOD','MAIN_EN']):
        p.test('TP'+str(390+j),n,side,x,y)
