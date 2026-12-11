"""Authoring utility (requires artifact_tool). Normal installer uses prebuilt workbook."""
from artifact_tool import Workbook, SpreadsheetFile
from pathlib import Path
import pipeline,json,hashlib,string
ROOT=Path(__file__).resolve().parent

def build(root=ROOT):
    root=Path(root);data=pipeline.calculate(root);wb=Workbook.create();checks=[]
    fmt='#,##0.00;[Red](#,##0.00);"-"';integer='#,##0;[Red](#,##0);"-"';pct='0.00%;[Red](0.00%);"-"'
    def col(i):
        s='';i+=1
        while i:i,r=divmod(i-1,26);s=chr(65+r)+s
        return s
    def sheet(name,headers,body,wide=None):
        sh=wb.worksheets.add(name);last=col(len(headers)-1);sh.get_range(f'A1:{last}1').values=[headers];sh.get_range(f'A1:{last}1').format={'fill':'#17334D','font':{'bold':True,'color':'#FFFFFF'},'row_height':26,'wrap_text':True};
        if body:sh.get_range(f'A2:{last}{len(body)+1}').values=body
        sh.get_range(f'A1:{last}{len(body)+1}').format.column_width=19;sh.get_range(f'A2:{last}{max(2,len(body)+1)}').format.font.color='#174C9C';sh.get_range(f'A2:{last}{max(2,len(body)+1)}').set_number_format(fmt);sh.freeze_panes.freeze_rows(1)
        for k,v in (wide or {}).items():sh.get_range(f'{k}:{k}').format.column_width=v
        return sh
    def raw(name,table,wide=None):
        rs=data[table];return sheet(name,list(rs[0]),[list(r.values()) for r in rs],wide)
    def f(sh,cell,formula,expect=None,number=None):
        rr=sh.get_range(cell);rr.formulas=[[formula]];rr.format.font.color='#008000' if '!' in formula else '#000000'
        if number:rr.set_number_format(number)
        if expect is not None:checks.append([sh.name,cell,float(expect)])
    def bulk(sh,letter,start,formulas,expected=None,number=None):
        r=sh.get_range(f'{letter}{start}:{letter}{start+len(formulas)-1}');r.formulas=[[x] for x in formulas];r.format.font.color='#000000'
        if number:r.set_number_format(number)
        if expected is not None:checks.extend([[sh.name,f'{letter}{i}',float(x)] for i,x in enumerate(expected,start)])
    summ={r['metric']:r['value'] for r in data['summary']};tb={r['account']:r for r in data['trial_balance']};config=json.loads((root/'data/config.json').read_text())
    dash=sheet('Dashboard',['FIN360 AI | M8 accounting & audit','Result','Basis'],[['Synthetic revenue (INR)',None,'Fictional ledger'],['Synthetic PAT (INR)',None,'Fictional ledger'],['Total assets (INR)',None,'Fictional ledger'],['Cash at year end (INR)',None,'Fictional ledger'],['Operating cash flow (INR)',None,'Fictional ledger'],['Trial balance difference (INR)',None,'Must be zero'],['P2P flagged invoices',None,'Unique synthetic invoices'],['Benford MAD',None,'Descriptive; bounded generated amounts'],['K-means holdout precision',None,'Synthetic evaluation'],['Control rule precision',None,'Synthetic evaluation'],['NACL FY26 CFO (INR crore)',None,'Public historical disclosure']],{'A':39,'B':23,'C':48})
    sheet('Start',['Stage','Instructions'],[[1,'Public historical disclosure from Module 6; fresh revenue/CFO spot checks.'],[2,'Synthetic journal lines are the accounting inputs. Edit only a copy.'],[3,'Ledger is a dated Python snapshot; trial balance sums journal lines.'],[4,'Statements derive from the trial balance and direct cash classifications.'],[5,'Ind AS examples are simplified; no compliance claim.'],[6,'P2P/O2C flags are evidence requests, not proof.'],[7,'Historical forensic indicators are not fraud accusations.'],[8,'Benford comparison is descriptive because the sample is bounded.'],[9,'ML scores are frozen Python results; compare rules.'],[10,'Samples are review selections, not completed audits.'],[11,'Optional UCI research requires source data download.'],[12,'Excel changes do not regenerate Python or Power BI.']],{'A':14,'B':100})
    inp=sheet('Inputs',['Assumption','Value','Source'],[[k,v,'Synthetic teaching input'] for k,v in config.items()],{'A':30,'C':32});ir={k:i for i,k in enumerate(config,2)}
    hist=raw('Historical','history',{'A':14,'Y':18}); hr=data['history'];headers=list(hr[0]);hc={k:col(i) for i,k in enumerate(headers)}
    for i,r in enumerate(hr,2):
        for k,formula in [('operating_ebitda',f'={hc["pbt_pre_exception_pre_associate"]}{i}+{hc["finance_cost"]}{i}+{hc["da"]}{i}-{hc["other_income"]}{i}'),('cash_after_capex',f'={hc["cfo"]}{i}-{hc["capex"]}{i}'),('dso_proxy',f'={hc["receivables"]}{i}/{hc["revenue"]}{i}*365'),('cash_earnings_gap',f'={hc["pat"]}{i}-{hc["cfo"]}{i}'),('pat_margin',f'={hc["pat"]}{i}/{hc["revenue"]}{i}')]:f(hist,f'{hc[k]}{i}',formula,r[k],pct if k=='pat_margin' else fmt)
    j=raw('Journal','journal',{'A':15,'D':32,'E':28});jn=len(data['journal'])+1;j.get_range('H1').values=[['Net debit (INR)']];j.get_range('H1').format={'fill':'#17334D','font':{'bold':True,'color':'#FFFFFF'}};bulk(j,'H',2,[f'=F{i}-G{i}' for i in range(2,jn+1)],[r['debit']-r['credit'] for r in data['journal']],integer)
    ledger=raw('Ledger','ledger',{'D':30,'E':28});ln=len(data['ledger'])+1
    # Link debit and credit to the original journal rows by stable entry/account key.
    lookup={(r['entry_id'],r['account']):i for i,r in enumerate(data['journal'],2)}
    for k,letter in [('debit','F'),('credit','G')]:bulk(ledger,letter,2,[f'=Journal!{letter}{lookup[(r["entry_id"],r["account"])]}' for r in data['ledger']],[r[k] for r in data['ledger']],integer)
    bulk(ledger,'H',2,[f'=F{i}-G{i}' if i==2 or r['account']!=data['ledger'][i-3]['account'] else f'=H{i-1}+F{i}-G{i}' for i,r in enumerate(data['ledger'],2)],[r['running_balance'] for r in data['ledger']],integer)
    ts=raw('TrialBalance','trial_balance',{'A':29,'B':20}); tr={r['account']:i for i,r in enumerate(data['trial_balance'],2)}
    for i,r in enumerate(data['trial_balance'],2):
        for l,form,k in [('C',f'=SUMIF(Journal!$E$2:$E${jn},A{i},Journal!$F$2:$F${jn})','debit_total'),('D',f'=SUMIF(Journal!$E$2:$E${jn},A{i},Journal!$G$2:$G${jn})','credit_total'),('E',f'=C{i}-D{i}','net'),('F',f'=MAX(E{i},0)','closing_debit'),('G',f'=MAX(-E{i},0)','closing_credit')]:f(ts,l+str(i),form,r[k],integer)
    end=len(tr)+1;ts.get_range(f'A{end+2}').values=[['Total difference']];f(ts,f'E{end+2}',f'=SUM(E2:E{end})',0,integer)
    p=sheet('Statements',['Statement line (INR)','Amount','Classification'],[['Revenue',None,'Synthetic'],*[[ac,None,'Synthetic expense'] for ac,t in pipeline.ACCOUNTS.items() if t=='Expense'],['—',None,''],['PBT',None,'Synthetic'],['PAT',None,'Synthetic'],['Assets',None,'Synthetic'],['Liabilities',None,'Synthetic'],['Equity',None,'Synthetic'],['Balance difference',None,'Must be zero']],{'A':32,'B':22,'C':30});
    exp=[ac for ac,t in pipeline.ACCOUNTS.items() if t=='Expense'];f(p,'B2',f'=-TrialBalance!E{tr["Sales"]}',summ['revenue'],integer)
    for i,ac in enumerate(exp,3):f(p,f'B{i}',f'=-TrialBalance!E{tr[ac]}',-tb[ac]['net'],integer)
    f(p,'B11','=SUM(B2:B8)',summ['pat']+tb['Tax expense']['net'],integer);f(p,'B12','=B11+B9',summ['pat'],integer)
    for i,t,expected in [(13,('Asset','Contra asset'),summ['assets']),(14,('Liability',),summ['liabilities'])]:
        terms='+'.join(f'TrialBalance!E{tr[ac]}' for ac,typ in pipeline.ACCOUNTS.items() if typ in t);f(p,f'B{i}',f'={"-("+terms+")" if i==14 else terms}',expected,integer)
    f(p,'B15',f'=-TrialBalance!E{tr["Capital"]}+B12',summ['equity'],integer);f(p,'B16','=B13-B14-B15',0,integer)
    cf=raw('CashMovements','cashflows');cn=len(data['cashflows'])+1
    bulk(cf,'C',2,[f'=Journal!F{lookup[(r["entry_id"],"Cash")]}-Journal!G{lookup[(r["entry_id"],"Cash")]}' for r in data['cashflows']],[r['amount'] for r in data['cashflows']],integer)
    cs=sheet('CashFlow',['Cash flow (INR)','Amount'],[['Operating',None],['Investing',None],['Financing',None],['Closing cash',None],['Indirect CFO',None],['Direct/indirect difference',None],['Cash vs ledger difference',None]],{'A':34,'B':25})
    for i,k in enumerate(['Operating','Investing','Financing'],2):f(cs,f'B{i}',f'=SUMIF(CashMovements!$B$2:$B${cn},A{i},CashMovements!$C$2:$C${cn})',sum(r['amount'] for r in data['cashflows'] if r['category']==k),integer)
    f(cs,'B5','=SUM(B2:B4)',summ['cash'],integer);# Net AR and inventory can directly be used; loss/NRV already included in PAT.
    t=lambda ac:f'TrialBalance!E{tr[ac]}'
    f(cs,'B6',f'=Statements!B12+{t("Depreciation")}-{t("Receivables")}-{t("Loss allowance")}-{t("Inventory")}-{t("Payables")}-{t("Salary payable")}-{t("Tax payable")}-{t("Contract liability")}',summ['cfo'],integer);f(cs,'B7','=B2-B6',0,integer);f(cs,'B8',f'=B5-{t("Cash")}',0,integer)
    a=raw('IndAS','adjustments',{'A':18,'B':28,'D':70});
    f(a,'C2',f'=Inputs!B{ir["inventory_write_down"]}',config['inventory_write_down'],integer);f(a,'C3',f'=ROUND((Inputs!B{ir["equipment_cost"]}-Inputs!B{ir["equipment_residual"]})/Inputs!B{ir["equipment_life"]},0)',tb['Depreciation']['net'],integer);f(a,'C4',f'=ROUND({t("Receivables")}*Inputs!B{ir["ecl_rate"]},0)',tb['Credit loss']['net'],integer);f(a,'C5',f'=Inputs!B{ir["customer_advance"]}',config['customer_advance'],integer);f(a,'C6',f'=Inputs!B{ir["salary_accrual"]}',config['salary_accrual'],integer);f(a,'C7',f'=ROUND(MAX(0,Statements!B11)*Inputs!B{ir["tax_rate"]},0)-IF(AND(MOD(MAX(0,Statements!B11)*Inputs!B{ir["tax_rate"]},1)=0.5,MOD(INT(MAX(0,Statements!B11)*Inputs!B{ir["tax_rate"]}),2)=0),1,0)',tb['Tax expense']['net'],integer)
    pp=raw('P2P','p2p',{'B':17,'C':17,'D':17,'M':27});pn=len(data['p2p'])+1;pc={k:col(i) for i,k in enumerate(data['p2p'][0])};flagcol=pc['rule_flags'];last=col(len(pc));nextcol=col(len(pc)+1);pp.get_range(f'{last}1:{nextcol}1').values=[['Open payable','First digit']];pp.get_range(f'{last}1:{nextcol}1').format={'fill':'#17334D','font':{'bold':True,'color':'#FFFFFF'}}
    bulk(pp,flagcol,2,[f'=IF(ABS(E{i}-F{i})>Inputs!$B${ir["match_tolerance"]},1,0)+IF(ABS(E{i}-G{i})>Inputs!$B${ir["match_tolerance"]},1,0)+H{i}+I{i}+J{i}' for i in range(2,pn+1)],[r['rule_flags'] for r in data['p2p']],integer)
    bulk(pp,last,2,[f'=E{i}-K{i}' for i in range(2,pn+1)],[r['invoice_amount']-r['paid'] for r in data['p2p']],integer)
    bulk(pp,nextcol,2,[f'=INT(E{i}/10^INT(LOG10(E{i})))' for i in range(2,pn+1)],[int(str(r['invoice_amount'])[0]) for r in data['p2p']],integer)
    oo=raw('O2C','o2c',{'B':16,'D':16,'E':16});oc={k:col(i) for i,k in enumerate(data['o2c'][0])};on=len(data['o2c'])+1;bulk(oo,oc['outstanding'],2,[f'=F{i}-G{i}' for i in range(2,on+1)],[r['outstanding'] for r in data['o2c']],integer)
    rec=sheet('Reconciliation',['Control','Difference (INR)','Expected'],[['Payables subledger',None,0],['Receivables subledger',None,0],['Trial balance',None,0],['Balance sheet',None,0],['Direct vs indirect CFO',None,0]],{'A':35,'B':25,'C':16});f(rec,'B2',f'=SUM(P2P!{last}2:{last}{pn})+{t("Payables")}',0,integer);f(rec,'B3',f'=SUM(O2C!{oc["outstanding"]}2:{oc["outstanding"]}{on})-{t("Receivables")}',0,integer);f(rec,'B4',f'=TrialBalance!E{end+2}',0,integer);f(rec,'B5','=Statements!B16',0,integer);f(rec,'B6','=CashFlow!B7',0,integer)
    b=raw('Benford','benford');
    for i,r in enumerate(data['benford'],2):
        for l,form,k in [('B',f'=COUNTIF(P2P!${nextcol}$2:${nextcol}${pn},A{i})','observed_count'),('C',f'=B{i}/Inputs!B{ir["invoice_count"]}','observed_share'),('D',f'=LOG10(1+1/A{i})','expected_share'),('E',f'=D{i}*Inputs!B{ir["invoice_count"]}','expected_count'),('F',f'=ABS(C{i}-D{i})','absolute_gap')]:f(b,l+str(i),form,r[k],pct if l in 'CDF' else fmt)
    b.get_range('A12').values=[['Mean absolute gap']];f(b,'F12','=AVERAGE(F2:F10)',summ['benford_mad'],'0.0000')
    fo=raw('Forensic','forensic',{'A':42,'C':66});h=lambda k,i:f'Historical!{hc[k]}{i}'
    for i,formula in enumerate([f'={h("revenue",3)}/{h("revenue",2)}-1',f'={h("receivables",3)}/{h("receivables",2)}-1',f'=({h("pat",3)}-{h("cfo",3)})/AVERAGE({h("assets",2)},{h("assets",3)})',f'={h("dso_proxy",3)}-{h("dso_proxy",2)}',f'={h("cash_after_capex",3)}'],2):f(fo,f'B{i}',formula,data['forensic'][i-2]['value'],pct if i<=4 else fmt)
    raw('Exceptions','exceptions',{'C':35});raw('MLScores','ml_scores');ml=raw('MLMetrics','ml_metrics',{'A':26});
    for i,r in enumerate(data['ml_metrics'],2):
        for l,form,k in [('F',f'=IF(B{i}+D{i}=0,0,B{i}/(B{i}+D{i}))','precision'),('G',f'=IF(B{i}+E{i}=0,0,B{i}/(B{i}+E{i}))','recall'),('H',f'=IF(F{i}+G{i}=0,0,2*F{i}*G{i}/(F{i}+G{i}))','f1'),('I',f'=(B{i}+C{i})/SUM(B{i}:E{i})','accuracy')]:f(ml,l+str(i),form,r[k],pct)
    raw('AuditSample','audit_sample',{'E':26});raw('SampleSummary','sample_summary');raw('Controls','controls',{'B':35,'C':35,'D':68});raw('Sources','sources',{'B':85,'C':90});raw('Validation','validation',{'A':38,'C':70})
    for i,form,val,num in [(2,'=Statements!B2',summ['revenue'],integer),(3,'=Statements!B12',summ['pat'],integer),(4,'=Statements!B13',summ['assets'],integer),(5,'=CashFlow!B5',summ['cash'],integer),(6,'=CashFlow!B2',summ['cfo'],integer),(7,'=Reconciliation!B4',0,integer),(8,f'=COUNTIF(P2P!{flagcol}2:{flagcol}{pn},">0")',summ['p2p_flagged'],integer),(9,'=Benford!F12',summ['benford_mad'],'0.0000'),(10,'=MLMetrics!F2',data['ml_metrics'][0]['precision'],pct),(11,'=MLMetrics!F3',data['ml_metrics'][1]['precision'],pct),(12,f'={h("cfo",3)}',hr[1]['cfo'],fmt)]:f(dash,f'B{i}',form,val,num)
    ch=dash.charts.add('column',dash.get_range('A2:B3'));ch.title_text='Synthetic revenue and profit (INR)';ch.has_legend=False;ch.set_position('E2','K15')
    # Cached result checks recorded separately for no-dependency installation.
    print(wb.inspect({'kind':'table','range':'Dashboard!A1:C12','include':'values,formulas','table_max_rows':12,'table_max_cols':3}).ndjson)
    path=root/'FIN360_Module8_Final_Master.xlsx';SpreadsheetFile.export_xlsx(wb).save(str(path));(root/'data/workbook_checks.json').write_text(json.dumps(checks));(root/'data/workbook_input_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'data/config.json',root/'data/history.csv',root/'data/sources.csv']},indent=2));print('Saved',path,len(checks),'checks')
    try:wb.render({'sheet_name':'Dashboard','range':'A1:K15','scale':1.2}).save(str(root/'output/workbook_preview.png'))
    except Exception as e:print('Preview unavailable:',e)
if __name__=='__main__':build()
