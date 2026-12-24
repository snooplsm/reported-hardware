"""Export the placement and routing study with the KiCad 9 Python bindings."""
from pathlib import Path
import hashlib,csv,json,math,os,subprocess
from collections import Counter,defaultdict
import pcbnew as k

def vec(x,y):
    return k.VECTOR2I(k.FromMM(float(x)),k.FromMM(float(y)))
def pt(x,y):
    return vec(100+x,80+y)
def save_table(path,fields,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

# A mating pad specification in projected assembly coordinates. Both halves align.
LINK=['GND','CAM_D0_P','CAM_D0_N','GND','CAM_CLK_P','CAM_CLK_N','GND','CAM_D1_P',
      'CAM_D1_N','GND','CAM_XCLK','GND','CAM_RESET_N','CAM_SCL','CAM_SDA','CAM_IO_EN',
      'CAM_AV_EN','CAM_CORE_EN','GND','IR_FAULT_N','IR_ALLOW','GND','SYS_3V3','SYS_3V3',
      'GND','SYS_5V','SYS_5V','GND']
def interface(cyl,host):
    # Linear solder flange for the cylinders, two-row interposer study for the cubes.
    if cyl:
        row=[(str(i+1),(i-13.5)*.85,0,.47,.85) for i in range(28)]
        if host:row=[(a,x,y,w,1.2) for a,x,y,w,h in row]
    else:
        row=[(str(i+1),(i%14-6.5)*.825,(-.46 if i<14 else .46),.45,.55) for i in range(28)]
    return row

def class_for(name):
    if name=='GND':return 1,25
    if name.startswith(('LTE_ANT','GNSS_ANT','ANT_','RF_')):return 1,-50
    if name.startswith(('CAM_D','CAM_CLK','USB','MODEM_D','PROG_D')):return 0,-30
    if name.startswith(('EMMC_','SDIO_')):return 0,-20
    if name.startswith(('VBAT','VIN_','LTE_3V8','SYS_','SW','RAW_','BUCK')):return 3,-10
    if name.startswith(('IR_ARM','IR_5V','K1','K2','K3','K4','CAM_1','CAM_2','SINK','LED')):return 1,-4
    if 'VCC' in name or 'VDD' in name or 'V8' in name:return 1,3
    return 0,5

class Board:
    def __init__(self,name,w,h,disc=False):
        self.out=Path('boards')/name
        self.out.mkdir(parents=True,exist_ok=True)
        self.name=name
        self.lib=self.out/'R20_Study.pretty'
        self.lib.mkdir(exist_ok=True)
        self.library_keys=set()
        (self.out/'fp-lib-table').write_text('(fp_lib_table\n  (version 7)\n  (lib (name "R20_Study")(type "KiCad")(uri "${KIPRJMOD}/R20_Study.pretty")(options "")(descr "R20 routing study"))\n)\n')
        self.w,self.h,self.disc=w,h,disc
        self.layers=[k.F_Cu,k.In2_Cu,k.In3_Cu,k.B_Cu] if disc else [k.F_Cu,k.In2_Cu,k.In3_Cu,k.In6_Cu,k.In7_Cu,k.B_Cu]
        self.planes={k.In1_Cu:'GND',k.In4_Cu:'GND'} if disc else {
            k.In1_Cu:'GND',k.In4_Cu:'SYS_3V3',k.In5_Cu:'LTE_3V8',k.In8_Cu:'GND'}
        self.b=k.BOARD()
        self.b.SetCopperLayerCount(len(self.planes)+len(self.layers))
        self.b.GetDesignSettings().SetBoardThickness(k.FromMM(1.2))
        self.nets={}
        self.pads=[]
        self.fps={}
        self.keep=[]
        self.open=[]
        self.vias=[]
        self.tracks=[]
        self.pos=[]
        self.zoneholes=[]
        self.skip=[]
        self.draw_edge()
    def net(self,n):
        if n and n not in self.nets:
            v=k.NETINFO_ITEM(self.b,n)
            self.b.Add(v)
            self.nets[n]=v
        return self.nets.get(n)
    def shape(self,x,y,a,b,layer=k.Edge_Cuts,circle=False):
        edge=k.PCB_SHAPE(self.b)
        edge.SetShape(k.SHAPE_T_CIRCLE if circle else k.SHAPE_T_SEGMENT)
        edge.SetStart(pt(x,y))
        edge.SetEnd(pt(a,b))
        edge.SetLayer(layer)
        edge.SetWidth(k.FromMM(.05))
        self.b.Add(edge)
    def box(self,x,y,w,h,layer=k.Dwgs_User):
        pts=[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
        for i in range(4):self.shape(*pts[i-1],*pts[i],layer)
    def label(self,text,x,y,size=.7):
        t=k.PCB_TEXT(self.b)
        t.SetLayer(k.Dwgs_User);t.SetText(text);t.SetPosition(pt(x,y))
        t.SetTextSize(vec(size,size));t.SetTextThickness(k.FromMM(size*.15));self.b.Add(t)
    def draw_edge(self):
        if self.disc:self.shape(self.w/2,self.h/2,self.w,self.h/2,circle=True)
        else:self.box(self.w/2,self.h/2,self.w,self.h,k.Edge_Cuts)
        self.label(self.name+'   DRAFT  /  DO NOT FABRICATE',self.w/2,-2,.85)
    def add(self,ref,value,key,lands,pins,x,y,side='F',rot=0,flip=None,paste=True,roundpad=False):
        assert ref not in self.fps,ref
        memo={str(i):v for i,v in pins.items()}
        front=side=='F'
        if flip is None:flip=not front
        ix=0 if front else len(self.layers)-1
        fl=k.F_Cu if front else k.B_Cu
        foot=k.FOOTPRINT(self.b)
        foot.SetLayer(k.F_Cu)
        # J20 is specified from the assembly face. Make its mirrored library part explicit.
        if flip==front:
            lands=[(num,-dx,dy,pw,ph) for num,dx,dy,pw,ph in lands]
            flip=not front
        signature=hashlib.sha256(repr((lands,paste,roundpad)).encode()).hexdigest()[:7]
        key=key+'_'+signature
        foot.SetReference(ref);foot.SetValue(value);foot.SetPosition(pt(x,y))
        foot.SetFPID(k.LIB_ID('R20_Study',key))
        foot.Reference().SetVisible(False);foot.Value().SetVisible(False)
        foot.SetAttributes(k.FP_SMD)
        self.fps[ref]=foot
        self.pos.append((ref,value,key,side,round(x,5),round(y,5),rot,flip))
        ids=set()
        for i,a,b,w,h in lands:
            i=str(i);ids.add(i)
            offset=vec(a,b)
            origsize=vec(w,h)
            if flip:a=-a
            for _ in range((rot%360)//90):a,b,w,h=-b,a,h,w
            X,Y=round(a+x,5),round(b+y,5)
            pad=k.PAD(foot);pad.SetNumber(i)
            pad.SetShape(k.PAD_SHAPE_CIRCLE if roundpad and abs(w-h)<1e-6 else k.PAD_SHAPE_RECT)
            pad.SetAttribute(k.PAD_ATTRIB_SMD)
            mask=k.LSET()
            mask.AddLayer(k.F_Cu);mask.AddLayer(k.F_Mask)
            if paste:mask.AddLayer(k.F_Paste)
            pad.SetLayerSet(mask)
            pad.SetSize(origsize);pad.SetPosition(pt(x,y)+offset)
            n=memo.get(i)
            if n:pad.SetNet(self.net(n))
            foot.Add(pad)
            self.pads.append((ref,i,n,ix,X,Y,round(w,5),round(h,5)))
        assert not set(memo)-ids,(ref,set(memo)-ids)
        if key not in self.library_keys:
            k.PCB_IO_KICAD_SEXPR().FootprintSave(str(self.lib.resolve()),foot)
            self.library_keys.add(key)
        if not front:foot.Flip(pt(x,y),k.FLIP_DIRECTION_LEFT_RIGHT)
        if rot:foot.Rotate(pt(x,y),k.EDA_ANGLE(-rot,k.DEGREES_T))
        if value.startswith('DNP'):foot.SetAttributes(foot.GetAttributes()|k.FP_DNP)
        self.b.Add(foot)
    def single(self,ref,x,y,n,diam=.65,side='F',value='Test'):
        self.add(ref,value,'Probe_'+str(diam),[('1',0,0,diam,diam)],{'1':n},x,y,side,flip=False,paste=False,roundpad=True)
    def link(self,cyl,host,x,y,side):
        self.add('J20','Camera interface','EDGE28' if cyl else 'INTERPOSER28',interface(cyl,host),{str(i+1):net for i,net in enumerate(LINK)},x,y,side,flip=False,paste=False)
    def route(self):
        keys=sorted(self.nets)
        num={n:i+1 for i,n in enumerate(keys)}
        info=[f'{self.w} {self.h} {int(self.disc)} {len(self.layers)}']
        for ref,i,n,l,x,y,w,h in self.pads:
            t,q=class_for(n or '')
            pref=0
            if not self.disc:
                if n and n.startswith(('CAM_D0_','CAM_D1_','CAM_CLK_')):pref=1
                if n in ('USB_DP','USB_DM','MODEM_DP','MODEM_DM','PROG_DP','PROG_DM'):pref=4
            info.append(f'{num.get(n,-1)} {l} {x} {y} {w} {h} {t} {q} {int(n in self.planes.values())} {pref}')
        for l,x,y,w,h in self.keep:
            info.append(f'-1 {l} {x} {y} {w} {h} 0 0 0 0')
        args=[os.environ.get('ROUTER','./router')]
        boost={}
        best=None
        for run in range(int(os.getenv('PASSES','10'))):
            inp=[info[0]]
            for record in info[1:]:
                row=record.split()
                row[-3]=str(int(row[-3])+boost.get(int(row[0]),0))
                inp.append(' '.join(row))
            test=subprocess.run(args,text=True,input='\n'.join(inp)+'\n',capture_output=True,check=True)
            failed=[int(a.split()[1]) for a in test.stdout.splitlines() if a.startswith('X ')]
            print('search',run,len(failed),','.join(keys[x-1] for x in sorted(set(failed))),flush=True)
            if best is None or len(failed)<best:best,result=len(failed),test
            if not failed:break
            for idx in set(failed):boost[idx]=-100-run*75
        for line in result.stdout.splitlines():
            mode,index,*f=line.split()
            net=keys[int(index)-1]
            if mode=='X':
                self.open.append(net)
                continue
            if mode=='T':
                layer,width,x,y,a,b=map(float,f)
                track=k.PCB_TRACK(self.b)
                track.SetLayer(self.layers[int(layer)])
                track.SetWidth(k.FromMM(width));track.SetStart(pt(x,y));track.SetEnd(pt(a,b))
                self.tracks.append((net,int(layer),width,x,y,a,b))
            else:
                x,y=map(float,f)
                track=k.PCB_VIA(self.b);track.SetPosition(pt(x,y));track.SetWidth(k.FromMM(.30));track.SetDrill(k.FromMM(.15))
                track.SetViaType(k.VIATYPE_THROUGH);track.SetLayerPair(k.F_Cu,k.B_Cu)
                self.vias.append((net,x,y))
            track.SetNet(self.net(net));self.b.Add(track)
        for l,n in self.planes.items():
            if n not in self.nets:continue
            z=k.ZONE(self.b)
            z.SetNet(self.net(n));z.SetLayer(l);z.SetPadConnection(k.ZONE_CONNECTION_FULL)
            z.SetLocalClearance(k.FromMM(.14));z.SetMinThickness(k.FromMM(.12))
            outline=k.VECTOR_VECTOR2I()
            if self.disc:
                for i in range(144):
                    a=math.pi*i/72
                    outline.append(pt(self.w/2+(self.w/2-.32)*math.cos(a),self.h/2+(self.h/2-.32)*math.sin(a)))
            else:
                end=self.h-.32

                for a,b in [(.32,.32),(self.w-.32,.32),(self.w-.32,end),(.32,end)]:outline.append(pt(a,b))
            z.AddPolygon(outline);self.b.Add(z)
        self.b.BuildListOfNets()

    def export(self):
        folder=self.out
        board=folder/(self.name+'.kicad_pcb')
        assert k.SaveBoard(str(board),self.b)
        config={'meta':{'filename':self.name+'.kicad_pro','version':3},'board':{'design_settings':{'meta':{'version':2},'rules':{
            'min_clearance':.1,'min_track_width':.1,'min_via_diameter':.30,
            'min_through_hole_diameter':.15,'min_via_annular_width':.07,
            'min_hole_clearance':.12,'min_hole_to_hole':.20,'min_copper_edge_clearance':.25,
            'min_silk_clearance':.10,'min_silk_text_height':.6,'min_silk_text_thickness':.1}}},
            'net_settings':{'meta':{'version':4},'classes':[{'name':'Default','clearance':.1,'track_width':.1,'via_diameter':.3,'via_drill':.15}]}}
        n=config['net_settings']
        n.update(net_colors=None,netclass_assignments=None,netclass_patterns=[])
        n['classes'][0].update(bus_width=12,diff_pair_gap=.15,diff_pair_via_gap=.25,diff_pair_width=.1,line_style=0,microvia_diameter=.3,microvia_drill=.1,pcb_color='rgba(0, 0, 0, 0.000)',priority=2147483647,schematic_color='rgba(0, 0, 0, 0.000)',wire_width=6)
        board.with_suffix('.kicad_pro').write_text(json.dumps(config,indent=2)+'\n')
        model=k.LoadBoard(str(board))
        model.BuildConnectivity()
        fill=k.ZONE_FILLER(model)
        fill.Fill(model.Zones())
        assert k.SaveBoard(str(board),model)
        board.with_suffix('.kicad_pro').write_text(json.dumps(config,indent=2)+'\n')
        save_table(folder/'positions.csv','ref part package side x_mm y_mm clockwise_deg mirror_x',self.pos)
        save_table(folder/'pads.csv','ref pin net signal_layer_index x_mm y_mm width_mm height_mm',self.pads)
        lengths=Counter();via_counts=Counter()
        paths=defaultdict(list)
        for n,l,w,x,y,a,b in self.tracks:lengths[n]+=math.hypot(x-a,y-b)
        for n,x,y in self.vias:via_counts[n]+=1
        for ref,i,n,*_ in self.pads:
            if n:paths[n].append(ref+'.'+i)
        rows=[]
        for n,terms in sorted(paths.items()):
            rows.append((n,len(terms),round(lengths[n],3),via_counts[n],self.open.count(n),' '.join(terms)))
        save_table(folder/'nets.csv','net pads track_mm vias search_misses terminals',rows)
        print(self.name,len(self.fps),'refs',len(self.pads),'pads',len(paths),'nets',len(self.vias),'vias',len(self.tracks),'tracks')
        print('singletons',','.join(n for n,t in paths.items() if len(t)==1))
        print('could not route:',self.open)
        subprocess.run(['kicad-cli','pcb','drc','--all-track-errors','--format','json','-o',str(folder/'drc.json'),str(board)],check=True)
        r=json.loads((folder/'drc.json').read_text())
        # Discard redundant single-layer fanout vias only if KiCad confirms
        # the refill introduces no new open connections or rule errors.
        redundant={v['items'][0]['uuid'] for v in r['violations'] if v['type']=='via_dangling'}
        if redundant and not self.open and not r['unconnected_items']:
            bad=[]
            for v in list(model.GetTracks()):
                if isinstance(v,k.PCB_VIA) and v.m_Uuid.AsString() in redundant:
                    x,y=v.GetPosition()
                    bad.append((v.GetNetname(),round(k.ToMM(x)-100,4),round(k.ToMM(y)-80,4)))
                    model.Remove(v)
            assert len(bad)==len(redundant)
            model.BuildConnectivity()
            fill.Fill(model.Zones())
            assert k.SaveBoard(str(board),model)
            board.with_suffix('.kicad_pro').write_text(json.dumps(config,indent=2)+'\n')
            subprocess.run(['kicad-cli','pcb','drc','--all-track-errors','--format','json','-o',str(folder/'drc.json'),str(board)],check=True)
            r=json.loads((folder/'drc.json').read_text())
            assert not r['unconnected_items'] and not any(v['severity']=='error' for v in r['violations'])
            for n,x,y in bad:
                self.vias.remove((n,x,y))
                via_counts[n]-=1
            rows=[(n,a,l,via_counts[n],f,t) for n,a,l,v,f,t in rows]
            save_table(folder/'nets.csv','net pads track_mm vias search_misses terminals',rows)
        print('DRC',Counter((v['severity'],v['type']) for v in r['violations']),len(r['unconnected_items']),'unconnected')
        for v in [q for q in r['violations'] if q['severity']=='error'][:8]:
            print(v['description'],[i['description'] for i in v['items']])
