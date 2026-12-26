"""Draws england_maps.png (three years beside HYDE) and england_tests.png from the tables that england_maps.py and england_tests.py wrote."""
import os, pickle, numpy as np, pandas as pd, matplotlib.pyplot as plt, shapely
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Patch
from matplotlib.colors import LogNorm, BoundaryNorm, ListedColormap
plt.rcParams.update({'font.size':10.5,'savefig.bbox':'tight','axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans'}); D=os.environ.get('ENGLAND','./'); Y=(1086,1290,1377); C=pickle.load(open(D+'counties.pkl','rb')); UK,ENG=C['UK'],C['ENG']
Q=pd.read_csv('england_squares.csv'); u,ix=np.unique(Q.sq,return_inverse=True); S=pd.DataFrame(dict(sq=u,km2=np.bincount(ix,Q.km2),x=(u//1000)*1e4,y=(u%1000)*1e4)); T={}
for y in Y:
    W=np.load(f'worlds_{y}.npy'); w=np.zeros((len(W),len(u))); np.add.at(w.T,ix,W.T); S[f'p{y}'],S[f'h{y}']=np.bincount(ix,Q[f'people_{y}']),np.bincount(ix,Q[f'hyde_{y}']); S[f'l{y}'],S[f'u{y}']=np.quantile(w,[.1,.9],axis=0); T[y]=np.quantile(W.sum(1),[.1,.9])/1e6
S=S[S.km2>=10]; parts=lambda g:g.geoms if hasattr(g,'geoms') else [g]; land=shapely.unary_union([shapely.simplify(UK[n],600) for n in ENG])
def patch(g):
    v=[];c=[]
    for p in parts(g):
        if p.geom_type=='Polygon':
            for r in [p.exterior,*p.interiors]: a=np.array(r.coords); v.append(a); c+=[Path.MOVETO]+[Path.LINETO]*(len(a)-2)+[Path.CLOSEPOLY]
    return PathPatch(Path(np.concatenate(v),c))
P=[patch(shapely.box(a,b,a+1e4,b+1e4).intersection(land)) for a,b in zip(S.x,S.y)]; L=[np.array(p.exterior.coords) for n in ENG for p in parts(shapely.simplify(UK[n],800)) if p.area>2e7]
nd=LogNorm(2,200); cd=plt.get_cmap('YlGnBu'); cr=plt.get_cmap('PuOr_r'); rc=[cr(v) for v in(.06,.2,.33,.67,.8,.94)]; nr=BoundaryNorm([1/8,1/4,1/2,1,2,4,8],6); f=lambda v:v/v.sum()
fig,ax=plt.subplots(3,3,figsize=(10,13.2)); fig.subplots_adjust(left=.035,right=.995,top=.972,bottom=.095,wspace=0,hspace=.02)
for r,(y,t) in enumerate(zip(Y,('Domesday Book','before the Black Death','after the Black Death'))):
    p,h=S[f'p{y}'],S[f'h{y}']; inside=(h>=S[f'l{y}'])&(h<=S[f'u{y}']); c=Q.groupby('county')[[f'people_{y}',f'hyde_{y}']].sum(); wrong=50*abs(f(c.iloc[:,0])-f(c.iloc[:,1])).sum()
    col=[[cd(nd(max(v,2))) for v in p/S.km2],[cd(nd(max(v,2))) for v in h/S.km2],['white' if i else rc[int(nr(v))] for i,v in zip(inside,np.clip(h/p,.126,7.99))]]; txt=(f'{c.iloc[:,0].sum()/1e6:.1f} million\n({T[y][0]:.1f} to {T[y][1]:.1f})',f'{c.iloc[:,1].sum()/1e6:.1f} million',f'{wrong:.0f} % in the\nwrong county')
    for a,k,s,n in zip(ax[r],col,txt,range(3)):
        a.add_collection(PatchCollection(P,facecolors=k,edgecolors=k if n<2 else '#D5D5D5',linewidths=.2)); a.add_collection(LineCollection(L,colors='#666666',linewidths=.4)); a.set(xlim=(8e4,6.6e5),ylim=(0,6.6e5),xticks=[],yticks=[],aspect='equal'); a.spines[:].set_visible(False); a.text(.02,.95,s,transform=a.transAxes,va='top')
    ax[r,0].set_ylabel(f'Around {y}, {t}',fontsize=12)
for a,t in zip(ax[0],('Our estimate','HYDE','HYDE against our estimate')): a.set_title(t,loc='left',fontsize=12)
k=fig.colorbar(plt.cm.ScalarMappable(nd,cd),cax=fig.add_axes([.06,.062,.5,.012]),orientation='horizontal',extend='both',label='People per km²'); k.set_ticks([2,5,10,20,50,100,200],labels=['2','5','10','20','50','100','200']); k.minorticks_off()
k=fig.colorbar(plt.cm.ScalarMappable(nr,ListedColormap(rc)),cax=fig.add_axes([.7,.062,.27,.012]),orientation='horizontal',label='HYDE has fewer (left) or more (right) people'); k.set_ticks([.25,.5,1,2,4],labels=['¼','½','same','2×','4×'])
fig.legend(handles=[Patch(facecolor='white',edgecolor='#8A8A8A',label='inside our 80 % range')],loc='lower left',bbox_to_anchor=(.69,0),frameon=False); fig.savefig('england_maps.png',dpi=170); plt.close(fig)
B=pd.read_csv('england_tests.csv'); G=[('A whole county is hidden','county',{'1290 hidden':{'bridge from 1086 and 1377':'from 1086 and 1377','neighbours':'from the neighbours','HYDE 1300':'HYDE'},'1377 hidden':{'bridge from 1290 and 1600':'from 1290 and 1600','neighbours':'from the neighbours','HYDE 1400':'HYDE'}}),('Only the county total is known\n(checked with the villages of 1377)','10 km square',{f'inside {c}':{'mix: a third each of Domesday, villages of today, even':'our mix','spread evenly':'spread evenly','Domesday 1086':'Domesday 1086 alone','HYDE 1400':'HYDE'} for c in ('Wiltshire','Leicestershire')})]
fig,ax=plt.subplots(1,2,figsize=(9.5,4.1),gridspec_kw=dict(wspace=.62)); fig.subplots_adjust(left=.19,right=.985,top=.8,bottom=.14)
for a,(t,w,g) in zip(ax,G):
    y=0; tk=[]; tl=[]
    for n,ms in g.items():
        a.text(.5,y-.66,n.replace('inside ',''),va='center',color='#333333')
        for me,lab in ms.items():
            q=B[(B.wrong==w)&(B.test==n)&(B.method==me)].iloc[0]; a.barh(y,q.percent,height=.66,color='#C2571A' if lab=='HYDE' else '#1F6FA8' if w=='county' or lab=='our mix' else '#9A9A9A'); a.plot([q.low90,q.high90],[y,y],color='#222222',lw=1.1); a.text(q.high90+.6,y,f'{q.percent:.0f} %',va='center',fontsize=9.5); tk.append(y); tl.append(lab); y+=1
        y+=1.05
    a.set_yticks(tk,labels=tl); a.set(xlim=(0,33),ylim=(y-1.4,-1.1),xlabel=f'People in the wrong {w} (%)'); a.set_title(t,loc='left',fontsize=12); a.tick_params(axis='y',length=0)
fig.savefig('england_tests.png',dpi=170)
