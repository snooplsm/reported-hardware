"""Indicative factory allowances at 1, 100 and 1,000, USD. Replace with bids."""
from cost import *
other=[
('Support electronics','CPU rails and clocks, load dump, reverse FET, DC/DC passives, POR, supervisor, hold-up cap, TVS, interlocks, RF jacks and matching',45,100,12,24,8,15),
('Circuit boards','Disc, ring and main carrier, controlled impedance, panel waste',120,280,9,18,5,10),
('Assembly','Stencils, right-angle joint, five internal leads, placement, BGA X-ray, AOI and test',180,480,12,25,7,14),
('Barrel and cooling','Alloy nose, PC sleeve, cap, guides, heat saddle and finish',280,740,20,47,9,19),
('Optics and seals','Visible/850 nm glass, lens seat, baffle, bonding, potting, boot and thermal pads',45,110,7,15,4,9),
('Power lead','18 AWG pair, 200 mm pigtail, plugs both halves, locks, terminals, fuse',26,58,9,16,6,11),
('Retention','Lined collar around nose, hardware and secondary tether',28,80,4,9,2,5),
('Final test','Firmware, SIM and identity, focus, IR, wireless, GPS, leak test, label and pack',75,155,12,22,6,12),
('Factory variance','Setup, rejects and rework. Exclude design fees and tooling',95,220,7,15,4,9)]
lines=['# Manufacturing budget · Rev F','','**Engineering estimates for supplier review.** USD at the factory, 23 December 2026. The [27 priced component lines](bom.csv) are combined with nine unquoted ranges below. The ranges are planning assumptions only. Obtain supplier bids before committing to a run.','','| USD per device | 1 prototype | 100 units | 1,000 units |','|---|---:|---:|---:|']
for name,desc,*v in other:lines.append('| '+name+' | '+' | '.join(f'{a}–{b}' for a,b in zip(v[::2],v[1::2]))+' |')
total=[]
for i,n in enumerate(BUILDS):
    lo,hi=[sum(q[2+i*2+p] for q in other) for p in range(2)]
    b=sum(p.cost(n) for p in parts())
    c=sum((UPGRADE if p.ref=='U23' else p).cost(n) for p in parts())
    total.append([f'{lo}–{hi}',f'{b:.2f}',f'{b+lo:.2f}–{b+hi:.2f}',f'{c+lo:.2f}–{c+hi:.2f}',f'{(b+lo)*n:,.2f}–{(b+hi)*n:,.2f}'])
for tag,v in zip(['Other factory allowances','16 GB components','16 GB total','32 GB total','16 GB lot'],zip(*total)):lines.append('| **'+tag+'** | '+' | '.join(v)+' |')
lines+=['','**The $200 target.** At 1,000 units the 16 GB component allowance leaves $101.0772 for the rest. A strict sub-$200 bid needs those costs at or below $101.07. For 32 GB the cap is $89.07. Availability, assembly yield, RF and thermal revisions can materially change both figures.','','The prototype assumes one set of machined parts and populated boards from a completed layout. Separate engineering, software, board spins, molds, fixtures, carrier approval, qualification, duty, shipping, tax, installation, connectivity and service. The harness includes a mating end and a fuse allowance. Vehicle-specific wiring beyond the mating end is excluded.','','Use [supplier-pricing.csv](supplier-pricing.csv) for price returns. Enter extended recurring prices per reader, including the stated quantity. Reconcile scope to avoid double counting.']
(ROOT/'manufacturing.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
with (ROOT/'supplier-pricing.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('line requirement qty_per_reader tier1_USD tier100_USD tier1000_USD MOQ lead_weeks alternative rationale'.split())
    for p in parts():w.writerow([p.ref,p.mpn,p.qty]+['']*7)
    for k,desc,*_ in other:w.writerow([k,desc,1]+['']*7)
    for opt in ['32 GB eMMC substitute, net change','NRE, software and layout','Molds and fixtures','Compliance and qualification','Cellular and server service per month']:
        w.writerow(['Separate',opt]+['']*8)
s=['# Price reductions · Rev F','','Same seller and ordering code, one piece versus the quantity for 100 readers. USD. No promotion or stock commitment assumed.','','| Item | Order | Single | Tier | Reduction | Saved / reader |','|---|---:|---:|---:|---:|---:|']
saved=D(0)
for p in sorted(parts(),key=lambda p:p.qty*(p.price(1)[1]-p.price(100)[1]),reverse=True):
    a=p.price(1)[1]; b=p.price(100)[1]
    reduction=100*(a-b)/a
    if reduction<20:continue
    saved+=p.qty*(a-b)
    s.append(f'| [{p.mpn}]({p.url}) | {100*p.qty} | {a:.4f} | {b:.4f} | {reduction:.1f}% | {(a-b)*p.qty:.4f} |')
s.extend(['',f'{len(s)-6} matched lines save USD {saved:.4f} per reader, or USD {saved*100:,.2f} per 100. The component subtotal already includes these prices. See [exceptions](component-cost.md) before ordering.'])
(ROOT/'discounts.md').write_text('\n'.join(s)+'\n',encoding='utf-8')
print('\n'.join(lines[15:20]))
print(s[-1])
