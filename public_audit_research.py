"""Optional UCI475 public audit-risk benchmark. No silent synthetic fallback."""
import argparse,csv,io,json,hashlib,urllib.request,zipfile,random,math
from pathlib import Path
from pipeline import fit_model,percentile
URL='https://archive.ics.uci.edu/static/public/475/audit+data.zip'
FEATURES=['PARA_A','PARA_B','numbers','Money_Value']
def read_data(path):
    data=Path(path).read_bytes()
    if zipfile.is_zipfile(io.BytesIO(data)):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=[n for n in z.namelist() if n.endswith('/audit_risk.csv') or n=='audit_risk.csv']
            if len(names)!=1:raise ValueError('Expected one audit_risk.csv')
            raw=z.read(names[0])
    else:raw=data
    rs=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))));out=[];skipped=0
    if not rs or not set(FEATURES+['Risk'])<=set(rs[0]):raise ValueError('Unexpected UCI schema; provide official audit_risk.csv')
    for row in rs:
        try:
            x=[math.log1p(float(row[k])) for k in FEATURES];y=float(row['Risk'])
            if not all(math.isfinite(v) for v in x) or y not in (0,1):raise ValueError()
            out.append((x,int(y)))
        except (ValueError,TypeError):skipped+=1
    if len(out)<100:raise ValueError('Too few valid records')
    return out,skipped,hashlib.sha256(data).hexdigest(),len(rs)
def research(path,out):
    data,skipped,digest,raw_count=read_data(path);rng=random.Random(3608);groups=[[],[],[]]
    for label in (0,1):
        sample=[r for r in data if r[1]==label];rng.shuffle(sample);n=len(sample);a=int(.6*n);b=int(.8*n)
        for group,part in zip(groups,[sample[:a],sample[a:b],sample[b:]]):group.extend(part)
    train,val,test=groups;model=fit_model([x for x,y in train if y==0],3);thr=percentile([model(x) for x,y in val if y==0],.95);pairs=[(y,int(model(x)>thr)) for x,y in test];tp=sum(a==b==1 for a,b in pairs);tn=sum(a==b==0 for a,b in pairs);fp=sum(a==0 and b==1 for a,b in pairs);fn=sum(a==1 and b==0 for a,b in pairs)
    result=dict(source='Hooda (2018), UCI 475, https://doi.org/10.24432/C5930Q, CC BY 4.0',sha256=digest,raw_count=raw_count,complete_cases=len(data),excluded_missing_or_invalid=skipped,features=FEATURES,train=len(train),validation=len(val),test=len(test),threshold=thr,tp=tp,tn=tn,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else 0,recall=tp/(tp+fn) if tp+fn else 0,limitations='Retrospective random split; source risk label is not proven fraud; audit-derived features may embed contemporaneous information; not prospective validation.')
    Path(out).parent.mkdir(parents=True,exist_ok=True);Path(out).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--file',type=Path);ap.add_argument('--download',action='store_true');args=ap.parse_args();root=Path(__file__).resolve().parent;path=args.file or root/'data/uci_audit.zip'
    if args.download:
        try:
            with urllib.request.urlopen(URL,timeout=60) as response:blob=response.read(2_000_001)
            if len(blob)>2_000_000 or not zipfile.is_zipfile(io.BytesIO(blob)):raise ValueError('Unexpected download')
            path.write_bytes(blob)
        except Exception as e:raise SystemExit('Download failed; obtain audit_risk.csv from official UCI page, then use --file. '+str(e))
    if not path.exists():raise SystemExit('No genuine source file. Use --download or --file. No substitute generated.')
    research(path,root/'output/public_audit_research.json')
