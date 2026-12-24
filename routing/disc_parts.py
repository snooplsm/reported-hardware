"""Camera-disc support routing draft. View from component side, mm, Y down."""
def rows(n,p,x,w,h):
    return [(str(j+1 if s<0 else 2*n-j),s*x,round((j-(n-1)/2)*p,5),w,h)
            for s in (-1,1) for j in range(n)]

PADS = {
    "0402": [("1",-.5,0,.54,.6),("2",.5,0,.54,.6)],
    "0603": [("1",-.8,0,.85,.95),("2",.8,0,.85,.95)],
    "SOT563": rows(3,.5,.74,.67,.3),
    "SC70_6": rows(3,.65,1.1,.9,.4),
    "SOT23_6": rows(3,.95,1.3,1.1,.6),
    "SOT23_3": [("1",-1.2,-.95,.8,.8),("2",-1.2,.95,.8,.8),("3",1.2,0,.8,.8)],
    "TSSOP16": rows(8,.65,2.9,1.5,.45),
    "TDFN8_2x3": rows(4,.5,1.36,.68,.3)+[("9",0,0,1.45,1.56)], # TAB = 9 locally
    "X2SON4_1x1": rows(2,.65,.43,.36,.21)+[("5",0,0,.24,.24)], # diamond EP proxy
}

PARTS = []
DNP = {"R113"}
def add(ref,value,pkg,*nets):
    PARTS.append((ref,value,pkg,{str(i):net for i,net in enumerate(nets,1)}))

def rc(ref,value,a,b="GND",pkg="0402"):
    add(ref,value,pkg,a,b)

g,v,h="GND","SYS_3V3","IR_ARM_5V"
add("U10","TMP302ADRLR","SOT563",g,g,"IR_EN",v,v,g)
rc("C100","100nF X7R",v)
add("U11","TPS2553DBVR-1","SOT23_6","SYS_5V",g,"IR_EN","IR_FAULT_N","IR_ILIM",h)
rc("C110","1uF 16V X7R","SYS_5V",g,"0603")
rc("C111","1uF 16V X7R",h,g,"0603")
rc("R110","68.1k 1%","IR_ILIM")
rc("R111","22k 1%","IR_LINK","IR_EN")
rc("R112","100k 1%","IR_EN")
rc("R113","DNP 0R LAB LINK","IR_ALLOW","IR_LINK","0603")
rc("R114","100k 1%","IR_EN","IR_FAULT_N")
rc("R115","47k 1%","IR_ALLOW")
add("U19","CAT4104VP2-GT3","TDFN8_2x3","IR_S1","IR_S2","IR_S3","IR_S4",g,"IR_PWM",h,"IR_RSET",g)
rc("C190","100nF 16V X7R",h)
rc("R190","2.10k 1%","IR_RSET")
for i in range(1,5):
    rc(f"R19{i}","4.7R 1%",f"K{i}",f"IR_S{i}","0603")
rc("R195","47k 1%","IR_PWM")
add("Q19","AO3401A","SOT23_3","IR_GATE",h,"IR_5V")
rc("R196","330R 1%","IR_WIN_N","IR_GATE")
rc("R197","47k 1%","IR_GATE",h)
add("U20","TXU0101DCKR","SC70_6","CAM_1V8",g,"CAM_STROBE","IR_STB","CAM_1V8",h)
rc("C200","100nF X7R","CAM_1V8")
rc("C201","100nF 16V X7R",h)
rc("R200","47k 1%","CAM_STROBE")
rc("R201","47k 1%","IR_STB")
add("U21","CD74HC221PWR","TSSOP16",g,"IR_STB",h,None,"IR_WIN","IR_C2","IR_RC2",g,
    g,"IR_HOLDOFF",h,"IR_WIN_N","IR_HOLDOFF","IR_C1","IR_RC1",h)
rc("C210","100nF 16V X7R",h)
rc("R211","91k 1%",h,"IR_RC1")
rc("C211","100nF 25V X7R 5%","IR_C1","IR_RC1","0603")
rc("R212","11k 1%",h,"IR_RC2")
rc("C212","10nF 5% C0G","IR_C2","IR_RC2","0603")
rc("R213","47k 1%","IR_WIN")
add("U22","SN74LVC1G11DBVR","SOT23_6","IR_STB",g,"IR_WIN","IR_DRIVE",v,"IR_EN")
rc("C220","100nF X7R",v)
rc("R220","1k 1%","IR_DRIVE","IR_PWM")
for n,mpn,rail,en in [
    (5,"TPS7A2012DQNR","CAM_1V2","CAM_CORE_EN"),
    (14,"TPS7A2028DQNR","CAM_2V8","CAM_AV_EN"),
    (15,"TPS7A2018DQNR","CAM_1V8","CAM_IO_EN")]:
    add(f"U{n}",mpn,"X2SON4_1x1",rail,g,en,v,g)
    rc(f"C{n}0","2.2uF 10V X7R",v,g,"0603")
    rc(f"C{n}1","2.2uF 10V X7R",rail,g,"0603")
    rc(f"R{n}0","100k 1%",en)
