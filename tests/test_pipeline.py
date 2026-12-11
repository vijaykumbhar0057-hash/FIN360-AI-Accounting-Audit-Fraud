import unittest,tempfile,shutil,json,sqlite3,math,csv,io,zipfile
from pathlib import Path
from contextlib import closing,redirect_stdout
import pipeline,build_powerbi,install,public_audit_research,public_card_research,verify_workbook,run_sql
ROOT=Path(__file__).resolve().parents[1]
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=pipeline.calculate(ROOT);cls.s={r['metric']:r['value'] for r in cls.t['summary']};cls.tb={r['account']:r for r in cls.t['trial_balance']}
    def test_journal_count(self):self.assertEqual(self.s['journal_entries'],932)
    def test_journal_per_entry(self):
        from collections import defaultdict
        net=defaultdict(int)
        for r in self.t['journal']:net[r['entry_id']]+=r['debit']-r['credit']
        self.assertTrue(all(x==0 for x in net.values()))
    def test_trial_balance(self):self.assertEqual(sum(r['closing_debit']-r['closing_credit'] for r in self.t['trial_balance']),0)
    def test_pnl(self):self.assertEqual(self.s['pat'],8812257-6077422-1105000-300000-120000-15000-35249-289896)
    def test_balance_sheet(self):self.assertEqual(self.s['assets'],self.s['liabilities']+self.s['equity'])
    def test_cash(self):self.assertEqual(self.s['cash'],10000000-600000+self.s['cfo'])
    def test_ar(self):self.assertEqual(self.tb['Receivables']['net'],sum(r['invoice_amount']-r['collected'] for r in self.t['o2c']))
    def test_ap(self):self.assertEqual(-self.tb['Payables']['net'],sum(r['invoice_amount']-r['paid'] for r in self.t['p2p']))
    def test_advance(self):self.assertEqual(self.tb['Contract liability']['closing_credit'],50000)
    def test_dep(self):self.assertEqual(self.tb['Depreciation']['net'],600000/5)
    def test_rounding(self):self.assertEqual(self.tb['Tax expense']['net'],289896)
    def test_ledger(self):
        last={r['account']:r['running_balance'] for r in self.t['ledger']};self.assertEqual(last,{k:v['net'] for k,v in self.tb.items()})
    def test_history(self):self.assertAlmostEqual(self.t['history'][1]['cfo'],-104.14);self.assertAlmostEqual(self.t['history'][1]['cash_after_capex'],-134.43)
    def test_no_fraud_claim(self):self.assertTrue(all(r['status']=='REVIEW' for r in self.t['exceptions']))
    def test_duplicate(self):self.assertGreater(sum(r['duplicate'] for r in self.t['p2p']),0)
    def test_benford(self):self.assertAlmostEqual(sum(r['expected_share'] for r in self.t['benford']),1);self.assertEqual(sum(r['observed_count'] for r in self.t['benford']),180)
    def test_ml_holdout(self):self.assertEqual(len(self.t['ml_scores']),45);self.assertEqual(sum(r['actual_injected_label'] for r in self.t['ml_scores']),13)
    def test_ml_counts(self):self.assertEqual([self.t['ml_metrics'][0][k] for k in ('tp','tn','fp','fn')],[13,31,1,0])
    def test_baseline(self):self.assertLess(self.t['ml_metrics'][0]['precision'],self.t['ml_metrics'][1]['precision'])
    def test_feature_labels_excluded(self):
        r=dict(self.t['p2p'][0]);a=pipeline.features(r);r['injected_label']=1;r['injection_type']='changed';self.assertEqual(a,pipeline.features(r))
    def test_sampling(self):self.assertEqual(len(self.t['audit_sample']),50);self.assertEqual(len({r['txn_id'] for r in self.t['audit_sample'] if r['method']=='Random'}),25)
    def test_reproducibility(self):self.assertEqual(self.t,pipeline.calculate(ROOT))
    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);shutil.copytree(ROOT/'data',p/'data');c=json.loads((p/'data/config.json').read_text());c['tax_rate']=2;(p/'data/config.json').write_text(json.dumps(c));self.assertRaises(ValueError,pipeline.calculate,p)
    def test_windows_sqlite_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);shutil.copytree(ROOT/'data',p/'data');pipeline.run(p);(p/'output/fin360_m8.sqlite').unlink();pipeline.run(p)
    def test_powerbi_namespace(self):
        with tempfile.TemporaryDirectory() as d:
            meta=build_powerbi.build(ROOT,Path(d));self.assertEqual(meta['pages'],10);self.assertEqual(meta['tables'],20)
    def test_launcher_preserve(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);launcher=p/'FIN360_Launcher';launcher.mkdir();(launcher/'modern_gui.py').write_text('original');cfg=launcher/'modules.local.json';old={'7':{'repo':'existing'}};cfg.write_text(json.dumps(old));self.assertTrue(install.register(p));self.assertEqual(json.loads(cfg.read_text())['7'],old['7']);self.assertEqual((launcher/'modern_gui.py').read_text(),'original');self.assertTrue(install.register(p));self.assertEqual(len(list((p/'FIN360_Launcher_Backups').iterdir())),1)
    def test_custom_launcher(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);l=p/'FIN360_Launcher';l.mkdir();(l/'modern_gui.py').write_text('old');c=l/'modules.local.json';c.write_text('{"8":{"repo":"custom"}}');self.assertFalse(install.register(p));self.assertEqual(json.loads(c.read_text())['8']['repo'],'custom')
    def test_workbook(self):self.assertGreater(verify_workbook.verify(ROOT)[2],8000)
    def test_public_import_fixture(self):
        # TEST FIXTURE ONLY; never publish as genuine UCI research.
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'audit_risk.csv'
            with p.open('w',newline='') as f:
                w=csv.writer(f);w.writerow(public_audit_research.FEATURES+['Risk']);w.writerows([[i%8,i%5,i%3,i%12,i%2] for i in range(140)])
            with redirect_stdout(io.StringIO()):r=public_audit_research.research(p,Path(d)/'result.json')
            self.assertEqual(r['raw_count'],140);self.assertEqual(sum(r[k] for k in ('tp','tn','fp','fn')),r['test'])
    def test_card_import_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'creditcard.csv'
            with p.open('w',newline='') as f:
                w=csv.writer(f);w.writerow(['Time']+public_card_research.FEATURES+['Class']);w.writerows([[i]+[i%7+j/100 for j in range(28)]+[i%40,i%11==0 and 1 or 0] for i in range(150)])
            with redirect_stdout(io.StringIO()):r=public_card_research.research(p,Path(d)/'result.json')
            self.assertEqual(r['rows'],150);self.assertEqual(sum(r[k] for k in ('tp','tn','fp','fn')),r['test'])
    def test_public_schema_reject(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.csv';p.write_text('a,b\n1,2');self.assertRaises(ValueError,public_audit_research.read_data,p)
if __name__=='__main__':unittest.main()
