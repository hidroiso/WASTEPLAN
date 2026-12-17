"""MEDAS aktarımı, proje kayıt/kilit, Excel ve çıktı araçları."""
from __future__ import annotations
import csv, json, re, os, getpass, socket, time, tempfile, hashlib, zipfile, html
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
import urllib.request
from engine import ModelError, yr, num, uid, VERSION, COMPONENTS

HERE=Path(__file__).resolve().parent
def table_rows(path):
    p=Path(path);ext=p.suffix.lower()
    if ext=='.xls':
        import xlrd
        w=xlrd.open_workbook(str(p),on_demand=True)
        try:return [(s.name,[s.row_values(i) for i in range(s.nrows)]) for s in w.sheets()]
        finally:w.release_resources()
    if ext in ('.xlsx','.xlsm'):
        import openpyxl
        w=openpyxl.load_workbook(p,read_only=True,data_only=True)
        try:return [(s.title,list(s.iter_rows(max_col=min(s.max_column or 100,100),max_row=min(s.max_row or 100000,100000),values_only=True))) for s in w]
        finally:w.close()
    if ext=='.csv':
        txt=p.read_text(encoding='utf-8-sig')
        try:d=csv.Sniffer().sniff(txt[:4096],delimiters=';,\t')
        except csv.Error:d=csv.excel
        return [('CSV',list(csv.reader(txt.splitlines(),d)))]
    raise ModelError('Yalnız .xls, .xlsx ve .csv dosyaları desteklenir.')

def maybe_year(v):
    try:return yr(v)
    except ModelError:return None

def medas_preview(path,kind):
    if kind not in ('population','waste'):raise ModelError('Aktarım türü tanınmıyor.')
    sheets=table_rows(path);out=[];skipped=[]
    for sheet,rows in sheets:
        if not rows:continue
        # Kullanıcının MEDAS uzun nüfus pivotu: A=yıl (birleştirilmiş), B=il/ilçe-kodu, C=değer.
        if kind=='population':
            current=None
            for i,r in enumerate(rows,1):
                if len(r)<3:continue
                first=maybe_year(r[0])
                if first is not None:current=first
                elif str(r[0] or '').strip():current=None
                label=str(r[1] or '').strip()
                if current is None or not label or 'toplam' in label.lower():continue
                if not re.search(r'\S',label):continue
                try:
                    v=num(r[2],'Nüfus',0)
                    if int(v)!=v:raise ModelError('Nüfus tam sayı olmalı.')
                except ModelError:
                    skipped.append(f'{sheet}!{i}: nüfus değeri eksik/uygunsuz');continue
                out.append({'year':current,'label':label,'value':int(v),'source':f'TÜİK MEDAS — {Path(path).name} / {sheet}!C{i}','kind':'population'})
        else:
            # MEDAS kişi başı gösterge: C=yıl, D ve sonraki resmî coğrafya sütunları.
            if len(rows)<2:continue
            header=rows[1]
            cols=[(j,str(v).strip()) for j,v in enumerate(header) if j>=3 and v and re.search(r'[-–]\d+\s*$',str(v))]
            for i,r in enumerate(rows,1):
                if len(r)<4:continue
                y=maybe_year(r[2])
                if y is None:continue
                for j,label in cols:
                    try:v=num(r[j] if j<len(r) else None,'kg/kişi-gün',0)
                    except ModelError:
                        skipped.append(f'{sheet}!{i}: {label} eksik');continue
                    out.append({'year':y,'label':label,'value':v,'source':f'TÜİK MEDAS — {Path(path).name} / {sheet}!{i}, sütun {j+1}','kind':'q'})
            if not cols:
                for i,r in enumerate(rows,1):
                    # Basit kullanıcı tablosu: yıl; il/ilçe; değer.
                    if len(r)<3 or maybe_year(r[0]) is None:continue
                    try:v=num(r[2],'kg/kişi-gün',0)
                    except ModelError:continue
                    out.append({'year':yr(r[0]),'label':str(r[1]),'value':v,'source':f'Kullanıcı dosyası — {Path(path).name}/{sheet}!C{i}','kind':'q'})
    if not out:raise ModelError('Tanınan MEDAS kayıtları bulunamadı. Sütun düzenini kontrol edin; manuel kayıt da kullanılabilir.')
    return out,skipped

def apply_import(p,preview,kind,area_map,replace=False):
    rows=p[kind];existing={(r['area'],r['year']):r for r in rows if r.get('enabled',True)}
    incoming=[]
    seen=set()
    for r in preview:
        a=area_map.get(r['label'])
        if a is None:continue
        key=(a,int(r['year']))
        if key in seen:raise ModelError('Aktarımda bir alana aynı yıl için birden fazla kayıt eşlendi.')
        seen.add(key)
        if key in existing and not replace:raise ModelError(f'{r["label"]}/{r["year"]}: var olan kayıtla çakışıyor. Değiştirme seçeneğini onaylayın.')
        incoming.append(dict(id=uid(),area=a,year=r['year'],value=r['value'],kind=r['kind'],source=r['source'],enabled=True))
    if not incoming:raise ModelError('Aktarım için en az bir alan eşleştirin.')
    p[kind]=[r for r in rows if (r['area'],r['year']) not in seen or not r.get('enabled',True)]+incoming
    return len(incoming)

class ProjectFile:
    def __init__(self,path):
        self.path=Path(path);self.lock=self.path.with_suffix(self.path.suffix+'.lock');self.writable=False;self.token=uid()
    def acquire(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        try:
            fd=os.open(self.lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump({'token':self.token,'host':socket.gethostname(),'user':getpass.getuser(),'time':datetime.now().isoformat()},f,ensure_ascii=False)
            self.writable=True
        except FileExistsError:self.writable=False
        return self.writable
    def load(self):return json.loads(self.path.read_text(encoding='utf-8'))
    def save(self,p):
        if not self.writable:raise ModelError('Bu proje salt okunur; farklı adla kaydedin.')
        try:owner=json.loads(self.lock.read_text(encoding='utf-8'))
        except Exception:raise ModelError('Proje kilidi kayboldu; kayıt durduruldu.')
        if owner.get('token')!=self.token:raise ModelError('Proje kilidi değişmiş; kayıt durduruldu.')
        if self.path.exists():
            backup=self.path.parent/'NETEN_Yedekler';backup.mkdir(exist_ok=True)
            b=backup/f'{self.path.stem}_{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}.json'
            b.write_bytes(self.path.read_bytes())
        p['revision']=p.get('revision',0)+1;p['saved_at']=datetime.now().isoformat()
        with tempfile.NamedTemporaryFile(dir=self.path.parent,prefix='.neten-',suffix='.tmp',delete=False,mode='w',encoding='utf-8') as f:
            tmp=Path(f.name);json.dump(p,f,ensure_ascii=False,indent=2,allow_nan=False);f.flush();os.fsync(f.fileno())
        try:os.replace(tmp,self.path)
        finally:
            if tmp.exists():tmp.unlink()
    def release(self):
        if self.writable:
            try:
                if json.loads(self.lock.read_text(encoding='utf-8')).get('token')==self.token:self.lock.unlink()
            except (OSError,ValueError):pass
        self.writable=False

def excel_export(path,p,result):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    w=openpyxl.Workbook();s=w.active;s.title='Yıllık hesap akışı'
    keys=result.keys()
    # Group columns next to each other rather than interleaving components.
    keys=ordered_keys(keys)
    if len(keys)>16383:raise ModelError('Excel sütun sınırı; daha küçük senaryo seçin.')
    col={k:get_column_letter(i+2) for i,k in enumerate(keys)}
    s.append(['Yıl']+[safe_cell(k) for k in keys]);s.freeze_panes='B2';s.row_dimensions[1].height=48
    for c in s[1]:c.fill=PatternFill('solid',fgColor='234F3E');c.font=Font(color='FFFFFF',bold=True);c.alignment=Alignment(wrap_text=True,vertical='center')
    count=0;static=0
    for rn,row in enumerate(result.rows,2):
        s.cell(rn,1,row.year)
        for i,k in enumerate(keys,2):
            c=row.cells.get(k)
            if c is None:continue
            value=c.value
            if c.excel and value is not None:
                value='='+re.sub(r'@\{([^}]+)\}',lambda m:col[m.group(1)]+str(rn),c.excel)
                count+=1
            else:
                static+=1
                # Do not allow spreadsheet injection by user-provided strings.
                if isinstance(value,str) and value.startswith(('=','+','-','@')):value="'"+value
            x=s.cell(rn,i,value)
            if isinstance(c.value,(int,float)):x.number_format='#,##0.000'
    s.auto_filter.ref=s.dimensions
    for i in range(1,min(len(keys)+2,16385)):s.column_dimensions[get_column_letter(i)].width=22 if i>1 else 10
    s2=w.create_sheet('Formül izleri');s2.append(['Yıl','Alan','Değer','Formül kimliği','Hesap','Kaynak','Excel formüllü'])
    for row in result.rows:
        for k,c in row.cells.items():s2.append([row.year,safe_cell(k),safe_cell(c.value),c.rule,safe_cell(c.expression),safe_cell(c.source),'Evet' if c.excel else 'Anlık değer'])
    def append_dict_sheet(name,data,headers):
        a=w.create_sheet(name);a.append(headers);a.freeze_panes='A2'
        for item in data:a.append([safe_cell(item.get(k)) for k in headers])
        a.auto_filter.ref=a.dimensions
    append_dict_sheet('Akım ayrıntısı',result.flows,['year','source','stream','target','area','component','tons','route'])
    append_dict_sheet('Uyarılar',result.issues,['year','unit','level','message'])
    append_dict_sheet('Aylık su',result.monthly,['year','month','unit','rain_mm','cell_m3','pond_rain_m3','other_m3','input_m3','treated_m3','storage_m3'])
    append_dict_sheet('Gaz kohortları',result.cohorts,['year','site','deposit_year','tons','methane_nm3'])
    report=w.create_sheet('Sürüm ve kapsam')
    for k,v in [('Firma', 'NETEN Çevre Dan. Müh. ve Ölç. Hiz. San. ve Tic. Ltd. Şti.'),('Proje',p['name']),('Sürüm',VERSION),('Revizyon',p.get('revision',0)),('Excel formülleri',count),('Diğer hücreler',static),('Durum','İnceleme sürümü; bağlı formüller yalnız işaretli alanlarda. Yönlendirme veya proses ayarı değişiminde programda yeniden hesaplayın.'),('Kaynaklar','belgeler/ dizinindeki 26.11.2026 tarihli formül ve mevzuat dokümanları')]:report.append([k,safe_cell(v)])
    w.save(path);return count,static
def safe_cell(v):
    return "'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v

def ordered_keys(keys):
    groups={}
    for k in keys:groups.setdefault(k.split('|',1)[0],[]).append(k)
    first=['Proje','Nüfus','Nüfus payı %','Özgül atık','Atık t/yıl','Bileşen %','Bileşen t/yıl','İlçe bileşen','Kompozisyon %','Kompozisyon t/yıl','İlçe kompozisyon','Ayrı toplama %','Ayrı toplama t/yıl','Ayrı toplama','Karışık t/yıl','Karışık atık']
    end=['Rota','Akım','Genel denge t/yıl','Mevzuat','Fizibilite TL']
    order=[a for a in first if a in groups]+[a for a in groups if a not in first+end]+[a for a in end if a in groups]
    return [k for g in order for k in groups[g]]

def report_lines(p,result,year):
    rows=[r for r in result.rows if r.year==year]
    if not rows:raise ModelError('Rapor yılı hesap aralığında değil.')
    row=rows[0]
    lines=['NETEN WASTEPLAN PRO', 'Neten Çevre Dan. Müh. ve Ölç. Hiz. San. ve Tic. Ltd. Şti.',
           'Mürsel Uluç Mah. 948. Cad. No:69/B Çankaya ANKARA | Tel: 0 312 480 52 80 | Faks: 0 312 480 52 84',
           f'{p["name"]} — {year} — sürüm {VERSION}, revizyon {p.get("revision",0)}',
           'Mühendislik inceleme çıktısı; nihai mevzuat ve tasarım uygunluk belgesi değildir.']
    for k,c in row.cells.items():
        if c.value is not None:
            val=f'{c.value:,.3f}' if isinstance(c.value,(int,float)) else str(c.value)
            lines.append(f'{k}: {val} ({c.rule})')
    lines+=['UYARILAR']+[f'{x["level"]}: {x["unit"]} — {x["message"]}' for x in result.issues if x['year']==year]
    return lines
def word_export(path,p,result,year):
    lines=report_lines(p,result,year)
    ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    body=''.join('<w:p><w:r><w:t xml:space="preserve">'+html.escape(s)+'</w:t></w:r></w:p>' for s in lines)
    doc=f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{ns}"><w:body>{body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1000" w:right="1000" w:bottom="1000" w:left="1000"/></w:sectPr></w:body></w:document>'
    ct='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
    rel='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,v in [('[Content_Types].xml',ct),('_rels/.rels',rel),('word/document.xml',doc)]:z.writestr(n,v)

def pdf_export(path,p,result,year):
    try:
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from textwrap import wrap
    except ImportError:raise ModelError('PDF için reportlab gerekli. KURULUM.cmd veya DERLE.cmd çalıştırın.')
    candidates=[HERE/'assets'/'DejaVuSans.ttf',Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'arial.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    f=next((x for x in candidates if x.exists()),None)
    if not f:raise ModelError('Türkçe PDF yazı tipi bulunamadı.')
    pdfmetrics.registerFont(TTFont('NETEN',str(f)))
    c=canvas.Canvas(str(path),pagesize=(595,842));c.setTitle(p['name']);y=804;page=1
    for line in report_lines(p,result,year):
        for segment in wrap(line,105,break_long_words=True) or ['']:
            if y<40:c.drawRightString(558,26,str(page));c.showPage();y=804;page+=1
            c.setFont('NETEN',8.5);c.drawString(34,y,segment);y-=13
    c.drawRightString(558,26,str(page));c.save()

def legal_urls():
    p=next((HERE/'belgeler').glob('*Resmi_Mevzuat*'))
    urls=re.findall(r'https://[^\s)\]<>"]+',p.read_text(encoding='utf-8'))
    return sorted({u.rstrip('.,;') for u in urls if gov_url(u)})
def gov_url(url):
    try:
        u=urlparse(url);h=(u.hostname or '').lower()
        return u.scheme=='https' and (h=='gov.tr' or h.endswith('.gov.tr')) and u.username is None and u.password is None and u.port in (None,443)
    except ValueError:return False
class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not gov_url(newurl):raise ModelError('Resmî gov.tr dışına yönlendirme engellendi.')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def check_official(url,previous=None):
    if not gov_url(url):raise ModelError('Yalnız HTTPS gov.tr resmî kaynakları.')
    op=urllib.request.build_opener(OfficialRedirect())
    with op.open(urllib.request.Request(url,headers={'User-Agent':'NETEN-WASTEPLAN/0.2 (manual source review)'}),timeout=15) as r:
        if not gov_url(r.geturl()):raise ModelError('Resmî alan dışı adres.')
        data=r.read(25*1024*1024+1)
        if len(data)>25*1024*1024:raise ModelError('Belge 25 MB üzeri; manuel inceleme gerekli.')
        digest=hashlib.sha256(data).hexdigest()
        return {'url':url,'date':datetime.now().isoformat(),'sha256':digest,'status':'İlk kayıt — inceleme gerekli' if not previous else ('İçerik aynı' if previous==digest else 'İçerik değişti — inceleme gerekli'),'approval':'Onaysız'},data
