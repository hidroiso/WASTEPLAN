from pathlib import Path
import sys,copy,json,math,unittest,tempfile,zipfile,os
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'));sys.path.insert(0,str(BASE))
from engine import *
from dataio import *
from flowview import svg_export,png_export
import openpyxl

def example():return json.loads((BASE/'ornekler/MUS_2026_2062.neten').read_text())
def u(p,id):return next(x for x in p['facilities'] if x['id']==id)
def v(r,key,y=2026):return next(x for x in r.rows if x.year==y).get(key)
def basic():
 p=new_project();p.update(start=2026,end=2027,method='Sabit',waste_growth=0)
 p['areas']=[{'id':'a','name':'Örnek','coverage':100}]
 p['population']=[{'area':'a','year':2026,'value':10000,'source':'Test'}]
 p['waste']=[{'area':'*','year':2026,'value':1,'kind':'q','source':'Test'}]
 p['profiles']=[{'name':'Test','weight':1,'values':[100]+[0]*17,'source':'Test'}]
 return p

class EngineTests(unittest.TestCase):
 def test_mus(self):
  p=example();r=compute(p)
  for key,val in [('Nüfus|TOPLAM',259735),('Atık t/yıl|TOPLAM',90253),('Ayrı toplama|TOPLAM',13537.95),('Karışık atık|TOPLAM',76715.05),('Genel denge t/yıl|Düzenli depolama',52562.7521),('Genel denge t/yıl|Bekleyen/rotasız',20027.1407),('Genel denge t/yıl|Net proses kaybı',4125.1572),('Kompost — yaş kütle testi [ko]|Giriş t/yıl',19097.95)]:
   self.assertAlmostEqual(v(r,key),val,places=6)
  self.assertEqual(len(r.rows),37)
  for x in r.rows:self.assertLess(abs(x.get('Genel denge t/yıl|Kütle farkı')),1e-6)
  self.assertEqual(v(r,'Proje|Takvim günü',2028),366);self.assertEqual(v(r,'Atık t/yıl|TOPLAM',2028),96051)
  self.assertAlmostEqual(v(r,'Mevzuat|2035 kapasite kıyas miktarı t/yıl',2035),71095.8,places=5)
  self.assertAlmostEqual(v(r,'Bileşen t/yıl|Metal'),658.8469,places=6)
 def test_compost_disabled_no_loss(self):
  p=example();u(p,'ko')['included']=False
  p['routes']=[r for r in p['routes'] if not (r['source']=='ma' and r['target']=='dd' and r['component'] in GROUPS['Organik'])]
  r=compute(p)
  self.assertAlmostEqual(v(r,'Genel denge t/yıl|Bekleyen/rotasız'),20027.1407+32220.321,places=6)
  self.assertAlmostEqual(v(r,'Genel denge t/yıl|Kütle farkı'),0,places=6)
  self.assertEqual(v(r,'Kompost — yaş kütle testi [ko]|Giriş t/yıl'),0)
 def test_fallback_and_period(self):
  p=basic();a=new_unit('Aktarma');a.update(id='t',capacity=1000,start=2026,end=2026);b=new_unit('Harici bertaraf');b.update(id='d',capacity=10000,start=2026,end=2027)
  p['facilities']=[a,b];p['routes']=[new_route('KARIŞIK','Atık','t',priority=1),new_route('KARIŞIK','Atık','d',priority=2),new_route('t','Atık','d')]
  r=compute(p)
  self.assertEqual(v(r,'Aktarma [t]|Giriş t/yıl'),1000);self.assertEqual(v(r,'Aktarma [t]|Giriş t/yıl',2027),0)
  self.assertAlmostEqual(v(r,'Genel denge t/yıl|Harici bertaraf'),3650)
  self.assertAlmostEqual(v(r,'Genel denge t/yıl|Kütle farkı'),0)
 def test_volume_limit(self):
  p=basic();a=new_unit('Düzenli depolama');a.update(id='d',capacity=10000,params={'density':1,'initial_volume':0,'lot_volume':1000,'cover':0})
  p['facilities']=[a];p['routes']=[new_route('KARIŞIK','Atık','d')];r=compute(p)
  self.assertEqual(v(r,'Genel denge t/yıl|Düzenli depolama'),1000);self.assertEqual(v(r,'Genel denge t/yıl|Düzenli depolama',2027),0)
  self.assertAlmostEqual(v(r,'Genel denge t/yıl|Bekleyen/rotasız'),2650)
 def test_invalid_pays_and_cycles(self):
  p=basic();a=new_unit('Aktarma');b=new_unit('Aktarma');a['id']='a1';b['id']='b1';p['facilities']=[a,b]
  p['routes']=[new_route('KARIŞIK','Atık','a1',share=70,mode='pay'),new_route('KARIŞIK','Atık','b1',share=40,mode='pay')]
  with self.assertRaises(ModelError):compute(p)
  p['routes']=[new_route('a1','Atık','b1'),new_route('b1','Atık','a1')]
  with self.assertRaises(ModelError):compute(p)
 def test_bad_character(self):
  p=basic();p['profiles'][0]['values'][0]=101
  with self.assertRaises(ModelError):compute(p)
 def test_period_weights(self):
  p=basic();p['profiles'].append({'name':'Dönem 2','weight':3,'values':[0,100]+[0]*16,'source':'Test'})
  self.assertEqual(profile_for(p)[0][0],.25);self.assertEqual(profile_for(p)[0][1],.75)
 def test_partial(self):
  p=json.loads((BASE/'ornekler/USAK_MEDAS.neten').read_text());p['waste_growth']=0;p['end']=2026
  r=compute(p);self.assertGreater(v(r,'Atık t/yıl|TOPLAM'),0);self.assertEqual(v(r,'Genel denge t/yıl|Kapanış durumu'),'Karakterizasyon bekliyor')
 def test_ko_bk(self):
  z=empty();z[('a',0)]=100
  u=new_unit('Kompost');u['params']={'model':'Fiziksel denge','pre':0,'moisture':60,'vs':75,'degradation':50,'product_moisture':50,'leach':0}
  out,d,l=process(u,z);self.assertAlmostEqual(d['Ürün KM (t)'],25);self.assertAlmostEqual(sumv(out['Ürün']),50);self.assertAlmostEqual(sum(sumv(v) for v in out.values())+l,100)
 def test_ad(self):
  z=empty();z[('a',0)]=100
  u=new_unit('Biyometanizasyon');u['params']={'model':'Fiziksel denge','pre':0,'moisture':75,'vs':80,'bmp':.3,'realization':80,'methane':60,'gas_density':1.2,'solid_share':25,'aid':36,'electric':40,'own_kwh':0}
  out,d,l=process(u,z);self.assertAlmostEqual(sum(sumv(v) for v in out.values())+l,100);self.assertAlmostEqual(d['Metan (Nm³/yıl)'],4800)
 def test_gas_after_closure(self):
  p=example();p['end']=2027;u(p,'dd')['end']=2026
  r=compute(p);self.assertEqual(v(r,'Depolama — koşullu test [dd]|Gömülen t/yıl',2027),0)
  self.assertGreater(v(r,'Depo gazı — sentetik sınama [dg]|CH₄ oluşumu Nm³',2027),0)
  self.assertEqual(v(r,'Depo gazı — sentetik sınama [dg]|CH₄ oluşumu Nm³',2026),0)
 def test_fod(self):
  u=new_unit('Depo gazı/enerji');u['params']={'site':'d','L0':100,'k':.1,'methane':50,'collection':0,'motor_share':0}
  row=YearRow(2027);res=Calculation()
  gas_model(u,2027,365,[(2026,1000)],row,res,'g')
  self.assertAlmostEqual(row.get('g|CH₄ oluşumu Nm³'),9516.25819640405)
 def test_compliance(self):
  p=example();p['compliance']=[{'year':2035,'scope':True,'recoverable':71095.8,'compare':True,'reference':40000,'evaluation':34000,'source':'SENTETİK test'}];r=compute(p)
  self.assertAlmostEqual(v(r,'Mevzuat|2035 kapasite açığı t/yıl',2035),0,places=5);self.assertEqual(v(r,'Mevzuat|Bertaraf azaltımı %',2035),15)
 def test_aty_strict(self):
  u=new_unit('ATY');u['params']['quality']={'calorific':2500,'size':49,'humidity':35,'chlorine':.9,'hg':329,'metals':2499,'pcb':50,'solvent':14,'source':'Sentetik'}
  row=YearRow(2026);r=Calculation();quality_check(u,row,r,2026,'aty')
  self.assertEqual(row.get('aty|ATY kalite sonucu'),'Sayısal sınır sağlanmıyor')
 def test_gov_only(self):
  self.assertTrue(gov_url('https://biruni.tuik.gov.tr/medas/'))
  for url in ['https://example.com','https://lexpera.com.tr','https://gov.tr.example.com','http://tuik.gov.tr','https://tuik.gov.tr:4/','https://tuik.gov.tr:abc']:
   self.assertFalse(gov_url(url))
  self.assertTrue(all(gov_url(x) for x in legal_urls()))
 def test_lock_backup(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'test.neten';a=ProjectFile(path);b=ProjectFile(path)
   self.assertTrue(a.acquire());self.assertFalse(b.acquire());p=basic();a.save(p)
   with self.assertRaises(ModelError):b.save(p)
   a.save(p);self.assertEqual(len(list((path.parent/'NETEN_Yedekler').glob('*.json'))),1);a.release();self.assertTrue(b.acquire());b.release()
 def test_outputs(self):
  p=example();p['end']=2026;r=compute(p)
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);x=d/'a.xlsx';n,m=excel_export(x,p,r);self.assertGreater(n,100)
   w=openpyxl.load_workbook(x,read_only=True,data_only=False);s=w['Yıllık hesap akışı'];rows=list(s.iter_rows(max_row=2,values_only=True));self.assertTrue(any(isinstance(v,str) and v.startswith('=') for v in rows[1]));w.close()
   word_export(d/'a.docx',p,r,2026);pdf_export(d/'a.pdf',p,r,2026);svg_export(d/'a.svg',p,r,2026);png_export(d/'a.png',p,r,2026)
   self.assertTrue(zipfile.is_zipfile(d/'a.docx'));self.assertTrue((d/'a.pdf').read_bytes().startswith(b'%PDF'));self.assertTrue((d/'a.png').read_bytes().startswith(b'\x89PNG'));self.assertIn('<svg',(d/'a.svg').read_text())
 def test_seasonal_projection(self):
  p=basic();p['seasonal']=[{'area':'a','name':'Yaz','from':2026,'to':2027,'days':90,'extra_people':2000,'q':1.5,'source':'SENTETİK'}]
  r=compute(p);wanted=(10000*275+12000*1.5*90)/1000
  self.assertAlmostEqual(v(r,'Atık t/yıl|TOPLAM'),wanted)
  self.assertAlmostEqual(v(r,'Nüfus|TOPLAM'),(10000*275+12000*90)/365)
  p['seasonal'].append({'area':'a','name':'Başka','from':2026,'to':2026,'days':300,'extra_people':0,'source':'test'})
  with self.assertRaises(ModelError):compute(p)
 def test_rich_report(self):
  from reportgen import write_word,write_pdf
  from docx import Document
  p=example();p['end']=2026
  r=compute(p)
  with tempfile.TemporaryDirectory() as folder:
   o=Path(folder);a,b=write_word(o/'report.docx',p,r,2026);self.assertGreaterEqual(a,25);self.assertGreaterEqual(b,5)
   d=Document(o/'report.docx');self.assertEqual(len(d.tables),a)
   self.assertEqual(sum(x.style.name=='Heading 1' and x.text.startswith('Bölüm ') for x in d.paragraphs),10)
   c,e=write_pdf(o/'report.pdf',p,r,2026);self.assertEqual((a,b),(c,e))
 def test_medas(self):
  up=BASE.parents[2]/'upload'
  if not up.exists():self.skipTest('Kaynak kullanıcı dosyaları yerel test ortamında yok')
  p,sp=medas_preview(up/'pivot_ilçe.xls','population');q,sq=medas_preview(up/'pivot_atık.xls','waste');m,sm=medas_preview(up/'muş_pivot-atık.xls','waste')
  self.assertEqual(len(p),114);self.assertEqual(len(q),14);self.assertEqual(len(m),14)
  self.assertEqual(next(x['value'] for x in q if x['year']==2024),1.1);self.assertEqual(next(x['value'] for x in m if x['year']==2024),.94)
if __name__=='__main__':unittest.main(verbosity=2)
