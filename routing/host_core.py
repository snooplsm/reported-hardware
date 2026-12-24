"""Rev F routing study, top view +x right +y down. See host-notes.md."""
# QFN contact envelopes, not production solder lands.
qfn = 'QFN128_12p3_P035_EP7'
bga = 'LFBGA153_11p5x13_P050'
PADS = {qfn: [], bga: []}
for n in range(128):
    side, i = divmod(n, 32)
    t = round((i - 15.5) * .35, 4)
    x, y = ((-5.95, t), (-t, 5.95), (5.95, -t), (t, -5.95))[side]
    w, h = (.40, .13) if side % 2 == 0 else (.13, .40)
    PADS[qfn].append((str(n+1), x, y, w, h))
PADS[qfn].append(('129', 0, 0, 7., 7.))

skip = {'D': range(5, 12), 'E': (4,11), 'K': (4,11), 'L': range(4,12)}
for r in 'FGHJ':
    skip[r] = (4,6,7,8,9,11)
for j, r in enumerate('ABCDEFGHJKLMNP'):
    for c in range(1, 15):
        if c not in skip.get(r, ()):
            PADS[bga].append((r+str(c), (c-7.5)*.5, (j-6.5)*.5, .30, .30))

u1 = {n: None for n,*_ in PADS[qfn]}
u23 = {n: None for n,*_ in PADS[bga]}
def assign(pins, name, group):
    for pad in group:
        k = str(pad)
        assert k in pins and pins[k] is None, (name,k)
        pins[k] = name

# Luckfox Core1106 schematic U2 sections A-D. Multiplexed functions selected here.
for signal, pin in {
    'CAM_D1_N':123, 'CAM_D1_P':124, 'CAM_CLK_N':125, 'CAM_CLK_P':126,
    'CAM_D0_N':127, 'CAM_D0_P':128, 'CAM_XCLK':2, 'CAM_RESET_N':3,
    'CAM_SCL':6, 'CAM_SDA':8, 'USB_DM':26, 'USB_DP':27,
    'SDIO_D0':14, 'SDIO_D1':12, 'SDIO_D2':18, 'SDIO_D3':17,
    'SDIO_CLK':15, 'SDIO_CMD':16,
}.items():
    assign(u1, signal, [pin])
for i, (port, ball) in enumerate(zip([41,42,44,39,40,38,45,46],
                                      'A3 A4 A5 B2 B3 B4 B5 B6'.split())):
    assign(u1, 'EMMC_D'+str(i), [port])
    assign(u23, 'EMMC_D'+str(i), [ball])
for signal, port, ball in [('EMMC_CMD',47,'M5'),('EMMC_CLK',48,'M6')]:
    assign(u1, signal, [port])
    assign(u23, signal, [ball])
assign(u23,'EMMC_RST_N',['K5'])
assign(u23,'EMMC_VDDI',['C2'])
assign(u23,'GND','J5 A6 C4 E7 G5 H10 K8 N2 N5 P4 P6'.split())
assign(u23,'SYS_3V3','E6 F5 J10 K9'.split())
assign(u23,'SYS_3V3','C6 M4 N4 P3 P5'.split())
assign(u1,'GND',[57,129])
assign(u1,'SYS_3V3',[13,28,43,61,81,88,108])
assign(u1,'VDD_0V9',[10,51,54,55,82,103,116,67,71])
assign(u1,'VDD_ARM',[115])
assign(u1,'VCC_DDR',[49,50,56])
assign(u1,'SYS_1V8',[53,70])
assign(u1,'RTC_AVDD3V3',[19])
assign(u1,'RTC_XOUT',[20])
assign(u1,'RTC_XIN',[21])
assign(u1,'CODEC_AVDD1V8',[31])
assign(u1,'CODEC_AVSS',[37])
assign(u1,'OTP_ETH_TSADC_1V8',[96])
assign(u1,'FEPHY_AVDD3V3',[101])
assign(u1,'FEPHY_REXT',[102])
assign(u1,'MIPI_AVDD1V8',[1])
assign(u1,'USB_AVDD1V8',[24])
assign(u1,'USB_VBUSDET',[25])
assign(u1,'DRAM_ZQ',[52])
assign(u1,'CORE_RESET_N',[66])
assign(u1,'XTAL_IN',[68])
assign(u1,'XTAL_OUT',[69])
assert len(u1) == len(PADS[qfn]) == 129
assert len(u23) == len(PADS[bga]) == 153
PARTS = [('U1','RV1106G3',qfn,u1),('U23','KLMAG1JETD-B041',bga,u23)]
