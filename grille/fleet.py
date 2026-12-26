"""Chicago TNP active vehicle records, not VINs or national shares. Python 3.10+."""
from pathlib import Path
import csv
from urllib.parse import urlencode
from collections import Counter, defaultdict
from urllib.request import urlopen
import sys
here=Path(__file__).resolve().parent
query={'$select':'make,model,year,count(*) as vehicles,sum(number_of_trips) as trips',
       '$where':"month_reported='2026-10' and number_of_trips>0 and year between 2024 and 2026",
       '$group':'make,model,year','$order':'vehicles DESC','$limit':20000}
url='https://data.cityofchicago.org/resource/bc6b-sq4u.csv?'+urlencode(query)
# Explicit grouping for the candidate list. Keep Cross, hatchback and regular Highlander separate.
variants={
  'Toyota Camry':['Camry','Camry Hybrid'],
  'Toyota RAV4':['Rav 4','Rav4','Rav4 Hybrid','Rav4 Prime Phev','Rav4 Plug-In Hybrid','Rav4 Prime','Rav4 Prime Phev Hybrid','Rav4 Phev Hybrid','Rav4 Phev'],
  'Toyota Grand Highlander':['Grand Highlander','Grand Highlander Hybrid'],
  'Toyota Sienna':['Sienna','Sienna Hybrid'],
  'Toyota Corolla':['Corolla','Corolla Hybrid'],
  'Toyota Highlander':['Highlander','Highlander Hybrid','Highlander Hyrid'],
  'Honda CR-V':['Cr-V','Cr-V Hybrid'],
  'Honda Accord':['Accord','Accord Hybrid','Accord Sedan'],
  'Nissan Rogue':['Rogue','Rogue Hybrid'],
  'Tesla Model Y':['Model Y'],
  'Chevrolet Trax':['Trax'],
  'Chevrolet Suburban':['Suburban'],
  'Nissan Sentra':['Sentra'],
  'Honda Civic':['Civic','Civic Sedan','Civic Hybrid','Civic Sedan Hybrid','Civic Si','Civic E:Hev'],
  'Hyundai Elantra':['Elantra','Elantra Hybrid'],
  'Nissan Altima':['Altima'],
  'Toyota Prius':['Prius','Prius Hybrid','Prius Prime','Prius Plug-In','Prius Plug-In Hybrid','Prius Phev','Prius Prime Phev'],
  'Tesla Model 3':['Model 3']}
nyc={'Toyota Camry':(1138,2704,900),'Toyota RAV4':(1437,1751,800),
     'Toyota Sienna':(1080,1881,1242),'Toyota Grand Highlander':(620,508,878),
     'Toyota Highlander':(682,368,283),'Honda CR-V':(417,437,490),
     'Tesla Model Y':(342,198,403),'Chevrolet Suburban':(490,765,1028)}
def read():
    f=here/'chicago-2026-10.csv'
    if '--refresh' in sys.argv:
        raw=urlopen(url,timeout=35).read()
        assert raw.startswith(b'"make","model","year","vehicles","trips"')
        f.write_bytes(raw)
    with f.open(encoding='utf-8-sig',newline='') as fh:
        rows=list(csv.DictReader(fh))
    assert 0<len(rows)<20000
    mapping={(name.split()[0],m):name for name,l in variants.items() for m in l}
    assert len(mapping)==sum(map(len,variants.values()))
    groups=defaultdict(Counter)
    for row in rows:
        assert row['year'] in ('2024','2025','2026')
        key=mapping.get((row['make'],row['model']),'Other')
        groups[key][row['year']]+=int(row['vehicles'])
        groups[key]['vehicles']+=int(row['vehicles'])
        groups[key]['trips']+=int(row['trips'])
    return groups

if __name__=='__main__':
    g=read()
    total=sum(c['vehicles'] for c in g.values())
    trips=sum(c['trips'] for c in g.values())
    print(total,trips)
    with (here/'markets.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        w.writerow(['Family','Chicago MY24','Chicago MY25','Chicago MY26','Active records','Active share %','Trips','Trip share %','NYC FHV MY24','NYC FHV MY25','NYC FHV MY26','NYC total if sampled'])
        for key,c in sorted(g.items(),key=lambda x:(x[0]=='Other',-x[1]['vehicles'])):
            n=c['vehicles']
            d=[key,c['2024'],c['2025'],c['2026'],n,round(100*n/total,2),c['trips'],round(100*c['trips']/trips,2)]
            w.writerow(d+list(nyc.get(key,('','','')))+[sum(nyc[key]) if key in nyc else ''])
    for name,seq in [('Camry 25-26 + RAV4 24-25',[('Toyota Camry','56'),('Toyota RAV4','45')]),
                     ('Above plus GH all',[('Toyota Camry','56'),('Toyota RAV4','45'),('Toyota Grand Highlander','456')]),
                     ('Four common Toyota families',[(k,'456') for k in list(nyc)[:4]]),
                     ('Five Toyota families',[(k,'456') for k in list(nyc)[:5]])]:
        n=sum(g[k]['202'+y] for k,years in seq for y in years)
        m=sum(nyc[k][int(y)-4] for k,years in seq for y in years)
        print(name,n,round(100*n/total,2),m,round(100*m/(104845*.311),2))
