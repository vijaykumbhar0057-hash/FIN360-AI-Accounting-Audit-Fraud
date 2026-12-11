"""Generate a native PBIP using the same PBIR / model.bim structure as Module 4.
Native rendering and DAX refresh must be checked in Power BI Desktop on Windows.
"""
from pathlib import Path, PureWindowsPath
import json,uuid,copy,math,sys
import pipeline
ROOT=Path(__file__).resolve().parent
NAME='FIN360_Module8_Accounting_Audit'
def build(root=ROOT,target=None,windows_root=None):
    root=Path(root);target=Path(target or root/'powerbi/native_project');templates=root/'powerbi/templates';tables=pipeline.calculate(root)
    def load(n):return json.loads((templates/n).read_text(encoding='utf-8'))
    def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
    def uid(key):return uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m8/'+key).hex[:20]
    def tag(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m8/'+key))
    def fmt(k):
        return '0.00%' if k in {'target_weight','assumed_return','equity_return','portfolio_return','drawdown','inflation','funded_ratio','fund_return','benchmark_return','tracking_difference','ter','fund_yield','benchmark_yield','after_weight','success_rate','observed_share','expected_share','precision','recall','f1','accuracy','pat_margin'} else '#,##0.00;(#,##0.00);-'
    model=load('model.json');model['name']=NAME;model['model']['tables']=[];byname={}
    for name,rows in tables.items():
        keys=list(rows[0]);cols=[];mtypes=[];quoted=[];numeric=[]
        for k in keys:
            values=[r[k] for r in rows if r[k] is not None];numeric_col=bool(values) and all(isinstance(v,(int,float)) for v in values) or k in {'irr','moic','ev_ebitda','value'}
            dtype='double' if numeric_col else 'string';typ='type number' if numeric_col else 'type text'
            if k in {'month'} and not numeric_col:dtype='dateTime';typ='type date'
            cc=dict(name=k,dataType=dtype,sourceColumn=k,summarizeBy='none',lineageTag=tag(name+'/'+k))
            if dtype=='double':cc['formatString']=fmt(k)
            if dtype=='dateTime':cc['formatString']='yyyy-MM-dd'
            cols.append(cc);mtypes.append('{"'+k+'", '+typ+'}');quoted.append('"'+k+'"');
            if dtype!='string':numeric.append('"'+k+'"')
        path=str(PureWindowsPath(windows_root)/'output'/(name+'.csv')) if windows_root else str((root/'output'/(name+'.csv')).resolve())
        path=path.replace('"','""')
        expr=['let',f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {'+', '.join(numeric)+'}),','    Typed = Table.TransformColumnTypes(Nulls, {'+', '.join(mtypes)+'}, "en-US"),','    Selected = Table.SelectColumns(Typed, {'+', '.join(quoted)+'})','in','    Selected']
        td=dict(name=name,lineageTag=tag(name),columns=cols,measures=[],partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]);model['model']['tables'].append(td);byname[name]=td
    def measure(t,n,e,fs):
        n='M8 '+n
        if n not in [m['name'] for m in byname[t]['measures']]:byname[t]['measures'].append(dict(name=n,expression=e,formatString=fs,lineageTag=tag(t+'/'+n)))
        return (t,n,'Measure')
    model['model']['annotations'][0]['value']=json.dumps(list(tables))
    def metric(k,title,fs='#,##0.00'):
        return measure('summary',title,f'CALCULATE(MAX(\'summary\'[value]), \'summary\'[metric] = "{k}")',fs)
    def m(t,k,title=None):return measure(t,title or k.replace('_',' ').title(),f'SELECTEDVALUE(\'{t}\'[{k}])',fmt(k))
    def field(t,k):return (t,k,'Column')
    def project(q):
        t,k,kind=q;return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)},queryRef=t+'.'+k,nativeQueryRef=k)
    rep=target/(NAME+'.Report');sem=target/(NAME+'.SemanticModel');pages=rep/'definition/pages';order=[];vis_count=0
    def page(num,title,cards,graphs,tab):
        nonlocal vis_count
        pid=uid('page'+str(num));order.append(pid);d=load('page.json');d.update(name=pid,displayName=f'{num:02} | {title}');write(pages/pid/'page.json',d)
        def add(kind,title,state,x,y,w,h,sort=None):
            nonlocal vis_count
            vis_count+=1;vid=uid('visual'+str(vis_count));v=load(kind+'.json');v['name']=vid;v['position']=dict(x=x,y=y,z=vis_count*1000,width=w,height=h,tabOrder=vis_count*1000);query={'queryState':{role:{'projections':[project(q) for q in fields]} for role,fields in state.items()}}
            if sort:query['sortDefinition']={'sort':[{'field':project(sort)['field'],'direction':'Ascending'}]}
            v['visual']['query']=query;v['visual']['visualContainerObjects']['title'][0]['properties']['text']['expr']['Literal']['Value']="'"+title.replace("'","''")+"'";write(pages/pid/'visuals'/vid/'visual.json',v)
        for i,(title,q) in enumerate(cards):
            w=1240/len(cards);add('card',title,{'Values':[q]},20+i*w,12,w-8,100)
        top=125 if cards else 12
        for i,(kind,title,category,ys) in enumerate(graphs):
            w=1240/len(graphs);add(kind,title,{'Category':[category],'Y':ys},20+i*w,top,w-12,325,category)
        start=top+340 if graphs else top
        for i,(title,t,keys) in enumerate(tab):
            w=1240/len(tab);add('tableEx',title,{'Values':[field(t,k) for k in keys]},20+i*w,start,w-12,700-start)
    chk=measure('validation','Checks',"COUNTROWS('validation')",'0');passed=measure('validation','Passed checks','CALCULATE(COUNTROWS(\'validation\'), \'validation\'[status] = "PASS")','0');failed=measure('validation','Failed checks','[M8 Checks] - [M8 Passed checks]','0')
    page(1,'Historical reporting and earnings quality',[],[('clusteredColumnChart','NACL | INR crore',field('history','period'),[m('history','revenue','Historical revenue')]),('clusteredColumnChart','Profit and cash | INR crore',field('history','period'),[m('history','pat','Historical PAT'),m('history','cfo','Historical CFO')])],[('Historical public disclosures','history',['period','revenue','pat','cfo','assets','receivables','payables'])])
    page(2,'Synthetic accounting close',[('Journal entries',metric('journal_entries','Journal entries','0')),('Revenue | INR',metric('revenue','Synthetic sales')),('PAT | INR',metric('pat','Synthetic profit'))],[],[('Account balances | INR','trial_balance',['account','category','debit_total','credit_total','closing_debit','closing_credit'])])
    page(3,'Synthetic financial statements',[('Total assets | INR',metric('assets','Total assets')),('Liabilities | INR',metric('liabilities','Total liabilities')),('Equity | INR',metric('equity','Total equity'))],[],[('P&L, balance sheet, cash flow | INR','statements',['section','line_item','amount'])])
    page(4,'Cash reconciliation and Ind AS examples',[('Operating cash | INR',metric('cfo','Operating cash')),('Closing cash | INR',metric('cash','Closing cash'))],[],[('Illustrative accounting adjustments | INR','adjustments',['standard','item','amount','scope'])])
    page(5,'Procure to pay',[('Invoices',metric('p2p_invoices','P2P invoices','0')),('Unique invoices flagged',metric('p2p_flagged','P2P flagged','0'))],[],[('Synthetic supplier invoices; review flags','p2p',['txn_id','vendor','invoice_no','invoice_amount','po_amount','grn_amount','rule_flags'])])
    page(6,'Order to cash',[('Sales invoices',metric('o2c_invoices','O2C invoices','0'))],[],[('Customer balances and cut-off | INR','o2c',['txn_id','customer','invoice_amount','collected','outstanding','overdue_days','cutoff_flag','limit_flag'])])
    page(7,'Forensic accounting and Benford',[('Benford MAD',metric('benford_mad','Benford MAD','0.0000'))],[('clusteredColumnChart','First digit shares | bounded synthetic data',field('benford','digit'),[m('benford','observed_share','Observed digit share'),m('benford','expected_share','Benford share')])],[('Historical indicators; mixed units as labelled','forensic',['indicator','value','interpretation'])])
    page(8,'ML anomaly research',[('Holdout records',metric('test_records','Holdout records','0')),('Injected positives',metric('test_injected','Holdout positives','0'))],[('clusteredColumnChart','Synthetic holdout precision and recall',field('ml_metrics','method'),[m('ml_metrics','precision','Precision'),m('ml_metrics','recall','Recall')])],[('Confusion matrix counts by method','ml_metrics',['method','tp','tn','fp','fn','precision','recall','f1'])])
    page(9,'Audit sampling and controls',[('Exception events (not unique invoices)',metric('exceptions','Exception events','0'))],[('clusteredColumnChart','Sample selection vs flags',field('sample_summary','method'),[m('sample_summary','selected','Selected'),m('sample_summary','flagged','Flagged')])],[('Risk control matrix; review required','controls',['cycle','risk','control','evidence','status'])])
    page(10,'Validation and provenance',[('Checks',chk),('Passed',passed),('Failed',failed)],[],[('Implementation checks','validation',['check_name','status','detail']),('Data source register','sources',['source_id','scope','url'])])
    d=load('project.json');d['artifacts'][0]['report']['path']=NAME+'.Report';write(target/(NAME+'.pbip'),d)
    d=load('definition.pbir');d['datasetReference']['byPath']['path']='../'+NAME+'.SemanticModel';write(rep/'definition.pbir',d)
    write(rep/'definition/report.json',load('report.json'));write(rep/'definition/version.json',load('version.json'));d=load('pages.json');d.update(pageOrder=order,activePageName=order[0]);write(pages/'pages.json',d);write(sem/'definition.pbism',load('definition.pbism'));write(sem/'model.bim',model)
    # Case-insensitive namespace test: protect against the Module 4 column/measure collision.
    colnames={c['name'].casefold() for t in byname.values() for c in t['columns']}
    measures=[m['name'].casefold() for t in byname.values() for m in t['measures']]
    assert len(measures)==len(set(measures)), 'Duplicate measure names'
    assert not colnames.intersection(measures), 'Column/measure collision'
    # field and position structural verification
    for path in pages.glob('*/visuals/*/visual.json'):
        v=json.loads(path.read_text());pos=v['position'];assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
        for role in v['visual']['query']['queryState'].values():
            for pr in role['projections']:
                kind,obj=next(iter(pr['field'].items()));t=obj['Expression']['SourceRef']['Entity'];assert obj['Property'] in [a['name'] for a in byname[t]['measures' if kind=='Measure' else 'columns']]
    total=sum(len(t['measures']) for t in byname.values());print(f'PASS: PBIP structural checks | {len(order)} pages | {vis_count} visuals | {len(byname)} tables | {total} measures');return dict(pages=len(order),visuals=vis_count,tables=len(byname),measures=total)
if __name__=='__main__':build(windows_root=r'C:\FIN360_AI\FIN360_Module8_Final')
