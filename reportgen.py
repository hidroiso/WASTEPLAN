"""Fizibilite rapor paketi. Ortak hesap nesnesinden Word/PDF tablo ve görseller.
2020 Uşak ve 2023 Balıkesir örneklerinin 10 bölüm sırası referans alınmıştır.
Eski formüller veya sayısal kabul kopyalanmaz.
"""
from pathlib import Path
from collections import defaultdict
from tempfile import TemporaryDirectory
from datetime import datetime
from engine import *
from flowview import png_export
from dataio import HERE

COMPANY='Neten Çevre Dan. Müh. ve Ölç. Hiz. San. ve Tic. Ltd. Şti.'
ADDRESS='Mürsel Uluç Mah. 948. Cad. No:69/B Çankaya ANKARA'
CONTACT='Tel: 0 312 480 52 80  |  Faks: 0 312 480 52 84'
def tr(v,nd=2):
    if v is None:return '—'
    if isinstance(v,(float,int)):
        if abs(v)<5e-8:v=0
        if isinstance(v,int) or v==int(v):return f'{int(v):,}'.replace(',','.')
        return f'{v:,.{nd}f}'.replace(',','_').replace('.',',').replace('_','.')
    return str(v)

def value(r,k):
    c=r.cells.get(k);return c.value if c else None
def short_label(k):return k.split('|',1)[-1]
def selected_year(result,y):
    return next((r for r in result.rows if r.year==y),result.rows[-1])
def line_chart(path,title,years,series,ylabel):
    from PIL import Image, ImageDraw, ImageFont
    import os,math
    file=next((x for x in [HERE/'assets'/'DejaVuSans.ttf', Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'arial.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')] if x.exists()),None)
    def font(n):return ImageFont.truetype(str(file),n) if file else ImageFont.load_default()
    w,h=1240,580;im=Image.new('RGB',(w,h),'white');d=ImageDraw.Draw(im);left,right,top,bottom=125,w-40,85,h-100
    d.text((28,20),title,font=font(26),fill='#1b3c30');d.text((left,54),ylabel,font=font(17),fill='#40544a')
    allv=[v for _,vs in series for v in vs if isinstance(v,(int,float)) and math.isfinite(v)]
    if not allv:return False
    lo=min(0,min(allv));hi=max(allv)
    if hi<=lo:hi=lo+1
    for i in range(6):
        y=bottom-(bottom-top)*i/5;val=lo+(hi-lo)*i/5
        d.line((left,y,right,y),fill='#dbe4db',width=1);d.text((left-10,y),tr(val,1),anchor='rm',font=font(16),fill='#40544a')
    d.line((left,top,left,bottom,right,bottom),fill='#6a8070',width=2)
    def xp(i):return left+(right-left)*(i/max(1,len(years)-1))
    def yp(v):return bottom-(v-lo)/(hi-lo)*(bottom-top)
    step=max(1,(len(years)+7)//8)
    for i in sorted(set(range(0,len(years),step))|{len(years)-1}):
        d.text((xp(i),bottom+8),str(years[i]),anchor='mt',font=font(15),fill='#40544a')
    colors=['#27654a','#d18a2e','#326e9e','#985a8c','#6d7e8c','#bb493d']
    for j,(lab,vs) in enumerate(series):
        color=colors[j%len(colors)];prior=None
        for i,v in enumerate(vs):
            if not isinstance(v,(int,float)):prior=None;continue
            pt=(xp(i),yp(v))
            if prior:d.line([prior,pt],fill=color,width=4)
            d.ellipse((pt[0]-3,pt[1]-3,pt[0]+3,pt[1]+3),fill=color);prior=pt
        lx=30+(j%3)*400;ly=h-48+(j//3)*22;d.line((lx,ly+9,lx+28,ly+9),fill=color,width=4);d.text((lx+37,ly),lab[:37],font=font(15),fill='#20382c')
    im.save(path);return True

class Book:
    def __init__(self):self.blocks=[];self.tables=0;self.figures=0
    def section(self,title):self.blocks.append(('h1',title))
    def sub(self,title):self.blocks.append(('h2',title))
    def text(self,t):self.blocks.append(('p',str(t)))
    def table(self,title,headers,rows):
        rows=list(rows)
        if not rows:return
        self.tables+=1;self.blocks.append(('table',(f'Tablo {self.tables}. {title}',headers,rows)))
    def fig(self,title,path):
        self.figures+=1;self.blocks.append(('figure',(f'Şekil {self.figures}. {title}',Path(path))))
def build_book(p,result,target,folder):
    r0=result.rows[0];rt=selected_year(result,target);target=rt.year;yrs=[r.year for r in result.rows];folder=Path(folder);b=Book();info=p.get('report_info',{})
    def manual(key,label):
        val=str(info.get(key,'')).strip();b.text(label+': '+(val if val else '[Proje sahibi/NETEN tarafından doldurulacak]'))
    def annual(title,spec):
        if not spec:return
        if not any(value(r,k) is not None for r in result.rows for _,k in spec):
            b.text(title+': [Hesap verisi henüz yok]');return
        # all year rows, compact tables readable in portrait
        for i in range(0,len(spec),5):
            ss=spec[i:i+5]
            b.table(title+(' — '+str(i//5+1) if len(spec)>5 else ''),['Yıl']+[a for a,k in ss],[[r.year]+[tr(value(r,k),3) for a,k in ss] for r in result.rows])
    def chart(title,spec,ylabel):
        path=folder/f'chart{b.figures+1}.png';series=[(label,[value(r,k) for r in result.rows]) for label,k in spec]
        if line_chart(path,title,yrs,series,ylabel):b.fig(title,path)
    units=[u for u in p['facilities'] if u.get('included',True)]
    def up(u):return f'{u["name"]} [{u["id"]}]'
    b.text('Bu rapor taslağı, programın seçili proje ve tesis senaryosundan otomatik üretilmiştir. Sayısal tablolar, kütle dengeleri ve şemalar aynı hesap revizyonuna dayanır. Eksik saha verileri ile açık mevzuat/izin ve ürün kanıtları açıkça gösterilir. Önceki örnek fizibilite raporlarının bölüm düzeni kullanılmıştır; onların geçmiş proje oranları güncel mevzuat veya varsayılan değer olarak devralınmamıştır.')
    b.table('Raporun hesap kimliği',['Alan','Değer'],[['Proje',p['name']],['Konum',p.get('location','')],['İlk yıl',str(r0.year)],['Hedef yıl',str(target)],['Son hesap yılı',str(yrs[-1])],['Nüfus yöntemi',p['method']],['Hesap motoru',VERSION],['Revizyon',p.get('revision',0)],['Hesap sonucu',value(rt,'Genel denge t/yıl|Kapanış durumu')],['Hedef yıl açık akım t/yıl',tr(value(rt,'Genel denge t/yıl|Bekleyen/rotasız'))],['Uyarı kaydı',len(result.issues)]])
    if p.get('note'):b.text(p['note'])
    b.section('Bölüm 1 Tesis Yeri İle İlgili Genel Bilgiler')
    manual('owner','Proje sahibi');manual('site','Saha konumu ve erişim');manual('coordinates','Sınır koordinatları ve koordinat sistemi');manual('settlements','En yakın yerleşimlere mesafe');manual('property','Mülkiyet ve parsel durumu');manual('site_area','Ünitelerin alan bilgisi');manual('life','Tesis ömrü ve etaplar')
    b.table('Ünitelerin işletme dönemleri',['Ünite','Tür','İlk yıl','Son yıl'],[[u['name'],u['kind'],u['start'],u['end']] for u in units])
    b.section('Bölüm 2 Kabul Edilecek Atık Türleri ve Kodları')
    b.table('Kabul kayıtları',['Ünite','Atık kodları / tanım','Kaynak ve kabul kanıtı'],[[u['name'],u.get('codes') or '[Kod ve kapsam doğrulanacak]',u.get('source') or '[Belge gerekli]'] for u in units if u['kind'] not in SUPPORT])
    b.text('18 karakterizasyon kategorisi proses kütlesinin izlenmesi içindir. Atık kodu ve lisans kabulü ayrıca belgeye bağlanmalıdır.')
    b.section('Bölüm 3 Mevcut Nüfus ve Nüfus Projeksiyonu')
    b.sub('3.1 Hizmet alanları ve nüfus kayıtları')
    b.table('Projeden faydalanacak alanlar',['İlçe / belediye','Kod','Kapsama %','Yöntem'],[[a['name'],a.get('code',''),tr(a.get('coverage',100)),a.get('method') or p['method']] for a in p['areas']])
    rec=records(p['population']);areas=p['areas']
    historical_years=sorted(set(y for a,y in rec if y<=p['start']))
    for i in range(0,len(areas),5):
        ls=areas[i:i+5]
        b.table('Nüfus kaynak kayıtları — baz yıla kadar',['Yıl']+[a['name'] for a in ls],[[y]+[tr(rec[(a['id'],y)][0]) if (a['id'],y) in rec else '—' for a in ls] for y in historical_years])
    histories=sorted(set(str(x.get('source','')) for x in p['population'] if x.get('source')))
    b.text('Nüfus kaynağı/kapsamı: '+ '; '.join(histories[:5])+(' (tam satır kayıtları Excel veri ekindedir)' if len(histories)>5 else ''))
    b.sub('3.2 Nüfus projeksiyonu yöntemleri ve karşılaştırma')
    b.text('Aritmetik, geometrik, bileşik ve İLBANK hesapları PRJ-01–03 ile izlenir. Seçilmiş seri veya kullanıcı dış senaryosu PRJ-04 olarak saklanır. Nüfus sınırları ve karşılaştırılabilir kaynak yılı koşulları ayrıca doğrulanmalıdır.')
    comps={}
    # Yöntem kıyası, aynı baz yılına kadar mevcut kaynak kayıtlarıyla bağımsız yapılır.
    for method in ['Aritmetik','Geometrik','Bileşik','İLBANK']:
        vals=[]
        for y in yrs:
            total=0
            try:
                for a in areas:
                    aa={**a,'method':method};hist={k:z for k,z in rec.items() if k[1]<=p['start']}
                    n,*_=pop_for(aa,y,p['start'],method,hist);total+=n*pct(a.get('coverage',100))
                vals.append(total)
            except ModelError:vals.append(None)
        comps[method]=vals
    b.table('Nüfus projeksiyonu yöntem karşılaştırması',['Yıl','Aritmetik','Geometrik','Bileşik','İLBANK','Seçilen'],[[r.year]+[tr(comps[k][i],0) for k in comps]+[tr(value(r,'Nüfus|TOPLAM'),0)] for i,r in enumerate(result.rows)])
    path=folder/'population.png'
    if line_chart(path,'Nüfus projeksiyonu yöntem karşılaştırması',yrs,[(k,v) for k,v in comps.items()]+[('Seçilen',[value(r,'Nüfus|TOPLAM') for r in result.rows])],'kişi'):b.fig('Nüfus projeksiyonu sonuçlarının karşılaştırılması',path)
    annual('Hizmet nüfusu ilçe bazında',[(a['name'],f'Nüfus|{a["name"]} [{a["id"]}]') for a in areas]+[('Toplam','Nüfus|TOPLAM')])
    if p.get('seasonal'):
        b.sub('3.3 Özel dönem ve ek nüfus')
        b.table('Mevsimsel / ek nüfus kayıtları',['Alan','Dönem','Yıllar','Gün','Ek nüfus'],[[next((a['name'] for a in areas if a['id']==x['area']),x['area']),x['name'],f'{x["from"]}–{x["to"]}',x['days'],tr(x['extra_people'])] for x in p['seasonal']])
        b.text('Yıllık eşdeğer nüfus, çakışmayan dönemlerin kişi-gün toplamının takvim gününe bölümüdür.')
    b.section('Bölüm 4 Atık Miktarı ve Projeksiyonu')
    b.sub('4.1 Kişi başı belediye atığı')
    b.text('Atık serisi, kullanıcının TÜİK/MEDAS ve/veya kantar kayıtlarından seçilir. Artış kabulü: '+tr(p.get('waste_growth'))+' %/yıl. Dayanak: '+str(p.get('growth_source','') or '[Belge gerekli]'))
    annual('Kişi başı atık projeksiyonu',[('Nüfus','Nüfus|TOPLAM'),('kg/kişi-gün','Özgül atık|TOPLAM ağırlıklı'),('Takvim günü','Proje|Takvim günü'),('Ton/yıl','Atık t/yıl|TOPLAM')])
    b.sub('4.2 Atık karakterizasyonu')
    if p.get('profiles'):
        for pr in p['profiles']:
            b.table('Karakterizasyon — '+pr['name'],['Bileşen','Oran %'],[[c,tr(v,3)] for c,v in zip(COMPONENTS,pr['values'])])
            b.text('Kaynak: '+str(pr.get('source','') or '[Kaynak gerekli]'))
        b.table('Yıllık ortalama bileşen ve ayrı toplama',['Bileşen','Oran %','Hedef yıl t/yıl','Ayrı yakalama %'],[[c,tr(value(rt,'Bileşen %|'+c),3),tr(value(rt,'Bileşen t/yıl|'+c),3),tr(value(rt,'Ayrı toplama %|'+c),3)] for c in COMPONENTS])
    else:b.text('[Karakterizasyon verisi gerekli]')
    b.sub('4.3 Toplam atık projeksiyonu ve kompozisyon')
    annual('Yıllık atık kompozisyonu t/yıl',[('Toplam','Atık t/yıl|TOPLAM'),('Organik','Kompozisyon t/yıl|Organik'),('Bakiye','Kompozisyon t/yıl|Bakiye'),('Yanabilir','Kompozisyon t/yıl|Yanabilen'),('Ambalaj','Kompozisyon t/yıl|Ambalaj'),('Özel','Kompozisyon t/yıl|Özel/tehlikeli'),('Ayrı','Ayrı toplama|TOPLAM'),('Karışık','Karışık atık|TOPLAM')])
    annual('İlçelere göre atık miktarları t/yıl',[(a['name'],f'Atık t/yıl|{a["name"]} [{a["id"]}]') for a in areas]+[('Toplam','Atık t/yıl|TOPLAM')])
    chart('Toplam belediye atığı ve karışık atık',[('Toplam','Atık t/yıl|TOPLAM'),('Karışık','Karışık atık|TOPLAM')],'t/yıl')
    b.section('Bölüm 5 Yapılması Öngörülen Tesisler')
    b.sub('5.1 Genel iş akımı ve kütle dengesi')
    b.table('Ünitelerin başlangıç ve hedef yıl kabul kapasitesi',['Ünite','İlk yıl kapasite t/yıl','Hedef yıl kapasite t/yıl','Hedef yıl giriş t/yıl'],[[u['name'],tr(value(r0,up(u)+'|Kapasite t/yıl')),tr(value(rt,up(u)+'|Kapasite t/yıl')),tr(value(rt,up(u)+'|Giriş t/yıl'))] for u in units if u['kind'] not in SUPPORT])
    labels=['Düzenli depolama','Harici bertaraf','Belgeli geri kazanıma yönelen','Kanıtı eksik nihai alıcı','Net proses kaybı','Bekleyen/rotasız','Kütle farkı']
    b.table('Proje sınırı kütle dengesi',['Açıklama',f'{r0.year} t/yıl',f'{target} t/yıl'],[['Toplam belediye atığı',tr(value(r0,'Atık t/yıl|TOPLAM'),3),tr(value(rt,'Atık t/yıl|TOPLAM'),3)]]+[[lab,tr(value(r0,'Genel denge t/yıl|'+lab),3),tr(value(rt,'Genel denge t/yıl|'+lab),3)] for lab in labels])
    path=folder/'overall.png';png_export(path,p,result,target);b.fig(f'Genel iş akım şeması ve kütle dengesi ({target})',path)
    pairs=defaultdict(float);names={u['id']:u['name'] for u in p['facilities']};names.update(AYRI='Kaynakta ayrı',KARIŞIK='Karışık',BEKLEYEN='Bekleyen')
    for f in result.flows:
        if f['year']==target:pairs[(f['source'],f['stream'],f['target'])]+=f['tons']
    b.table(f'Genel yönlendirme cetveli {target}',['Kaynak','Akım','Hedef','t/yıl'],[[names.get(a,a),s,names.get(c,c),tr(v,3)] for (a,s,c),v in pairs.items()])
    for n,u in enumerate((x for x in units if x['kind'] not in SUPPORT and x['kind'] not in ['Harici geri kazanım','Harici bertaraf']),2):
        pr=up(u);b.sub(f'5.{n} {u["name"]}')
        b.text(f'Ünite türü: {u["kind"]}. Dayanak: {u.get("source") or "[Proses verisi ve belge gerekli]"}.')
        base=['Giriş t/yıl','Kapasite t/yıl','Günlük ortalama t/gün','Ön işlem sonrası (t)','Ön işlem reddi t/yıl','Ürün t/yıl','İkinci ürün t/yıl','Bakiye t/yıl','Proses suyu t/yıl','Net proses çıkışı/kayıp t','Kütle farkı t','Gömülen t/yıl','Atık hacmi m³','Örtü hacmi m³','Yıllık dolum m³','Kümülatif t','Kalan lot hacmi m³','Ayrılan proses suyu (t/yıl)']
        labels=[lab for lab in base if any(pr+'|'+lab in row.cells for row in result.rows)]
        b.table('Ünite kütle dengesi',['Akım / hesap',f'{r0.year}',f'{target}'],[[lab,tr(value(r0,pr+'|'+lab),3),tr(value(rt,pr+'|'+lab),3)] for lab in labels])
        annual('Yıllık kapasite ve akımlar — '+u['name'],[(lab,pr+'|'+lab) for lab in labels])
        if u['kind']!='Düzenli depolama':
            b.table('Hedef yıl girdi bileşenleri',['Bileşen','t/yıl'],[[c,tr(value(rt,pr+'|Giriş / '+c),3)] for c in COMPONENTS])
        path=folder/f'unit{n}.png';png_export(path,p,result,target,u['id']);b.fig(f'{u["name"]} iş akımı ({target})',path)
        if u['kind']=='Düzenli depolama':
            upstream=sorted({f['source'] for f in result.flows if f['target']==u['id']})
            if upstream:
                data=defaultdict(float)
                for f in result.flows:
                    if f['target']==u['id']:data[(f['year'],f['source'])]+=f['tons']
                for i in range(0,len(upstream),5):
                    ls=upstream[i:i+5];b.table('Düzenli depolamaya gelen atıklar kaynaklarına göre t/yıl',['Yıl']+[names.get(a,a) for a in ls],[[yr]+[tr(data[(yr,a)],3) for a in ls] for yr in yrs])
        if u['kind']=='ATY':
            qkeys=[k for k in rt.cells if k.startswith(pr+'|ATY kalite')]
            b.table('ATY parti kalite kontrolü',['Parametre','Değer','İşlem / koşul'],[[short_label(k),tr(value(rt,k),3),rt.cells[k].expression] for k in qkeys])
    b.sub('Mevzuat sayısal kıyasları')
    b.table('Ayrı mevzuat kontrolleri',['Yıl','Kontrol','Sonuç'],[[r.year,short_label(k),tr(c.value,3)] for r in result.rows for k,c in r.cells.items() if k.startswith('Mevzuat|') and c.value is not None and c.value!='Uygulanmaz' and (r.year in (target,2035) or c.rule=='HE-15' and isinstance(c.value,(float,int)))])
    b.section('Bölüm 6 Tesiste Yer Alacak Diğer Üniteler')
    manual('additional_units','Kantar, tekerlek yıkama, idari bina, trafo, jeneratör, stok ve ürün sahaları')
    annual('Taşıma ve yıkama girdileri',[('Araç (ayrı filolar)','Taşıma|Toplam araç (ayrı filolar)'),('Yıkama m³/yıl','Taşıma|Yıkama suyu toplam m³/yıl'),('m³/gün','Taşıma|Yıkama suyu günlük ortalama m³')])
    b.section('Bölüm 7 Biyogaz ve Sızıntı Suyu Yönetimi')
    b.sub('7.1 Gaz yönetimi ve elektrik üretimi')
    for u in units:
        pr=up(u)
        if u['kind']=='Depo gazı/enerji':
            cols=[k for k in result.keys() if k.startswith(pr+'|') and k.split('|')[-1]!='Durum']
            annual('Depo gazı ve enerji — '+u['name'],[(short_label(k),k) for k in cols])
            gas=[('Metan',pr+'|CH₄ oluşumu Nm³'),('Depo gazı',pr+'|Depo gazı Nm³'),('Toplanan',pr+'|Toplanan gaz Nm³')]
            chart('Yıllık depo gazı oluşumu ve toplama',gas,'Nm³/yıl')
            chart('Yıllık brüt ve net elektrik',[('Brüt',pr+'|Brüt elektrik kWh'),('Net',pr+'|Net elektrik kWh')],'kWh/yıl')
            b.text('FOD model girdileri kullanıcıya özgüdür. Gaz potansiyeli ve bozunma sabiti için saha bileşimi/iklim ve kaynağı ayrıca onaylanmalıdır. Kohort matrisi Excel ekindedir.')
        elif u['kind']=='Biyometanizasyon':
            cols=[k for k in result.keys() if k.startswith(pr+'|') and any(x in k for x in ('Biyogaz (','Metan (','Gaz kütlesi','elektrik (','Fermente ürün ('))]
            annual('Biyometanizasyon gaz ve enerji — '+u['name'],[(short_label(k),k) for k in cols])
    if not any(u['kind'] in ('Depo gazı/enerji','Biyometanizasyon') for u in units):b.text('[Gaz yönetimi seçilmemiş veya proje verisi gerekli]')
    b.sub('7.2 Sızıntı suyu yönetimi')
    for u in units:
        pr=up(u)
        if u['kind']=='Sızıntı suyu/arıtma':
            cols=[k for k in result.keys() if k.startswith(pr+'|') and ' ay ' not in k and k.split('|')[-1]!='Durum']
            annual('Yıllık sızıntı suyu ve havuz hesabı — '+u['name'],[(short_label(k),k) for k in cols])
            ms=[x for x in result.monthly if x['unit']==u['id'] and x['year']==target]
            b.table('Hedef yıl aylık sızıntı suyu dengesi',['Ay','Yağış mm','Hücre m³','Havuz yağış m³','Giriş m³','Arıtılan m³'],[[x['month'],tr(x['rain_mm']),tr(x['cell_m3']),tr(x['pond_rain_m3']),tr(x['input_m3']),tr(x['treated_m3'])] for x in ms])
            b.table('Aylık havuz seviyeleri',['Ay','Diğer kirli su m³','Ay sonu stok m³'],[[x['month'],tr(x['other_m3']),tr(x['storage_m3'])] for x in ms])
            chart('Yıllık sızıntı suyu oluşumu ve arıtılan hacim',[('Giriş',pr+'|Yıllık giriş m³'),('Arıtılan',pr+'|Arıtılan m³')],'m³/yıl')
            b.text('Aylık ön hesap kesin pik debi ve havuz tasarımı değildir. Günlük/olay yağış, kot–hacim, arıtma duruşu, ölçülen/salınan su ve saha verisi gereklidir.')
        if u['kind'] in ('Mekanik ayırma','Kompost','Biyokurutma'):
            cols=[k for k in result.keys() if k.startswith(pr+'|') and any(x in k for x in ('Proses suyu t/yıl','Ayrılan proses suyu (t/yıl)','Girdi suyu','Girdi nemi'))]
            if cols:annual('Ünite proses suyu — '+u['name'],[(short_label(k),k) for k in cols])
    manual('water_design','Sızıntı suyu toplama, dengeleme havuzu ve arıtma tasarımı / pik debi / deşarj')
    b.section('Bölüm 8 Yüzeysel Su ve Atıksu Yönetimi')
    manual('surface_water','Temiz yağmur suyu, drenaj, havza ve hidrolik tasarım');manual('domestic_water','Evsel nitelikli atıksu ve içme/kullanma suyu');manual('discharge','Arıtma çıkışı, alıcı ortam, deşarj ve izin dayanağı')
    b.section('Bölüm 9 Yer Altı Suyuna Etkilere Karşı Tedbirler')
    manual('groundwater','Jeoloji/hidrojeoloji, yeraltı suyu, taban-yan yüzey sızdırmazlığı, izleme ve tedbirler')
    b.section('Bölüm 10 Maliyet Analizi')
    manual('cost_notes','Yatırım ve işletme giderlerinin fiyat tarihi ve kapsamı')
    annual('Yıllık yatırım, işletme ve gelir hesabı TL',[('Gelir','Fizibilite TL|Gelir'),('OPEX','Fizibilite TL|OPEX'),('CAPEX','Fizibilite TL|CAPEX'),('Nakit akışı','Fizibilite TL|Nakit akışı'),('İskontolu akış','Fizibilite TL|İskontolu nakit akışı')])
    b.text('Net bugünkü değer: '+tr(value(result.rows[-1],'Fizibilite TL|NBD'))+' TL. Eksik yıllar varsa hesap oluşturulmaz.')
    b.section('Ek Hesap Doğrulaması ve Açık Kayıtlar')
    counts=defaultdict(int)
    for x in result.issues:counts[(x['level'],x['unit'])]+=1
    b.table('Bütün dönem uyarı özetleri',['Tür','Ünite/kayıt','Adet'],[[x,y,n] for (x,y),n in counts.items()])
    b.table(f'Hedef yıl {target} açık kayıtları',['Tür','Ünite','Açıklama'],[[x['level'],x['unit'],x['message']] for x in result.issues if x['year']==target])
    b.text('Aritmetik kütle farkının kapanması, tüm atığın izinli nihai tesise ulaştığını veya ürün uygunluğunu kanıtlamaz. Açık akımlar ve kullanıcı/saha verisi eksiklikleri çözülmeden rapor nihai onaya hazır değildir. Excel ekinde tüm yıllar, ayrıntılı akım kayıtları, formül izleri, gaz kohortları ve aylık su tabloları bulunur.')
    b.text('Resmî kaynak ve yöntem kayıtları: NETEN WASTEPLAN PRO Resmî Mevzuat ve Kaynak Kütüphanesi ile Matematiksel Formüller ve Hesaplama Algoritmaları. Proje kütüphanesindeki açık maddeler korunur; kaynaklar yalnız Türkiye Cumhuriyeti resmî gov.tr kurumlarıdır.')
    return b

def write_word(path,p,result,target):
    from docx import Document
    from docx.shared import Inches,Pt,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
    with TemporaryDirectory() as folder:
        book=build_book(p,result,target,folder);d=Document();sec=d.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69);sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.65);sec.left_margin=Inches(.55);sec.right_margin=Inches(.55)
        for style in ['Normal','Title','Heading 1','Heading 2','Caption']:
            st=d.styles[style];st.font.name='Arial';st.font.color.rgb=RGBColor.from_string('172B22')
        d.styles['Title'].font.color.rgb=RGBColor(0,0,0)
        for border in d.styles['Title']._element.xpath('.//w:pBdr'):border.getparent().remove(border)
        d.styles['Normal'].font.size=Pt(9);d.styles['Title'].font.size=Pt(21);d.styles['Heading 1'].font.size=Pt(15);d.styles['Heading 2'].font.size=Pt(12);d.styles['Caption'].font.size=Pt(9)
        d.styles['Normal'].paragraph_format.space_after=Pt(5);d.styles['Normal'].paragraph_format.line_spacing=1.12
        footer=sec.footer.paragraphs[0];footer.text='NETEN WASTEPLAN PRO  |  İnceleme taslağı  |  Rev. '+str(p.get('revision',0));footer.style='Caption'
        header=sec.header.paragraphs[0];header.text=COMPANY;header.style='Caption'
        if (HERE/'assets'/'neten_logo.png').exists():d.add_picture(str(HERE/'assets'/'neten_logo.png'),width=Inches(1.4))
        d.add_paragraph(p['name'],style='Title');d.add_heading('Fizibilite Raporu Hesap ve Tablo Taslağı',level=1);d.add_paragraph(f'Hedef yıl {target}  |  Hesap sürümü {VERSION}\n{COMPANY}\n{ADDRESS}\n{CONTACT}')
        for typ,obj in book.blocks:
            if typ=='h1':d.add_heading(obj,1)
            elif typ=='h2':d.add_heading(obj,2)
            elif typ=='p':d.add_paragraph(obj)
            elif typ=='figure':
                caption,fn=obj;d.add_picture(str(fn),width=Inches(7.05));d.add_paragraph(caption,style='Caption')
            elif typ=='table':
                title,headers,rows=obj;cap=d.add_paragraph(title,style='Caption');cap.paragraph_format.keep_with_next=True
                t=d.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
                h=t.rows[0];h._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
                for j,lab in enumerate(headers):
                    c=h.cells[j];c.text=str(lab);sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'DDEBDA');c._tc.get_or_add_tcPr().append(sh)
                    for r in c.paragraphs[0].runs:r.bold=True
                for row in rows:
                    cells=t.add_row().cells
                    for i,x in enumerate(row):cells[i].text=str(x) if headers[i] in ('Yıl','İlk yıl','Son yıl') and x is not None else tr(x) if x is not None else '—'
                for row in t.rows:
                    for c in row.cells:
                        c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                        for para in c.paragraphs:
                            para.paragraph_format.space_before=Pt(1);para.paragraph_format.space_after=Pt(1);para.paragraph_format.line_spacing=1.03
                            for run in para.runs:run.font.size=Pt(8)
                d.add_paragraph().paragraph_format.space_after=Pt(1)
        d.save(path);return book.tables,book.figures

def write_pdf(path,p,result,target):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from PIL import Image as PI
    import os,html
    font=next((x for x in [HERE/'assets'/'DejaVuSans.ttf',Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'arial.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')] if x.exists()),None)
    if not font:raise ModelError('Türkçe PDF yazı tipi bulunamadı.')
    pdfmetrics.registerFont(TTFont('Neten',str(font)));pg=A4;styles={
      'p':ParagraphStyle('body',fontName='Neten',fontSize=9,leading=12,spaceAfter=6,textColor=colors.HexColor('#172B22')),
      'h1':ParagraphStyle('h1',fontName='Neten',fontSize=14,leading=18,spaceBefore=12,spaceAfter=7,keepWithNext=True,textColor=colors.HexColor('#172B22')),
      'h2':ParagraphStyle('h2',fontName='Neten',fontSize=11,leading=14,spaceBefore=8,spaceAfter=5,keepWithNext=True),
      'caption':ParagraphStyle('caption',fontName='Neten',fontSize=8,leading=10,spaceAfter=4,keepWithNext=True),
      'cell':ParagraphStyle('cell',fontName='Neten',fontSize=7.4,leading=9.5,spaceAfter=0,wordWrap='CJK'),
    }
    def P(s,typ='p'):return Paragraph(html.escape(str(s)).replace('\n','<br/>'),styles[typ])
    with TemporaryDirectory() as folder:
        b=build_book(p,result,target,folder);story=[P(p['name'],'h1'),P('Fizibilite Raporu Hesap ve Tablo Taslağı','h1'),P(f'{COMPANY}\n{ADDRESS}\n{CONTACT}\nHedef yıl: {target} — sürüm {VERSION}')]
        width=pg[0]-62
        for typ,obj in b.blocks:
            if typ in ('h1','h2','p'):story.append(P(obj,typ))
            elif typ=='figure':
                cap,fn=obj
                with PI.open(fn) as im:w,h=im.size
                factor=min(width/w,400/h);story.extend([Image(str(fn),width=w*factor,height=h*factor),P(cap,'caption')])
            elif typ=='table':
                title,heads,rows=obj;story.append(P(title,'caption'))
                data=[[P(x,'cell') for x in heads]]+[[P(str(x) if heads[i] in ('Yıl','İlk yıl','Son yıl') and x is not None else tr(x) if x is not None else '—','cell') for i,x in enumerate(r)] for r in rows]
                t=Table(data,colWidths=[width/len(heads)]*len(heads),repeatRows=1,hAlign='LEFT')
                t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DDEBDA')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#A4B9A6')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]));story.extend([t,Spacer(1,7)])
        def page(c,d):
            c.setFont('Neten',7);c.setFillColor(colors.HexColor('#516456'));c.drawString(31,17,'NETEN WASTEPLAN PRO — inceleme taslağı');c.drawRightString(pg[0]-31,17,str(d.page))
        SimpleDocTemplate(str(path),pagesize=pg,leftMargin=31,rightMargin=31,topMargin=30,bottomMargin=30).build(story,onFirstPage=page,onLaterPages=page)
        return b.tables,b.figures
