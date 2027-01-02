# ano exato: represas do NID dentro da bacia do medidor (poligonos GAGES-II, Albers), teste unico da emenda 3h06
import zipfile,io,struct,numpy as np,pandas as pd,sys
sys.path.insert(0,'.');from causa import D,hy,ba,S
# lista de rios congelada (mesma regra de causa2)
W=D[D.ano>=1950].sort_values('ano');L={}
for s,v in W.groupby('s'):
    a=v.ano.values;zz=v.z.values
    if zz.sum()<3 or len(a)<25:continue
    u=a[zz].max();dep=(a>u).sum()
    if dep>=12 and zz[a<=u].mean()>=.3:L[s]=(u,a.min())
print('rios',len(L))
N=pd.read_csv('dados/nid.csv',skiprows=1,low_memory=False);N=N.drop_duplicates('NID ID')
N['ano']=pd.to_numeric(N['Year Completed'],errors='coerce');c=[x for x in N.columns if 'Storage' in x and 'Normal' in x][0];N['st']=pd.to_numeric(N[c],errors='coerce').fillna(pd.to_numeric(N['NID Storage (Acre-Ft)'],errors='coerce'));N=N[N.Latitude.between(24,50)&N.Longitude.between(-126,-66)&N.ano.notna()&(N.st>0)]
# Albers NAD83 (esfera GRS80 autalica ~ erro < 1 km)
e2=.00669438;e=e2**.5;A=6378137.
q=lambda f:(1-e2)*(np.sin(f)/(1-e2*np.sin(f)**2)-np.log((1-e*np.sin(f))/(1+e*np.sin(f)))/(2*e));mm=lambda f:np.cos(f)/np.sqrt(1-e2*np.sin(f)**2)
f1,f2,f0,l0=np.radians([29.5,45.5,23,-96]);n=(mm(f1)**2-mm(f2)**2)/(q(f2)-q(f1));C=mm(f1)**2+n*q(f1);r0=A*np.sqrt(C-n*q(f0))/n
la,lo=np.radians(N.Latitude.values),np.radians(N.Longitude.values);r=A*np.sqrt(C-n*q(la))/n;th=n*(lo-l0);px,py=r*np.sin(th),r0-r*np.cos(th)
def dbf(b):
    nr,hl,rl=struct.unpack('<IHH',b[4:12]);F=[];p=32;o=1
    while b[p]!=13:F.append((b[p:p+11].split(b'\0')[0].decode(),o,b[p+16]));o+=b[p+16];p+=32
    return [{k:b[hl+i*rl+o:hl+i*rl+o+w].decode('latin1').strip() for k,o,w in F} for i in range(nr)]
def dentro(pts,an): # par-impar com todos os aneis
    I=np.zeros(len(pts),bool)
    for a in an:
        x,y=a[:,0],a[:,1];x2,y2=np.roll(x,-1),np.roll(y,-1)
        for k in range(len(pts)):
            X,Y=pts[k];c=(y>Y)!=(y2>Y);I[k]^=(np.sum(X<(x2[c]-x[c])*(Y-y[c])/(y2[c]-y[c])+x[c])%2)==1
    return I
z=zipfile.ZipFile('dados/bac.zip');names=z.namelist();R=[];visto=set()
def proc(z):
    for nshp in [x for x in z.namelist() if x.lower().endswith('.shp')]:
        db=dbf(z.read(nshp[:-4]+'.dbf'));k=[c for c in db[0] if 'GAGE' in c.upper() or 'STAID' in c.upper()][0]
        if not any(d[k].zfill(8) in L for d in db):continue
        b=z.read(nshp);p=100;i=0
        while p<len(b):
            ln=struct.unpack('>I',b[p+4:p+8])[0]*2;s=db[i][k].zfill(8);i+=1
            if s in L and s not in visto:
                visto.add(s);t=b[p+8:p+8+ln];x0,y0,x1,y1=struct.unpack('<4d',t[4:36]);np_,nv=struct.unpack('<2i',t[36:44]);pa=list(struct.unpack(f'<{np_}i',t[44:44+4*np_]))+[nv];V=np.frombuffer(t[44+4*np_:44+4*np_+16*nv],'<f8').reshape(-1,2)
                j=np.flatnonzero((px>=x0)&(px<=x1)&(py>=y0)&(py<=y1))
                if len(j):j=j[dentro(np.c_[px[j],py[j]],[V[a:c_] for a,c_ in zip(pa[:-1],pa[1:])])]
                R.extend((s,N.ano.values[m],N.st.values[m]*1233.48) for m in j)
            p+=8+ln
for nn in names:
    if nn.endswith('.zip'):proc(zipfile.ZipFile(io.BytesIO(z.read(nn))))
if any(x.lower().endswith('.shp') for x in names):proc(z)
print('bacias achadas',len(visto))
R=pd.DataFrame(R,columns=['s','ano','m3']);vol=ba.DRAIN_SQKM*1e6*hy.RUNAVE7100.clip(lower=1)/1000;R['f']=R.m3/R.s.map(vol);R.to_csv('represas_na_bacia.csv',index=False)
g=dam_=zipfile.ZipFile(io.BytesIO(zipfile.ZipFile('dados/g2.zip').read('spreadsheets-in-csv-format.zip')));dg=pd.read_csv(io.BytesIO(g.read('conterm_hydromod_dams.txt')),dtype={'STAID':str}).set_index('STAID').NDAMS_2009
q_=R[R.ano<=2009].groupby('s').size();cc=dg.reindex(list(visto));print('confere com GAGES-II (numero de represas): correlacao',np.corrcoef(q_.reindex(cc.index).fillna(0),cc)[0,1].round(3))
big=R[R.f>.1].sort_values('f').groupby('s').tail(1).set_index('s').ano
T=pd.DataFrame([(s,u,a0,big.get(s,np.nan)) for s,(u,a0) in L.items() if s in visto],columns='s u ini rep'.split());t=T.dropna();print('com represa >10% da vazao',len(t),'de',len(T))
def dentroj(u,d):return ((d>=u-6)&(d<=u+1)).mean()
ob=dentroj(t.u.values,t.rep.values);rg=np.random.default_rng(4);n0=np.array([dentroj(t.u.values,rg.permutation(t.rep.values)) for _ in range(10000)])
print('represa terminada de 6 anos antes a 1 depois do ultimo zero: %d (%.0f%%), acaso %.0f%%, p %.4f'%(ob*len(t),100*ob,100*n0.mean(),(1+(n0>=ob-1e-9).sum())/10001))
print('diferenca ultimo zero - represa:',sorted((t.u-t.rep).astype(int).tolist()))
