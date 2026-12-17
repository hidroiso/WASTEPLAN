"""Geliştirici aracı: kullanıcının kaynak dosyalarından izlenebilir sınama projesi üretir."""
from pathlib import Path
import sys,json
from engine import *
from dataio import medas_preview
import openpyxl
BASE=Path(__file__).resolve().parent
upload=BASE.parents[2]/'upload'
if len(sys.argv)>1:upload=Path(sys.argv[1])
# Muş: özgün yıllık nüfus serisi ve q; tesis akımları yalnız §9.5 bağımsız doğrulama senaryosu.
p=new_project();p.update(name='Muş — 2026–2062 hesap zinciri SİSTEM SINAMASI',location='Muş',start=2026,end=2062,method='Manuel yıllık seri',waste_growth=.68,growth_source='Muş 2014–2024 kullanıcı kabulü; örnek projeksiyonun ara yuvarlanmış q serisi ayrıca kayıtlı',rounding='Excel karşılaştırma',note='Örnek projeksiyondaki nüfus ve özgül atık değerleri. 2026 hesap testi; diğer yıllarda aynı test yönlendirmesi. Tesis kapasitesi, örtü, gaz ve su katsayıları sentetik işlev testi, gerçek proje kararı değildir.')
w=openpyxl.load_workbook(upload/'Örnek Projeksiyon.xlsx',data_only=True,read_only=True);s=w['3-Atık Projeksiyonu']
for i,name in enumerate(['Bulanık','Hasköy','Korkut','Malazgirt','Merkez','Varto']):
    p['areas'].append({'id':'mus'+str(i),'name':name,'code':'','coverage':100,'method':'Manuel yıllık seri'})
for r in s.iter_rows(min_row=16,max_row=53,max_col=8,values_only=True):
    y=int(r[0]);p['waste'].append({'id':uid(),'area':'*','year':y,'value':r[1],'kind':'q','enabled':True,'source':f'Örnek Projeksiyon.xlsx / 3-Atık Projeksiyonu!B{y-2025+16}, projeksiyon test serisi'})
    for i,a in enumerate(p['areas']):
        p['population'].append({'id':uid(),'area':a['id'],'year':y,'value':r[i+2],'kind':'population','enabled':True,'source':f'Örnek Projeksiyon.xlsx / 3-Atık Projeksiyonu, {y} projeksiyonu'})
ch=[r[0]*100 for r in w['2-Karakterizasyon'].iter_rows(min_row=3,max_row=20,min_col=24,max_col=24,values_only=True)]
w.close()
q,_=medas_preview(upload/'muş_pivot-atık.xls','waste')
p['waste']+= [dict(id=uid(),area='*',year=x['year'],value=x['value'],kind='q',source=x['source'],enabled=True) for x in q if x['year']<2025]
p['profiles']=[{'name':'2026 örnek yıllık ortalama','weight':1,'source':'Örnek Projeksiyon.xlsx / 2-Karakterizasyon!X3:X20','values':ch}]
target=13537.95/17960.347*100;p['capture']=[target if i in GROUPS['Ambalaj'] else 0 for i in range(18)];p['capture_source']='§9.5 sınama: 2026 toplam atığın %15’i ambalaj içerisinde oransal dağıtım; nitelikli sıfır atık belge hesabı değildir.'
def unit(kind,id,name,params=None,**kw):
    u=new_unit(kind,name);u.update(id=id,capacity=1000000,start=2026,end=2062,source='SENTETİK işlev testi — proje tasarım kapasitesi veya saha verisi değildir.',params=params or {});u.update(kw);p['facilities'].append(u);return u
unit('Harici geri kazanım','ayri','Ayrı toplama — alıcı kanıtı eksik',verified=False)
unit('Mekanik ayırma','ma','Mekanik ayırma — test',{'rates':[0]*18})
unit('Kompost','ko','Kompost — yaş kütle testi',{'model':'Yaş kütle','pre':20,'product':28,'secondary':0,'loss':27})
unit('Düzenli depolama','dd','Depolama — koşullu test',{'density':.8,'cover':10,'lot_volume':5000000,'initial_volume':0,'history':[]})
unit('ATY','aty','ATY — seçilmemiş',{},included=False,start=2030)
unit('Biyometanizasyon','bm','Biyometanizasyon — seçilmemiş',{},included=False)
unit('Biyokurutma','bk','Biyokurutma — seçilmemiş',{},included=False)
unit('Depo gazı/enerji','dg','Depo gazı — sentetik sınama',{'site':'dd','L0':100,'k':.1,'methane':55,'collection':70,'motor_share':100,'aid':36,'electric':41,'motor_hours':8000,'own_kwh':0})
unit('Sızıntı suyu/arıtma','ss','Sızıntı suyu — sentetik sınama',{'site':'dd','active_area':410,'closed_area':0,'pond_area':606,'runoff_active':10,'runoff_closed':80,'other_m3_day':.8,'waste_water_m3_year':0,'treat_m3_day':10,'initial_storage':0,'pond_capacity':1000,'rain_mm':[45,45,40,40,30,20,10,10,20,30,40,45],'evap_mm':[10,10,15,20,30,30,30,30,20,15,10,10]})
routes=p['routes']
def rt(a,stream,b,component=-1,share=100,mode='kalan',prior=1):routes.append(new_route(a,stream,b,component,share,mode,prior))
rt('AYRI','Atık','ayri');rt('KARIŞIK','Atık','ma')
# 2026 kompost payı = 19.097,95 / 32.220,321
organ=19097.95/32220.321*100
for c in GROUPS['Organik']:
    rt('ma','Bakiye','ko',c,organ,'pay',1);rt('ma','Bakiye','dd',c,100,'kalan',2)
for c in GROUPS['Bakiye']:rt('ma','Bakiye','dd',c)
for st in ['Ön işlem reddi','Ürün','Bakiye','İkinci ürün']:rt('ko',st,'dd')
# Yanabilir ve kalan ambalaj intentionally unresolved: §9.5.
p['note']+=' Açık yanabilir/ambalaj rotası bilinçli testtir; kullanıcı alıcı seçmelidir.'
(BASE/'ornekler'/'MUS_2026_2062.neten').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8')
# Uşak: sadece gerçek MEDAS kayıtları; karakterizasyon ve büyüme oranı bilinçli boş.
q=new_project();q.update(name='Uşak — aktarılan MEDAS veri seti',location='Uşak',start=2026,end=2062,method='İLBANK',waste_growth=None,note='Gerçek TÜİK nüfus ve kişi başı belediye atığı kayıtları. Fizibilite için artış oranı, karakterizasyon ve tesis verileri kullanıcı tarafından girilir.')
pv,_=medas_preview(upload/'pivot_ilçe.xls','population');wc,_=medas_preview(upload/'pivot_atık.xls','waste')
labels=list(dict.fromkeys(x['label'] for x in pv))
for i,label in enumerate(labels):q['areas'].append({'id':'usak'+str(i),'name':label,'code':label.rsplit('-',1)[-1],'coverage':100,'method':''})
mp={x['name']:x['id'] for x in q['areas']}
q['population']=[dict(id=uid(),area=mp[x['label']],year=x['year'],value=x['value'],kind='population',source=x['source'],enabled=True) for x in pv]
q['waste']=[dict(id=uid(),area='*',year=x['year'],value=x['value'],kind='q',source=x['source'],enabled=True) for x in wc]
(BASE/'ornekler'/'USAK_MEDAS.neten').write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8')
print('Muş',len(p['population']),len(p['waste']),'Uşak',len(q['population']),len(q['waste']))
