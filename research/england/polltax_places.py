"""Puts the villages of the poll tax of 1377 on the map: Wiltshire (529 receipts, Victoria County History, Wiltshire 4, british-history.ac.uk/vch/wilts/vol4/pp304-313, saved as bho/wilts.html) and Leicestershire (Victoria County History, Leicestershire 3, table II, pages 163 to 165, typed into leicestershire_1377.csv: hundred, raw, n). Both tables are under copyright, so they are not in this repository. Writes WW.pkl and LW.pkl."""
import os,re,html,difflib,numpy as np,pandas as pd
D=os.environ.get('ENGLAND','./'); O=pd.read_pickle(D+'O.pkl'); P=pd.read_pickle(D+'P.pkl')
def norm(s):
    s=s.lower().replace('st.','st').replace('&','and'); s=re.sub(r"[^a-z ]",' ',s); return re.sub(r'\s+',' ',s).strip()
def variants(raw):
    """'*Dean, West (in Alderbury)' gives the names to look for and the parish"""
    s=re.sub(r'\(fn\.[^)]*\)','',raw).replace('*',''); s=re.sub(r'\[|\]','',s); par=re.findall(r'\((?:both |all )?in ([^),]+)',s); s0=re.sub(r"'",'',re.sub(r'\([^)]*\)','',s).strip(' ,')); v=[]
    for p in [p.strip(' ,') for p in re.split(r'\band\b|\bwith\b|;',s0)]:
        if not p: continue
        m=re.match(r'^([^,]+),\s*(.+)$',p)
        if m: a,b=m[1].strip(),m[2].strip(' ,'); v+=[f'{b} {a}',f'{a} {b}',a]
        else: v.append(p)
    return [norm(x) for x in (re.sub(r'\b(borough|barton|liberty|city)\b','',x).strip() for x in v) if x],[norm(p) for p in par]
def merge(c,r=3500):
    out=[]
    for t in c:
        for i,(q,n) in enumerate(out):
            if np.hypot(q[0]-t[0],q[1]-t[1])<r: out[i]=(((q[0]*n+t[0])/(n+1),(q[1]*n+t[1])/(n+1)),n+1); break
        else: out.append((t,1))
    return [q for q,_ in out]
def gaz(cent,rad,dom):
    o=O[(abs(O.x-cent[0])<rad)&(abs(O.y-cent[1])<rad)]; p=P[(P.countyName==dom)&P.x.notna()]; return pd.DataFrame([(norm(a),x,y) for q in (o,p) for a,x,y in zip(q['name'],q.x,q.y)],columns=['k','x','y'])
def place(W,cent,rad,dom,man={},out=(),lim=25000):
    """among places of the same name the one nearest to the rest of its hundred; a name not found goes to its parish, else to the middle of its hundred"""
    G=gaz(cent,rad,dom); by=G.groupby('k'); keys=list(dict.fromkeys(G.k)); W=W.reset_index(drop=True).copy(); C=[]
    def look(n):
        if n in by.groups: return merge([tuple(a) for a in by.get_group(n)[['x','y']].values])
        m=[k for k in keys if k.startswith(n+' ') or k.endswith(' '+n)] if len(n)>4 else []
        if m: return merge([tuple(a) for q in m for a in by.get_group(q)[['x','y']].values])
        m=difflib.get_close_matches(n,keys,1,.87); return merge([tuple(a) for a in by.get_group(m[0])[['x','y']].values]) if m else []
    for r in W.raw:
        h=[p for k,p in man.items() if k in r.replace('*','')]
        if h: C.append((h[:1],[])); continue
        if any(o in r for o in out): C.append((None,[])); continue
        v,p=variants(r); C.append((next((q for q in (look(n) for n in v) if q),[]),next((q for q in (look(n) for n in p) if q),[])))
    pos=np.full((len(W),2),np.nan); H=W.hundred.values; hw=np.array(['']*len(W),object); dist=lambda t,a:np.hypot(t[0]-a[0],t[1]-a[1]); near=lambda L,a:min(L,key=lambda t:dist(t,a))
    for i,(c,p) in enumerate(C):
        if c and len(c)==1 and not p: pos[i]=c[0]
    for _ in range(6):
        for i,(c,p) in enumerate(C):
            if c is None: hw[i]='outside'; continue
            j=(H==H[i]); j[i]=False; q=pos[j]; q=q[~np.isnan(q[:,0])]; m=np.median(q,0) if len(q)>1 else np.array(cent)
            if p:
                pp=near(p,m); ok=c and dist(near(c,pp),pp)<9000; pos[i]=near(c,pp) if ok else pp; hw[i]='name' if ok else 'parish'
            elif c:
                t=near(c,m); ok=dist(t,m)<lim or 'Boroughs' in H[i] or len(q)<2; pos[i]=t if ok else np.nan; hw[i]='name' if ok else ''
    W['x'],W['y']=pos.T; W['how']=hw; med=W.groupby('hundred')[['x','y']].transform('median'); g=(W.how==''); W.loc[g,['x','y']]=med[g]; W.loc[g,'how']='middle of the hundred'; return W
def wiltshire():
    s=open(D+'bho/wilts.html',encoding='utf8').read(); H='Boroughs and Liberties'; out=[]
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S):
        c=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
        if len(c)==1 and re.search(r'Hundred|Liberty|Uncertain',c[0]) and 'See' not in c[0]: H=c[0]
        elif len(c)>=3 and not (H=='Uncertain' and '/' not in c[2]):
            v=re.sub(r'[^\d]','',c[1])
            if v and c[0]!='Place': out.append((H.replace(' Hundred',''),c[0],int(v)))
    return pd.DataFrame(out,columns=['hundred','raw','n'])
MAN={'Amesbury Countess': (415500, 141500), 'Rodbourne Cheney': (413500, 186500), 'Haydon Wick': (413200, 188000), 'Blunsdon Gay': (414500, 189500), 'Downton foreign': (418000, 121500), 'Preshute': (417900, 168500), 'Stratford-sub-Castle': (413000, 132500), 'Westbury Leigh': (386300, 150000), 'Boreham': (389000, 144500), 'Eastmanstreet': (399800, 171000), 'Orcheston': (405800, 145500), 'Collingbourne Vallance': (423500, 155000), "Winterslow 'of": (423000, 133000)}
OUT=('Diddenham', 'Farley Hill', 'Hinton Hatch', 'Sheepbridge')   # detached parts of Wiltshire in Berkshire
MANL={'Eaton': (479500, 329000), 'Normanton': (481000, 340500), 'Holwell': (473500, 323600), 'Stormsworth': (458300, 280600), 'Poultney': (449700, 284900), 'Bradgate': (453500, 310300), 'Whittington': (448500, 308500), 'Gopsall': (435300, 306500), 'Woodthorpe': (454300, 317400), 'Newbold': (440200, 318800), 'Coton': (439000, 302300), 'Seal': (429300, 315800), 'Upton': (436300, 299600), 'Normanton Turville': (449000, 298500), 'Normanton le Heath': (437700, 312700), 'Belton': (444700, 320800), 'Cotes': (455300, 320800), 'Tonge': (441900, 323100), 'Whatborough': (476800, 305900), 'Halstead': (474900, 305600), 'Rolleston': (473200, 300300), 'Bagworth': (444900, 308000), 'Newbold Verdon': (444500, 303700), 'Appleby': (431500, 309800), 'Oakthorpe': (432200, 312900)}
if __name__=='__main__':
    W=place(wiltshire(),(405000,157000),52000,'Wiltshire',MAN,OUT); W.to_pickle(D+'WW.pkl')
    L0=pd.read_csv(D+'leicestershire_1377.csv'); L=place(L0,(455000,310000),36000,'Leicestershire')
    for i,r in enumerate(L0.raw):
        if r in MANL: L.loc[i,['x','y']]=MANL[r]; L.loc[i,'how']='name'
    L.to_pickle(D+'LW.pkl')
    for n,q in (('Wiltshire',W),('Leicestershire',L)): print(n,len(q),'places,',q.n.sum(),'taxpayers;',q.groupby('how').n.agg(['size','sum']).to_dict('index'))
