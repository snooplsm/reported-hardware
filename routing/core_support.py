"""R20 host support network. Import this module instead of host_core for placement.

Reference sources
  [L] Luckfox Core1106 sheet 1, U2A-D, U7 and associated circuits
      https://wiki.luckfox.com/assets/files/Core1106-75c4bf40ace3640ddb05ede0677ad4ca.pdf
  [G] Rockchip RV1103G/RV1106G Hardware Design Guide v1.1, sections 2.1-2.3
      https://www.scribd.com/document/931146523/Rockchip-RV1103G-RV1106G-Hardware-Design-Guide-en-V1-1-20221221
  [I] Rockchip RV1106G AI IPC v1.3 reference, NPOR and recovery key
      https://www.scribd.com/document/931146396/RV1106G-AI-IPC-V13-20231110LX
  [S] Samsung KLMAG1JETD-B041 section 3.1
      https://www.pilover.com/wp-content/uploads/2020/05/KLMAG1JETD-B041.pdf#page=5

Component contact envelopes and suggested values only. Validate crystal load,
drive level, startup and temperature range, capacitor derating, filter current,
reset/strap thresholds and power sequence before prototype release. No
regulators, VBUS detection conditioner or RTC backup source are included.
Probes identify measurement nodes only. They do not constitute supply inputs.
"""
import host_core

PADS = dict(host_core.PADS)
PADS.update({
    '0402': [('1',-.5,0,.56,.55), ('2',.5,0,.56,.55)],
    '0603': [('1',-.8,0,.86,.85), ('2',.8,0,.86,.85)],
    'X2016': [('1',-.75,.55,.88,.74), ('2',.75,.55,.88,.74),
              ('3',.75,-.55,.88,.74), ('4',-.75,-.55,.88,.74)],
    'X2012': [('1',-.8,0,.8,1.2), ('2',.8,0,.8,1.2)],
    'Probe0.8': [('1',0,0,.8,.8)],
    'Probe1.0': [('1',0,0,1.,1.)],
})
PARTS = [(r,v,p,pins.copy()) for r,v,p,pins in host_core.PARTS]
anchors = {r:pins for r,v,p,pins in PARTS}
cpu = anchors['U1']
# [L] R53, recovery ADC input, C42 and clock source terminations R21/29/25.
for pin,net in [('11','SDMMC_DET'), ('23','RECOVERY'), ('30','CODEC_VCM')]:
    assert cpu[pin] is None
    cpu[pin] = net
GROUPS = {}
TARGETS = {}

def add(ref, val, at, *nets, pkg='0402'):
    """at is the nearest processor pin or memory ball, independent of board face."""
    pin = str(at)
    group = 'U1' if pin.isdigit() else 'U23'
    assert pin in anchors[group] and ref not in GROUPS
    assert len(nets) == len(PADS[pkg])
    PARTS.append((ref, val, pkg, {str(i+1):n for i,n in enumerate(nets)}))
    GROUPS[ref] = group
    TARGETS[ref] = pin

def cap(number, val, pin, net=None):
    group = 'U1' if str(pin).isdigit() else 'U23'
    net = net or anchors[group][str(pin)]
    package = '0603' if val in ('4.7u','10u') else '0402'
    add('C'+str(number), val, pin, net, 'GND', pkg=package)

# [L] Y1, R7/R8, C17/C18. Check the effective load with actual PCB parasitics.
add('Y401','24MHz',68,'XTAL_IN','GND','XTAL_DRIVE','GND',pkg='X2016')
add('R401','22R',69,'XTAL_OUT','XTAL_DRIVE')
add('R402','1M',68,'XTAL_OUT','XTAL_IN')
cap(401,'18p C0G',68)
cap(402,'18p C0G',69,'XTAL_DRIVE')
# [L] Y2, R14, C26/C21/C22. [G] 2.1.1. No battery or diode OR connection.
add('Y402','32.768kHz',21,'RTC_XIN','RTC_XOUT',pkg='X2012')
add('R403','100R',19,'SYS_3V3','RTC_AVDD3V3')
cap(403,'1u',19)
cap(404,'18p C0G',20)
cap(405,'18p C0G',21)
# [I] R1110/C1114, R1207. Use an external momentary short to GND for recovery.
add('R404','1k',66,'SYS_3V3','CORE_RESET_N')
cap(406,'10n',66)
add('R405','100R',23,'RECOVERY','RECOVERY_KEY')
# [G] table 2-2. LOW selects SDMMC instead of JTAG on the radio bus.
add('R406','10k',11,'SDMMC_DET','GND')
for ref,pin,name in [('R407',2,'CAM_XCLK'),('R408',15,'SDIO_CLK'),('R409',48,'EMMC_CLK')]:
    assert cpu[str(pin)] == name
    cpu[str(pin)] = name+'_SRC'
    add(ref,'22R',pin,name+'_SRC',name)

# [L] R23/30/24/28/26, FB2/3/4, C37/53/42, C77/78.
add('R410','1R',1,'SYS_1V8','MIPI_AVDD1V8')
cap(407,'100n',1)
add('R411','1R',24,'SYS_1V8','USB_AVDD1V8')
cap(408,'100n',24)
add('R412','240R 1%',52,'DRAM_ZQ','GND')
add('R413','6.04k 1%',102,'FEPHY_REXT','GND')
add('R414','0R',37,'CODEC_AVSS','GND')
add('FB401','BLM15PD121SN1',96,'SYS_1V8','OTP_ETH_TSADC_1V8')
add('FB402','BLM15PD121SN1',101,'SYS_3V3','FEPHY_AVDD3V3')
add('FB403','BLM15PD121SN1',31,'SYS_1V8','CODEC_AVDD1V8')
cap(409,'4.7u',30)
cap(410,'10u',31)
cap(411,'100n',31)

# [L] C19/20, C30/31, C35, C43, C51/52, C54, C61-76.
# Extend local HF bypass to all CPU rail pins following [G] 2.1.8 and 2.2.3.
for i,pin in enumerate([13,28,43,61,81,88,108,53,70,96,101,115,49,50,56,
                        10,51,54,55,82,103,116,67,71],412):
    cap(i,'100n',pin)
for i,(pin,val) in enumerate([(115,'10u'),(115,'1u'),(49,'10u'),(56,'10u'),
                              (50,'1u'),(10,'10u'),(103,'10u'),(51,'1u'),
                              (82,'1u'),(53,'1u')],436):
    cap(i,val,pin)

# [L] U7 circuit adapted to [S] U23 ball names. Confirm VDDI capacitance
# and bias with the memory supplier. The optional R33 pad defaults unstuffed.
cap(446,'1u','C2')
for i,ball in enumerate(('E6','F5','J10','K9','C6','M4','N4','P3','P5'),447):
    cap(i,'100n',ball)
cap(456,'4.7u','E6')
cap(457,'4.7u','M4')
add('R415','10k','A3','SYS_3V3','EMMC_D0')
add('R416','10k','M5','SYS_3V3','EMMC_CMD')
add('R417','DNP 4.7k','K5','SYS_3V3','EMMC_RST_N')

# Measurement access. USB_VBUSDET must stay below 3.3 V per [G] 2.3.3.
# Leave off-board detection conditioning open pending USB role design.
for i,pin in enumerate((25,66,23,57,61,70,51,115,50),401):
    net = 'RECOVERY_KEY' if pin == 23 else cpu[str(pin)]
    add('TP'+str(i),'Probe',pin,net,pkg='Probe0.8' if i<404 else 'Probe1.0')

assert all(net for _,_,_,pins in PARTS[2:] for net in pins.values())
assert set(GROUPS) == set(TARGETS) == {r for r,*_ in PARTS[2:]}
