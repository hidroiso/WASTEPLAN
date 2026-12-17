"""NETEN WASTEPLAN PRO — bağımsız, izlenebilir yıllık hesap motoru.
Sürüm 0.2.0, mühendislik inceleme sürümü. Sayısal proses girdileri kullanıcıya aittir.
"""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
import calendar, math, uuid
VERSION = '0.3.0'
COMPONENTS = ['Mutfak atıkları','Kâğıt-karton','Tetrapak','Plastik poşet','PET','Diğer plastik','Cam','Metal','Çocuk bezi ve ped','Tekstil','Ahşap','Kauçuk ve deri','Atık elektrikli ve elektronik eşya','Park ve bahçe atığı','Tehlikeli atık','Diğer yanmayanlar','Diğer yanabilenler','Diğer (10 mm elek altı)']
GROUPS = {'Organik':[0,13],'Kâğıt-karton':[1,2],'Plastik':[3,4,5],'Cam':[6],'Metal':[7],'Ambalaj':[1,2,3,4,5,6,7],'Yanabilen':[8,9,10,11,16],'Bakiye':[15,17],'Özel/tehlikeli':[12,14]}
KINDS = ['Aktarma','Mekanik ayırma','Ayrı toplama/ambalaj ayırma','Kompost','Biyometanizasyon','Biyokurutma','ATY','Düzenli depolama','Harici geri kazanım','Harici bertaraf','Depo gazı/enerji','Sızıntı suyu/arıtma']
SUPPORT = {'Depo gazı/enerji','Sızıntı suyu/arıtma'}
TERMINALS = {'Düzenli depolama','Harici geri kazanım','Harici bertaraf'}
METHODS = ['İLBANK','Aritmetik','Geometrik','Bileşik','Manuel yıllık seri','Sabit']
EPS=1e-7
class ModelError(ValueError): pass
def uid(): return uuid.uuid4().hex[:12]
def num(x, name='Değer', lo=None, hi=None):
    if x is None or x == '': raise ModelError(f'{name}: veri eksik.')
    if isinstance(x,bool): raise ModelError(f'{name}: sayı bekleniyor.')
    try:
        s=str(x).strip().replace(' ','').replace('\xa0','')
        if ',' in s: s=s.replace('.','').replace(',','.')
        v=float(s)
    except (TypeError,ValueError): raise ModelError(f'{name}: geçersiz sayı ({x}).')
    if not math.isfinite(v) or (lo is not None and v < lo) or (hi is not None and v > hi): raise ModelError(f'{name}: aralık dışında ({x}).')
    return v
def pct(x,name='Oran'): return num(x,name,0,100)/100
def yr(x): 
    n=num(x,'Yıl',1900,2200)
    if n!=int(n): raise ModelError('Yıl tamsayı olmalı.')
    return int(n)
def sumv(v): return sum(v.values())
def addv(a,b):
    for k,v in b.items(): a[k]+=v
def scale(a,f): return {k:v*f for k,v in a.items() if v*f>0}
def empty(): return defaultdict(float)
def new_project():
    return {'schema':2,'id':uid(),'name':'Yeni atık yönetimi projesi','location':'','start':2026,'end':2062,'method':'İLBANK','waste_growth':None,'growth_source':'','areas':[],'population':[],'waste':[],'profiles':[],'capture':[0]*18,'capture_source':'','facilities':[],'routes':[],'legal_reviews':[],'finances':[],'compliance':[],'transport':{},'discount_rate':None,'seasonal':[],'report_info':{},'annual_capture_targets':{},'note':'','rounding':'Tam hassasiyet','revision':0}
def new_unit(kind,name=None):
    return {'id':uid(),'name':name or kind,'kind':kind,'included':True,'start':2026,'end':2062,'capacity':None,'unit':'t/yıl','days':None,'hours':None,'schedule':[],'components':list(range(18)),'verified':False,'source':'','params':{}}
def new_route(source='KARIŞIK',stream='Atık',target='',component=-1,share=100,mode='kalan',priority=1):
    return {'id':uid(),'source':source,'stream':stream,'target':target,'component':component,'share':share,'mode':mode,'priority':priority}
@dataclass
class Cell:
    value: float|str|None
    rule: str=''
    expression: str=''
    source: str=''
    excel: str|None=None
@dataclass
class YearRow:
    year:int
    cells:dict[str,Cell]=field(default_factory=dict)
    def put(self,k,v,rule='',expr='',source='',excel=None):
        self.cells[k]=Cell(v,rule,expr,source,excel);return v
    def get(self,k): return self.cells[k].value
@dataclass
class Calculation:
    rows:list[YearRow]=field(default_factory=list)
    flows:list[dict]=field(default_factory=list)
    issues:list[dict]=field(default_factory=list)
    monthly:list[dict]=field(default_factory=list)
    cohorts:list[dict]=field(default_factory=list)
    def warn(self,y,unit,msg,level='Uyarı'):
        self.issues.append({'year':y,'unit':unit,'level':level,'message':msg})
    def keys(self):
        return list(dict.fromkeys(k for row in self.rows for k in row.cells))

def records(items, field='value'):
    d={}
    for x in items:
        if not x.get('enabled',True): continue
        a=str(x.get('area',''));y=yr(x.get('year'))
        if not a: raise ModelError('Kayıt alanı boş.')
        k=(a,y)
        if k in d: raise ModelError(f'{a}, {y}: mükerrer etkin kayıt.')
        v=num(x.get(field),f'{a}, {y}',0)
        d[k]=(v,x)
    return d

def pop_for(area,year,base,method,pops):
    a=area['id']; found=pops.get((a,year))
    if found: return found[0], 'PRJ-04',f'Girilen yıl: {year}',found[1].get('source','')
    hist=sorted((y,v,x) for (n,y),(v,x) in pops.items() if n==a and y<=base)
    if not hist: raise ModelError(f'{area["name"]}: nüfus verisi eksik.')
    last,n2,rec=hist[-1]; method=area.get('method') or method
    if method=='Manuel yıllık seri': raise ModelError(f'{area["name"]} {year}: manuel nüfus eksik.')
    if method=='Sabit': return n2,'PRJ-04',f'N({last}) = {n2}',rec.get('source','')
    if len(hist)<2: raise ModelError(f'{area["name"]}: nüfus eğilimi için iki tarih gerekli.')
    first,n1,r1=hist[0]; dt=last-first
    if dt<=0 or n1<=0 or n2<=0: raise ModelError(f'{area["name"]}: nüfus eğilimi tanımsız.')
    if method=='Aritmetik':
        val=n2+(n2-n1)/dt*(year-last); rule='PRJ-01'; expr=f'{n2} + ({n2}−{n1})/{dt}×({year}−{last})'
    elif method in ('Geometrik','Bileşik','İLBANK'):
        g=(n2/n1)**(1/dt)-1
        if method=='İLBANK': g=min(.03,max(.01,g))
        val=n2*(1+g)**(year-last); rule='PRJ-03' if method=='İLBANK' else 'PRJ-02';expr=f'{n2} × (1+{g:.12g})^({year}−{last})'
    else: raise ModelError(f'Bilinmeyen yöntem: {method}')
    if val<0: raise ModelError(f'{area["name"]} {year}: negatif nüfus.')
    return val,rule,expr,f'{r1.get("source","")} / {rec.get("source","")}; {first}–{last}; {method}'

def profile_for(p):
    profiles=p.get('profiles',[])
    if not profiles: raise ModelError('18 bileşenli karakterizasyon girişi gerekli.')
    w=[]; values=[]
    for pr in profiles:
        if len(pr.get('values',[]))!=18: raise ModelError('Karakterizasyon 18 değer içermeli.')
        vals=[pct(x,'Karakterizasyon oranı') for x in pr['values']]
        if abs(sum(vals)-1)>1e-6: raise ModelError(f'{pr.get("name")}: karakterizasyon toplamı %100 değil.')
        values.append(vals)
        w.append(1 if len(profiles)==1 else num(pr.get('weight'),'Dönem tonaj ağırlığı',0))
    if sum(w)<=0: raise ModelError('Dönem toplam ağırlığı pozitif olmalı.')
    return [sum(v[i]*a for v,a in zip(values,w))/sum(w) for i in range(18)], ' / '.join(f'{pr.get("name")}: {pr.get("source","")}' for pr in profiles)

def status(u,y):
    if not u.get('included',True): return 'Seçilmedi'
    if y<yr(u['start']): return 'Planlanan'
    if y>yr(u['end']): return 'Kapalı'
    q=effective(u,y)
    if not q.get('active',True): return 'Duruş'
    return 'Faal'
def effective(u,y):
    r=dict(u)
    sch=[x for x in u.get('schedule',[]) if yr(x['from'])<=y<=yr(x['to'])]
    if len(sch)>1: raise ModelError(f'{u["name"]} {y}: işletme dönemleri çakışıyor.')
    if sch:r.update({k:v for k,v in sch[0].items() if k not in ('from','to') and v not in ('',None)})
    r.update({k:v for k,v in u.get('year_overrides',{}).get(str(y),{}).items() if k in ('capacity','unit','days','hours','active')})
    r['params']={**u.get('params',{}),**u.get('year_params',{}).get(str(y),{})}
    return r
def capacity(u,y):
    if status(u,y)!='Faal': return 0
    q=effective(u,y);v=num(q.get('capacity'),f'{u["name"]} kapasite',0)
    if q.get('unit') not in ['t/yıl','t/gün','t/saat']: raise ModelError('Kapasite birimi geçersiz.')
    if q['unit'] in ('t/gün','t/saat'):v*=num(q.get('days'),'İşletme günü',0,366)
    if q['unit']=='t/saat':v*=num(q.get('hours'),'Saat/gün',0,24)
    return v

def topology(units,routes):
    nodes=['AYRI','KARIŞIK']+[u['id'] for u in units if u['kind'] not in SUPPORT]
    dependencies={u:set() for u in nodes}; streams=set()
    for r in routes:
        source,target=r['source'],r['target']
        if source not in dependencies or target not in dependencies or target in ('AYRI','KARIŞIK'):
            raise ModelError('Yönlendirmede tanımsız kaynak/hedef veya destek ünitesi var.')
        if source==target: raise ModelError('Bir ünite kendisine yönlendirilemez.')
        if source in ('AYRI','KARIŞIK') and r['stream']!='Atık':raise ModelError('Kaynak akımı Atık olmalı.')
        byid={u['id']:u for u in units}
        if source in byid and byid[source]['kind'] in TERMINALS:raise ModelError('Nihai alıcıya gelen tonaj ikinci kez yönlendirilemez.')
        if int(r.get('component',-1)) not in range(-1,18):raise ModelError('Bileşen seçimi geçersiz.')
        pct(r.get('share'),'Yönlendirme payı')
        if r.get('mode') not in ('pay','kalan'):raise ModelError('Yönlendirme türü geçersiz.')
        dependencies[target].add(source)
        streams.add((source,r['stream']))
    # Aynı kaynağın başlangıç payları, bileşen bazında %100'ü aşamaz.
    for source,stream in streams:
        for comp in range(18):
            shares=sum(pct(r['share']) for r in routes if r['source']==source and r['stream']==stream and r['mode']=='pay' and int(r.get('component',-1)) in (-1,comp))
            if shares>1+EPS:raise ModelError(f'{source}/{stream}/{COMPONENTS[comp]}: yönlendirme payı %100 üzerinde.')
    order=[]
    while dependencies:
        ready=[k for k,v in dependencies.items() if not v]
        if not ready: raise ModelError('Akım ağında çözülmeyen çevrim var. Geri devir henüz ayrı model gerektirir.')
        for k in ready:
            order.append(k);dependencies.pop(k)
            for v in dependencies.values():v.discard(k)
    return order

def process(u,incoming):
    """Süreç çıkışları: kaynağı izlenen yaş kütle; ürün adları uygunluk kanıtı değildir."""
    total=sumv(incoming);kind=u['kind'];p=u.get('params',{})
    if total<=EPS:
        names=['Atık'] if kind=='Aktarma' else ['Ürün','Bakiye'] if kind in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma') else ['Ön işlem reddi','Ürün','İkinci ürün','Bakiye','Proses suyu']
        return {x:{} for x in names},{},0.0
    if kind=='Aktarma':return {'Atık':dict(incoming)}, {},0
    if kind in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma'):
        rates=p.get('rates',[])
        if len(rates)!=18: raise ModelError(f'{u["name"]}: 18 bileşen ayırma verimi eksik.')
        free=0.0
        if p.get('released_water') not in (None,''):
            free=pct(p['released_water'],'Girdiden gerçekten ayrılan su %')
            moisture=pct(p.get('input_moisture'),'Ölçülmüş girdi nemi %')
            if free>moisture+EPS:raise ModelError('Ayrılan su atık nemini aşıyor.')
        feed=scale(incoming,1-free)
        product={k:m*pct(rates[k[1]],'Ayırma verimi') for k,m in feed.items()}
        out={'Ürün':product,'Bakiye':{k:m-product[k] for k,m in feed.items()}}
        detail={'Yakalanan oran (%)':sumv(product)/total*100}
        if free:
            out['Proses suyu']=scale(incoming,free);detail['Ayrılan proses suyu (t/yıl)']=total*free;detail['Girdi nemi (t/yıl)']=total*moisture
        return out,detail,0
    # Aşağıdaki modlar, tüm açık katsayıları proje girdisi olarak ister.
    if p.get('model','Yaş kütle')=='Yaş kütle':
        pre=pct(p.get('pre'),'Ön işlem reddi')
        prod=pct(p.get('product'),'Ürün payı')
        sec=pct(p.get('secondary'),'İkinci ürün payı')
        loss=pct(p.get('loss'),'Net proses kaybı')
        if prod+sec+loss>1+EPS:raise ModelError(f'{u["name"]}: proses payları %100 üzerinde.')
        remain=1-pre
        outputs={'Ön işlem reddi':scale(incoming,pre),'Ürün':scale(incoming,remain*prod),'İkinci ürün':scale(incoming,remain*sec),'Bakiye':scale(incoming,remain*max(0,1-prod-sec-loss))}
        return outputs,{'Ön işlem sonrası (t)':total*remain,'Net proses kaybı (t)':total*remain*loss},total*remain*loss
    pre=pct(p.get('pre'),'Ön işlem reddi')
    feed=total*(1-pre)
    w=pct(p.get('moisture'),'Girdi nemi');km=feed*(1-w)
    out={'Ön işlem reddi':scale(incoming,pre)}
    detail={'Ön işlem sonrası (t)':feed,'Girdi suyu (t)':feed*w,'Girdi KM (t)':km}
    if kind in ('Kompost','Biyokurutma','ATY'):
        if kind=='ATY':degrade=0
        else:
            ukm=pct(p.get('vs'),'UKM/KM'); deg=pct(p.get('degradation'),'UKM bozunması'); degrade=km*ukm*deg
            detail['UKM (t)']=km*ukm
        product_km=km-degrade
        m=pct(p.get('product_moisture'),'Ürün nemi')
        if m>=1:raise ModelError('Ürün nemi %100 olamaz.')
        product=product_km/(1-m); leach=num(p.get('leach'),'Serbest su/atıksu t/t besleme',0)*feed
        vapour=feed-product-degrade-leach
        if vapour < -EPS:raise ModelError('Su dengesi: ürün/atıksu girdi suyunu aşıyor; ek su modeli gerekli.')
        vapour=max(0,vapour);loss=degrade+vapour
        out.update({'Ürün':scale(incoming,product/total),'İkinci ürün':{},'Bakiye':{},'Proses suyu':scale(incoming,leach/total)})
        detail.update({'Ürün KM (t)':product_km,'Ürün suyu (t)':product-product_km,'Ayrışan KM (t)':degrade,'Buhar/ayrılan su (t)':vapour,'Proses suyu (t)':leach})
        return out,detail,loss
    if kind=='Biyometanizasyon':
        vs=km*pct(p.get('vs'),'UKM/KM');ch4=vs*1000*num(p.get('bmp'),'BMP Nm³ CH₄/kg UKM',0)*pct(p.get('realization'),'Gerçekleşme')
        x=pct(p.get('methane'),'Metan oranı')
        if x<=0:raise ModelError('Metan oranı sıfır olamaz.')
        gas=ch4/x;gm=gas*num(p.get('gas_density'),'Gaz yoğunluğu kg/Nm³',0)/1000
        digest=feed-gm
        if digest<0:raise ModelError('Biyogaz kütlesi besleme kütlesini aşıyor.')
        solid=digest*pct(p.get('solid_share'),'Katı fermente ürün payı')
        out.update({'Ürün':scale(incoming,solid/total),'İkinci ürün':scale(incoming,(digest-solid)/total),'Bakiye':{}})
        detail.update({'UKM (t)':vs,'Biyogaz (Nm³/yıl)':gas,'Metan (Nm³/yıl)':ch4,'Gaz kütlesi (t)':gm,'Fermente ürün (t)':digest})
        if p.get('aid') not in (None,'') and p.get('electric') not in (None,''):
            e=ch4*num(p['aid'],'AID MJ/Nm³',0)*pct(p['electric'],'Elektrik verimi')/3.6
            detail['Brüt elektrik (kWh)']=e
            detail['Net elektrik (kWh)']=e-num(p.get('own_kwh'),'Öz tüketim kWh',0)
        return out,detail,gm
    raise ModelError(f'{kind}: seçilen detay modeli desteklenmiyor.')

def compute(p):
    if p.get('schema')!=2: raise ModelError('Proje dosyası sürümü desteklenmiyor.')
    start,end=yr(p.get('start')),yr(p.get('end'))
    if end<start:raise ModelError('Bitiş yılı başlangıçtan önce.')
    if not p.get('areas'):raise ModelError('Önce hizmet alanı ve nüfus ekleyin.')
    if len({a['id'] for a in p['areas']})!=len(p['areas']):raise ModelError('Mükerrer hizmet alanı.')
    pops=records(p['population']); wastes=records(p['waste'])
    partial=not p.get('profiles')
    fractions,chr_source=([0]*18,'Karakterizasyon bekliyor') if partial else profile_for(p)
    base_captures=[pct(x,'Kaynakta ayrı toplama verimi') for x in p['capture']]
    if len(base_captures)!=18:raise ModelError('18 ayrı toplama oranı gerekli.')
    units=p['facilities']; u_by={u['id']:u for u in units}; routes=p['routes']
    if len(u_by)!=len(units):raise ModelError('Mükerrer tesis kimliği.')
    for u in units:
        if u['kind'] not in KINDS:raise ModelError('Tesis türü tanınmıyor.')
        if yr(u['end'])<yr(u['start']):raise ModelError(f'{u["name"]}: tesis tarihleri geçersiz.')
    order=topology(units,routes)
    res=Calculation(); cumulative=defaultdict(float); volume=defaultdict(float); cohorts=defaultdict(list);storage=defaultdict(float)
    for u in units:
        if u['kind']=='Düzenli depolama':
            for h in u.get('params',{}).get('history',[]):
                y=yr(h['year']);m=num(h['tons'],'Tarihsel gömme tonajı',0)
                if y>=start:raise ModelError('Tarihsel gömme yılı projeksiyon başlangıcından önce olmalı.')
                cohorts[u['id']].append((y,m));cumulative[u['id']]+=m
            if u.get('params',{}).get('initial_volume') not in (None,''):volume[u['id']]=num(u['params']['initial_volume'],'Önceki dolum hacmi',0)
        if u['kind']=='Sızıntı suyu/arıtma' and u.get('params',{}).get('initial_storage') not in (None,''):
            storage[u['id']]=num(u['params']['initial_storage'],'Başlangıç havuz hacmi',0)
    for y in range(start,end+1):
        # A separate collection target from packaging is a project input, not the legal certificate target.
        captures=base_captures.copy()
        target=p.get('annual_capture_targets',{}).get(str(y))
        if target not in (None,'') and not partial:
            t=pct(target,'Ambalajdan ayrı toplama hedefi, toplam atığa oran');available=sum(fractions[i] for i in GROUPS['Ambalaj'])
            if t>available+EPS:raise ModelError(f'{y}: ambalajdan ayrılması istenen %{t*100:.3f}, mevcut ambalaj %{available*100:.3f} değerini aşıyor. Hedefi veya başka atık fraksiyonunun ayrı toplama oranını düzeltin.')
            for i in GROUPS['Ambalaj']:captures[i]=t/available if available else 0.0
        # All share/priority overrides are evaluated for the visible calendar year.
        yr_routes=[{**r,'share':r.get('year_shares',{}).get(str(y),r['share'])} for r in routes]
        if any(r.get('year_shares',{}).get(str(y)) is not None for r in routes):topology(units,yr_routes)
        rs=defaultdict(list)
        for r in yr_routes:rs[(r['source'],r['stream'])].append(r)
        for rr in rs.values():rr.sort(key=lambda x:(num(x.get('priority',1),'Öncelik',0),x['id']))
        days=365+calendar.isleap(y);row=YearRow(y);res.rows.append(row)
        row.put('Proje|Takvim günü',days,'PRJ-08','365/366','Takvim')
        pop=mass=0.0; source_flows={'AYRI':empty(),'KARIŞIK':empty()}
        for a in p['areas']:
            aid=a['id'];name=a['name']; prefix=f'{name} [{aid}]'
            n,rule,expr,src=pop_for(a,y,start,p['method'],pops);cov=pct(a.get('coverage',100),'Kapsama');n*=cov
            base_n=n
            row.put('Baz nüfus|'+prefix,base_n,rule,expr+f' × {cov}',src)
            wr=wastes.get((aid,y)) or wastes.get(('*',y))
            if wr is None:
                hist=sorted((wy,v,x) for (wa,wy),(v,x) in wastes.items() if wa in (aid,'*') and wy<=y)
                if not hist:raise ModelError(f'{name}: atık verisi eksik.')
                wy,value,rec=max(hist,key=lambda z:(z[0],z[2]['area']==aid))
                if rec.get('kind','q')=='tons':raise ModelError(f'{name} {y}: tonaj serisi için yılı girin veya kişi başı değer tanımlayın.')
                g=num(p.get('waste_growth'),'Kişi başı atık yıllık artış (%)',-99.99)/100
                q=value*(1+g)**(y-wy); wsrc=f'{rec.get("source","")} / {wy}; {p.get("growth_source","")}'
                wexpr=f'{value} × (1+{g})^({y}−{wy})'; m=n*q*days/1000
            else:
                value,rec=wr;wsrc=rec.get('source','')
                if rec.get('kind','q')=='tons':
                    if rec['area']=='*' and len(p['areas'])>1:raise ModelError('İl toplam tonajı birden çok ilçeye çoğaltılamaz.')
                    if n<=0:raise ModelError('Kantar özgül hesabı için pozitif nüfus gerekli.')
                    q=value*1000/(n*days);m=value;wexpr=f'{value}×1000/({n}×{days})'
                else:q=value;wexpr='Girilen kişi başı değer';m=n*q*days/1000
            periods=[z for z in p.get('seasonal',[]) if z.get('area')==aid and yr(z['from'])<=y<=yr(z['to'])]
            if periods:
                if wr and wr[1].get('kind')=='tons':raise ModelError('Kantar tonajı ile mevsimsel tahmin aynı yıl/bölge için birleştirilemez.')
                dsum=0;pd=0;mm=0
                for z in periods:
                    d=num(z.get('days'),'Dönem günü',1,days);extra=num(z.get('extra_people'),'Dönem ek nüfusu',0)
                    if d!=int(d):raise ModelError('Dönem gün sayısı tamsayı olmalı.')
                    dsum+=d;qn=q if z.get('q') in (None,'') else num(z['q'],'Dönem kişi başı atık',0)
                    sn=base_n+extra;pd+=sn*d;mm+=sn*qn*d/1000;lab=f'{prefix} / {z.get("name","Dönem")}'
                    row.put('Dönem|'+lab+' / Gün',d,'PRJ-05','Kullanıcı takvimi',z.get('source',''))
                    row.put('Dönem|'+lab+' / Nüfus',sn,'PRJ-05','Temel nüfus + ek nüfus',z.get('source',''))
                    row.put('Dönem|'+lab+' / kg-kişi-gün',qn,'PRJ-06','Dönem özgül atık',z.get('source',''))
                    row.put('Dönem|'+lab+' / t',sn*qn*d/1000,'PRJ-08','Nüfus×kg×gün/1000',z.get('source',''))
                if dsum>days:raise ModelError(f'{name} {y}: dönemler takvim gününü aşıyor.')
                pd+=base_n*(days-dsum);mm+=base_n*q*(days-dsum)/1000
                m=mm;n=pd/days
                row.put('Dönem|'+prefix+' / Kalan gün',days-dsum,'PRJ-05','Takvim − özel dönemlerin günleri')
                row.put('Baz özgül atık|'+prefix,q,'PRJ-06',wexpr,wsrc)
                q=m*1000/pd if pd else 0;wexpr='Σ dönem kütlesi ×1000 / Σ kişi-gün'
                rule='PRJ-05';expr='Σ dönem kişi-gün / takvim günü'
            row.put('Nüfus|'+prefix,n,rule,expr+('' if periods else f' × {cov}'),src)
            pop+=n
            row.put('Özgül atık|'+prefix,q,'PRJ-06/07',wexpr,wsrc)
            if p.get('rounding')=='Excel karşılaştırma':m=math.floor(m+.5)
            mkey='Atık t/yıl|'+prefix
            f=f'@{{Nüfus|{prefix}}}*@{{Özgül atık|{prefix}}}*@{{Proje|Takvim günü}}/1000'
            if p.get('rounding')=='Excel karşılaştırma':f='ROUND('+f+',0)'
            row.put(mkey,m,'PRJ-08','Nüfus × kg/kişi-gün × gün / 1000',wsrc,f)
            mass+=m
            for i,c in enumerate(COMPONENTS):
                if partial:continue
                z=m*fractions[i]; key=f'İlçe bileşen|{prefix} / {c}'
                row.put(key,z,'KAR-03','Toplam × bileşen payı',chr_source,f'@{{{mkey}}}*@{{Bileşen %|{c}}}/100')
                separate=z*captures[i];source_flows['AYRI'][(aid,i)]=separate;source_flows['KARIŞIK'][(aid,i)]=z-separate
        def total_formula(keys):return '+'.join('@{'+k+'}' for k in keys) or '0'
        row.put('Nüfus|TOPLAM',pop,'PRJ-05','Σ hizmet nüfusu','',total_formula([k for k in row.cells if k.startswith('Nüfus|')]))
        row.put('Atık t/yıl|TOPLAM',mass,'PRJ-08','Σ ilçe tonajı','',total_formula([k for k in row.cells if k.startswith('Atık t/yıl|')]))
        row.put('Atık t/yıl|Günlük ortalama',mass/days,'PRJ-08','Toplam / takvim günü','','@{Atık t/yıl|TOPLAM}/@{Proje|Takvim günü}')
        row.put('Özgül atık|TOPLAM ağırlıklı',mass*1000/(pop*days) if pop else None,'PRJ-07','1000 × toplam / nüfus-gün','','IF(@{Nüfus|TOPLAM}>0,@{Atık t/yıl|TOPLAM}*1000/(@{Nüfus|TOPLAM}*@{Proje|Takvim günü}),"")')
        for a in p['areas']:
            prefix=f'{a["name"]} [{a["id"]}]'
            row.put('Nüfus payı %|'+prefix,100*row.get('Nüfus|'+prefix)/pop if pop else None,'PRJ-05','İlçe / toplam × 100','',f'IF(@{{Nüfus|TOPLAM}}>0,@{{Nüfus|{prefix}}}/@{{Nüfus|TOPLAM}}*100,"")')
        if partial:
            row.put('Genel denge t/yıl|Kapanış durumu','Karakterizasyon bekliyor','KAR-03','Yalnız nüfus ve atık projeksiyonu hesaplandı')
            res.warn(y,'Karakterizasyon','18 bileşen girilince tesis ve kütle dengeleri hesaplanabilir.','Eksik veri')
            continue
        for i,c in enumerate(COMPONENTS):
            row.put('Bileşen %|'+c,fractions[i]*100,'KAR-03','Dönem ağırlıklı pay',chr_source)
            row.put('Bileşen t/yıl|'+c,mass*fractions[i],'KAR-03','Toplam × pay',chr_source,f'@{{Atık t/yıl|TOPLAM}}*@{{Bileşen %|{c}}}/100')
            row.put('Ayrı toplama %|'+c,captures[i]*100,'AK-02','Kullanıcı kabulü',p.get('capture_source',''))
            row.put('Ayrı toplama t/yıl|'+c,mass*fractions[i]*captures[i],'AK-02','Bileşen × ayrı yakalama payı',p.get('capture_source',''),f'@{{Bileşen t/yıl|{c}}}*@{{Ayrı toplama %|{c}}}/100')
            row.put('Karışık t/yıl|'+c,mass*fractions[i]*(1-captures[i]),'AK-02','Bileşen − ayrı toplama','',f'@{{Bileşen t/yıl|{c}}}-@{{Ayrı toplama t/yıl|{c}}}')
        for group,ix in GROUPS.items():
            row.put('Kompozisyon %|'+group,sum(fractions[i] for i in ix)*100,'KAR-03/AK-01','Σ bileşen oranı','',total_formula(['Bileşen %|'+COMPONENTS[i] for i in ix]))
            row.put('Kompozisyon t/yıl|'+group,mass*sum(fractions[i] for i in ix),'KAR-03','Σ bileşen tonajı','',total_formula(['Bileşen t/yıl|'+COMPONENTS[i] for i in ix]))
            for a in p['areas']:
                prefix=f'{a["name"]} [{a["id"]}]'
                row.put('İlçe kompozisyon|'+prefix+' / '+group,row.get('Atık t/yıl|'+prefix)*sum(fractions[i] for i in ix),'KAR-03','Σ ilçe bileşenleri','',total_formula([f'İlçe bileşen|{prefix} / {COMPONENTS[i]}' for i in ix]))
        row.put('Ayrı toplama|TOPLAM',sumv(source_flows['AYRI']),'AK-02','Σ ayrı toplanan','',total_formula(['Ayrı toplama t/yıl|'+c for c in COMPONENTS]))
        row.put('Karışık atık|TOPLAM',sumv(source_flows['KARIŞIK']),'AK-02','Toplam − ayrı','','@{Atık t/yıl|TOPLAM}-@{Ayrı toplama|TOPLAM}')
        incoming={k:empty() for k in order}; caps={}; used=defaultdict(float)
        recovered=deposited=disposed=unverified=loss=pending=0.0
        for u in units:
            if u['kind'] in SUPPORT:continue
            name=f'{u["name"]} [{u["id"]}]';st=status(u,y)
            row.put(name+'|Durum',st,'T34','İşletme takvimi',u.get('source',''))
            try:
                caps[u['id']]=capacity(u,y)
                if u['kind']=='Düzenli depolama' and caps[u['id']]>0:
                    z=effective(u,y).get('params',{})
                    # İzinli kalan hacim mevcutsa kütle kabulünü de sınırlandır.
                    if all(z.get(k) not in (None,'') for k in ('density','cover','lot_volume','initial_volume')):
                        rho=num(z['density'],'Yoğunluk',1e-12);cover=pct(z['cover'],'Örtü');lv=num(z['lot_volume'],'Lot hacmi',0)
                        caps[u['id']]=min(caps[u['id']],max(0,lv-volume[u['id']])*rho/(1+cover))
            except ModelError as e:caps[u['id']]=0;res.warn(y,u['name'],str(e),'Eksik veri')
            row.put(name+'|Kapasite t/yıl',caps[u['id']],'KD-02','Kapasite × çalışma takvimi ve kalan hacim',u.get('source',''))
            eu=effective(u,y)
            row.put(name+'|Girilen kapasite',eu.get('capacity'),'Girdi','Yılın nominal kapasitesi',u.get('source',''))
            row.put(name+'|Kapasite birimi',eu.get('unit'),'Girdi','Kapasite birimi')
        def route_stream(node,stream,vec):
            nonlocal pending
            initial=dict(vec);remain=defaultdict(float,vec)
            for r in rs.get((node,stream),[]):
                target=r['target'];u=effective(u_by[target],y);allowed=set(u.get('components',range(18)));part=int(r.get('component',-1));ratio=pct(r['share'])
                proposed={}
                for k,m in remain.items():
                    if k[1] not in allowed or (part!=-1 and part!=k[1]):continue
                    amount=(initial.get(k,0) if r['mode']=='pay' else m)*ratio
                    proposed[k]=min(m,amount)
                request=sumv(proposed);available=max(0,caps.get(target,0)-used[target]);portion=min(1,available/request) if request>0 else 0
                sent=scale(proposed,portion);taken=sumv(sent);used[target]+=taken;addv(incoming[target],sent)
                for k,m in sent.items():
                    remain[k]-=m;res.flows.append({'year':y,'source':node,'stream':stream,'target':target,'area':k[0],'component':COMPONENTS[k[1]],'tons':m,'route':r['id']})
                row.put('Rota payı|'+r['id'],r['share'],'Girdi','Yılın yönlendirme payı (%)')
                row.put('Rota|'+r['id']+' '+node+' → '+u['name'],taken,'KD-03','min(uygun pay, boş kapasite, kalan kütle)',u.get('source',''))
            left=sumv(remain)
            if left>EPS:
                pending+=left;res.warn(y,node,f'{stream}: {left:,.3f} t yönlendirme/kabul bekliyor.','Açık akım')
                for k,m in remain.items():
                    if m>EPS:res.flows.append({'year':y,'source':node,'stream':stream,'target':'BEKLEYEN','area':k[0],'component':COMPONENTS[k[1]],'tons':m,'route':''})
            row.put('Akım|'+node+' / '+stream+' / Bekleyen',max(0,left),'KD-03','Çıkış − sevk toplamı')
        for node in order:
            if node in source_flows:
                route_stream(node,'Atık',source_flows[node]);continue
            u=effective(u_by[node],y);name=f'{u["name"]} [{node}]';tin=sumv(incoming[node]);kind=u['kind']
            row.put(name+'|Giriş t/yıl',tin,'KD-01','Σ kabul edilen akımlar',u.get('source',''))
            row.put(name+'|Günlük ortalama t/gün',tin/days,'KD-02','Giriş / takvim günü','',f'@{{{name}|Giriş t/yıl}}/@{{Proje|Takvim günü}}')
            for i,c in enumerate(COMPONENTS):row.put(name+'|Giriş / '+c,sum(m for k,m in incoming[node].items() if k[1]==i),'KD-01','Kaynak bileşen izleme')
            if kind in TERMINALS:
                if kind=='Düzenli depolama':
                    deposited+=tin;cumulative[node]+=tin
                    if tin>EPS:cohorts[node].append((y,tin))
                    row.put(name+'|Gömülen t/yıl',tin,'DD-01','Kabul edilen net kütle','',f'@{{{name}|Giriş t/yıl}}')
                    row.put(name+'|Kümülatif t',cumulative[node],'DD-03','Önceki toplam + yıllık gömme')
                    z=u.get('params',{})
                    try:
                        rho=num(z.get('density'),'Sıkışmış yoğunluk t/m³',1e-12);cover=pct(z.get('cover'),'Atık hacmine ek örtü (%)');cap=num(z.get('lot_volume'),'İzinli lot hacmi m³',0)
                        v=tin/rho;vv=v*(1+cover);volume[node]+=vv
                        row.put(name+'|Atık hacmi m³',v,'DD-01','Tonaj / yoğunluk',u.get('source',''),f'@{{{name}|Gömülen t/yıl}}/{rho}')
                        row.put(name+'|Örtü hacmi m³',v*cover,'DD-02','Atık hacmi × projeye özgü örtü payı',u.get('source',''),f'@{{{name}|Atık hacmi m³}}*{cover}')
                        row.put(name+'|Yıllık dolum m³',vv,'DD-01','Atık + örtü','','@{'+name+'|Atık hacmi m³}+@{'+name+'|Örtü hacmi m³}')
                        row.put(name+'|Kümülatif dolum m³',volume[node],'DD-03','Önceki dolum + yıllık dolum')
                        row.put(name+'|Kalan lot hacmi m³',cap-volume[node],'DD-03','İzinli hacim − tüketilen hacim')
                        if volume[node]>cap+EPS:res.warn(y,u['name'],'Lot hacmi aşımı; gömme kapasitesi/rotası revize edilmeli.','Hata')
                    except ModelError as e:
                        if tin>EPS:res.warn(y,u['name'],str(e),'Eksik veri')
                        for key in ('Atık hacmi m³','Örtü hacmi m³','Yıllık dolum m³','Kümülatif dolum m³','Kalan lot hacmi m³'):row.put(name+'|'+key,None,'DD-01','Parametre eksik')
                elif kind=='Harici bertaraf':disposed+=tin
                elif u.get('verified',False) and str(u.get('source','')).strip():recovered+=tin
                else:
                    unverified+=tin
                    if tin>EPS:res.warn(y,u['name'],'Harici nihai geri kazanım kanıtı eksik.','Eksik belge')
                row.put(name+'|Nihai kabul t/yıl',tin,'KD-01','Nihai varış; kazanım onayı ayrı')
                continue
            try:output,detail,l=process(u,incoming[node])
            except ModelError as e:
                pending+=tin;res.warn(y,u['name'],str(e),'Eksik proses')
                for k,m in incoming[node].items():
                    if m>EPS:res.flows.append({'year':y,'source':node,'stream':'İşlenemeyen giriş','target':'BEKLEYEN','area':k[0],'component':COMPONENTS[k[1]],'tons':m,'route':''})
                row.put(name+'|İşlenemeyen t/yıl',tin,'KD-01','Proses verisi eksik')
                continue
            loss+=l; row.put(name+'|Net proses çıkışı/kayıp t',l,'KD-01','Açıkça tanımlanmış net süreç kütlesi',u.get('source',''))
            for k,v in detail.items():row.put(name+'|'+k,v,'Proses dengesi','Kullanıcı katsayılarıyla hesap',u.get('source',''))
            for k,v in u.get('params',{}).items():
                if isinstance(v,(str,int,float)):row.put(name+'|Parametre / '+k,v,'Proje kabulü','Kullanıcı girdisi',u.get('source',''))
            if kind=='ATY' and tin>EPS:
                quality_check(u,row,res,y,name)
            for stream,vec in output.items():
                row.put(name+'|'+stream+' t/yıl',sumv(vec),'KD-01','Σ çıkış kütlesi',u.get('source',''))
                for i,c in enumerate(COMPONENTS):row.put(name+'|'+stream+' / '+c,sum(m for k,m in vec.items() if k[1]==i),'KD-01','Kaynak kütle kimliği; ürün analizi değildir')
                route_stream(node,stream,vec)
            delta=tin-sum(sumv(z) for z in output.values())-l
            row.put(name+'|Kütle farkı t',delta,'KD-01','Giriş − tüm çıkış − net kayıp')
            if abs(delta)>max(EPS,tin*1e-9):res.warn(y,u['name'],'Ünite kütle dengesi kapanmadı.','Hata')
        for u0 in units:
            if u0['kind'] not in SUPPORT or not u0.get('included',True):continue
            u=effective(u0,y)
            name=f'{u["name"]} [{u["id"]}]';row.put(name+'|Durum',status(u,y),'T34','İşletme takvimi')
            if y<yr(u['start']):continue
            try:
                site=u['params'].get('site')
                if site not in u_by or u_by[site]['kind']!='Düzenli depolama':raise ModelError('Bağlı depolama sahası seçilmeli.')
                if u['kind']=='Depo gazı/enerji':gas_model(u,y,days,cohorts[site],row,res,name)
                else:water_model(u,y,storage,row,res,name)
            except ModelError as e:res.warn(y,u['name'],str(e),'Eksik veri')
        total=deposited+disposed+recovered+unverified+loss+pending;delta=mass-total
        for label,val,rule,exp in [
            ('Düzenli depolama',deposited,'DD-01','Σ net gömme'),('Harici bertaraf',disposed,'KD-01','Σ harici bertaraf'),('Belgeli geri kazanıma yönelen',recovered,'HE-60','Doğrulanmış hedefe kabul (model)'),('Kanıtı eksik nihai alıcı',unverified,'HE-60','Kazanım sayılmaz'),('Net proses kaybı',loss,'KD-01','Σ tanımlı süreç kütlesi'),('Bekleyen/rotasız',pending,'KD-03','Σ açık akım'),('Kütle farkı',delta,'AK-03','Toplam − bütün çıkışlar')]:
            row.put('Genel denge t/yıl|'+label,val,rule,exp)
        if abs(delta)>max(EPS,mass*1e-9):res.warn(y,'Genel',f'Genel kütle farkı: {delta:.9f} t','Hata')
        row.put('Mevzuat|2035 kapasite kıyas miktarı t/yıl',mass*.6 if y==2035 else None,'M01/HE-60','2035 toplanan belediye atığı × %60','Yalnız aynı kapsam doğrulanınca', '@{Atık t/yıl|TOPLAM}*0.6' if y==2035 else None)
        row.put('Mevzuat|2035 kapasite değerlendirmesi','İnceleme gerekli' if y==2035 else 'Uygulanmaz','M01','Belgeli geri kazanılabilir tasarım kapasitesi ve alıcı kanıtı ayrıca gerekli')
        row.put('Mevzuat|%15 belge değerlendirmesi','Referans/kanıt gerekli','M02/HE-15','Ayrı toplama oranı değildir')
        compare_compliance(p,row,y,mass,res)
        if p.get('transport'):
            try:transport(p,row,y,days)
            except ModelError as e:res.warn(y,'Taşıma',str(e),'Eksik veri')
        row.put('Genel denge t/yıl|Kapanış durumu','HATA' if abs(delta)>max(EPS,mass*1e-9) else ('Açık akım var' if pending>EPS else 'Aritmetik kapalı'),'KD-01','Aritmetik kapanma mevzuat uygunluğu değildir')
        for fn in p.get('finances',[]):
            if yr(fn['year'])==y:
                rev=num(fn.get('revenue'),'Gelir');opex=num(fn.get('opex'),'İşletme gideri',0);capex=num(fn.get('capex'),'Yatırım',0)
                row.put('Fizibilite TL|Gelir',rev,'FZ-01','Kullanıcı girdisi',fn.get('source',''));row.put('Fizibilite TL|OPEX',opex);row.put('Fizibilite TL|CAPEX',capex)
                row.put('Fizibilite TL|Nakit akışı',rev-opex-capex,'FZ-01','Gelir − OPEX − CAPEX','','@{Fizibilite TL|Gelir}-@{Fizibilite TL|OPEX}-@{Fizibilite TL|CAPEX}')
                if p.get('discount_rate') not in (None,''):
                    d=num(p['discount_rate'],'İskonto oranı %',-99.99)/100
                    row.put('Fizibilite TL|İskontolu nakit akışı',(rev-opex-capex)/(1+d)**(y-start),'FZ-01','Nakit akışı / (1+r)^n','',f'@{{Fizibilite TL|Nakit akışı}}/(1+{d})^{y-start}')
    if p.get('discount_rate') not in (None,''):
        values=[r.cells.get('Fizibilite TL|İskontolu nakit akışı') for r in res.rows]
        if all(v is not None for v in values):
            res.rows[-1].put('Fizibilite TL|NBD',sum(v.value for v in values),'FZ-01','Σ iskonto edilmiş yıllık nakit akışı')
        else:res.warn(end,'Fizibilite','NBD için bütün yıl nakit akışları gerekli.','Eksik veri')
    return res

def quality_check(u,row,res,y,name):
    q=u.get('params',{}).get('quality',{})
    limits=[('calorific','Kalorifik değer kcal/kg',2500,'>'),('size','Tane boyutu mm',50,'<'),('humidity','Nem %',35,'<'),('chlorine','Klor %',1,'<'),('hg','Hg µg/MJ',330,'<'),('metals','Ağır metal toplamı mg/MJ',2500,'<'),('pcb','PCB ppm',50,'<'),('solvent','Solvent %',15,'<')]
    checks=[]
    for key,lab,lim,op in limits:
        try:
            v=num(q.get(key),lab,0);ok=v>lim if op=='>' else v<lim;checks.append(ok)
            row.put(name+'|ATY kalite / '+lab,v,'M10 Ek-3 Tablo 4',f'{v} {op} {lim}: '+('eşik sağlanır' if ok else 'eşik sağlanmaz'),q.get('source',''))
        except ModelError:checks.append(None);row.put(name+'|ATY kalite / '+lab,None,'M10 Ek-3 Tablo 4',f'Ölçüm gerekli: {op}{lim}')
    decision='Sayısal sınır sağlanmıyor' if False in checks else ('Sekiz normal eşik sağlanıyor; parti/kod/izin incelemesi gerekli' if all(x is True for x in checks) and q.get('source') else 'Eksik analiz / kanıt')
    row.put(name+'|ATY kalite sonucu',decision,'M10','Yazılı istisnalar manuel inceleme; ürün uygunluğu kesinleşmez')
    if False in checks:res.warn(y,u['name'],decision,'Uygunluk uyarısı')
    else:res.warn(y,u['name'],decision,'İnceleme gerekli')

def compare_compliance(p,row,y,mass,res):
    records=[x for x in p.get('compliance',[]) if yr(x['year'])==y]
    if len(records)>1:raise ModelError('Mevzuat kıyas kaydı mükerrer.')
    if not records:return
    q=records[0];src=q.get('source','')
    if y==2035 and q.get('scope') and src and q.get('recoverable') not in (None,''):
        v=num(q['recoverable'],'Belgeli tasarım net geri kazanılabilir kapasite',0,mass)
        row.put('Mevzuat|2035 belgeli tasarım t/yıl',v,'HE-60','Kullanıcının bağımsız kapasite kanıtı',src)
        row.put('Mevzuat|2035 kapasite açığı t/yıl',max(0,mass*.6-v),'AK-04','max(0, hedef − belgeli tasarım)',src)
        row.put('Mevzuat|2035 kapasite değerlendirmesi','Sayısal eşik sağlanıyor; kapsam/izin incelemesi' if v>=mass*.6 else 'Sayısal eşik sağlanmıyor','M01','Projeye özgü kanıt; otomatik nihai uygunluk değil',src)
    if q.get('compare') and src and q.get('reference') not in (None,'') and q.get('evaluation') not in (None,''):
        a=num(q['reference'],'Referans bertaraf',1e-12);b=num(q['evaluation'],'Değerlendirme bertaraf',0)
        v=(a-b)/a*100
        row.put('Mevzuat|Bertaraf azaltımı %',v,'HE-15','(Referans−değerlendirme)/referans ×100',src)
        row.put('Mevzuat|%15 belge değerlendirmesi','Sayısal eşik sağlanıyor; belge şartları ayrıca' if v>=15 else 'Sayısal eşik sağlanmıyor','M02','Karşılaştırılabilir dönem/kapsam',src)

def transport(p,row,y,days):
    z=p['transport'];payload=num(z.get('payload'),'Araç taşıma kapasitesi t/sefer',1e-12);trips=num(z.get('trips'),'Sefer/araç-gün',1e-12);av=pct(z.get('availability'),'Filo kullanılabilirliği')
    if not av:raise ModelError('Filo kullanılabilirliği pozitif olmalı.')
    opdays=num(z.get('days'),'Taşıma çalışma günü/yıl',1,days);factor=num(z.get('peak'),'Pik gün katsayısı',1)
    wash=num(z.get('wash_per_trip'),'Sefer başı yıkama adedi',0);water=num(z.get('wash_m3'),'Yıkama başı m³',0)
    tf=0;tw=0
    for a in p['areas']:
        name=f'{a["name"]} [{a["id"]}]';m=row.get('Atık t/yıl|'+name);sefer=math.ceil(m/opdays*factor/payload);fleet=math.ceil(sefer/(trips*av));annualtrip=math.ceil(m/payload);q=annualtrip*wash*water;tf+=fleet;tw+=q
        for lab,v in [('Tasarım sefer/gün',sefer),('Araç sayısı',fleet),('Yıllık tam yük eşdeğeri sefer',annualtrip),('Yıkama suyu m³/yıl',q)]:
            row.put('Taşıma|'+name+' / '+lab,v,'TR-01/02','Proje yükü ve çalışma takvimi',z.get('source',''))
    row.put('Taşıma|Toplam araç (ayrı filolar)',tf,'TR-01','Σ ilçe filosu',z.get('source',''))
    row.put('Taşıma|Yıkama suyu toplam m³/yıl',tw,'TR-02','Σ sefer × yıkama × m³',z.get('source',''))
    row.put('Taşıma|Yıkama suyu günlük ortalama m³',tw/days,'TR-02','Yıllık su / takvim günü',z.get('source',''))

def gas_model(u,y,days,cohorts,row,res,name):
    p=u['params'];L=num(p.get('L0'),'L0 Nm³ CH₄/t',0);k=num(p.get('k'),'k 1/yıl',0);x=pct(p.get('methane'),'CH₄ oranı')
    if x<=0:raise ModelError('CH₄ oranı pozitif olmalı.')
    total=0
    for cy,m in cohorts:
        a=max(0,y-cy-1);b=max(0,y-cy)
        v=m*L*(math.exp(-k*a)-math.exp(-k*b))
        total+=v;res.cohorts.append({'year':y,'site':p['site'],'deposit_year':cy,'tons':m,'methane_nm3':v})
    gas=total/x;collect=gas*pct(p.get('collection'),'Gaz toplama verimi') if status(u,y)=='Faal' else 0
    mot=collect*pct(p.get('motor_share'),'Motor gaz payı');flare=collect-mot
    for lab,v,rule,e in [('CH₄ oluşumu Nm³',total,'DG-01','Σ M×L0×(exp(−ka)−exp(−kb))'),('Depo gazı Nm³',gas,'DG-02','CH₄ / CH₄ payı'),('Toplanan gaz Nm³',collect,'DG-02','Gaz × toplama verimi'),('Motor Nm³',mot,'DG-03','Toplanan × motor payı'),('Meşale Nm³',flare,'DG-03','Toplanan − motor'),('Saatlik ortalama Nm³/saat',gas/(days*24),'DG-02','Yıllık hacim / takvim saati')]:row.put(name+'|'+lab,v,rule,e,u.get('source',''))
    if mot>0:
        e=mot*x*num(p.get('aid'),'AID MJ/Nm³ CH₄',0)*pct(p.get('electric'),'Elektrik verimi')/3.6
        h=num(p.get('motor_hours'),'Motor çalışma saati',1,days*24)
        row.put(name+'|Brüt elektrik kWh',e,'DG-04','Motor metanı × AID × verim / 3,6',u.get('source',''))
        row.put(name+'|Net elektrik kWh',e-num(p.get('own_kwh'),'Öz tüketim kWh',0),'DG-04','Brüt − öz tüketim',u.get('source',''))
        row.put(name+'|Çalışma gücü kW',e/h,'DG-04','Brüt kWh / çalışma saati',u.get('source',''))

def water_model(u,y,storage,row,res,name):
    p=u['params'];rain=p.get('rain_mm',[]);evap=p.get('evap_mm',[])
    if len(rain)!=12 or len(evap)!=12:raise ModelError('12 aylık yağış ve buharlaşma gerekli.')
    act=num(p.get('active_area'),'Aktif alan m²',0);closed=num(p.get('closed_area'),'Kapalı alan m²',0);pond=num(p.get('pond_area'),'Havuz alanı m²',0)
    ra=pct(p.get('runoff_active'),'Aktif yüzey akış payı');rc=pct(p.get('runoff_closed'),'Kapalı yüzey akış payı')
    other=num(p.get('other_m3_day'),'Diğer bağlı kirli su m³/gün',0);moist=num(p.get('waste_water_m3_year'),'Atıktan ayrılan ölçülen/hesaplanan su m³/yıl',0)
    treatment=num(p.get('treat_m3_day'),'Arıtma kapasitesi m³/gün',0) if status(u,y)=='Faal' else 0
    pondcap=num(p.get('pond_capacity'),'Havuz kullanılabilir hacmi m³',0)
    total=treated=0;peak=storage[u['id']];days=365+calendar.isleap(y)
    for m in range(1,13):
        d=calendar.monthrange(y,m)[1];pr=num(rain[m-1],'Aylık yağış mm',0);ev=num(evap[m-1],'Aylık ET mm',0)
        a=pr*(1-ra)-ev;c=pr*(1-rc)-ev
        if a<0 or c<0:res.warn(y,u['name'],f'{m}. ay: yüzey su açığı; dışa negatif debi yok.','Model notu')
        cell=(max(0,a)*act+max(0,c)*closed)/1000
        incoming=cell+pr*pond/1000+other*d+moist*d/days
        pond_evap=min(storage[u['id']]+incoming,ev*pond/1000)
        storage[u['id']]+=incoming-pond_evap;peak=max(peak,storage[u['id']]);tr=min(storage[u['id']],treatment*d);storage[u['id']]-=tr
        total+=incoming;treated+=tr
        res.monthly.append({'year':y,'month':m,'unit':u['id'],'rain_mm':pr,'cell_m3':cell,'pond_rain_m3':pr*pond/1000,'other_m3':other*d+moist*d/days,'input_m3':incoming,'treated_m3':tr,'storage_m3':storage[u['id']]})
        row.put(f'{name}|{m:02d} ay kirli su m³',incoming,'SS-01–04','Hücre + havuz yağışı + bağlı su')
    for lab,v,expr in [('Yıllık giriş m³',total,'Σ aylık kirli su'),('Günlük ortalama m³',total/days,'Yıllık / gün'),('Arıtılan m³',treated,'Σ arıtılan'),('Havuz yıl sonu m³',storage[u['id']],'Giriş − çıkış − buharlaşma'),('Hesaplanan üst stok m³',peak,'Aylık brüt giriş öncesi/sonrası üst stok'),('Havuz kullanılabilir m³',pondcap,'Proje girdisi')]:
        row.put(name+'|'+lab,v,'SS-01–05',expr,u.get('source',''))
    if peak>pondcap+EPS:res.warn(y,u['name'],'Aylık üst stok kullanılabilir havuz hacmini aşıyor.','Hata')
    res.warn(y,u['name'],'Aylık ön hesap; günlük/olay yağış şiddeti, kot-hacim ve saha verisi ile nihai tasarım ayrıca doğrulanmalı.','Model notu')
