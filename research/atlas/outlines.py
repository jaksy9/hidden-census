import shapefile, shapely, numpy as np, pickle
from shapely.geometry import shape, box
r=shapefile.Reader('/home/claude/night/data/ext/natural-earth-vector/10m_cultural/ne_10m_admin_0_countries.shp',encoding='utf-8'); o={}
for a,b in (('EU',(-25,34,62,72)),('EA',(73,17,147,54.5))):
    bx=box(*b); g=shapely.union_all([shapely.make_valid(shape(s.__geo_interface__)).intersection(bx) for s in r.shapes() if s.bbox[0]<b[2] and s.bbox[2]>b[0] and s.bbox[1]<b[3] and s.bbox[3]>b[1]]); g=g.simplify(.08); L=[]
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type=='Polygon' and p.area>.15:
            L.append(np.array(p.exterior.coords)); L+=[np.array(i.coords) for i in p.interiors if shapely.Polygon(i).area>1]
    o[a]=L; print(a,len(L),sum(map(len,L)))
pickle.dump(o,open('/home/claude/night/atlas/build/outlines.pkl','wb'))
