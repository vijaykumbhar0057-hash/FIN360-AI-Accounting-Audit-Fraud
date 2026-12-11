"""FIN360 M8. Standard library, integer INR ledger, synthetic control research."""
from pathlib import Path
from datetime import date,timedelta
from collections import Counter,defaultdict
from contextlib import closing
import csv,json,math,random,statistics as st,sqlite3,html,sys
ROOT=Path(__file__).resolve().parent
ACCOUNTS={'Cash':'Asset','Receivables':'Asset','Inventory':'Asset','Equipment':'Asset','Accumulated depreciation':'Contra asset','Loss allowance':'Contra asset','Payables':'Liability','Salary payable':'Liability','Tax payable':'Liability','Contract liability':'Liability','Capital':'Equity','Sales':'Revenue','COGS':'Expense','Salary':'Expense','Rent':'Expense','Depreciation':'Expense','Inventory impairment':'Expense','Credit loss':'Expense','Tax expense':'Expense'}
def read_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def rows(keys,values):return [dict(zip(keys,v)) for v in values]
def percentile(x,q):
    x=sorted(x);i=(len(x)-1)*q;j=int(i);return x[j]+(x[min(j+1,len(x)-1)]-x[j])*(i-j)
def features(r):return [math.log1p(r['invoice_amount']),abs(r['invoice_amount']-r['po_amount'])/max(r['po_amount'],1),abs(r['invoice_amount']-r['grn_amount'])/max(r['grn_amount'],1),r['approval_missing'],r['same_user'],r['duplicate']]
def fit_model(train,k=3):
    if len(train)<k or k<1:raise ValueError('Too few training records')
    cols=list(zip(*train));mu=[st.mean(c) for c in cols];sd=[max(st.pstdev(c),0.05) for c in cols]
    def scale(x):return [(v-m)/s for v,m,s in zip(x,mu,sd)]
    xs=[scale(x) for x in train];centers=[xs[i*len(xs)//k][:] for i in range(k)]
    def dist(x,c):return sum((a-b)**2 for a,b in zip(x,c))
    for _ in range(40):
        groups=[[] for _ in centers]
        for x in xs:groups[min(range(k),key=lambda i:dist(x,centers[i]))].append(x)
        nxt=[[st.mean(v) for v in zip(*g)] if g else centers[i] for i,g in enumerate(groups)]
        if nxt==centers:break
        centers=nxt
    def score(x):return math.sqrt(min(dist(scale(x),c) for c in centers))
    return score

def calculate(root=ROOT):
    root=Path(root);c=json.loads((root/'data/config.json').read_text());rng=random.Random(c['seed']);n=c['invoice_count'];checks=[]
    def check(name,ok,detail=''):
        checks.append(dict(check_name=name,status='PASS' if ok else 'FAIL',detail=detail))
        if not ok:raise ValueError(name+': '+detail)
    check('Fixed educational scope',n==180 and c['k_clusters']==3,'Default 180 invoices per cycle; workbook is fixed snapshot')
    check('Finite nonnegative inputs',all(isinstance(v,(int,float)) and math.isfinite(v) and v>=0 for v in c.values()))
    check('Integer amount and count inputs',all(isinstance(c[k],int) for k in ('seed','opening_capital','equipment_cost','equipment_life','equipment_residual','inventory_write_down','salary_accrual','customer_advance','invoice_count','audit_sample','match_tolerance','k_clusters')))
    check('Rate and life constraints',0<=c['ecl_rate']<=1 and 0<=c['tax_rate']<=1 and c['equipment_life']>0 and c['equipment_residual']<=c['equipment_cost'] and 0<c['audit_sample']<=n)
    hist=[]
    for row in read_csv(root/'data/history.csv'):
        r={k:(v if k in ('period','source_id') else float(v)) for k,v in row.items()};r['operating_ebitda']=r['pbt_pre_exception_pre_associate']+r['finance_cost']+r['da']-r['other_income'];r['cash_after_capex']=r['cfo']-r['capex'];r['dso_proxy']=r['receivables']/r['revenue']*365;r['cash_earnings_gap']=r['pat']-r['cfo'];r['pat_margin']=r['pat']/r['revenue'];hist.append(r)
        check(r['period']+' balance sheet',math.isclose(r['assets'],r['equity']+r['liabilities'],abs_tol=.011));check(r['period']+' PBT bridge',math.isclose(r['pbt'],r['pbt_pre_exception_pre_associate']+r['exceptional']+r['associate'],abs_tol=.011));check(r['period']+' PAT bridge',math.isclose(r['pat'],r['pbt']-r['tax'],abs_tol=.011))
    check('Historical periods',[r['period'] for r in hist]==['FY25','FY26']);a,b=hist
    forensic=rows(['indicator','value','interpretation'],[['Revenue growth (fraction)',b['revenue']/a['revenue']-1,'Retrospective comparison'],['Receivable growth (fraction)',b['receivables']/a['receivables']-1,'Investigate collection and mix'],['Accrual proxy / average assets (fraction)',(b['pat']-b['cfo'])/((a['assets']+b['assets'])/2),'Not fraud proof'],['DSO change days',b['dso_proxy']-a['dso_proxy'],'Closing receivables / annual revenue; not credit-sales DSO'],['FY26 CFO less capex Cr',b['cash_after_capex'],'Simple cash flow proxy']])
    journal=[];cashflows=[];p2p=[];o2c=[];start=date(2025,4,1);end=date(2026,3,31);seq=0
    def post(day,ref,desc,legs,cf=None):
        nonlocal seq
        seq+=1;check(f'JE {seq:04d} balanced',sum(d-cr for _,d,cr in legs)==0 and all(ac in ACCOUNTS and d>=0 and cr>=0 and (d==0)!=(cr==0) for ac,d,cr in legs))
        for ac,d,cr in legs:journal.append(dict(entry_id=f'J{seq:04d}',date=str(day),reference=ref,description=desc,account=ac,debit=d,credit=cr))
        cash=sum(d-cr for ac,d,cr in legs if ac=='Cash')
        if cash:
            if cf not in ('Operating','Investing','Financing'):raise ValueError('Unclassified cash movement')
            cashflows.append(dict(entry_id=f'J{seq:04d}',category=cf,amount=cash))
    def pair(day,ref,desc,dr,cr,amt,cf=None):
        if amt:post(day,ref,desc,[(dr,amt,0),(cr,0,amt)],cf)
    pair(start,'OPEN','Capital introduced','Cash','Capital',c['opening_capital'],'Financing');pair(start,'PPE','Equipment acquired','Equipment','Cash',c['equipment_cost'],'Investing')
    # All purchasing and sales are booked. Exceptions are unresolved control indicators, not assumed losses.
    seen=set()
    for i in range(n):
        day=start+timedelta(days=2*i);vendor=f'VEN{1+i%15:02d}';invoice=f'INV{i+1:04d}';base=rng.randint(18000,65000);amt=base;po=base;grn=base;missing=0;same=0;label=0;kind='normal'
        if i>=90 and i%11==0:amt=base+15000;label=1;kind='price mismatch'
        if i>=90 and i%13==0:grn=0;label=1;kind='missing receipt'
        if i>=90 and i%17==0:missing=1;label=1;kind='missing approval'
        if i>=90 and i%19==0:same=1;label=1;kind='segregation conflict'
        if i>=90 and i%23==0:vendor=p2p[-1]['vendor'];invoice=p2p[-1]['invoice_no'];label=1;kind='duplicate reference'
        dup=int((vendor,invoice) in seen);seen.add((vendor,invoice));paid=round(amt*.7);ref=f'P{i+1:04d}'
        p2p.append(dict(txn_id=ref,date=str(day),vendor=vendor,invoice_no=invoice,invoice_amount=amt,po_amount=po,grn_amount=grn,approval_missing=missing,same_user=same,duplicate=dup,paid=paid,injected_label=label,injection_type=kind,split='train' if i<90 else 'validation' if i<135 else 'test'))
        pair(day,ref,'Supplier invoice','Inventory','Payables',amt);pair(day,ref,'Supplier payment','Payables','Cash',paid,'Operating')
        sale=round(base*.85*1.45);cost=round(base*.85);collected=round(sale*.8);delivery=day+timedelta(days=1 if i>=90 and i%16==0 else 0);due=day+timedelta(days=30);credit_limit=50000
        sref=f'S{i+1:04d}';o2c.append(dict(txn_id=sref,date=str(day),customer=f'CUS{1+i%25:02d}',delivery_date=str(delivery),due_date=str(due),invoice_amount=sale,collected=collected,outstanding=sale-collected,overdue_days=max(0,(end-due).days),credit_limit=credit_limit,cutoff_flag=int(delivery>day),limit_flag=int(sale>credit_limit)))
        # Accounting period unchanged; early invoices flagged for supporting delivery evidence. All deliveries occur before year-end.
        pair(day,sref,'Credit sale','Receivables','Sales',sale);pair(day,sref,'Cost of sale','COGS','Inventory',cost);pair(day,sref,'Collection','Cash','Receivables',collected,'Operating')
    for m in range(12):
        day=start+timedelta(days=30*m);pair(day,'PAYROLL','Salary paid','Salary','Cash',90000,'Operating');pair(day,'RENT','Rent paid','Rent','Cash',25000,'Operating')
    pair(end,'ADV','Unearned customer receipt','Cash','Contract liability',c['customer_advance'],'Operating')
    def balance(ac):return sum(j['debit']-j['credit'] for j in journal if j['account']==ac)
    pre_inventory=balance('Inventory');pre_ar=balance('Receivables');dep=round((c['equipment_cost']-c['equipment_residual'])/c['equipment_life']);ecl=round(pre_ar*c['ecl_rate']);write=c['inventory_write_down']
    check('NRV adjustment bounded',0<=write<=pre_inventory)
    pair(end,'ADJ-NRV','Illustrative NRV write down','Inventory impairment','Inventory',write);pair(end,'ADJ-ECL','Simplified loss allowance','Credit loss','Loss allowance',ecl);pair(end,'ADJ-DEP','Straight line depreciation','Depreciation','Accumulated depreciation',dep);pair(end,'ADJ-SAL','Salary accrued','Salary','Salary payable',c['salary_accrual'])
    pbt=-balance('Sales')-sum(balance(a) for a,t in ACCOUNTS.items() if t=='Expense');tax=round(max(0,pbt)*c['tax_rate']);pair(end,'ADJ-TAX','Illustrative tax provision','Tax expense','Tax payable',tax)
    tb=[]
    for ac,typ in ACCOUNTS.items():
        dr=sum(j['debit'] for j in journal if j['account']==ac);cr=sum(j['credit'] for j in journal if j['account']==ac);tb.append(dict(account=ac,category=typ,debit_total=dr,credit_total=cr,net=dr-cr,closing_debit=max(dr-cr,0),closing_credit=max(cr-dr,0)))
    check('Trial balance',sum(t['net'] for t in tb)==0);revenue=-balance('Sales');expenses=sum(balance(a) for a,t in ACCOUNTS.items() if t=='Expense');pat=revenue-expenses;assets=sum(balance(a) for a,t in ACCOUNTS.items() if t in ('Asset','Contra asset'));liab=-sum(balance(a) for a,t in ACCOUNTS.items() if t=='Liability');equity=-balance('Capital')+pat
    check('Balance sheet identity',assets==liab+equity);check('Profit bridge',pat==pbt-tax);check('Receivables subledger',pre_ar==sum(r['outstanding'] for r in o2c));check('Payables subledger',-balance('Payables')==sum(r['invoice_amount']-r['paid'] for r in p2p));check('Inventory positive',balance('Inventory')>=0)
    cfo=sum(r['amount'] for r in cashflows if r['category']=='Operating');cfi=sum(r['amount'] for r in cashflows if r['category']=='Investing');cff=sum(r['amount'] for r in cashflows if r['category']=='Financing');indirect=pat+dep+ecl+write-pre_ar-pre_inventory-balance('Payables')-balance('Salary payable')-balance('Tax payable')-balance('Contract liability');check('Direct/indirect CFO',cfo==indirect);check('Cash flow reconciliation',cfo+cfi+cff==balance('Cash'))
    check('Closing cash nonnegative',balance('Cash')>=0)
    statements=rows(['section','line_item','amount'],[['P&L','Revenue',revenue]]+[['P&L',a,-balance(a)] for a,t in ACCOUNTS.items() if t=='Expense']+[['P&L','Profit before tax',pbt],['P&L','Profit after tax',pat]]+[['Balance sheet',a,balance(a) if t in ('Asset','Contra asset') else -balance(a)] for a,t in ACCOUNTS.items() if t not in ('Revenue','Expense')]+[['Balance sheet','Retained earnings',pat],['Balance sheet','Total assets',assets],['Balance sheet','Total liabilities',liab],['Balance sheet','Total equity',equity],['Cash flow','Operating',cfo],['Cash flow','Investing',cfi],['Cash flow','Financing',cff],['Cash flow','Closing cash',balance('Cash')]])
    adjustments=rows(['standard','item','amount','scope'],[['Ind AS 2','Inventory write down',write,'Assumed NRV shortfall; no SKU valuation evidence'],['Ind AS 16','Depreciation',dep,'Straight-line full year; no component accounting'],['Ind AS 109','Loss allowance',ecl,'Illustrative flat provision, not calibrated ECL'],['Ind AS 115','Contract liability',c['customer_advance'],'Advance before performance'],['Accrual basis','Salary accrual',c['salary_accrual'],'Unpaid expense'],['Ind AS 12','Tax provision',tax,'Simplified current tax; no deferred tax']])
    exceptions=[]
    for r in p2p:
        flags=[('PO mismatch',abs(r['invoice_amount']-r['po_amount'])>c['match_tolerance']),('GRN mismatch',abs(r['invoice_amount']-r['grn_amount'])>c['match_tolerance']),('Missing approval',r['approval_missing']),('Segregation conflict',r['same_user']),('Duplicate invoice reference',r['duplicate'])]
        r['rule_flags']=sum(bool(v) for _,v in flags)
        for name,flag in flags:
            if flag:exceptions.append(dict(cycle='P2P',txn_id=r['txn_id'],control=name,amount=r['invoice_amount'],status='REVIEW'))
    for r in o2c:
        for name,flag in [('Invoice before delivery',r['cutoff_flag']),('Invoice above limit proxy',r['limit_flag']),('Overdue open balance',r['overdue_days']>0 and r['outstanding']>0)]:
            if flag:exceptions.append(dict(cycle='O2C',txn_id=r['txn_id'],control=name,amount=r['outstanding'] if name=='Overdue open balance' else r['invoice_amount'],status='REVIEW'))
    # invoice population contains bounded generated amounts, so Benford is descriptive only.
    cnt=Counter(int(str(r['invoice_amount'])[0]) for r in p2p);benford=[]
    for d in range(1,10):
        p=math.log10(1+1/d);benford.append(dict(digit=d,observed_count=cnt[d],observed_share=cnt[d]/n,expected_share=p,expected_count=p*n,absolute_gap=abs(cnt[d]/n-p)))
    mad=st.mean(r['absolute_gap'] for r in benford);check('Benford counts sum',sum(cnt.values())==n);check('Benford expected probabilities',math.isclose(sum(r['expected_share'] for r in benford),1))
    train=[r for r in p2p if r['split']=='train'];val=[r for r in p2p if r['split']=='validation'];test=[r for r in p2p if r['split']=='test'];score=fit_model([features(r) for r in train],c['k_clusters']);threshold=percentile([score(features(r)) for r in val if not r['injected_label']],.95)
    scored=[]
    for r in test:
        s=score(features(r));scored.append(dict(txn_id=r['txn_id'],anomaly_score=s,threshold=threshold,predicted_flag=int(s>threshold),actual_injected_label=r['injected_label'],rule_flag=int(r['rule_flags']>0)))
    metrics=[]
    for method,key in [('K-means distance','predicted_flag'),('Control rules','rule_flag'),('Never flag',None)]:
        pairs=[(x['actual_injected_label'],x[key] if key else 0) for x in scored];tp=sum(a==p==1 for a,p in pairs);tn=sum(a==p==0 for a,p in pairs);fp=sum(a==0 and p==1 for a,p in pairs);fn=sum(a==1 and p==0 for a,p in pairs);precision=tp/(tp+fp) if tp+fp else 0;recall=tp/(tp+fn) if tp+fn else 0;metrics.append(dict(method=method,tp=tp,tn=tn,fp=fp,fn=fn,precision=precision,recall=recall,f1=2*precision*recall/(precision+recall) if precision+recall else 0,accuracy=(tp+tn)/len(pairs)))
    check('Train validation test disjoint',len(train)==90 and len(val)==45 and len(test)==45 and not set(r['txn_id'] for r in train)&set(r['txn_id'] for r in test));check('Training clean synthetic sample',not any(r['injected_label'] for r in train));check('ML confusion totals',all(sum(r[k] for k in ('tp','tn','fp','fn'))==len(test) for r in metrics))
    samples=[]
    for method,sel in [('Random',random.Random(c['seed']+1).sample(p2p,c['audit_sample'])),('Risk targeted',sorted(p2p,key=lambda r:(r['rule_flags'],r['invoice_amount']),reverse=True)[:c['audit_sample']])]:
        for r in sel:samples.append(dict(method=method,txn_id=r['txn_id'],amount=r['invoice_amount'],rule_flags=r['rule_flags'],status='REQUEST EVIDENCE'))
    check('Sampling counts',len(samples)==2*c['audit_sample']);sample_summary=[dict(method=m,selected=sum(r['method']==m for r in samples),flagged=sum(r['method']==m and r['rule_flags']>0 for r in samples),sample_value=sum(r['amount'] for r in samples if r['method']==m)) for m in ('Random','Risk targeted')]
    controls=rows(['cycle','risk','control','evidence','status'],[['P2P','Unauthorized or duplicate payment','Three-way match and approval','PO, GRN, invoice, payment bank reference','REVIEW'],['P2P','Conflicting duties','Separate creator and approver','Access matrix and approval log','REVIEW'],['O2C','Premature revenue','Delivery and invoice cut-off','Proof of delivery and contract','REVIEW'],['O2C','Collection risk','Credit limit and ageing','Customer ledger and subsequent cash','REVIEW'],['Close','Misstatement','Reconcile subledgers and trial balance','Signed reconciliations','REVIEW'],['IT','Unauthorized posting','Role access and change logs','Access review, immutable logs','REVIEW']])
    summary=rows(['metric','value'],[['revenue',revenue],['pat',pat],['assets',assets],['liabilities',liab],['equity',equity],['cash',balance('Cash')],['cfo',cfo],['journal_entries',seq],['p2p_invoices',n],['o2c_invoices',n],['p2p_flagged',sum(r['rule_flags']>0 for r in p2p)],['exceptions',len(exceptions)],['benford_mad',mad],['test_records',len(test)],['test_injected',sum(r['injected_label'] for r in test)],['ml_threshold',threshold]])
    ledger=[];running=defaultdict(int)
    for r in sorted(journal,key=lambda x:(x['account'],x['date'],x['entry_id'])):
        running[r['account']]+=r['debit']-r['credit'];ledger.append(dict(**r,running_balance=running[r['account']]))
    check('General ledger closes to trial balance',all(running[t['account']]==t['net'] for t in tb))
    return dict(summary=summary,history=hist,forensic=forensic,journal=journal,ledger=ledger,trial_balance=tb,statements=statements,cashflows=cashflows,adjustments=adjustments,p2p=p2p,o2c=o2c,exceptions=exceptions,benford=benford,ml_scores=scored,ml_metrics=metrics,audit_sample=samples,sample_summary=sample_summary,controls=controls,sources=read_csv(root/'data/sources.csv'),validation=checks)
def run(root=ROOT):
    root=Path(root);tables=calculate(root);out=root/'output';out.mkdir(exist_ok=True);db=out/'fin360_m8.sqlite';db.unlink(missing_ok=True)
    with closing(sqlite3.connect(db)) as con:
        for name,rs in tables.items():
            keys=list(rs[0]);q=lambda x:'"'+x.replace('"','""')+'"';types=['REAL' if any(isinstance(r[k],(int,float)) for r in rs) else 'TEXT' for k in keys]
            con.execute(f'CREATE TABLE {q(name)} ('+','.join(q(k)+' '+t for k,t in zip(keys,types))+')');con.executemany(f'INSERT INTO {q(name)} VALUES ('+','.join('?' for _ in keys)+')',[tuple(r[k] for k in keys) for r in rs]);
            with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rs)
        con.commit()
    sections=[]
    for name,rs in tables.items():
        keys=list(rs[0]);body=''.join('<tr>'+''.join('<td>'+html.escape(f'{v:,.4f}' if isinstance(v,float) else str(v))+'</td>' for v in r.values())+'</tr>' for r in rs[:100]);sections.append(f'<details {"open" if name in ("summary","ml_metrics") else ""}><summary>{name.replace("_"," ").title()} · {len(rs)} rows</summary><div class="scroll"><table><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in keys)+'</tr>'+body+'</table></div><small>First 100 rows; complete CSV available in output.</small></details>')
    sm={r['metric']:r['value'] for r in tables['summary']}
    kpis=''.join(f'<div class="kpi"><small>{label}</small><strong>{value}</strong></div>' for label,value in [('Journal entries',f"{sm['journal_entries']:,}"),('Synthetic PAT | INR',f"{sm['pat']:,}"),('P2P flagged invoices',f"{sm['p2p_flagged']}/{sm['p2p_invoices']}"),('Implementation checks',f"{len(tables['validation'])} passed")])
    bars=''.join(f'<div class="digit"><span>{r["digit"]}</span><div><i style="width:{r["observed_share"]*100/.35:.2f}%"></i><b style="width:{r["expected_share"]*100/.35:.2f}%"></b></div><small>{r["observed_share"]:.1%} / {r["expected_share"]:.1%}</small></div>' for r in tables['benford'])
    overview='<div class="kpis">'+kpis+'</div><section class="chart"><h2>Benford first-digit comparison</h2><p>Blue: observed; teal: theoretical. Bounded synthetic invoice amounts; descriptive only.</p>'+bars+'</section>'
    (out/'dashboard.html').write_text('<!doctype html><meta charset="utf-8"><title>FIN360 M8</title><style>body{font:15px system-ui;background:#0c1727;color:#e4edf7;margin:30px}h1{color:#45d8c3}details{background:#17283e;padding:16px;margin:12px 0;border-radius:8px}summary{cursor:pointer;font-weight:bold}table{border-collapse:collapse;min-width:100%}td,th{padding:8px;border-bottom:1px solid #344861;text-align:left}th{background:#22405b}.scroll{overflow:auto;max-height:440px}small{color:#adc1d6}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:20px 0}.kpi,.chart{background:#17283e;padding:18px;border-radius:8px}.kpi strong{display:block;font-size:26px;margin-top:8px}.chart{margin-bottom:20px}.digit{display:grid;grid-template-columns:30px 1fr 110px;gap:10px;align-items:center;margin:5px 0}.digit i,.digit b{display:block;height:8px;margin:3px 0;background:#609dd4}.digit b{background:#43c6b2}.chart h2{font-size:18px}</style><h1>FIN360 AI | Accounting, Audit & Fraud Analytics</h1><p>Historical public disclosure and fictional accounting data are separate. Flags are requests for investigation, never fraud findings.</p><input id="q" placeholder="Search workspaces" oninput="document.querySelectorAll(\'details\').forEach(e=>e.hidden=!e.querySelector(\'summary\').innerText.toLowerCase().includes(this.value.toLowerCase()))">'+overview+''.join(sections),encoding='utf-8')
    print(f"PASS: {len(tables['validation'])} checks | {len(tables)} tables");return tables
if __name__=='__main__':run()
