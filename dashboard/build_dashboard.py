"""Build an offline dashboard using only the Python standard library."""
from pathlib import Path
import csv, json
ROOT = Path(__file__).resolve().parents[1]
def rows(name):
    with (ROOT/'data'/'processed'/name).open(encoding='utf-8-sig') as f:
        return [{k: (int(v) if k=='Year' else v if k in ('Region','Indicator') else float(v) if v and v.lower()!='nan' else None) for k,v in r.items()} for r in csv.DictReader(f)]
data=rows('main.csv'); national=rows('education_national.csv')
assert len({(r['Region'],r['Year']) for r in data})==len(data), 'Duplicate region/year'
topo=json.loads((ROOT/'notebooks'/'Ukraine-regions.json').read_text())
mapping=dict(zip(['Cherkaska','Chernihivska','Chernivetska','Dnipropetrovska','Donetska','Ivano-Frankivska','Kharkivska','Khersonska','Khmelnytska','Kirovohradska','Kyiv','Kyivska','Luhanska','Lvivska','Mykolaivska','Odeska','Poltavska','Rivnenska','Sumska','Ternopilska','Vinnytska','Volynska','Zakarpatska','Zaporizka','Zhytomyrska'],['Cherkasy','Chernihiv','Chernivtsi',"Dnipropetrovs'k","Donets'k","Ivano-Frankivs'k",'Kharkiv','Kherson',"Khmel'nyts'kyy",'Kirovohrad','Kiev City','Kiev',"Luhans'k","L'viv",'Mykolayiv','Odessa','Poltava','Rivne','Sumy',"Ternopil'",'Vinnytsya','Volyn','Transcarpathia','Zaporizhzhya','Zhytomyr']))
reverse={v:k for k,v in mapping.items()}
# Decode TopoJSON delta-encoded arcs, retaining holes and multipolygons.
arcs=[]
for a in topo['arcs']:
    x=y=0; points=[]
    for dx,dy in a:
        x+=dx;y+=dy
        points.append([x*topo['transform']['scale'][0]+topo['transform']['translate'][0],y*topo['transform']['scale'][1]+topo['transform']['translate'][1]])
    arcs.append(points)
def ring(ids):
    result=[]
    for i in ids:
        part=arcs[i] if i>=0 else arcs[~i][::-1]
        result.extend(part if not result else part[1:])
    return result
features=[]
for g in topo['objects']['UKR_adm1']['geometries']:
    polys=[g['arcs']] if g['type']=='Polygon' else g['arcs']
    features.append(dict(name=g['properties']['NAME_1'],region=reverse.get(g['properties']['NAME_1']),polygons=[[ring(r) for r in poly] for poly in polys]))
assert set(mapping)=={r['Region'] for r in data}
payload=json.dumps(dict(data=data,national=national,features=features),allow_nan=False).replace('</','<\\/')
template=(ROOT/'dashboard'/'template.html').read_text()
out=ROOT/'dashboard'/'ukraine_education_dashboard_melis.html'
out.write_text(template.replace('__DATA__',payload),encoding='utf-8')
print(f'Created {out}')
