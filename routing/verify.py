"""Cross-check exported board geometry and interfaces, including single-pad nets.
Run from routing with the same KiCad 9 Python bindings as layout.py.
"""
from pathlib import Path
from collections import Counter
import csv,json
from layout import LINK,save_table
import pcbnew as k

def rows(path):
    with path.open(encoding='utf8') as f:return list(csv.DictReader(f))
summaries=json.loads(Path('reports.json').read_text())
pairs=[]
matches={}
for name,info in summaries.items():
    d=Path('boards')/name
    report=json.loads((d/'drc.json').read_text())
    assert not report['unconnected_items'] and not any(v['severity']=='error' for v in report['violations']),name
    assert all((d/(l+'.svg')).stat().st_size>300 for l in info['layers'])
    if name=='ring':
        assert all(v['type']=='lib_footprint_issues' for v in report['violations'])
        continue
    assert not report['violations'] and not info['single']
    model=k.LoadBoard(str(d/(name+'.kicad_pcb')))
    assert model.GetCopperLayerCount()==len(info['layers'])
    expected=rows(d/'pads.csv')
    def measure(p):
        x,y=p.GetPosition()
        return (p.GetParentFootprint().GetReference(),p.GetNumber(),p.GetNetname(),
            'F' if p.IsOnLayer(k.F_Cu) else 'B',round(k.ToMM(x)-100,4),round(k.ToMM(y)-80,4))
    actual=Counter(map(measure,model.GetPads()))
    csvpads=Counter((r['ref'],r['pin'],r['net'],'F' if r['signal_layer_index']=='0' else 'B',
                            round(float(r['x_mm']),4),round(float(r['y_mm']),4)) for r in expected)
    assert actual==csvpads,(actual-csvpads,csvpads-actual)
    matches[name]={int(i):(net,x,y) for ref,i,net,side,x,y in actual if ref=='J20'}
    assert [matches[name][idx+1][0] for idx in range(28)]==LINK
    if name.startswith('camera'):
        ring={r['item']:r['net'] for r in rows(Path('../rev-f/ring-pins.csv')) if r['item'].startswith('W')}
        assert {ref:net for ref,i,net,side,x,y in actual if ref.startswith('W')}==ring
        assert model.FindFootprintByReference('R113').GetAttributes() & k.FP_DNP
        assert not model.FindFootprintByReference('U2')
    lengths=Counter()
    vias=Counter()
    layers={}
    for t in model.GetTracks():
        net=t.GetNetname()
        if isinstance(t,k.PCB_VIA):vias[net]+=1
        else:
            lengths[net]+=t.GetLength()/1e6
            layers.setdefault(net,set()).add(model.GetLayerName(t.GetLayer()))
    assert sum(vias.values())==info['vias']
    for r in rows(d/'nets.csv'):
        n=r['net']
        assert int(r['vias'])==vias[n] and abs(float(r['track_mm'])-lengths[n])<.002,(name,n)
        assert int(r['search_misses'])==0 and int(r['pads'])>1
    for stem in ['CAM_CLK_','CAM_D0_','CAM_D1_','USB_D','PROG_D','MODEM_D']:
        a=stem+'P'
        b=stem+('N' if stem.endswith('_') else 'M')
        if a in lengths:
            assert b in lengths
            pairs.append((name,a,b,round(lengths[a],3),round(lengths[b],3),round(abs(lengths[a]-lengths[b]),3),
                vias[a],vias[b],' '.join(sorted(layers[a])),' '.join(sorted(layers[b]))))
    print(name,len(expected),'pad records verified')
for host,camera in [('host-cube','camera-cube'),('host-stacked','camera-cylinder'),('host-original','camera-cylinder')]:
    for i,(net,x,y) in matches[host].items():
        n,s,t=matches[camera][i]
        assert n==net and abs(x-s-(7.9 if host=='host-cube' else -3.1))<1e-4
        if host=='host-cube':assert abs(y-t-2.9)<1e-4
save_table(Path('pair-review.csv'),'board positive negative mm_p mm_n delta_mm vias_p vias_n layers_p layers_n',pairs)
print('Three J20 mappings and both ring mappings agree. Electrical review outstanding.')
