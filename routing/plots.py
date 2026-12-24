"""Plot copper directly from each saved KiCad board and publish a small index."""
import csv,json,subprocess,sys,tempfile,re
from pathlib import Path
from collections import Counter
import pcbnew as k

folders=['host-cube','camera-cube','host-stacked','host-original','camera-cylinder','ring']
def plot(key):
    ring=key=='ring'
    d=Path('boards')/key
    d.mkdir(exist_ok=True,parents=True)
    src=Path('../rev-f/R20-F-ring.kicad_pcb') if ring else d/(key+'.kicad_pcb')
    if ring:
        subprocess.run(['kicad-cli','pcb','drc','--all-track-errors','--format','json','-o',str(d/'drc.json'),str(src)],check=True)
    m=k.LoadBoard(str(src))
    count=m.GetCopperLayerCount()
    layers=['F.Cu']+['In%d.Cu'%n for n in range(1,count-1)]+['B.Cu']
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(['kicad-cli','pcb','export','svg','-l',','.join(layers),'--cl','Edge.Cuts','--page-size-mode','2',
            '--exclude-drawing-sheet','--mode-multi','-o',td,str(src)],check=True,stdout=subprocess.DEVNULL)
        for i,name in enumerate(layers):
            img=next(Path(td).glob('*-'+name.replace('.','_')+'.svg'))
            s=img.read_text()
            s=s[s.index('<svg'):]
            s=re.sub(r'<title>.*?</title>',f'<title>R20 · {key} · {name} · Design review only</title>',s)
            color='#CB3D29' if i==0 else '#205BB2' if i==count-1 else '#047367'
            s=re.sub(r'#[0-9A-F]{6}',lambda t:{'#FFFFFF':'#FFFFFF','#D0D2CD':'#112F40'}.get(t[0],color),s)
            (d/(name+'.svg')).write_text('\n'.join(x.rstrip() for x in s.splitlines())+'\n')
    report=json.loads((d/'drc.json').read_text())
    r=Counter(q['severity'] for q in report['violations'])
    single=[]
    if not ring:
        with open(d/'nets.csv') as f:single=[row['net'] for row in csv.DictReader(f) if int(row['pads'])<2]
    result=dict(layers=layers,errors=r['error'],warnings=r['warning'],opens=len(report['unconnected_items']),
        single=single,pads=len(list(m.GetPads())),vias=sum(isinstance(v,k.PCB_VIA) for v in m.GetTracks()),
        tracks=sum(not isinstance(v,k.PCB_VIA) for v in m.GetTracks()))
    print(key,result['tracks'],'tracks',result['errors'],'errors',result['opens'],'open',len(single),'single pads')
    return result
if __name__=='__main__':
    data={key:plot(key) for key in (sys.argv[1:] or folders)}
    Path('reports.json').write_text(json.dumps(data,indent=2)+'\n')
