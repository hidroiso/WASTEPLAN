from pathlib import Path
import sys,copy,json,tempfile,unittest
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'));sys.path.insert(0,str(BASE))
from engine import compute,ModelError,new_project
from workbook import *
from spreadsheet_export import export_workbook
def p_sample():return json.loads((BASE/'ornekler/MUS_2026_2062.neten').read_text(encoding='utf-8'))
def item(s,year,id):
    i=next(i for i,r in enumerate(s.rows) if r[0].value==year);return s.cell(i,s.idx(id))
class WorkbookTests(unittest.TestCase):
 def setUp(self):
    self.p=p_sample();self.p['end']=2028;self.r=compute(self.p);self.s=build_main(self.p,self.r)
 def test_original_order(self):
    actual=list(dict.fromkeys(c.group for c in self.s.columns));self.assertEqual(actual,sorted(actual,key=lambda g:GROUP_ORDER.index(g)))
    self.assertEqual([c.title for c in self.s.columns[:9]],['Yıl','Kişi başına düşen katı atık','Bulanık','Hasköy','Korkut','Malazgirt','Merkez','Varto','Toplam'])
    self.assertEqual(item(self.s,2026,'m:sum').value,90253)
    self.assertAlmostEqual(item(self.s,2026,'mixed').value,76715.05,places=6)
    self.assertEqual(self.s.frozen,2);self.assertFalse(item(self.s,2026,'m:sum').token)
    self.assertTrue(item(self.s,2026,'q').token)
 def test_original_258_reference(self):
    s=original_reference(self.p);self.assertEqual(len(s.columns),258);self.assertEqual(len(s.rows),38)
    self.assertAlmostEqual(s.rows[1][s.idx('ref:AY')].value,90253)
    self.assertEqual(s.rows[1][s.idx('ref:AF')].value,'#REF!')
 def test_edit_q_and_multi_paste(self):
    s=self.s;before=item(s,2026,'m:sum').value
    p=apply_edits(self.p,[(item(s,2026,'q'),'1,000'),(item(s,2027,'q'),'1,050')])
    r=compute(p);s2=build_main(p,r)
    self.assertGreater(item(s2,2026,'m:sum').value,before)
    self.assertEqual(item(s2,2026,'q').value,1.0)
    self.assertEqual(item(s2,2027,'q').value,1.05)
    self.assertEqual(item(s2,2028,'q').value,item(s,2028,'q').value)
    self.assertEqual(len(p['edit_log']),2)
 def test_pop_format_and_validation(self):
    c=item(self.s,2026,'n:mus0')
    p=apply_edits(self.p,[(c,'50.000')]);r=compute(p);s=build_main(p,r)
    self.assertEqual(item(s,2026,'n:mus0').value,50000)
    with self.assertRaises(ModelError):apply_edits(self.p,[(item(self.s,2026,'m:sum'),'1')])
 def test_target_over_availability_reject(self):
    with self.assertRaises(ModelError):apply_edits(self.p,[(item(self.s,2026,'target'),'20')])
    p=apply_edits(self.p,[(item(self.s,2026,'target'),'10')]);r=compute(p);s=build_main(p,r)
    self.assertAlmostEqual(item(s,2026,'capture').value,9025.3)
    self.assertAlmostEqual(item(s,2027,'capture').value,item(self.s,2027,'capture').value)
 def test_annual_parameter_changes_actual_calculation(self):
    p=apply_edits(self.p,[(item(self.s,2026,'ko:param:pre'),'10')]);s=build_main(p,compute(p))
    self.assertGreater(item(s,2026,'ko:Ön işlem sonrası (t)').value,item(self.s,2026,'ko:Ön işlem sonrası (t)').value)
    self.assertAlmostEqual(item(s,2027,'ko:Ön işlem sonrası (t)').value,item(self.s,2027,'ko:Ön işlem sonrası (t)').value)
    self.assertAlmostEqual(item(s,2026,'balance:Kütle farkı').value,0,places=6)
 def test_annual_capacity_and_open_flow(self):
    p=apply_edits(self.p,[(item(self.s,2026,'ko:cap'),'10000')]);s=build_main(p,compute(p))
    self.assertLessEqual(item(s,2026,'ko:in').value,10000+1e-6)
    self.assertEqual(item(s,2027,'ko:in').value,item(self.s,2027,'ko:in').value)
    self.assertAlmostEqual(item(s,2026,'balance:Kütle farkı').value,0,places=6)
 def test_facilities_direct_selection(self):
    s=facility_sheet(self.p);row=next(r for r in s.rows if r[1].value=='Kompost');p=apply_edits(self.p,[(row[0],'Hayır')])
    t=build_main(p,compute(p));self.assertFalse(any(c.group=='Kompost Tesisi' for c in t.columns))
    self.assertAlmostEqual(item(t,2026,'balance:Kütle farkı').value,0,places=6)
 def test_expanded_includes_all_engine_keys(self):
    s=build_main(self.p,self.r,expanded=True);keys={x.engine_key for row in s.rows for x in row if x.engine_key}
    self.assertFalse(set(self.r.keys())-keys)
 def test_no_result_inputs_and_template(self):
    p=new_project();ss=sheets(p,None);self.assertEqual(ss[0].name,'Atık Projeksiyonu');self.assertGreater(len(ss[0].rows),0)
    f=facility_sheet(p);row=next(r for r in f.rows if r[1].value=='Kompost');p=apply_edits(p,[(row[0],'Evet')]);self.assertEqual(p['facilities'][0]['kind'],'Kompost')
 def test_export_merged_cells_direct_inputs(self):
    import openpyxl
    with tempfile.TemporaryDirectory() as d:
        x=Path(d)/'test.xlsx';n,m=export_workbook(x,self.p,self.r);self.assertGreater(n,1000)
        w=openpyxl.load_workbook(x,data_only=False);s=w.active
        self.assertEqual(s.title,'Atık Projeksiyonu');self.assertEqual(s.freeze_panes,'C5')
        self.assertEqual(s['B5'].value,.952);self.assertGreater(len(s.merged_cells.ranges),20)
        self.assertIn('Motor Formülleri',w.sheetnames);self.assertEqual(s['I5'].data_type,'f')
if __name__=='__main__':unittest.main(verbosity=2)
