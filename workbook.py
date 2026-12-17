"""NETEN Excel düzeni: hesap motorunun tek kaynaktan beslendiği çalışma sayfaları.

Ana projeksiyon görünümü kullanıcının A:IX düzenini dinamik ilçe/tesis kolonlarıyla
yeniden kurar. Hesap hücresi üzerine değer yazılmaz; girdi hücresi proje kaydını
değiştirir. İleri işlemlerin izleri ayrı ayrıntı sayfasında kaybolmadan kalır.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from collections import defaultdict
from datetime import datetime
import copy, re, calendar, math
from engine import (COMPONENTS,GROUPS,KINDS,SUPPORT,TERMINALS,ModelError,pct,num,yr,
                    new_unit,new_route,uid,effective,status,profile_for,topology)
from dataio import ordered_keys

GROUP_ORDER=['Yıl ve özgül atık','Nüfus','Nüfus %','Atık Projeksiyonu (Toplam)',
    'Yanabilen Atık Projeksiyonu','Bakiye Atıklar','Tehlikeli ve Elektronik',
    'Organik Atık Projeksiyonu','Ambalaj Atıkları Projeksiyonu','Toplam Atık Miktarı',
    'Toplam Atık Miktarı Azaltımı','Aktarma','Mekanik Ayırma Tesisi',
    'Ayrı Toplama / Ambalaj Ayırma','Atıktan Türetilmiş Yakıt Üretim Tesisi',
    'Biyometanizasyon Tesisi','Biyokurutma Tesisi','Kompost Tesisi',
    'Düzenli Depolama Tesisi','Harici Tesisler','Kümülatif','Taşıt Sayısı',
    'Araç Kapasitesi','Yıkama Suyu','Depo Gazı ve Enerji','Sızıntı Suyu',
    'Genel Kütle Dengesi','Mevzuat Kontrolü','Fizibilite']
GROUP_PALETTE={
    'Yıl ve özgül atık':'#DCE9D7','Nüfus':'#C6D9B3','Nüfus %':'#D9E8C7',
    'Atık Projeksiyonu (Toplam)':'#C1D9ED','Yanabilen Atık Projeksiyonu':'#F7DDB5',
    'Bakiye Atıklar':'#E7DFCF','Tehlikeli ve Elektronik':'#F7D5D1',
    'Organik Atık Projeksiyonu':'#D3E5BD','Ambalaj Atıkları Projeksiyonu':'#D5E8E9',
    'Toplam Atık Miktarı':'#B9D5E5','Toplam Atık Miktarı Azaltımı':'#FCE9A9',
    'Mekanik Ayırma Tesisi':'#BAD8CF','Ayrı Toplama / Ambalaj Ayırma':'#D8EACA',
    'Atıktan Türetilmiş Yakıt Üretim Tesisi':'#EAD7B9','Biyometanizasyon Tesisi':'#D3D8EF',
    'Biyokurutma Tesisi':'#EDD8BC','Kompost Tesisi':'#C4DCAC','Düzenli Depolama Tesisi':'#D8DCC5',
    'Kümülatif':'#D4DDDB','Genel Kütle Dengesi':'#C4D7E9','Mevzuat Kontrolü':'#F8E1B4',
    'Depo Gazı ve Enerji':'#DBE4C8','Sızıntı Suyu':'#C8E0ED'}
KINDBLOCK={'Aktarma':'Aktarma','Mekanik ayırma':'Mekanik Ayırma Tesisi',
 'Ayrı toplama/ambalaj ayırma':'Ayrı Toplama / Ambalaj Ayırma','ATY':'Atıktan Türetilmiş Yakıt Üretim Tesisi',
 'Biyometanizasyon':'Biyometanizasyon Tesisi','Biyokurutma':'Biyokurutma Tesisi','Kompost':'Kompost Tesisi',
 'Düzenli depolama':'Düzenli Depolama Tesisi','Harici geri kazanım':'Harici Tesisler','Harici bertaraf':'Harici Tesisler',
 'Depo gazı/enerji':'Depo Gazı ve Enerji','Sızıntı suyu/arıtma':'Sızıntı Suyu'}
PARAM_LABELS={'pre':('Ön işlem reddi','%'),'product':('Ürün oranı','%'),'secondary':('İkinci ürün oranı','%'),'loss':('Net ayrışma / proses kaybı','%'),'moisture':('Girdi nemi','%'),'vs':('UKM / KM','%'),'degradation':('UKM bozunma','%'),'product_moisture':('Ürün nemi','%'),'leach':('Serbest proses suyu','t/t'),'released_water':('Fiilen ayrılan su','%'),'input_moisture':('Ölçülen girdi nemi','%'),'density':('Sıkışmış yoğunluk','t/m³'),'cover':('Örtü / atık hacmi','%'),'lot_volume':('İzinli lot hacmi','m³'),'initial_volume':('Önceki dolum hacmi','m³'),'L0':('Metan potansiyeli L₀','Nm³ CH₄/t'),'k':('Bozunma k','1/yıl'),'methane':('Metan oranı','%'),'collection':('Gaz yakalama','%'),'motor_share':('Motor payı','%'),'aid':('Alt ısıl değer','MJ/Nm³'),'electric':('Elektrik verimi','%'),'motor_hours':('Motor çalışma saati','saat/yıl'),'own_kwh':('Öz tüketim','kWh/yıl'),'bmp':('BMP','Nm³ CH₄/kg UKM'),'realization':('BMP gerçekleşme','%'),'gas_density':('Gaz yoğunluğu','kg/Nm³'),'solid_share':('Katı ürün payı','%'),'active_area':('Aktif lot alanı','m²'),'closed_area':('Kapalı lot alanı','m²'),'pond_area':('Havuz alanı','m²'),'runoff_active':('Aktif yüzey akışı','%'),'runoff_closed':('Kapalı yüzey akışı','%'),'other_m3_day':('Diğer kirli su','m³/gün'),'waste_water_m3_year':('Atıktan ayrılan su','m³/yıl'),'treat_m3_day':('Arıtma kapasitesi','m³/gün'),'initial_storage':('Başlangıç havuz stoğu','m³'),'pond_capacity':('Kullanılabilir havuz','m³')}
PARAM_BY_KIND={
'Mekanik ayırma':['input_moisture','released_water'],'Ayrı toplama/ambalaj ayırma':['input_moisture','released_water'],
'Kompost':['pre','loss','product','secondary','moisture','vs','degradation','product_moisture','leach'],
'Biyokurutma':['pre','loss','product','secondary','moisture','vs','degradation','product_moisture','leach'],
'ATY':['pre','loss','product','secondary','moisture','product_moisture','leach'],
'Biyometanizasyon':['pre','loss','product','secondary','moisture','vs','bmp','realization','methane','gas_density','solid_share','aid','electric','own_kwh'],
'Düzenli depolama':['density','cover','lot_volume','initial_volume'],
'Depo gazı/enerji':['L0','k','methane','collection','motor_share','aid','electric','motor_hours','own_kwh'],
'Sızıntı suyu/arıtma':['active_area','closed_area','pond_area','runoff_active','runoff_closed','other_m3_day','waste_water_m3_year','treat_m3_day','initial_storage','pond_capacity']}
@dataclass
class GCell:
    value:object=None
    rule:str=''
    expression:str=''
    source:str=''
    token:tuple|None=None
    choices:dict|None=None
    engine_key:str|None=None
    total:bool=False
    warning:bool=False
    excel:str|None=None
@dataclass
class Column:
    id:str
    group:str
    sub:str
    title:str
    unit:str=''
    width:int=105
@dataclass
class Sheet:
    name:str
    columns:list[Column]=field(default_factory=list)
    rows:list[list[GCell]]=field(default_factory=list)
    frozen:int=1
    note:str=''
    def cell(self,r,c):return self.rows[r][c]
    def idx(self,id):return next(i for i,c in enumerate(self.columns) if c.id==id)
    def add(self,id,group,sub,title,unit,values,width=110):
        self.columns.append(Column(id,group,sub,title,unit,width))
        while len(self.rows)<len(values):self.rows.append([])
        for row,v in zip(self.rows,values):row.append(v if isinstance(v,GCell) else GCell(v))
    def col_count(self):return len(self.columns)
def letters(n):
    s=''
    while n:
        n,r=divmod(n-1,26);s=chr(65+r)+s
    return s
def human(v,unit=''):
    if v is None or v=='':return ''
    if isinstance(v,bool):return '✓' if v else '☐'
    if isinstance(v,(int,float)):
        if abs(v)<1e-7:v=0
        if unit in ('kişi','adet','yıl','gün','') and isinstance(v,int):return str(v) if unit=='yıl' else f'{v:,}'.replace(',','.')
        dec=3 if unit in ('kg/kişi-gün','%','t/yıl','t/gün') else 2
        if unit in ('kişi','adet','gün','saat'):dec=0
        return f'{v:,.{dec}f}'.replace(',','_').replace('.',',').replace('_','.')
    return str(v)
def calc_cell(rc,key,token=None,total=False,warning=False):
    c=rc.cells.get(key) if rc else None
    return GCell(c.value if c else None,c.rule if c else '',c.expression if c else '',c.source if c else '',token=token,engine_key=key,total=total,warning=warning,excel=c.excel if c else None)
def val(c):return c.value if c else None
def record(p,kind,area,year):
    return next((r for r in p.get(kind,[]) if r['area']==area and int(r['year'])==year and r.get('enabled',True)),None)
def common_q(p):
    return not p.get('seasonal') and not any(r.get('enabled',True) and (r['area']!='*' or r.get('kind','q')!='q') for r in p.get('waste',[]))
def safe_name(u):return re.sub(r'\s*— (?:test|yaş kütle testi|koşullu test|sentetik sınama|seçilmemiş)$','',u['name'],flags=re.I)
def route_label(p,r):
    names={u['id']:safe_name(u) for u in p['facilities']};names.update(AYRI='Kaynakta ayrı',KARIŞIK='Karışık')
    c=int(r.get('component',-1));return names.get(r['source'],r['source'])+' → '+names.get(r['target'],r['target'])+(' / '+COMPONENTS[c] if c>=0 else '')
def units_for(p,show_unselected=False):
    return [u for u in p['facilities'] if show_unselected or u.get('included',True)]
def build_main(p,result,show_unselected=False,expanded=False):
    """Ana Excel sayfası: projeksiyonun gerçek sırası ve okunur başlıklar."""
    rows={r.year:r for r in result.rows} if result else {}
    years=list(range(yr(p['start']),yr(p['end'])+1))
    s=Sheet('Atık Projeksiyonu',frozen=2,note='Sarı = girdi • Beyaz = hesap • Yeşil = toplam • Açık akım turuncu. Çift tık / F2: girdi düzenle.')
    def add(id,g,sub,title,unit,fn,width=112):
        s.add(id,g,sub,title,unit,[fn(y,rows.get(y)) for y in years],width)
    def eng(id,g,sub,title,unit,k,total=False,width=112,warning=False):
        add(id,g,sub,title,unit,lambda y,r:calc_cell(r,k,total=total,warning=warning),width)
    def dyn(id,g,sub,title,unit,fn,width=112):
        add(id,g,sub,title,unit,fn,width)
    def derived(r,x,expr,rule='KD-01',total=False,warning=False):
        return GCell(x if r else None,rule,expr,'Hesap motoru akım/kütle kayıtları',total=total,warning=warning)
    def sumkeys(r,keys):
        if r is None:return None
        values=[r.cells[k].value for k in keys if k in r.cells and isinstance(r.cells[k].value,(int,float))]
        return sum(values) if values else None
    areas=p['areas'];prefix={a['id']:f'{a["name"]} [{a["id"]}]' for a in areas}
    flows=defaultdict(float);flow_group=defaultdict(float);flow_pair=defaultdict(float)
    if result:
        for f in result.flows:
            flows[(f['year'],f['source'],f['target'],f['stream'])]+=f['tons']
            flow_pair[(f['year'],f['source'],f['target'])]+=f['tons']
            if f['component'] in COMPONENTS:
                ix=COMPONENTS.index(f['component'])
                for g,ids in GROUPS.items():
                    if ix in ids:flow_group[(f['year'],f['source'],f['target'],g)]+=f['tons']
    add('year','Yıl ve özgül atık','Takvim','Yıl','yıl',lambda y,r:GCell(y,'PRJ-08','Takvim yılı'),62)
    def qcell(y,r):
        c=calc_cell(r,'Özgül atık|TOPLAM ağırlıklı')
        if common_q(p):
            m=record(p,'waste','*',y)
            if m:c.value=m['value'];c.source=m.get('source','');c.expression='Girilen ortak kişi başı atık'
            if m or r is None:c.token=('q',y,'*')
        return c
    add('q','Yıl ve özgül atık','Kişi başı atık','Kişi başına düşen katı atık','kg/kişi-gün',qcell,138)
    for a in areas:
        aid=a['id'];key='Nüfus|'+prefix[aid]
        def ncell(y,r,a=a,aid=aid,key=key):
            c=calc_cell(r,key)
            if a.get('coverage',100)==100 and not any(z.get('area')==aid and int(z['from'])<=y<=int(z['to']) for z in p.get('seasonal',[])):
                m=record(p,'population',aid,y)
                if m or r is None or (a.get('method') or p['method'])=='Manuel yıllık seri':c.token=('pop',y,aid)
                if m:c.value=m['value'];c.source=m.get('source','')
            return c
        add('n:'+aid,'Nüfus','Hizmet nüfusu',a['name'],'kişi',ncell,102)
    eng('n:sum','Nüfus','Hizmet nüfusu','Toplam','kişi','Nüfus|TOPLAM',True,120)
    for a in areas:eng('np:'+a['id'],'Nüfus %','Nüfus payı',a['name'],'%','Nüfus payı %|'+prefix[a['id']],width=84)
    dyn('np:sum','Nüfus %','Nüfus payı','Toplam','%',lambda y,r:derived(r,sumkeys(r,['Nüfus payı %|'+prefix[a['id']] for a in areas]),'Σ ilçe nüfus payları',total=True),85)
    for a in areas:eng('m:'+a['id'],'Atık Projeksiyonu (Toplam)','İlçe toplam atığı',a['name'],'t/yıl','Atık t/yıl|'+prefix[a['id']])
    eng('m:sum','Atık Projeksiyonu (Toplam)','İlçe toplam atığı','Toplam','t/yıl','Atık t/yıl|TOPLAM',True,125)
    for short,group in [('Yanabilen','Yanabilen Atık Projeksiyonu'),('Bakiye','Bakiye Atıklar'),('Özel/tehlikeli','Tehlikeli ve Elektronik'),('Organik','Organik Atık Projeksiyonu'),('Ambalaj','Ambalaj Atıkları Projeksiyonu')]:
        eng('pct:'+short,group,'Karakterizasyon','Oran','%','Kompozisyon %|'+short,width=86)
        for a in areas:eng('part:'+short+':'+a['id'],group,'İlçe bazında',a['name'],'t/yıl','İlçe kompozisyon|'+prefix[a['id']]+' / '+short)
        eng('part:'+short+':sum',group,'İlçe bazında','Toplam','t/yıl','Kompozisyon t/yıl|'+short,True,120)
        if short=='Ambalaj':
            for c in ('Kâğıt-karton','Plastik','Cam','Metal'):
                def norm(y,r,c=c):
                    a=val(r.cells.get('Kompozisyon %|'+c)) if r else None;b=val(r.cells.get('Kompozisyon %|Ambalaj')) if r else None
                    return derived(r,a/b*100 if a is not None and b else None,'Alt grup oranı = bileşen ana atık oranı / ambalaj oranı × 100','AK-01')
                dyn('norm:'+c,group,'Ambalaj içindeki pay',c,'%',norm,96)
            for c in ('Kâğıt-karton','Plastik','Cam','Metal'):eng('pack:'+c,group,'Ambalaj miktarları',c,'t/yıl','Kompozisyon t/yıl|'+c)
    for c in ('Bakiye','Organik','Yanabilen','Özel/tehlikeli','Ambalaj'):
        eng('sum:'+c,'Toplam Atık Miktarı','Kompozisyon toplamı',c,'t/yıl','Kompozisyon t/yıl|'+c)
    eng('sum:all','Toplam Atık Miktarı','Kompozisyon toplamı','Toplam','t/yıl','Atık t/yıl|TOPLAM',True,126)
    g='Toplam Atık Miktarı Azaltımı'
    def target(y,r):
        ex=p.get('annual_capture_targets',{}).get(str(y))
        if ex is not None:return GCell(ex,'AK-02','Ambalajdan ayrı toplama hedefi, toplam atığın yüzdesi','Kullanıcı yıllık kabulü',('target',y))
        if r:
            m=val(r.cells.get('Atık t/yıl|TOPLAM'));a=sumkeys(r,['Ayrı toplama t/yıl|'+COMPONENTS[i] for i in GROUPS['Ambalaj']])
            return GCell(a/m*100 if a is not None and m else None,'AK-02','Ambalajdan ayrı toplama / toplam × 100','Fraksiyon bazlı kabul',('target',y))
        return GCell(None,'AK-02','Yıllık hedef giriniz','',('target',y))
    dyn('target',g,'Kaynakta ayrı toplama','Ambalajdan ayrı toplama hedefi','%',target,154)
    ref=original_reference(p)
    if ref:
        refmap={int(r[0].value):r[ref.idx('ref:FH')].value for r in ref.rows if isinstance(r[0].value,(int,float))}
        dyn('reference_target',g,'Özgün Excel — yalnız kıyas','Excel azaltım oranı','%',lambda y,r:GCell(refmap.get(y)*100 if isinstance(refmap.get(y),(int,float)) else None,'Referans','Özgün Excel FH; hesap motoruna uygulanmaz','Örnek Projeksiyon.xlsx',warning=isinstance(refmap.get(y),(int,float)) and r is not None and val(r.cells.get('Kompozisyon %|Ambalaj')) is not None and refmap[y]*100>val(r.cells.get('Kompozisyon %|Ambalaj'))+1e-7),125)
    eng('capture',g,'Kaynakta ayrı toplama','Ayrı toplanan atık','t/yıl','Ayrı toplama|TOPLAM',True,135)
    eng('mixed',g,'Kaynakta ayrı toplama','Karışık atık miktarı','t/yıl','Karışık atık|TOPLAM',True,135)
    dyn('capturecheck',g,'Kontrol','Kütle farkı','t/yıl',lambda y,r:derived(r,(val(r.cells.get('Atık t/yıl|TOPLAM'))-val(r.cells.get('Ayrı toplama|TOPLAM'))-val(r.cells.get('Karışık atık|TOPLAM'))) if r and all(k in r.cells for k in ['Atık t/yıl|TOPLAM','Ayrı toplama|TOPLAM','Karışık atık|TOPLAM']) else None,'Toplam − ayrı − karışık','KD-01',True),105)
    unitlist=units_for(p,show_unselected);nameby={u['id']:safe_name(u) for u in p['facilities']}
    # Process blocks same relative order as reference; all actual unit instances remain independent.
    for group in GROUP_ORDER:
        for u in unitlist:
            if KINDBLOCK[u['kind']]!=group or u['kind'] in SUPPORT:continue
            uid_=u['id'];pr=f'{u["name"]} [{uid_}]';title=safe_name(u)
            def sub(t):return title+' · '+t if sum(1 for a in unitlist if KINDBLOCK[a['kind']]==group)>1 else t
            dyn(uid_+':status',group,sub('İşletme'),'Durum','',lambda y,r,u=u:GCell(status(u,y),'T34','İşletme dönemi / yıllık duruş','',('active_year',u['id'],y) if u.get('included',True) and int(u['start'])<=y<=int(u['end']) else None,choices={'Faal':True,'Duruş':False}),104)
            def cap(y,r,u=u,pr=pr):
                eu=effective(u,y)
                return GCell(eu.get('capacity'),'KD-02','Girilen nominal kapasite ('+eu.get('unit','t/yıl')+')',u.get('source',''),('capacity_year',u['id'],y))
            dyn(uid_+':cap',group,sub('İşletme'),'Girilen kapasite','',cap,125)
            dyn(uid_+':capunit',group,sub('İşletme'),'Kapasite birimi','',lambda y,r,u=u:GCell(effective(u,y).get('unit'),'KD-02','Nominal kapasite birimi','',('unit_year',u['id'],y),choices={a:a for a in ['t/yıl','t/gün','t/saat']}),91)
            eng(uid_+':available',group,sub('İşletme'),'Kullanılabilir kapasite','t/yıl',pr+'|Kapasite t/yıl')
            eng(uid_+':in',group,sub('Girdi (Toplam)'),'Toplam girdi','t/yıl',pr+'|Giriş t/yıl',True,125)
            eng(uid_+':day',group,sub('Girdi (Toplam)'),'Günlük ortalama','t/gün',pr+'|Günlük ortalama t/gün')
            if u['kind'] in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma'):
                for g2 in ('Organik','Bakiye','Yanabilen','Ambalaj','Özel/tehlikeli'):
                    ks=[pr+'|Giriş / '+COMPONENTS[i] for i in GROUPS[g2]]
                    dyn(uid_+':in:'+g2,group,sub('Girdi (Kompozisyon)'),{'Organik':'Biyobozunur','Ambalaj':'Geri dönüşebilir','Özel/tehlikeli':'Tehlikeli / elektronik'}.get(g2,g2),'t/yıl',lambda y,r,ks=ks:derived(r,sumkeys(r,ks),'Σ karakterizasyon bileşenleri'))
                    dyn(uid_+':in_day:'+g2,group,sub('Girdi (Kompozisyon)'),g2,'t/gün',lambda y,r,ks=ks:derived(r,sumkeys(r,ks)/(365+calendar.isleap(y)) if sumkeys(r,ks) is not None else None,'Yıllık / takvim günü'))
            # Essential process inputs inline, user can modify by year.
            ps=u.get('params',{});model=ps.get('model','Yaş kütle')
            chosen=PARAM_BY_KIND.get(u['kind'],[])
            if u['kind'] in ('Kompost','ATY','Biyokurutma','Biyometanizasyon'):
                chosen=chosen[:4] if model=='Yaş kütle' else [k for k in chosen if k not in ('loss','product','secondary')]
            for k in chosen:
                if k=='initial_volume':continue
                lab,un=PARAM_LABELS[k]
                dyn(uid_+':param:'+k,group,sub('Proses kabulleri'),lab,un,lambda y,r,u=u,k=k:GCell(effective(u,y)['params'].get(k),'Proje kabulü','Yıla özgü kullanıcı girdisi',u.get('source',''),('param_year',u['id'],y,k)),115)
            if u['kind']=='Düzenli depolama':
                inz=sorted({(f['source'],f['stream']) for f in (result.flows if result else []) if f['target']==uid_})
                # Include configured routes even if the current scenario is zero.
                inz=sorted(set(inz)|{(r['source'],r['stream']) for r in p['routes'] if r['target']==uid_})
                for src,stream in inz:
                    dyn(uid_+':from:'+src+':'+stream,group,sub('Girdi — kaynağa göre'),nameby.get(src,src)+' / '+stream,'t/yıl',lambda y,r,src=src,stream=stream,uid_=uid_:derived(r,flows[(y,src,uid_,stream)],'Σ gerçek kabul edilen kaynak akımı'),152)
                for k,title2,un in [('Gömülen t/yıl','Toplam düzenli depolama','t/yıl'),('Atık hacmi m³','Sıkışmış atık hacmi','m³/yıl'),('Örtü hacmi m³','Örtü hacmi','m³/yıl'),('Yıllık dolum m³','Toplam dolum','m³/yıl')]:
                    eng(uid_+':'+k,group,sub('Çıktı'),title2,un,pr+'|'+k,True,126)
            elif u['kind'] in TERMINALS:
                eng(uid_+':terminal',group,sub('Nihai kabul'),'Nihai varış','t/yıl',pr+'|Nihai kabul t/yıl',True)
            else:
                proc_columns=[('Ön işlem sonrası (t)','Ön işlem sonrası','t/yıl'),('Ön işlem reddi t/yıl','Ön işlem fire','t/yıl'),('Net proses çıkışı/kayıp t','Ayrışma / proses kaybı','t/yıl'),('Bakiye t/yıl','Kompost / proses atığı' if u['kind']=='Kompost' else 'Bakiye','t/yıl'),('Ürün t/yıl','Kompost ürünü' if u['kind']=='Kompost' else 'ATY ürünü' if u['kind']=='ATY' else 'Ürün','t/yıl'),('İkinci ürün t/yıl','İkinci ürün','t/yıl'),('Proses suyu t/yıl','Proses suyu','t/yıl'),('Atık t/yıl','Aktarılan atık','t/yıl'),('Kütle farkı t','Kontrol','t/yıl')]
                for key,lab,un in proc_columns:
                    exists=any(pr+'|'+key in r.cells for r in rows.values())
                    if exists or key in ('Ürün t/yıl','Bakiye t/yıl','Net proses çıkışı/kayıp t','Kütle farkı t') or u['kind']=='Kompost' and 'Ön işlem' in key:
                        eng(uid_+':'+key,group,sub('Çıktı'),lab,un,pr+'|'+key,key=='Kütle farkı t',120,key=='Kütle farkı t')
                # Facility-specific detailed technical outputs are not hidden in another form.
                for key in dict.fromkeys(k for r in rows.values() for k in r.cells if k.startswith(pr+'|') and ' / ' not in k.split('|',1)[1] and not k.endswith('Durum')):
                    lab=key.split('|',1)[1]
                    if lab in [k for k,_,_ in proc_columns] or lab in ('Giriş t/yıl','Günlük ortalama t/gün','Kapasite t/yıl','Girilen kapasite','Kapasite birimi'):continue
                    eng(uid_+':detail:'+lab,group,sub('Proses ayrıntısı'),lab,'',key,width=138)
            if u['kind'] in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma'):
                targets=sorted({r['target'] for r in p['routes'] if r['source']==uid_})
                for dest in targets:
                    relevant=[r for r in p['routes'] if r['source']==uid_ and r['target']==dest]
                    for gg in ('Organik','Bakiye','Yanabilen','Ambalaj','Özel/tehlikeli'):
                        if not any(int(r.get('component',-1)) in [-1]+GROUPS[gg] for r in relevant):continue
                        lab=nameby.get(dest,dest)+' — '+('Biyobozunur' if gg=='Organik' else gg)
                        dyn(uid_+':outgroup:'+dest+':'+gg,group,sub('Çıktı — kompozisyon ve hedef'),lab,'t/yıl',lambda y,r,dest=dest,gg=gg,uid_=uid_:derived(r,flow_group[(y,uid_,dest,gg)],'Σ seçili bileşenin gerçek hedefe sevk edilen kütlesi','KD-03'),150)
                        if gg=='Organik':
                            ks=[pr+'|Giriş / '+COMPONENTS[i] for i in GROUPS['Organik']]
                            dyn(uid_+':outpct:'+dest+':'+gg,group,sub('Çıktı — kompozisyon ve hedef'),lab+' oranı','%',lambda y,r,dest=dest,gg=gg,uid_=uid_,ks=ks:derived(r,flow_group[(y,uid_,dest,gg)]/sumkeys(r,ks)*100 if sumkeys(r,ks) else None,'Hedefe giden organik / organik girdi ×100','KD-03'),125)
            if u['kind']=='Kompost':
                ks=pr+'|Ön işlem sonrası (t)'
                dyn(uid_+':post_day',group,sub('Çıktı'),'Kompostlaştırma günlük girdi','t/gün',lambda y,r,ks=ks:derived(r,val(r.cells.get(ks))/(365+calendar.isleap(y)) if r and val(r.cells.get(ks)) is not None else None,'Ön işlem sonrası / takvim günü'),130)
            # Actual component route (by route id) and share cell side-by-side: no hidden routing.
            for rr in [r for r in p['routes'] if r['source']==uid_]:
                rid=rr['id'];targetname=nameby.get(rr['target'],rr['target']);comp=int(rr.get('component',-1))
                label=targetname+' / '+(COMPONENTS[comp] if comp>=0 else rr['stream'])
                dyn('share:'+rid,group,sub('Çıktı — tesislere dağılım'),label+' payı','%',lambda y,r,rr=rr:GCell(rr.get('year_shares',{}).get(str(y),rr['share']),'KD-03','Yıllık yönlendirme payı, '+rr['mode'],'',('route_year',rr['id'],y)),145)
                key='Rota|'+rid+' '+uid_+' → '+next(q['name'] for q in p['facilities'] if q['id']==rr['target'])
                eng('route:'+rid,group,sub('Çıktı — tesislere dağılım'),label,'t/yıl',key,width=150)
            dyn(uid_+':waiting',group,sub('Kontrol'),'Bekleyen / açık rota','t/yıl',lambda y,r,uid_=uid_:derived(r,flow_pair[(y,uid_,'BEKLEYEN')],'Σ varışı olmayan ünite çıkışı','KD-03',True,True),137)
    for u in unitlist:
        if u['kind']!='Düzenli depolama':continue
        pr=f'{u["name"]} [{u["id"]}]'
        for key,title,un in [('Kümülatif t','Kümülatif gömülen','t'),('Kümülatif dolum m³','Kümülatif dolum','m³'),('Kalan lot hacmi m³','Kalan izinli hacim','m³')]:
            eng(u['id']+':'+key,'Kümülatif',safe_name(u),title,un,pr+'|'+key,True,130)
    for a in areas:eng('truck:'+a['id'],'Taşıt Sayısı','İlçe araç ihtiyacı',a['name'],'adet','Taşıma|'+prefix[a['id']]+' / Araç sayısı',width=95)
    eng('truck:sum','Taşıt Sayısı','İlçe araç ihtiyacı','Toplam','adet','Taşıma|Toplam araç (ayrı filolar)',True)
    for k,lab,un in [('payload','Araç yükü','t/sefer'),('trips','Sefer / araç-gün','adet'),('days','Çalışma günü','gün'),('availability','Kullanılabilirlik','%'),('peak','Pik katsayı','')]:
        dyn('tr:'+k,'Araç Kapasitesi','Nakliye kabulü',lab,un,lambda y,r,k=k:GCell(p.get('transport',{}).get(k),'TR-01','Proje geneli nakliye girdisi','',('transport',k)),104)
    for k,lab,un in [('wash_per_trip','Sefer başına yıkama','adet'),('wash_m3','Yıkama başına su','m³')]:
        dyn('wash:'+k,'Yıkama Suyu','Yıkama kabulü',lab,un,lambda y,r,k=k:GCell(p.get('transport',{}).get(k),'TR-02','Proje geneli yıkama girdisi','',('transport',k)),110)
    eng('washdaily','Yıkama Suyu','Su tüketimi','Günlük ortalama','m³/gün','Taşıma|Yıkama suyu günlük ortalama m³')
    eng('washannual','Yıkama Suyu','Su tüketimi','Yıllık toplam','m³/yıl','Taşıma|Yıkama suyu toplam m³/yıl',True)
    for u in unitlist:
        if u['kind'] not in SUPPORT:continue
        group=KINDBLOCK[u['kind']];pr=f'{u["name"]} [{u["id"]}]'
        for key in PARAM_BY_KIND[u['kind']]:
            if key=='initial_storage':continue
            lab,un=PARAM_LABELS[key]
            dyn(u['id']+':param:'+key,group,safe_name(u)+' · Girdi',lab,un,lambda y,r,u=u,key=key:GCell(effective(u,y)['params'].get(key),'Proje kabulü','Yılın etkin parametresi',u.get('source',''),('param_year',u['id'],y,key)),120)
        for key in dict.fromkeys(k for r in rows.values() for k in r.cells if k.startswith(pr+'|') and not ' ay ' in k):
            label=key.split('|',1)[1]
            eng(u['id']+':detail:'+label,group,safe_name(u)+' · Hesap',label,'',key,width=145)
    for lab in ['Düzenli depolama','Harici bertaraf','Belgeli geri kazanıma yönelen','Kanıtı eksik nihai alıcı','Net proses kaybı','Bekleyen/rotasız','Kütle farkı','Kapanış durumu']:
        eng('balance:'+lab,'Genel Kütle Dengesi','Nihai kütle kontrolü',lab,'' if lab=='Kapanış durumu' else 't/yıl','Genel denge t/yıl|'+lab,True,147,lab in ('Bekleyen/rotasız','Kanıtı eksik nihai alıcı','Kütle farkı'))
    for key in dict.fromkeys(k for r in rows.values() for k in r.cells if k.startswith(('Mevzuat|','Fizibilite TL|'))):
        gr='Mevzuat Kontrolü' if key.startswith('Mevzuat|') else 'Fizibilite'
        eng('other:'+key,gr,'Değerlendirme',key.split('|')[1],'',key,width=150)
    if expanded and result:
        used={c.engine_key for rr in s.rows for c in rr if c.engine_key}
        for k in ordered_keys(result.keys()):
            if k in used:continue
            a,b=k.split('|',1);title=re.sub(r'\s*\[[^\]]+\]','',b)
            eng('extra:'+k,'Ayrıntılı hesaplar',re.sub(r'\s*\[[^\]]+\]','',a),title,'',k,width=150)
    # Column order must follow actual reference blocks (support/transport/financial may be generated later).
    rank={a:i for i,a in enumerate(GROUP_ORDER)}
    order=sorted(range(len(s.columns)),key=lambda i:rank.get(s.columns[i].group,999))
    s.columns=[s.columns[i] for i in order];s.rows=[[r[i] for i in order] for r in s.rows]
    return s

def project_sheet(p):
    from engine import METHODS
    s=Sheet('Proje Bilgileri',frozen=1,note='Proje adı, çalışma yılı, yöntem ve atık artışını doğrudan düzenleyin. TÜİK/manuel nüfus ve atık kayıtları öteki sayfalardadır.')
    fields=[('name','Proje adı','',None),('location','İl / saha','',None),('start','İlk projeksiyon yılı','yıl',None),('end','Son projeksiyon yılı','yıl',None),('method','Nüfus projeksiyonu yöntemi','',{k:k for k in METHODS}),('waste_growth','Kişi başı atık yıllık artışı','%',None),('growth_source','Atık artış oranı kaynağı','',None),('rounding','Hesap hassasiyeti','',{k:k for k in ['Tam hassasiyet','Excel karşılaştırma']}),('note','Proje açıklaması','',None)]
    s.add('field','Proje','Girdiler','Alan','',[GCell(l) for k,l,u,o in fields],280)
    s.add('val','Proje','Girdiler','Değer','',[GCell(p.get(k),'Proje girdisi','Kullanıcı proje kabulü','',('project',k),o) for k,l,u,o in fields],460)
    s.add('unit','Proje','Girdiler','Birim','',[GCell(u) for k,l,u,o in fields],120)
    return s
def data_sheet(p,result,kind):
    s=Sheet('Nüfus Verileri' if kind=='population' else 'Atık Verileri',frozen=1,note='TÜİK veya manuel kaynak yılları. Sarı hücreye doğrudan yazabilir, Excel’den aralık yapıştırabilirsiniz.')
    years=sorted(set(range(yr(p['start']),yr(p['end'])+1))|{int(r['year']) for r in p.get(kind,[])})
    s.add('year','Veri','Takvim','Yıl','yıl',[GCell(y) for y in years],70)
    areas=[(a['id'],a['name']) for a in p['areas']]
    if kind=='waste':areas=[('*','İl geneli / ortak')]+areas
    for aid,name in areas:
        cells=[]
        for y in years:
            r=record(p,kind,aid,y)
            if r and kind=='waste' and r.get('kind','q')!='q':
                cells.append(GCell(r['value'],'PRJ-07','Kantar ton/yıl kaydı — kaynak formunda düzenlenir',r.get('source',''),warning=True))
            else:cells.append(GCell(r['value'] if r else None,'PRJ-04' if kind=='population' else 'PRJ-06','Doğrudan kullanıcı / TÜİK verisi',r.get('source','') if r else '',('pop' if kind=='population' else 'q',y,aid)))
        s.add(aid,'Nüfus kaydı' if kind=='population' else 'Kişi başı atık kaydı','Alan',name,'kişi' if kind=='population' else 'kg/kişi-gün',cells,132)
    return s
def char_sheet(p,result):
    s=Sheet('Karakterizasyon',frozen=1,note='Her dönem %100 olmalı. Ortalama tek profil veya dönemlerin ağırlıklı ortalaması. Sarı giriş, yeşil hesap.')
    s.add('c','Karakterizasyon','2024/8 bileşenleri','Atık bileşeni','',[GCell(c) for c in COMPONENTS],250)
    profiles=p.get('profiles',[])
    for j,pr in enumerate(profiles):
        s.add('p'+str(j),'Karakterizasyon','Ölçüm dönemi',pr.get('name','Profil'),'%',[GCell(v,'KAR-03','Ölçülen karakterizasyon',pr.get('source',''),('char',j,i)) for i,v in enumerate(pr['values'])],140)
    try:fr,_=profile_for(p)
    except ModelError:fr=[None]*18
    s.add('avg','Ortalama','Yıllık kompozisyon','Ortalama','%',[GCell(x*100 if x is not None else None,'KAR-03','Dönem tonaj ağırlıklı ortalama',total=True) for x in fr],125)
    s.add('cap','Ayrı toplama','Kaynakta ayrı toplama','Bileşen yakalama payı','%',[GCell(v,'AK-02','Bileşenin ayrı toplama oranı',p.get('capture_source',''),('capture',i)) for i,v in enumerate(p.get('capture',[0]*18))],140)
    s.rows.append([GCell('TOPLAM',total=True)]+[GCell(sum(pr['values']) if all(isinstance(x,(int,float)) for x in pr['values']) else None,total=True) for pr in profiles]+[GCell(sum(fr)*100 if all(x is not None for x in fr) else None,total=True),GCell('Bileşen bazlı',total=True)])
    s.rows.append([GCell('Dönem tonaj / bağıl ağırlık')]+[GCell(pr.get('weight'),'KAR-03','Dönem ağırlığı','',('profile_meta',i,'weight')) for i,pr in enumerate(profiles)]+[GCell(),GCell()])
    s.rows.append([GCell('Ölçüm kaynağı')]+[GCell(pr.get('source'),'KAR-03','Numune / rapor kaynağı','',('profile_meta',i,'source')) for i,pr in enumerate(profiles)]+[GCell(),GCell()])
    return s
def facility_sheet(p):
    s=Sheet('Tesis Seçimi',frozen=2,note='Seçili hücreye çift tıklayın. Olmayan tesis seçildiğinde eklenir; başlangıç, bitiş, kapasite ve işletme koşulları aynı satırdan girilir.')
    units=p['facilities']+[dict(new_unit(k,k),id='NEW:'+k,included=False,start=p['start'],end=p['end']) for k in KINDS if not any(u['kind']==k for u in p['facilities'])]
    opts={'Evet':True,'Hayır':False}
    fields=[('included','Seçili','',80),('kind','Tesis türü','',230),('name','Tesis / hat adı','',210),('start','İlk yıl','yıl',85),('end','Son yıl','yıl',85),('capacity','Kapasite','',125),('unit','Birim','',90),('days','Çalışma günü','gün',110),('hours','Saat/gün','saat',100),('codes','Atık kodları','',174),('source','Kaynak / izin / kabul gerekçesi','',270)]
    for key,label,un,w in fields:
        cells=[]
        for u in units:
            token=None if key=='kind' or u['id'].startswith('NEW:') and key!='included' else ('facility',u['id'],key)
            choices=opts if key=='included' else {a:a for a in ('t/yıl','t/gün','t/saat')} if key=='unit' else None
            cells.append(GCell(u.get(key),'T33–T35','Proje tesis envanteri',u.get('source',''),token,choices))
        s.add(key,'Tesis ve üniteler','Seçim / envanter' if key in ('included','kind','name') else 'İşletme ve kayıt',label,un,cells,w)
    return s

def param_sheet(p):
    s=Sheet('Proses Kabulleri',frozen=2,note='Bu sayfa proje genelindeki temel proses parametreleridir. Ana akışta yıllık sarı parametre hücreleri ayrı yıl kabulü oluşturur.')
    entries=[]
    for u in units_for(p):
        par=u.get('params',{})
        if u['kind'] in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma'):
            for i,c in enumerate(COMPONENTS):entries.append((u,f'{c} ürün yakalama','%',(par.get('rates') or [None]*18)[i],('rate',u['id'],i),None))
        if u['kind'] in ('Kompost','Biyometanizasyon','Biyokurutma','ATY'):entries.append((u,'Hesap modeli','',par.get('model','Yaş kütle'),('param',u['id'],'model'),{x:x for x in ['Yaş kütle','Fiziksel denge']}))
        for k in PARAM_BY_KIND.get(u['kind'],[]):
            lab,un=PARAM_LABELS[k];entries.append((u,lab,un,par.get(k),('param',u['id'],k),None))
        if u['kind'] in SUPPORT:
            choices={safe_name(z)+' / '+z['id']:z['id'] for z in p['facilities'] if z['kind']=='Düzenli depolama'}
            entries.append((u,'Bağlı depolama lotu','',next((x for x,v in choices.items() if v==par.get('site')),''),('param',u['id'],'site'),choices))
        if u['kind']=='Sızıntı suyu/arıtma':
            for k,label in [('rain_mm','Yağış'),('evap_mm','ET')]:
                vals=par.get(k) or [None]*12
                for i in range(12):entries.append((u,f'{i+1}. ay {label}','mm',vals[i],('monthparam',u['id'],k,i),None))
    for id_,lab,un,idx in [('unit','Tesis','',0),('param','Parametre','',1),('measure','Birim','',2),('value','Değer','',3),('source','Kaynak','',-1)]:
        cells=[]
        for u,desc,measure,v,token,choices in entries:
            x={'unit':safe_name(u),'param':desc,'measure':measure,'value':v,'source':u.get('source','')}[id_]
            cells.append(GCell(x,'Proje kabulü','Temel kullanıcı girdisi',u.get('source',''),token if id_=='value' else ('facility',u['id'],'source') if id_=='source' else None,choices if id_=='value' else None))
        s.add(id_,'Proses parametreleri','Temel değer',lab,un,cells,230 if id_ in ('unit','param','source') else 130)
    return s
def route_sheet(p):
    s=Sheet('Yönlendirmeler',frozen=1,note='Kaynaktan hedefe her ayrı akım. Pay veya kalan yöntemi, bileşen ve öncelik. Yeni rota düğmesiyle bağlantı ekleyin.')
    srcs={'Kaynakta ayrı':'AYRI','Karışık belediye atığı':'KARIŞIK',**{safe_name(u)+' / '+u['id']:u['id'] for u in p['facilities'] if u['kind'] not in SUPPORT|TERMINALS}}
    dest={safe_name(u)+' / '+u['id']:u['id'] for u in p['facilities'] if u['kind'] not in SUPPORT}
    components={'Bütün bileşenler':-1,**{c:i for i,c in enumerate(COMPONENTS)}}
    fields=[('source','Kaynak',srcs,235),('stream','Çıkış akımı',{x:x for x in ('Atık','Ürün','Bakiye','Ön işlem reddi','İkinci ürün','Proses suyu')},145),('target','Hedef',dest,240),('component','Bileşen',components,230),('share','Pay %',None,95),('mode','Yöntem',{'Başlangıç payı':'pay','Kalan payı':'kalan'},140),('priority','Öncelik',None,90)]
    for k,lab,choices,w in fields:
        cells=[]
        for r in p['routes']:
            v=r.get(k)
            if choices:v=next((x for x,a in choices.items() if a==v),v)
            cells.append(GCell(v,'KD-03','Kullanıcı yönlendirme girdisi','',('route',r['id'],k),choices))
        s.add(k,'Dinamik atık yönlendirme','Bağlantı',lab,'%' if k=='share' else '',cells,w)
    return s
def detail_sheet(p,result):
    s=Sheet('Tüm Hesap Ayrıntıları',frozen=1,note='Motorun her hesap sütunu. Ana akışa ilave 18 bileşen ve bütün ara değerler, kaynağı ve formülüyle korunur.')
    rows=result.rows if result else []
    s.add('year','Takvim','Yıllar','Yıl','yıl',[GCell(r.year) for r in rows],65)
    if result:
        for k in ordered_keys(result.keys()):
            a,b=k.split('|',1);a=re.sub(r'\s*\[[^\]]+\]','',a);b=re.sub(r'\s*\[[^\]]+\]','',b)
            s.add(k,a,'Ayrıntı',b,'',[calc_cell(r,k) for r in rows],max(100,min(200,len(b)*6)))
    return s
def list_sheet(name,items,headers,note):
    s=Sheet(name,frozen=1,note=note)
    for k,label,unit,width in headers:s.add(k,name,'Ayrıntı',label,unit,[GCell(x.get(k)) for x in items],width)
    return s

def original_reference(p):
    from pathlib import Path
    import json
    if not ('Muş' in p.get('name','') or any('Örnek Projeksiyon.xlsx' in x.get('source','') for x in p.get('population',[]))):return None
    path=Path(__file__).resolve().parent/'ornekler'/'EXCEL_ORNEK_KARSILASTIRMA.json'
    if not path.exists():return None
    d=json.loads(path.read_text(encoding='utf-8'));s=Sheet('Özgün Excel Referansı',frozen=2,note=d['note'])
    for i,c in enumerate(d['cols']):
        s.add('ref:'+c['letter'],c['group'],c['sub'],c['letter']+' / '+c['title'],c['unit'],[GCell(r[i],'Referans','Özgün Excel önbellekli hücre — hesap motorunda kullanılmaz','Örnek Projeksiyon.xlsx',warning=isinstance(r[i],str) and r[i].startswith('#')) for r in d['rows']],105 if i else 65)
    return s

def sheets(p,result,show_unselected=False,expanded=False):
    names={u['id']:safe_name(u) for u in p['facilities']};names.update(AYRI='Kaynakta ayrı',KARIŞIK='Karışık',BEKLEYEN='Bekleyen')
    an={a['id']:a['name'] for a in p['areas']}
    flows=[{**f,'source':names.get(f['source'],f['source']),'target':names.get(f['target'],f['target']),'area':an.get(f['area'],f['area'])} for f in (result.flows if result else [])]
    all_=[build_main(p,result,show_unselected,expanded),data_sheet(p,result,'population'),data_sheet(p,result,'waste'),char_sheet(p,result),facility_sheet(p),param_sheet(p),route_sheet(p),project_sheet(p),detail_sheet(p,result),
            list_sheet('Akımlar',flows,[('year','Yıl','yıl',65),('source','Kaynak','',220),('stream','Akım','',130),('target','Hedef','',200),('area','İlçe','',130),('component','Bileşen','',220),('tons','Miktar','t/yıl',112)],'Kaynak, alıcı ve bileşen düzeyindeki bütün gerçek akım kayıtları.'),
            list_sheet('Sızıntı Suyu Aylık',result.monthly if result else [],[('year','Yıl','yıl',65),('month','Ay','',65),('unit','Ünite','',120),('rain_mm','Yağış','mm',90),('cell_m3','Hücre','m³',110),('pond_rain_m3','Havuz yağışı','m³',110),('other_m3','Diğer su','m³',110),('input_m3','Toplam giriş','m³',115),('treated_m3','Arıtılan','m³',110),('storage_m3','Stok','m³',110)],'Aylık saha su dengesi — yalnız doğrulanmış proje girdileri.'),
            list_sheet('Depo Gazı Kohortları',result.cohorts if result else [],[('year','Yıl','yıl',65),('site','Lot','',130),('deposit_year','Gömme yılı','yıl',105),('tons','Gömülen atık','t/yıl',125),('methane_nm3','CH₄','Nm³',125)],'Gömme yılına göre gaz kohortları.'),
            list_sheet('Kontroller',result.issues if result else [],[('year','Yıl','yıl',65),('unit','Ünite / kaynak','',165),('level','Durum','',130),('message','Açıklama','',650)],'Açık akımlar, veri eksikleri ve uygunluk kayıtları.')]
    ref=original_reference(p)
    if ref:all_.append(ref)
    return all_

def apply_edits(project,items):
    """Transactional copy: actual inputs, never overwrite computed cell. Caller recalculates."""
    p=copy.deepcopy(project);u_by={u['id']:u for u in p['facilities']};r_by={r['id']:r for r in p['routes']};log=[]
    src='Ana çalışma sayfası — manuel giriş'
    for cell,raw in items:
        if not cell.token:raise ModelError('Hesap hücresi değiştirilemez.')
        t=cell.token;kind=t[0];raw=raw.strip() if isinstance(raw,str) else raw
        if cell.choices is not None:
            if raw in cell.choices:raw=cell.choices[raw]
            elif raw not in cell.choices.values():raise ModelError('Geçerli seçenek seçin.')
        if kind in ('pop','q'):
            _,year,area=t;field='population' if kind=='pop' else 'waste';old=record(p,field,area,year)
            if kind=='pop' and isinstance(raw,str) and re.fullmatch(r'\d{1,3}(?:\.\d{3})+',raw):raw=raw.replace('.','')
            v=None if raw=='' else num(raw,'Veri',0)
            if kind=='pop' and v is not None and v!=int(v):raise ModelError('Nüfus tamsayı olmalı.')
            if old:p[field].remove(old)
            if v is not None:p[field].append({'id':old['id'] if old and 'id' in old else uid(),'area':area,'year':year,'value':v,'kind':'population' if kind=='pop' else 'q','source':src,'enabled':True})
        elif kind=='target':
            y=str(t[1])
            if raw=='':p.setdefault('annual_capture_targets',{}).pop(y,None)
            else:
                v=num(raw,'Ambalajdan ayrı toplama hedefi',0,100)
                try:fr,_=profile_for(p)
                except ModelError:fr=None
                if fr and v>sum(fr[i] for i in GROUPS['Ambalaj'])*100+1e-6:raise ModelError('Ambalaj hedefi mevcut ambalaj oranını aşamaz.')
                p.setdefault('annual_capture_targets',{})[y]=v
        elif kind=='project':
            k=t[1]
            if k in ('start','end'):p[k]=yr(raw)
            elif k=='waste_growth':p[k]=None if raw=='' else num(raw,'Yıllık atık artışı',-99.99)
            else:p[k]=str(raw)
            if not p['name'].strip():raise ModelError('Proje adı boş olamaz.')
        elif kind=='profile_meta':
            p['profiles'][t[1]][t[2]]=num(raw,'Dönem ağırlığı',0) if t[2]=='weight' else str(raw)
        elif kind=='capture':
            p['capture'][t[1]]=num(raw,'Bileşen yakalama',0,100);p['capture_source']=src
        elif kind=='char':
            p['profiles'][t[1]]['values'][t[2]]=num(raw,'Karakterizasyon',0,100) if raw!='' else None;p['profiles'][t[1]]['source']=src
        elif kind=='facility':
            _,id_,k=t
            if id_.startswith('NEW:'):
                if k!='included' or raw is not True:continue
                ty=id_[4:];u=new_unit(ty);u.update(start=p['start'],end=p['end'],source=src);p['facilities'].append(u);u_by[u['id']]=u
                # Enable selection first; additional parameters explicitly entered by user.
            else:
                u=u_by[id_]
                if k=='included':u[k]=bool(raw)
                elif k in ('start','end'):u[k]=yr(raw)
                elif k in ('capacity','days','hours'):u[k]=None if raw=='' else num(raw,k,0)
                elif k in ('name','unit','codes','source'):
                    if k=='name' and not raw:raise ModelError('Tesis adı boş olamaz.')
                    u[k]=str(raw)
        elif kind in ('capacity_year','unit_year','active_year'):
            _,id_,y=t;u=u_by[id_];o=u.setdefault('year_overrides',{}).setdefault(str(y),{})
            if kind=='active_year':o['active']=bool(raw)
            elif kind=='unit_year':o['unit']=raw
            else:o['capacity']=None if raw=='' else num(raw,'Kapasite',0)
        elif kind in ('param','param_year','rate','monthparam'):
            u=u_by[t[1]]
            if kind=='rate':
                vals=u['params'].setdefault('rates',[None]*18);vals[t[2]]=None if raw=='' else num(raw,'Ayırma verimi',0,100)
            elif kind=='monthparam':
                vals=u['params'].setdefault(t[2],[None]*12);vals[t[3]]=None if raw=='' else num(raw,'Meteoroloji',0)
            else:
                key=t[-1];params=u['params'] if kind=='param' else u.setdefault('year_params',{}).setdefault(str(t[2]),{})
                if key in ('model','site'):v=raw
                elif raw=='':v=None
                else:v=num(raw,PARAM_LABELS.get(key,(key,''))[0],0,100 if PARAM_LABELS.get(key,('',''))[1]=='%' else None)
                params[key]=v
        elif kind=='route_year':
            _,rid,y=t;r_by[rid].setdefault('year_shares',{})[str(y)]=num(raw,'Yönlendirme payı',0,100) if raw!='' else r_by[rid]['share']
        elif kind=='route':
            _,rid,k=t;r_by[rid][k]=num(raw,'Yönlendirme payı',0,100) if k=='share' else int(num(raw,'Öncelik',0)) if k=='priority' else raw
        elif kind=='transport':
            p.setdefault('transport',{})[t[1]]=None if raw=='' else num(raw,'Nakliye girdisi',0)
        else:raise ModelError('Desteklenmeyen hücre girişi.')
        log.append({'time':datetime.now().isoformat(timespec='seconds'),'field':list(t),'old':cell.value,'new':raw})
    if int(p['start'])>int(p['end']):raise ModelError('Projeksiyon bitiş yılı ilk yıldan önce.')
    for u in p['facilities']:
        if u['start']>u['end']:raise ModelError('Tesis faaliyet dönemi geçersiz.')
    if p['routes']:topology(p['facilities'],p['routes'])
    p.setdefault('edit_log',[]).extend(log)
    return p
