import zipfile,io,numpy as np,pandas as pd
z=zipfile.ZipFile('dados/g2.zip');y=zipfile.ZipFile(io.BytesIO(z.read('spreadsheets-in-csv-format.zip')))
r=lambda n:pd.read_csv(io.BytesIO(y.read(n)),dtype={'STAID':str},encoding='latin1').set_index('STAID')
H=[n for n in y.namelist() if n.startswith('conterm_hydro.') or n=='conterm_hydro.txt'];print([n for n in y.namelist() if n.startswith('conterm')])
dam=r('conterm_hydromod_dams.txt');ot=r('conterm_hydromod_other.txt');pp=r('conterm_climate_ppt_annual.txt');hy=r('conterm_hydro.txt');ba=r('conterm_basinid.txt');cl=r('conterm_bas_classif.txt')
m=pd.read_csv(io.BytesIO(zipfile.ZipFile('data/GSIM_metadata.zip').read('GSIM_metadata/GSIM_catalog/GSIM_metadata.csv')),encoding='latin1',low_memory=False)
u=m[m.country=='US'];print(u['reference.db'].value_counts().head(3).to_dict(),u['paired.db'].value_counts().head(3).to_dict())
id_=u.set_index('gsim.no')
def st(a):
    for c,d in(('reference.no','reference.db'),('paired.db.no','paired.db')):
        v=str(a[c]).split('.')[0]
        if v.isdigit() and v.zfill(8) in dam.index:return v.zfill(8)
S=id_.apply(st,axis=1).dropna();print('com GAGES-II',len(S))
D=pd.read_parquet('data/years.parquet').dropna(subset=['min','med']);D=D[D.g.isin(S.index)];D['s']=D.g.map(S);D['z']=D['min']<=.0005
rng=np.random.default_rng(3)
def tab(c,k=3):
    a=D[(D.ano<c)&(D.ano>=c-25)].groupby('s').z.agg(['size','sum']);b=D[(D.ano>=c)&(D.ano<c+25)].groupby('s').z.agg(['size','sum']);x=a.join(b,lsuffix='a',rsuffix='b',how='inner');x=x[(x.sizea>=12)&(x.sizeb>=12)]
    x['seca']=(x.suma==0)&(x.sumb>=k);x['parou']=(x.sumb==0)&(x.suma>=k);x['grupo']=x.suma>=k
    d0,d1=f'pre{c-20}_STOR',f'pre{min(c+10,1990)}_STOR';ru=hy.RUNAVE7100.reindex(x.index).clip(lower=1)
    x['dstor']=(dam[d1]-dam[d0]).reindex(x.index)/ru;x['stor0']=dam[d0].reindex(x.index)/ru
    P=lambda a,b:pp[[f'PPT{y}_AVG' for y in range(a,b)]].reindex(x.index).mean(axis=1)
    x['dp']=100*(P(c,min(c+25,2010))/P(c-25 if c-25>=1950 else 1950,c)-1)
    x['esg']=ot.NPDES_MAJ_DENS.reindex(x.index);x['irr']=ot.PCT_IRRIG_AG.reindex(x.index);x['reg']=ba.HUC02.reindex(x.index).astype(str);x['A']=[int(s[-1])%2==0 for s in x.index];return x
def perm(x,col,y,B=4000):
    v=x[col].astype(float).values;w=x[y].values.astype(float);ob=v[w==1].mean()-v[w==0].mean();g=pd.factorize(x.reg)[0];n=0;n1=w.sum();n0=len(w)-n1
    idx=[np.flatnonzero(g==i) for i in np.unique(g)]
    for _ in range(B):
        q=w.copy()
        for i in idx:q[i]=rng.permutation(w[i])
        t=v[q==1].mean()-v[q==0].mean();n+=abs(t)>=abs(ob)-1e-12
    return ob,(n+1)/(B+1)
if __name__=='__main__':
    for c in(1980,):
        x=tab(c);g=x[x.grupo];print('corte',c,'estacoes',len(x),'secavam',len(g),'pararam',g.parou.sum(),'passaram a secar',x.seca.sum())
        g=g.assign(rep=g.dstor>.1,chuva=g.dp,npd=g.esg>0,irr5=g.irr>2).dropna(subset=['dstor','dp'])
        for lado in(True,False):
            h=g[g.A==lado];p=h[h.parou];q=h[~h.parou];print('metade','A' if lado else 'B',len(p),len(q))
            for v in('rep','chuva','npd','irr5'):
                o,pv=perm(h,v,'parou');print(f'  {v}: pararam {p[v].mean():.2f}  seguiram {q[v].mean():.2f}  dif {o:.2f} p(dentro da regiao) {pv:.4f}')
