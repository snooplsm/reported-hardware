"""Radio land patterns in component top view, +Y down. See routing notes."""
PARTS=[]
PADS={}
def ic(ref,part,pads,nets):
    rows=[(str(i),round(x,5),round(y,5),w,h) for i,x,y,w,h in pads]
    PADS[ref]=rows
    PARTS.append((ref,part,ref,{str(i):nets.get(i) for i,*_ in pads}))

# Quectel hardware design v1.1, Fig 2, 44. Left and right groups have 1.7 mm gaps.
q=[]
for i in range(18):
    y=-9.7+i*1.1+(.6 if i>=10 else 0)
    q.extend([(1+i,-9.125,y,1.05,.70),(49-i,9.125,y,1.05,.70)])
for i in range(13):
    q.append((19+i,-7.45+i*1.1+(1.4 if i>=6 else 0),10.975,.70,1.05))
    q.append((62-i,-7.45+i*1.1+(1.4 if i>=6 else 0),-10.975,.70,1.05))
for row,nums in enumerate([
    [103,114,82,81,80,79,113,112],[104,115,102,101,100,99,118,111],
    [63,83,0,0,0,0,98,78],[64,84,0,119,126,0,97,77],
    [65,85,0,120,125,0,96,76],[66,86,0,121,124,0,95,75],
    [67,87,0,122,123,0,94,74],[68,88,0,0,0,0,93,73],
    [105,116,89,90,91,92,117,110],[106,107,69,70,71,72,108,109]]):
    for col,num in enumerate(nums):
        if num:q.append((num,(col-3.5)*1.7,(row-4.5)*1.7,1,1))
assert sorted(a[0] for a in q)==list(range(1,127))
g=[3,31,47,48,50,54,55,58,59,61,62,*range(67,75),*range(79,83),89,90,91,100,101,102]
ic('U12','EG915QNALG-N03-SGNSA',q,{**dict.fromkeys(g,'GND'),8:'SYS_5V',9:'MODEM_DP',10:'MODEM_DM',15:'MODEM_KEY_N',
   17:'MODEM_RESET_N',20:'MODEM_STATUS',32:'LTE_3V8',33:'LTE_3V8',43:'SIM_VCC',44:'SIM_RST_M',
   45:'SIM_IO_M',46:'SIM_CLK_M',49:'GNSS_ANT',52:'LTE_3V8',53:'LTE_3V8',60:'LTE_ANT'})

# Espressif Figures 3-1,11-1. Pad field is referenced to the shield, antenna toward -Y.
es=[]
for i in range(11):
    es.extend([(1+i,-5.9,-4+.8*i,.8,.4),(35-i,5.9,-4+.8*i,.8,.4)])
for i in range(13):
    es.extend([(12+i,-4.8+.8*i,4.9,.4,.8),(48-i,-4.8+.8*i,-4.9,.4,.8)])
for a,b,n in [(-1,-1,53),(1,-1,50),(-1,1,52),(1,1,51)]:es.append((n,a*5.95,b*4.95,.7,.7))
for x in (-2,0,2):
    for y in (-2,0,2):es.append((49,x,y,1.4,1.4))
ic('U24','ESP32-C6-MINI-1-H4',es,{**dict.fromkeys([1,2,11,14,*range(36,54)],'GND'),3:'SYS_3V3',
   8:'WIFI_EN',24:'SDIO_CMD',25:'SDIO_CLK',26:'SDIO_D0',27:'SDIO_D1',28:'SDIO_D2',29:'SDIO_D3',
   30:'WIFI_RX',31:'WIFI_TX',23:'WIFI_BOOT'})
# Velocity MFF2. Top view, VSS is 1. Confirm supplier mask and exposed paddle treatment.
ic('U4','VIOT-1SIM-MFF2-NA',[(n,x,(i-1.5)*1.27,1.0,.55) for i in range(4) for n,x in [(1+i,-2.68),(8-i,2.68)]],
   {1:'GND',3:'SIM_IO',6:'SIM_CLK',7:'SIM_RST',8:'SIM_VCC'})
# TI RSE0010A
mux=[(n,x,(i-1.5)*.5,.55,.25 if i in (0,3) else .20) for i in range(4) for n,x in [(1+i,-.675),(9-i,.675)]]
mux.extend([(10,0,-.9,.3,.6),(5,0,.9,.3,.6)])
ic('U13','TS3USB221AQRSERQ1',mux,{1:'MODEM_DP',2:'MODEM_DM',3:'PROG_DP',4:'PROG_DM',5:'GND',6:'GND',
    7:'USB_DM',8:'USB_DP',9:'USB_SEL',10:'SYS_3V3'})
for j,sig in [('J1','LTE_ANT'),('J4','GNSS_ANT')]:
    ic(j,'U.FL-R-SMT-1',[(1,-1.05,0,1.05,1),(2,.475,-1.475,2.2,1.05),(2,.475,1.475,2.2,1.05)],{1:sig,2:'GND'})

PADS.update({'0402':[('1',-.5,0,.56,.55),('2',.5,0,.56,.55)],
    '0603':[('1',-.8,0,.86,.85),('2',.8,0,.86,.85)],
    '1210':[('1',-1.55,0,1.2,2.55),('2',1.55,0,1.2,2.55)]})
def part(ref,val,a,b='GND',pkg='0402'):
    PARTS.append((ref,val,pkg,{'1':a,'2':b}))
for i,s in enumerate(['SIM_RST','SIM_IO','SIM_CLK']):
    part('R'+str(201+i),'0R',s+'_M',s)
    part('C'+str(201+i),'33p',s)
part('C204','100n','SIM_VCC')
part('R204','15k','SIM_VCC','SIM_IO')
part('C205','100n','SYS_3V3')
part('R205','10k','USB_SEL')
part('C206','100n','SYS_3V3')
part('C207','10u','SYS_3V3',pkg='0603')
part('C208','1u','WIFI_EN')
part('R206','10k','WIFI_EN','SYS_3V3')
part('R207','10k','WIFI_BOOT','SYS_3V3')
for i,s in enumerate(['SDIO_CMD','SDIO_D0','SDIO_D1','SDIO_D2','SDIO_D3']):
    part('R'+str(208+i),'10k',s,'SYS_3V3')
for j in range(2):
    for i,v in enumerate(['100n','33p','10p','100u']):
        part('C'+str(209+j*4+i),v,'LTE_3V8',pkg='1210' if i==3 else '0402')
