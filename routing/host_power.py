"""Rev F power routing study. TI top views, not a fabrication release.
D300/Q300/U300/U301 and reservoir terminals are unverified study envelopes.
"""
PARTS, PADS, GROUPS = [], {}, {}
def part(group, ref, val, pkg, pins):
    assert set(pins) == {p[0] for p in PADS[pkg]}
    PARTS.append((ref,val,pkg,pins))
    GROUPS.setdefault(group,[]).append(ref)
def proxy(group, ref, val, width, height, ports):
    pkg='PROXY_'+ref
    pads=PADS[pkg]=[]
    rows=(len(ports)+1)//2
    for i,pin in enumerate(ports):
        side,j=divmod(i,rows)
        pads.append((pin, (-1 if not side else 1)*(width-.70)/2,
                     round((j-(rows-1)/2)*height/rows,4),.70,min(.45,height/rows-.17)))
    part(group,ref,val+' PROXY',pkg,ports)
def pair(group,ref,val,package,a,b='GND'):
    part(group,ref,val,package,{'1':a,'2':b})
for pkg,pitch,w,h in [('P0402',1,.54,.58),('P0603',1.6,.8,.95),('P0805',2.0,1,1.35),
                      ('P1206',2.9,1.15,1.85),('L4',3,1.25,3.95),('L3',2.45,.95,3),
                      ('TVS',4.4,1.65,3.6),('BULK_LANDS',5,2.0,2.0)]:
    PADS[pkg]=[('1',-pitch/2,0,w,h),('2',pitch/2,0,w,h)]
pair('U6','D300','Bidirectional TVS TBD','TVS','VIN_12V')
proxy('U6','U300','OVP inrush filter block',4.5,3.5,dict(IN='VIN_12V',GND='GND',OUT='VIN_PROT'))
proxy('U6','Q300','Reverse N-FET',4,3,dict(S='VIN_PROT',G='IDEAL_GATE',D='VBAT_HOLD'))

def ti(ref,val,key,n,pitch,span,w,h,pins,thermal=None):
    lands=[]
    for i in range(n//2):
        y=round((i-(n//2-1)/2)*pitch,4)
        for number,x in [(i+1,-span/2),(n-i,span/2)]:
            lands.append((str(number),x,y,w,h))
    if thermal:
        lands.append((str(n+1),0,0,*thermal))
    PADS[key]=lands
    part(ref,ref,val,key,{str(i+1):net for i,net in enumerate(pins)})

# LM74700-Q1 Table 5-1 DBV, recommended EN at ANODE.
g='GND'
hold='VBAT_HOLD'
ti('U6','LM74700QDBVTQ1','DBV0006A',6,.95,2.6,1.1,.60,
   ['CAP_U6',g,'VIN_PROT',hold,'IDEAL_GATE','VIN_PROT'])
pair('U6','C301','220n 25V','P0603','CAP_U6','VIN_PROT')
pair('U6','C302','100n 50V','P0603','VIN_PROT')
pair('U6','C306','220n 50V','P0805',hold)
pair('BULK','C300','470u 35V positive 1 remote can','BULK_LANDS',hold)
# TPS7B82-Q1 Table 4-1 DRV, DNC open, ground EP.
ti('U7','TPS7B8233QWDRVRQ1','DRV0006A',6,.65,1.95,.45,.30,
   [hold,hold,g,g,None,'AON_3V3',g],(1,1.6))
pair('U7','C303','10u 50V','P1206',hold)
pair('U7','C304','4u7 10V','P0805','AON_3V3')
proxy('U7','U301','Feed detector block',3.5,3,dict(VDD=hold,SENSE='VIN_PROT',GND=g,GOOD='PWR_GOOD'))
pair('U7','R300','10k','P0402','AON_3V3','PWR_GOOD')
pair('U7','R301','47k bleed','P0603','VIN_PROT')
pair('U7','C305','100n 50V','P0603',hold)
# LMR51450-Q1 Table 5-1. PG, RT open. Short local join pin 8 to pad 13 required.
ti('U8','LMR51450FSQDRRRQ1','DRR0012_U8',12,.50,2.78,.62,.25,
   ['SW_U8']*3+['BOOT_U8',None,None,'FB_U8',g,'MAIN_EN',hold,hold,hold,g],(1.3,2.5))
pair('U8','L300','4u7 trial','L4','SW_U8','LTE_3V8')
pair('U8','C310','100n 50V','P0603',hold)
pair('U8','C311','10u 50V','P1206',hold)
for ref in ['C312','C313']:pair('U8',ref,'33u 10V','P1206','LTE_3V8')
pair('U8','C314','100n 16V','P0402','BOOT_U8','SW_U8')
pair('U8','R310','75k 0.1%','P0402','LTE_3V8','FB_U8')
pair('U8','R311','20k 0.1%','P0402','FB_U8')
# LM63635-Q1 Table 5-1 D version WSON. 400kHz, 5V, AUTO, RESET open.
ti('U9','LM63635DQDRRRQ1','DRR0012E_U9',12,.50,2.78,.62,.25,
   ['SW_U9','BOOT_U9','VCC_U9','VCC_U9','VCC_U9',g,None,'SYS_5V',g,'MAIN_EN',None,hold,g],(1.3,2.5))
pair('U9','L301','6u8 trial','L4','SW_U9','SYS_5V')
pair('U9','C320','220n 50V','P0603',hold)
pair('U9','C321','10u 50V','P1206',hold)
for ref in ['C322','C323','C326']:pair('U9',ref,'22u 10V','P0805','SYS_5V')
pair('U9','C324','220n 16V','P0603','BOOT_U9','SW_U9')
pair('U9','C325','1u 10V','P0603','VCC_U9')
# TPS62A02-Q1 Table 5-1. PG open. Nominal output 3.315V per Table 9-3.
ti('U16','TPS62A02QDRLRQ1','DRL0006A',6,.5,1.48,.67,.3,
   [g,'SW_U16','SYS_5V','MAIN_EN','FB_U16',None])
pair('U16','L302','1u trial','L3','SW_U16','SYS_3V3')
pair('U16','C330','4u7 10V','P0805','SYS_5V')
pair('U16','C332','22u 10V','P0805','SYS_3V3')
pair('U16','R330','88k7 0.1%','P0402','SYS_3V3','FB_U16')
pair('U16','R331','19k6 0.1%','P0402','FB_U16')
assert len({p[0] for p in PARTS})==len(PARTS)
