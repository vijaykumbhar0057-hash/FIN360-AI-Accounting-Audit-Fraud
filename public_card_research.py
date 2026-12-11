"""Optional ULB/Worldline creditcard.csv, not bundled. Chronological holdout.
No synthetic fallback. User supplies original schema Time,V1..V28,Amount,Class.
"""
from pathlib import Path
import argparse,csv,math,random,json,hashlib,statistics
from pipeline import fit_model,percentile
FEATURES=[f'V{i}' for i in range(1,29)]+['Amount']
def research(path,out):
    path=Path(path);data=[];last=-math.inf;digest=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):digest.update(chunk)
    with path.open(encoding='utf-8-sig',newline='') as f:
        rdr=csv.DictReader(f)
        if not set(['Time','Class']+FEATURES)<=set(rdr.fieldnames or []):raise ValueError('Expected original ULB creditcard.csv including Time and Class')
        for i,r in enumerate(rdr):
            t=float(r['Time']);label=float(r['Class']);v=[float(r[k]) for k in FEATURES]
            if not all(math.isfinite(x) for x in [t,label]+v) or label not in (0,1) or v[-1]<0 or t<last:raise ValueError(f'Invalid or unsorted row {i+2}')
            last=t;v[-1]=math.log1p(v[-1]);data.append((t,v,int(label)))
    if len(data)<100:raise ValueError('Too few rows')
    a=int(len(data)*.6);b=int(len(data)*.8)
    # Move equal-time records to earlier segment to avoid same-timestamp cross-boundary split.
    while a<len(data) and data[a][0]==data[a-1][0]:a+=1
    b=max(b,a+1)
    while b<len(data) and data[b][0]==data[b-1][0]:b+=1
    if not 0<a<b<len(data):raise ValueError('Insufficient distinct timestamps')
    train,val,test=data[:a],data[a:b],data[b:];rng=random.Random(3608)
    normal=[v for t,v,y in train if y==0];cal=[v for t,v,y in val if y==0]
    if len(normal)<3 or not cal:raise ValueError('Insufficient non-fraud training/calibration data')
    model=fit_model(rng.sample(normal,min(5000,len(normal))),3);th=percentile([model(x) for x in rng.sample(cal,min(5000,len(cal)))],.95)
    tp=tn=fp=fn=0
    for t,v,y in test:
        p=int(model(v)>th)
        if y and p:tp+=1
        elif y:fn+=1
        elif p:fp+=1
        else:tn+=1
    outdata=dict(source='ULB/Worldline credit card fraud, September 2013; https://www.openml.org/search?id=1597&type=data',sha256=digest.hexdigest(),rows=len(data),positive_labels=sum(y for _,_,y in data),train=len(train),validation=len(val),test=len(test),train_normals_used=min(5000,len(normal)),calibration_normals_used=min(5000,len(cal)),threshold=th,tp=tp,tn=tn,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else 0,recall=tp/(tp+fn) if tp+fn else 0,baseline_accuracy=(tn+fp)/len(test),limitations='Anonymized historical card payments; not accounting entries, current fraud rates or a production model. File supplied by user; hash records exact bytes but does not authenticate origin.')
    Path(out).write_text(json.dumps(outdata,indent=2));print(json.dumps(outdata,indent=2));return outdata
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--file',type=Path,required=True);args=ap.parse_args();root=Path(__file__).resolve().parent;(root/'output').mkdir(exist_ok=True);research(args.file,root/'output/public_card_research.json')
