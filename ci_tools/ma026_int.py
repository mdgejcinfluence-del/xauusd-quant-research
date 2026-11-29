#!/usr/bin/env python3
"""MA-026 (CI, gele seq588): SEL-INT1 = REF-A, entree refusee si vol60>Q75
mars-sept ET retournement signe 3min>Q75 mars-sept. Validation
retrospective inversee janvier-fevrier."""
import hashlib, json, pathlib, sys, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma023_backtest import dans_fenetre
OUT = pathlib.Path('docs/checkpoints/MA_026'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]
def sha256(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<22), b''): h.update(b)
    return h.hexdigest()
def simulate_int(b, seuil_vol, seuil_ret):
    mid=(b.bid+b.ask)/2; ret30=(mid/mid.shift(30)-1)*10000; ret3=(mid/mid.shift(3)-1)*10000
    vol60=(np.log(mid/mid.shift(1))*10000).rolling(60).std()
    paniers,cur,refuses=[],None,0
    for i in range(61,len(b)):
        t=b.index[i]; pb,pa=float(b.bid.iloc[i]),float(b.ask.iloc[i]); mm=(pb+pa)/2
        if (t-b.index[i-1]).total_seconds()>600:
            if cur is not None:
                s0=cur['signe']; w0=sum(p for p,_ in cur['pos'])/len(cur['pos']); m0=float(mid.iloc[i-1])
                cur.update({'fin':None,'pnl_bp':float(s0*(m0/w0-1)*10000),'ouvert':1,'stop':False}); paniers.append(cur); cur=None
            continue
        if cur is not None:
            s=cur['signe']; w=sum(p for p,_ in cur['pos'])/len(cur['pos']); fl=s*(mm/w-1)*10000; cur['dd']=min(cur['dd'],fl)
            gain=s*((pb if s>0 else pa)/w-1)*10000
            if gain>=3.7:
                cur.update({'fin':str(t),'pnl_bp':float(gain),'ouvert':0,'stop':False}); paniers.append(cur); cur=None; continue
            if len(cur['pos'])<14:
                d=cur['pos'][-1][0]
                if -s*(mm/d-1)*10000>=7.8: cur['pos'].append((pa if s>0 else pb,t))
            continue
        if not dans_fenetre(t): continue
        r30,r3=ret30.iloc[i],ret3.iloc[i]
        if pd.isna(r30) or pd.isna(r3): continue
        s=0
        if r30<=-15 and r3>=0: s=1
        elif r30>=15 and r3<=0: s=-1
        if s:
            if float(vol60.iloc[i])>seuil_vol and s*float(r3)>seuil_ret: refuses+=1; continue
            cur={'debut':str(t),'signe':s,'pos':[(pa if s>0 else pb,t)],'dd':0.0}
    if cur is not None:
        s=cur['signe']; w=sum(p for p,_ in cur['pos'])/len(cur['pos']); mm=float(mid.iloc[-1])
        cur.update({'fin':None,'pnl_bp':float(s*(mm/w-1)*10000),'ouvert':1,'stop':False}); paniers.append(cur)
    return paniers,refuses
def resume(p):
    return {'paniers':len(p),'ouverts':int(sum(x['ouvert'] for x in p)),'pnl_total_bp':float(sum(x['pnl_bp'] for x in p)),
            'dd_flottant_min_bp':float(min(x['dd'] for x in p)),'dangereux_moins100':int(sum(x['dd']<-100 for x in p)),
            'positions_totales':int(sum(len(x['pos']) for x in p))}
def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api=KaggleApi(); api.authenticate()
    man={f['file']:f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames=[]
    for nom in PARTS:
        tmp=pathlib.Path('/tmp/ma026'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(man[nom]['dataset'],nom,path=str(tmp),force=True,quiet=True)
        cible=None
        for c in list(tmp.glob(nom+'*')):
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(nom): cible=p
        assert sha256(cible)==man[nom]['sha256_source'], nom
        frames.append(pd.read_parquet(cible)[['timestamp_utc','bid','ask']]); cible.unlink(); print(nom,'SHA OK',flush=True)
    df=pd.concat(frames).sort_values('timestamp_utc'); df['timestamp_utc']=pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    df=df[(df.timestamp_utc>='2026-01-01')&(df.timestamp_utc<'2026-10-01')]
    bars=pd.DataFrame({'bid':df.set_index('timestamp_utc').bid.resample('1min').last(),'ask':df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    feat=pd.read_csv('docs/checkpoints/MA_024/REF_A_BASKET_FEATURES.csv')
    sv=float(feat.vol60_bp.quantile(.75)); sr=float((feat.ret3_signe).quantile(.75))
    res={'seuil_vol60_bp':sv,'seuil_ret3_signe_bp':sr}
    for nom,b in (('jan_fev',bars[bars.index<'2026-03-01']),('mars_sept_descriptif',bars[bars.index>='2026-03-01'])):
        p,ref=simulate_int(b,sv,sr); r=resume(p); r['entrees_refusees']=ref; res[nom]=r
        pd.DataFrame([{**{k:v for k,v in x.items() if k!='pos'},'n_positions':len(x['pos'])} for x in p]).to_csv(OUT/f'PANIERS_SEL_INT1_{nom}.csv',index=False)
    (OUT/'SEL_INT1_SUMMARY.json').write_text(json.dumps(res,indent=1)); print(json.dumps(res,indent=1),flush=True)
if __name__=='__main__': main()
