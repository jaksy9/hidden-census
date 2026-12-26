"""Draws the three maps of China beside HYDE (china_maps.png). Needs the borders of Zheng and Wu (2026) in zw/s and the tables china_map_YEAR.csv."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt, shapely, ground
from matplotlib.collections import PatchCollection
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Patch
from matplotlib.colors import LogNorm, BoundaryNorm, ListedColormap
plt.rcParams.update({'font.size':10.5,'hatch.linewidth':.4,'axes.spines.left':False,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.bottom':False,'savefig.bbox':'tight'})
R=ground.read('ResearchArea'); R['PrefID']=R.PrefID.astype(int); Y=(1102,1393,1820); Q={y:pd.read_csv(f'china_map_{y}.csv').set_index('id') for y in Y}; SH={}
for y in Y:
    r=R[R.YEAR==('1102AD' if y==1102 else '1820AD')]; SH[y]=r if y==1102 else r[r.ProvNAM.str.contains('Prov|Gui Zhou')&~r.PrefNAM.str.contains('Island')]
def patch(g):
    g=shapely.simplify(g,4000); v=[];c=[]
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type!='Polygon' or p.area<3e7: continue
        for r in [p.exterior,*p.interiors]: a=np.array(r.coords); v.append(a); c+=[Path.MOVETO]+[Path.LINETO]*(len(a)-2)+[Path.CLOSEPOLY]
    return PathPatch(Path(np.concatenate(v),c)) if v else None
nd=LogNorm(1,500); cd=plt.get_cmap('YlGnBu'); cr=plt.get_cmap('PuOr_r'); rc=[cr(v) for v in(.06,.2,.33,.67,.8,.94)]; nr=BoundaryNorm([1/8,1/4,1/2,1,2,4,8],6)
def draw(ax,y,kind):
    P=[];fc=[]
    for i,g in zip(SH[y].PrefID,SH[y].geom):
        p=patch(g); j=68 if y==1102 and i==52 else i
        if p is None: continue
        P.append(p)
        if j not in Q[y].index: fc.append('#E3E3E3'); continue
        r=Q[y].loc[j]
        if kind=='against': fc.append('white' if r.low<=r.hyde_people<=r.high else rc[int(nr(np.clip(r.hyde_people/r.people,.126,7.99)))])
        else: fc.append(cd(nd(max(r[kind]/r.land_km2,1))))
        if kind=='people' and r.source=='estimated': ax.add_patch(PathPatch(p.get_path(),facecolor='none',edgecolor='#333333',hatch='....',lw=0,zorder=3))
    ax.add_collection(PatchCollection(P,facecolors=fc,edgecolors='#8A8A8A',linewidths=.25)); ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect('equal'); ax.set_xlim(*XL); ax.set_ylim(*YL)
B=np.array([p.bounds for y in Y for g in SH[y].geom for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>3e9]); XL=(B[:,0].min()-5e4,B[:,2].max()+5e4); YL=(B[:,1].min()-5e4,B[:,3].max()+5e4)
fig,ax=plt.subplots(3,3,figsize=(11,11.3)); fig.subplots_adjust(left=.035,right=.995,top=.965,bottom=.115,wspace=.02,hspace=.03)
for r,y in enumerate(Y):
    for c,k in enumerate(('people','hyde_people','against')): draw(ax[r,c],y,k)
    t,h=Q[y].people/Q[y].people.sum(),Q[y].hyde_people/Q[y].hyde_people.sum(); T=np.quantile(np.load(f'worlds_{y}.npy').sum(1),[.1,.9])/1e6; ax[r,0].set_ylabel(f'Around {y}',fontsize=12)
    for c,s in enumerate((f'{Q[y].people.sum()/1e6:.0f} million\n({T[0]:.0f} to {T[1]:.0f})',f'{Q[y].hyde_people.sum()/1e6:.0f} million',f'{50*np.abs(t-h).sum():.0f} % in the\nwrong prefecture')): ax[r,c].text(.02,.015,s,transform=ax[r,c].transAxes)
for a,t in zip(ax[0],('Our estimate','HYDE','HYDE against our estimate')): a.set_title(t,loc='left',fontsize=12)
k=fig.colorbar(plt.cm.ScalarMappable(nd,cd),cax=fig.add_axes([.06,.075,.5,.014]),orientation='horizontal',extend='both',label='People per km²'); k.set_ticks([1,3,10,30,100,300],labels=['1','3','10','30','100','300']); k.minorticks_off()
k=fig.colorbar(plt.cm.ScalarMappable(nr,ListedColormap(rc)),cax=fig.add_axes([.69,.075,.27,.014]),orientation='horizontal',label='HYDE has fewer (left) or more (right) people'); k.set_ticks([.25,.5,1,2,4],labels=['¼','½','same','2×','4×'])
fig.legend(handles=[Patch(facecolor='#CFE8C8',edgecolor='#333333',hatch='....',lw=0,label='no count, filled in from the neighbours'),Patch(facecolor='#E3E3E3',label='no estimate')],loc='lower left',bbox_to_anchor=(.055,0),ncols=2,frameon=False)
fig.legend(handles=[Patch(facecolor='white',edgecolor='#8A8A8A',label='inside our 80 % range')],loc='lower left',bbox_to_anchor=(.685,0),frameon=False); fig.savefig('china_maps.png',dpi=170)
