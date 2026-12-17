"""NETEN WASTEPLAN PRO — Windows masaüstü arayüzü (Tk/ttk)."""
from __future__ import annotations
import sys, os, json, copy, threading, traceback, webbrowser
from pathlib import Path
HERE=Path(__file__).resolve().parent
if (HERE/'vendor').exists():sys.path.insert(0,str(HERE/'vendor'))
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from engine import *
from dataio import *
from flowview import diagram, svg_export, png_export
from reportgen import write_word, write_pdf
from sheetgrid import WorkbookUI
from spreadsheet_export import export_workbook

GREEN='#234F3E'; LIGHT='#EEF4EC'; WHITE='#FFFFFF'; MUTED='#607467'
def fmt(v):
    if v is None:return '—'
    if isinstance(v,(int,float)):
        if isinstance(v,int):return str(v)
        return f'{v:,.3f}'.replace(',','_').replace('.',',').replace('_','.')
    return str(v)
def choice_map(d):
    return d
def form(parent,title,fields,old=None):
    """fields=(key,label,type[,options]) ; type text/number/check/choice/multi."""
    old=old or {};win=tk.Toplevel(parent);win.title(title);win.geometry('660x620');win.transient(parent);win.grab_set()
    body=ttk.Frame(win,padding=10);body.pack(fill='both',expand=True)
    can=tk.Canvas(body,highlightthickness=0);bar=ttk.Scrollbar(body,orient='vertical',command=can.yview);can.configure(yscrollcommand=bar.set);bar.pack(side='right',fill='y');can.pack(side='left',fill='both',expand=True)
    inner=ttk.Frame(can,padding=8);wid=can.create_window((0,0),window=inner,anchor='nw');inner.bind('<Configure>',lambda e:can.configure(scrollregion=can.bbox('all')));can.bind('<Configure>',lambda e:can.itemconfigure(wid,width=e.width));inner.columnconfigure(1,weight=1)
    can.bind('<MouseWheel>',lambda e:can.yview_scroll(-int(e.delta/120),'units'))
    win.bind('<MouseWheel>',lambda e:can.yview_scroll(-int(e.delta/120),'units'))
    widgets={};result={}
    for i,field in enumerate(fields):
        k,label,typ,*extra=field;v=old.get(k,'');opts=extra[0] if extra else None
        ttk.Label(inner,text=label,wraplength=245).grid(row=i,column=0,sticky='nw',padx=(0,10),pady=4)
        if typ=='check':
            var=tk.BooleanVar(value=bool(v));w=ttk.Checkbutton(inner,variable=var);get=var.get
        elif typ=='choice':
            mapping=opts if isinstance(opts,dict) else {str(x):x for x in opts};show=next((x for x,a in mapping.items() if a==v),'')
            var=tk.StringVar(value=show);w=ttk.Combobox(inner,textvariable=var,values=list(mapping),state='readonly');get=lambda var=var,mp=mapping:mp.get(var.get(),'')
        elif typ=='multi':
            w=tk.Text(inner,height=4,wrap='word');w.insert('1.0',str(v or ''));get=lambda w=w:w.get('1.0','end-1c').strip()
        else:
            var=tk.StringVar(value='' if v is None else str(v));w=ttk.Entry(inner,textvariable=var);get=lambda var=var:var.get().strip()
        w.grid(row=i,column=1,sticky='ew',pady=4);widgets[k]=(get,typ,label)
    def accept():
        try:
            data={}
            for k,(get,typ,label) in widgets.items():
                v=get()
                if typ=='number':v=None if v=='' else num(v,label)
                data[k]=v
            result.update(data);win.destroy()
        except (ValueError,ModelError) as e:messagebox.showerror('Veri kontrolü',str(e),parent=win)
    bottom=ttk.Frame(win,padding=10);bottom.pack(fill='x');ttk.Button(bottom,text='Kaydet',command=accept,style='Accent.TButton').pack(side='right',padx=5);ttk.Button(bottom,text='Vazgeç',command=win.destroy).pack(side='right')
    win.bind('<Escape>',lambda e:win.destroy());parent.wait_window(win)
    return result or None

class App:
    def __init__(self,root):
        self.root=root;self.p=new_project();self.file=None;self.result=None;self.dirty=False;self.trees={};self.project_vars={};self.grid_keys=[];self.logo=None
        root.title('NETEN WASTEPLAN PRO — '+VERSION);root.geometry('1450x900');root.minsize(1050,650)
        self.style=ttk.Style(root)
        try:self.style.theme_use('clam')
        except tk.TclError:pass
        self.style.configure('.',font=('Segoe UI',10));self.style.configure('TFrame',background=LIGHT);self.style.configure('TLabel',background=LIGHT,foreground=GREEN)
        self.style.configure('Accent.TButton',background=GREEN,foreground='white',padding=8);self.style.map('Accent.TButton',background=[('active','#376B51')])
        self.style.configure('Treeview',rowheight=25,font=('Segoe UI',10),fieldbackground=WHITE,background=WHITE);self.style.configure('Treeview.Heading',font=('Segoe UI',9,'bold'),background='#D6E5D1',foreground=GREEN)
        self.style.configure('TNotebook.Tab',padding=(12,7),font=('Segoe UI',9,'bold'));self.style.configure('Title.TLabel',font=('Segoe UI',18,'bold'))
        self.style.configure('Sub.TLabel',font=('Segoe UI',10),foreground=MUTED)
        self.header=ttk.Frame(root,padding=(15,10));self.header.pack(fill='x')
        try:
            self.logo=tk.PhotoImage(file=str(HERE/'assets'/'neten_logo.png'));ttk.Label(self.header,image=self.logo).pack(side='left',padx=(0,12))
        except Exception:pass
        titles=ttk.Frame(self.header);titles.pack(side='left')
        ttk.Label(titles,text='NETEN WASTEPLAN PRO',style='Title.TLabel').pack(anchor='w')
        self.subtitle=tk.StringVar(value='Mühendislik ve fizibilite • Masaüstü inceleme sürümü '+VERSION);ttk.Label(titles,textvariable=self.subtitle,style='Sub.TLabel').pack(anchor='w')
        for t,c in [('Hesapla',self.calculate),('Kaydet',self.save),('Aç',self.open),('Yeni',self.new)]:
            ttk.Button(self.header,text=t,command=c,style='Accent.TButton' if t=='Hesapla' else 'TButton').pack(side='right',padx=4)
        self.book=ttk.Notebook(root);self.book.pack(fill='both',expand=True,padx=8,pady=(0,6))
        self.tabs={}
        for name in ['Hesap Akışı','Proje','Nüfus / Atık','Karakterizasyon','Tesis ve Üniteler','Yönlendirme','Akım Şeması','Mevzuat / Çıktı']:
            f=ttk.Frame(self.book,padding=10);self.book.add(f,text='Çalışma kitabı' if name=='Hesap Akışı' else name);self.tabs[name]=f
        self.status=tk.StringVar(value='Yeni proje — veri girişine başlayın.')
        ttk.Label(root,textvariable=self.status,padding=6).pack(fill='x')
        self.build_project();self.build_records();self.build_character();self.build_units();self.build_routes();self.build_grid();self.build_diagram();self.build_legal()
        self.menu();self.refresh();root.protocol('WM_DELETE_WINDOW',self.close)
        # Start on an immediately inspectable, clearly marked test workbook; never a real project.
        try:
            self.p=json.loads((HERE/'ornekler'/'MUS_2026_2062.neten').read_text(encoding='utf-8'));self.p['id']=uid();self.p['name']='Muş — örnek hesap akışı (sınama)';self.result=compute(self.p);self.dirty=False;self.refresh();self.render_grid();self.render_diagram();self.book.select(self.tabs['Hesap Akışı'])
        except Exception as ex:
            self.status.set('Örnek otomatik yüklenemedi: '+str(ex));self.result=None;self.render_grid()
    def menu(self):
        m=tk.Menu(self.root);f=tk.Menu(m,tearoff=0)
        for label,cmd in [('Yeni proje',self.new),('Proje aç',self.open),('Kaydet',self.save),('Farklı kaydet',lambda:self.save(True)),('Muş sınama örneği',self.sample),('Uşak veri örneği',lambda:self.sample('usak')),('Çıkış',self.close)]:f.add_command(label=label,command=cmd)
        m.add_cascade(label='Dosya',menu=f);self.root.configure(menu=m);self.root.bind('<Control-s>',lambda e:self.save());self.root.bind('<F5>',lambda e:self.calculate())
    def note(self,frame,text):
        ttk.Label(frame,text=text,wraplength=1300,style='Sub.TLabel').pack(fill='x',anchor='w',pady=(0,8))
    def btns(self,frame,buttons):
        bar=ttk.Frame(frame);bar.pack(fill='x',pady=(0,6))
        for a,b in buttons:ttk.Button(bar,text=a,command=b).pack(side='left',padx=(0,5))
        return bar
    def tree(self,frame,key,cols,widths=None,height=10):
        box=ttk.Frame(frame);box.pack(fill='both',expand=True)
        tr=ttk.Treeview(box,columns=[str(i) for i in range(len(cols))],show='headings',height=height,selectmode='browse')
        sx=ttk.Scrollbar(box,orient='horizontal',command=tr.xview);sy=ttk.Scrollbar(box,orient='vertical',command=tr.yview);tr.configure(xscrollcommand=sx.set,yscrollcommand=sy.set)
        tr.grid(row=0,column=0,sticky='nsew');sx.grid(row=1,column=0,sticky='ew');sy.grid(row=0,column=1,sticky='ns');box.columnconfigure(0,weight=1);box.rowconfigure(0,weight=1)
        for i,c in enumerate(cols):tr.heading(str(i),text=c);tr.column(str(i),width=widths[i] if widths else 155,stretch=False)
        tr.tag_configure('odd',background='#F3F7F0');self.trees[key]=tr;return tr
    def fill(self,key,rows):
        t=self.trees[key];t.delete(*t.get_children())
        for i,r in enumerate(rows):t.insert('','end',iid=str(i),values=[fmt(x) for x in r],tags=('odd',) if i%2 else ())
    def index(self,key):
        sel=self.trees[key].selection()
        if not sel:messagebox.showinfo('Seçim','Önce satırı seçin.');return None
        return int(sel[0])
    def change(self):
        self.dirty=True;self.result=None;self.refresh_data()
        try:self.result=compute(self.p);message='Girdiler değişti — yıllık akış otomatik güncellendi.'
        except (ModelError,KeyError,ValueError,TypeError) as e:message='Girdi kaydedildi; hesap eksik: '+str(e)
        if hasattr(self,'workbook'):
            self.workbook.refresh()
            if self.result:self.render_diagram()
            else:self.canvas.delete('all')
        self.status.set(message)
    def area_labels(self,global_ok=False):
        a={f'{z["name"]} ({z.get("code","")})':z['id'] for z in self.p['areas']}
        if global_ok:a={'İl/ortak kişi başı veri (*)':'*',**a}
        return a
    def area_name(self,id):return next((a['name'] for a in self.p['areas'] if a['id']==id),'İl/ortak' if id=='*' else id)
    def unit_name(self,id):return next((u['name'] for u in self.p['facilities'] if u['id']==id),{'AYRI':'Kaynakta ayrı','KARIŞIK':'Karışık','BEKLEYEN':'Bekleyen'}.get(id,id))
    def build_project(self):
        f=self.tabs['Proje'];self.note(f,'Her projede kendi hizmet alanınızı, yıl aralığını, nüfus yöntemini ve yıllık atık artışını belirleyin. Oranlar proje verisidir; otomatik yasal varsayım yoktur.')
        meta=ttk.LabelFrame(f,text='Proje bilgileri',padding=10);meta.pack(fill='x')
        fields=[('name','Proje adı'),('location','İl / tesis konumu'),('start','İlk yıl'),('end','Son yıl'),('method','Nüfus yöntemi'),('waste_growth','Kişi başı atık artışı (%/yıl)'),('growth_source','Artış oranı kaynağı'),('rounding','Hassasiyet')]
        for i,(key,label) in enumerate(fields):
            r=i//2;c=(i%2)*2;ttk.Label(meta,text=label).grid(row=r,column=c,sticky='w',padx=4,pady=4)
            var=tk.StringVar();self.project_vars[key]=var
            opts=METHODS if key=='method' else ['Tam hassasiyet','Excel karşılaştırma'] if key=='rounding' else None
            w=ttk.Combobox(meta,textvariable=var,values=opts,state='readonly') if opts else ttk.Entry(meta,textvariable=var)
            w.grid(row=r,column=c+1,sticky='ew',padx=4,pady=4);meta.columnconfigure(c+1,weight=1)
            var.trace_add('write',lambda *a:self.mark_meta())
        ttk.Button(meta,text='Proje bilgilerini uygula',command=self.apply_meta,style='Accent.TButton').grid(row=4,column=3,sticky='e',pady=5)
        ttk.Label(f,text='Hizmet alanları / ilçeler',style='Title.TLabel').pack(anchor='w',pady=(12,4))
        self.btns(f,[('İlçe ekle',lambda:self.edit_area()),('Düzenle',lambda:self.edit_area(self.index('areas')) if self.trees['areas'].selection() else None),('Çıkar',self.delete_area),('Muş örneği',self.sample),('Uşak veri örneği',lambda:self.sample('usak')),('Dönem / yazlık nüfus',self.season_inputs)])
        t=self.tree(f,'areas',['Alan','Kod','Kapsama %','Yöntem'],[340,100,130,170]);t.bind('<Double-1>',lambda e:self.edit_area(self.index('areas')))
    def mark_meta(self):
        if getattr(self,'refreshing',False):return
        self.dirty=True;self.result=None;self.status.set('Proje ayarları değişti; Hesapla ile güncelleyin.')
        if hasattr(self,'workbook'):self.workbook.refresh();self.canvas.delete('all')
    def apply_meta(self,quiet=False):
        try:
            d={k:v.get() for k,v in self.project_vars.items()}
            if not d['name'].strip():raise ModelError('Proje adı boş.')
            d['start']=yr(d['start']);d['end']=yr(d['end'])
            if d['end']<d['start']:raise ModelError('Bitiş yılı başlangıç yılı öncesi.')
            d['waste_growth']=None if not d['waste_growth'] else num(d['waste_growth'],'Atık artışı',-99.99)
            if any(self.p.get(k)!=v for k,v in d.items()):self.p.update(d);self.change()
            return True
        except ModelError as e:
            if not quiet:messagebox.showerror('Proje ayarı',str(e));return False
    def edit_area(self,i=None):
        old=self.p['areas'][i] if i is not None else {'coverage':100,'method':''}
        d=form(self.root,'Hizmet alanı', [('name','İl/ilçe/belediye adı','text'),('code','Resmî coğrafya kodu','text'),('coverage','Hizmet kapsama oranı %','number'),('method','Alan nüfus yöntemi','choice',{'Projenin yöntemi':'',**{x:x for x in METHODS}})],old)
        if d:
            if not d['name']:return messagebox.showerror('Alan','Ad boş.')
            d['id']=old.get('id',uid())
            if i is None:self.p['areas'].append(d)
            else:self.p['areas'][i]=d
            self.change()
    def delete_area(self):
        i=self.index('areas')
        if i is None:return
        a=self.p['areas'][i]
        if any(r['area']==a['id'] for k in ['population','waste'] for r in self.p[k]):
            return messagebox.showwarning('Alan','Önce bu bölgeye ait veri kayıtlarını çıkarın.')
        if messagebox.askyesno('Onay',f'{a["name"]} çıkarılsın mı?'):self.p['areas'].pop(i);self.change()
    def build_records(self):
        f=self.tabs['Nüfus / Atık'];self.note(f,'MEDAS .xls/.xlsx veya CSV dosyalarını önizleyin ve hizmet alanlarıyla eşleştirin. Nüfus ve kişi başı atık referans yılları ayrı tutulur. Eksik yıllar sıfıra dönüştürülmez.')
        self.btns(f,[('TÜİK MEDAS',lambda:webbrowser.open('https://biruni.tuik.gov.tr/medas/')),('TÜİK nüfus',lambda:webbrowser.open('https://biruni.tuik.gov.tr/medas/?kn=95&locale=tr')),('Nüfus dosyası aktar',lambda:self.import_data('population')),('Atık dosyası aktar',lambda:self.import_data('waste'))])
        nb=ttk.Notebook(f);nb.pack(fill='both',expand=True)
        for k,title in [('population','Nüfus kayıtları'),('waste','Kişi başı atık / kantar')]:
            b=ttk.Frame(nb,padding=6);nb.add(b,text=title)
            self.btns(b,[('Yeni kayıt',lambda k=k:self.edit_record(k)),('Düzenle',lambda k=k:self.edit_record(k,self.index(k)) if self.trees[k].selection() else None),('Çıkar',lambda k=k:self.remove(k)),('Tümünü temizle',lambda k=k:self.clear_records(k))])
            t=self.tree(b,k,['Alan','Yıl','Değer','Tür','Kaynak','Etkin'],[250,80,130,120,510,80]);t.bind('<Double-1>',lambda e,k=k:self.edit_record(k,self.index(k)))
    def edit_record(self,k,i=None):
        old=self.p[k][i] if i is not None else {'year':self.p['start'],'kind':'population' if k=='population' else 'q','enabled':True}
        fields=[('area','Hizmet alanı','choice',self.area_labels(k=='waste')),('year','Veri yılı','number'),('value','Değer (kişi / kg-kişi-gün / ton-yıl)','number'),('kind','Gösterge','choice',{'Nüfus (kişi)':'population'} if k=='population' else {'Kişi başı kg/kişi-gün':'q','Kantar ton/yıl':'tons'}),('source','Kaynak / belge / kapsam','multi'),('enabled','Hesaba dahil','check')]
        d=form(self.root,'Veri kaydı',fields,old)
        if d:
            try:
                d['year']=yr(d['year']);d['value']=num(d['value'],'Değer',0)
                if not d['area'] or not d['kind']:raise ModelError('Alan ve gösterge seçin.')
                if k=='population' and int(d['value'])!=d['value']:raise ModelError('Nüfus tam sayı olmalı.')
                if any(r.get('enabled',True) and d['enabled'] and r['area']==d['area'] and r['year']==d['year'] and j!=i for j,r in enumerate(self.p[k])):raise ModelError('Aynı alan ve yılda etkin kayıt mevcut.')
                d['id']=old.get('id',uid())
                if i is None:self.p[k].append(d)
                else:self.p[k][i]=d
                self.change()
            except ModelError as e:messagebox.showerror('Veri',str(e))
    def remove(self,k):
        i=self.index(k)
        if i is not None and messagebox.askyesno('Onay','Seçili kayıt bu senaryodan çıkarılsın mı?'):self.p[k].pop(i);self.change()
    def clear_records(self,k):
        if messagebox.askyesno('Onay','Bu senaryonun ilgili tüm veri kayıtları çıkarılsın mı?'):self.p[k]=[];self.change()
    def import_data(self,k):
        path=filedialog.askopenfilename(filetypes=[('MEDAS / Excel / CSV','*.xls *.xlsx *.csv'),('Tüm dosyalar','*.*')])
        if not path:return
        try:preview,skip=medas_preview(path,k)
        except Exception as e:return messagebox.showerror('Aktarım',str(e))
        w=tk.Toplevel(self.root);w.title('Aktarım önizleme ve alan eşleştirme');w.geometry('960x660');w.transient(self.root);w.grab_set()
        ttk.Label(w,text=f'{len(preview)} geçerli satır • {len(skip)} eksik/uygunsuz satır',padding=8).pack(anchor='w')
        fr=ttk.Frame(w,padding=8);fr.pack(fill='x')
        labels=list(dict.fromkeys(r['label'] for r in preview));mapping={};choices={'Aktarma':'',**self.area_labels(k=='waste')}
        if k=='population':choices['Yeni hizmet alanı oluştur']='NEW'
        for i,lab in enumerate(labels):
            ttk.Label(fr,text=lab).grid(row=i,column=0,sticky='w',pady=2)
            default=next((x for x in choices if lab in x),'Yeni hizmet alanı oluştur' if k=='population' else 'Aktarma')
            vv=tk.StringVar(value=default);mapping[lab]=vv;ttk.Combobox(fr,textvariable=vv,values=list(choices),state='readonly',width=50).grid(row=i,column=1,sticky='ew',padx=8,pady=2)
        tr=ttk.Treeview(w,columns=('label','year','value','source'),show='headings')
        for x,b in [('label',230),('year',70),('value',100),('source',450)]:tr.heading(x,text=x);tr.column(x,width=b)
        tr.pack(fill='both',expand=True,padx=8)
        for r in preview:tr.insert('','end',values=(r['label'],r['year'],r['value'],r['source']))
        replace=tk.BooleanVar();ttk.Checkbutton(w,text='Aynı alan/yıldaki eski etkin kayıtları değiştir',variable=replace).pack(anchor='w',padx=8)
        def go():
            pcopy=copy.deepcopy(self.p);mp={}
            try:
                for lab,v in mapping.items():
                    a=choices.get(v.get())
                    if a=='NEW':
                        a=uid();pcopy['areas'].append({'id':a,'name':lab,'code':lab.rsplit('-',1)[-1],'coverage':100,'method':''})
                    if a:mp[lab]=a
                n=apply_import(pcopy,preview,k,mp,replace.get());self.p=pcopy;self.change();w.destroy();self.status.set(f'{n} kayıt aktarıldı; {len(skip)} eksik kayıt sayısal sıfır yapılmadı.')
            except ModelError as e:messagebox.showerror('Aktarım',str(e),parent=w)
        ttk.Button(w,text='Seçilen kayıtları aktar',command=go,style='Accent.TButton').pack(pady=8)
    def build_character(self):
        f=self.tabs['Karakterizasyon'];self.note(f,'Tek yıllık ortalama ile çalışabilirsiniz. Birden fazla dönem kullanırsanız ağırlık olarak dönemin temsilî atık tonajını girin. Her profil 18 bileşende %100 olmalıdır.')
        self.btns(f,[('Ortalama / dönem ekle',lambda:self.edit_profile()),('Düzenle',lambda:self.edit_profile(self.index('profiles')) if self.trees['profiles'].selection() else None),('Çıkar',lambda:self.remove('profiles')),('Kaynakta ayrı toplama oranları',self.edit_capture)])
        self.tree(f,'profiles',['Profil','Ağırlık (ton veya bağıl)','Toplam %','Kaynak'],[230,160,130,550],height=4)
        ttk.Label(f,text='18 bileşen ve kaynakta ayrı yakalama',style='Title.TLabel').pack(anchor='w',pady=8)
        self.tree(f,'charview',['Bileşen','Yıllık oran %','Ayrı toplama verimi %'],[390,180,200],height=15)
    def edit_profile(self,i=None):
        old=self.p['profiles'][i] if i is not None else {'name':'Yıllık ortalama','weight':1,'values':[None]*18,'source':''}
        initial={**old,**{f'x{j}':v for j,v in enumerate(old['values'])}}
        d=form(self.root,'Karakterizasyon profili',[('name','Profil / ölçüm dönemi','text'),('weight','Tonaj ağırlığı (tek profilde 1)','number'),('source','Kaynak / numune tarihi','multi')]+[(f'x{j}',f'{j+1}. {c} (%)','number') for j,c in enumerate(COMPONENTS)],initial)
        if d:
            try:
                values=[num(d.pop(f'x{j}'),COMPONENTS[j],0,100) for j in range(18)]
                if abs(sum(values)-100)>1e-5:raise ModelError(f'Toplam {sum(values):.5f}%; 100 olmalı.')
                d['values']=values
                if i is None:self.p['profiles'].append(d)
                else:self.p['profiles'][i]=d
                self.change()
            except ModelError as e:messagebox.showerror('Karakterizasyon',str(e))
    def edit_capture(self):
        d=form(self.root,'Fraksiyon bazında kaynakta ayrı toplama',[('source','Oran kaynağı / kabul gerekçesi','multi')]+[(f'x{i}',f'{c} yakalama (%)','number') for i,c in enumerate(COMPONENTS)],{'source':self.p['capture_source'],**{f'x{i}':v for i,v in enumerate(self.p['capture'])}})
        if d:
            try:self.p['capture']=[num(d[f'x{i}'],c,0,100) for i,c in enumerate(COMPONENTS)];self.p['capture_source']=d['source'];self.change()
            except ModelError as e:messagebox.showerror('Ayrı toplama',str(e))
    def build_units(self):
        f=self.tabs['Tesis ve Üniteler'];self.note(f,'Tesisleri bağımsız ekleyin, çoğaltın, devre dışı bırakın ve yıllık kapasite dönemlerini tanımlayın. Bir hesap katsayısı eksikse ilgili akım bekleyen olarak görünür.')
        self.btns(f,[('Tesis ekle',lambda:self.edit_unit()),('Düzenle / seç',lambda:self.edit_unit(self.index('facilities')) if self.trees['facilities'].selection() else None),('Çoğalt',self.duplicate_unit),('Proses girdileri',self.edit_params),('Kapasite/duruş takvimi',self.edit_schedule),('Çıkar',self.delete_unit)])
        t=self.tree(f,'facilities',['Tesis adı','Tür','Seçili','İlk yıl','Son yıl','Kapasite','Birim','Kabul/kanıt'],[240,200,80,80,80,125,85,250]);t.bind('<Double-1>',lambda e:self.edit_unit(self.index('facilities')))
    def edit_unit(self,i=None):
        old=self.p['facilities'][i] if i is not None else new_unit('Mekanik ayırma','Yeni tesis')
        old=copy.deepcopy(old);old['components_text']=','.join(str(j+1) for j in old.get('components',range(18)))
        d=form(self.root,'Tesis tanımı',[('name','Tesis / hat adı','text'),('kind','Tesis türü','choice',KINDS),('included','Bu senaryoya dahil','check'),('start','İşletmeye giriş yılı','number'),('end','Atık kabul / işletme son yılı','number'),('capacity','Kapasite (gaz/su destek ünitesinde boş)','number'),('unit','Kapasite birimi','choice',['t/yıl','t/gün','t/saat']),('days','Çalışma günü/yıl','number'),('hours','Saat/gün','number'),('components_text','Kabul edilen bileşen no (1–18, virgüllü)','multi'),('verified','Nihai harici kazanım kanıtı mevcut','check'),('codes','Kabul edilecek atık kodları ve açıklamalar','multi'),('source','Kaynak/kabul kodu/lisans/teknik dayanak','multi')],old)
        if d:
            try:
                if not d['name'] or not d['kind']:raise ModelError('Tesis adı ve türü gerekli.')
                d['start']=yr(d['start']);d['end']=yr(d['end'])
                if d['end']<d['start']:raise ModelError('Bitiş yılı önce olamaz.')
                vals=[int(j.strip())-1 for j in d.pop('components_text').split(',') if j.strip()]
                if any(j not in range(18) for j in vals):raise ModelError('Bileşen numarası 1–18 arası.')
                if d['verified'] and not d['source']:raise ModelError('Nihai kazanım kanıtı için belge/kaynak girin.')
                if i is not None and d['kind']!=old['kind'] and any(r['source']==old['id'] or r['target']==old['id'] for r in self.p['routes']):raise ModelError('Tür değişikliğinden önce bağlı rotaları kaldırın.')
                d.update(id=old['id'],components=sorted(set(vals)),params=old['params'] if d['kind']==old['kind'] else {},schedule=old['schedule'])
                if i is None:self.p['facilities'].append(d)
                else:self.p['facilities'][i]=d
                self.change()
            except (ModelError,ValueError) as e:messagebox.showerror('Tesis',str(e))
    def duplicate_unit(self):
        i=self.index('facilities')
        if i is not None:
            u=copy.deepcopy(self.p['facilities'][i]);u['id']=uid();u['name']+=' — 2';self.p['facilities'].append(u);self.change()
    def delete_unit(self):
        i=self.index('facilities')
        if i is None:return
        u=self.p['facilities'][i]
        if any(r['source']==u['id'] or r['target']==u['id'] for r in self.p['routes']):return messagebox.showwarning('Bağlı rota','Önce bağlı yönlendirmeleri çıkarın veya tesisi devre dışı bırakın.')
        if messagebox.askyesno('Onay','Bu senaryodan tesis çıkarılsın mı?'):self.p['facilities'].pop(i);self.change()
    def edit_schedule(self):
        i=self.index('facilities')
        if i is None:return
        u=self.p['facilities'][i]
        w=tk.Toplevel(self.root);w.title(u['name']+' — yıllık işletme dönemleri');w.geometry('720x450');w.transient(self.root);w.grab_set()
        tr=ttk.Treeview(w,columns=('a','b','c','d','e','f','g'),show='headings')
        for k,lab in zip(tr['columns'],['İlk yıl','Son yıl','Faal','Kapasite','Birim','Gün','Saat']):tr.heading(k,text=lab);tr.column(k,width=95)
        tr.pack(fill='both',expand=True)
        def refresh():
            tr.delete(*tr.get_children())
            for j,x in enumerate(u['schedule']):tr.insert('','end',iid=str(j),values=[x.get(k,'') for k in ['from','to','active','capacity','unit','days','hours']])
        def edit(ix=None):
            d=form(w,'Yıllık dönem',[('from','İlk yıl','number'),('to','Son yıl','number'),('active','Faal','check'),('capacity','Kapasite (boşsa temel)','number'),('unit','Birim','choice',['t/yıl','t/gün','t/saat']),('days','Çalışma günü','number'),('hours','Saat/gün','number')],u['schedule'][ix] if ix is not None else {'from':2030,'to':2034,'active':True,'unit':u['unit']})
            if d:
                try:
                    d['from']=yr(d['from']);d['to']=yr(d['to'])
                    if d['to']<d['from']:raise ModelError('Tarih aralığı geçersiz.')
                    if any(j!=ix and d['from']<=x['to'] and d['to']>=x['from'] for j,x in enumerate(u['schedule'])):raise ModelError('Dönem çakışması.')
                    if ix is None:u['schedule'].append(d)
                    else:u['schedule'][ix]=d
                    self.change();refresh()
                except ModelError as e:messagebox.showerror('Dönem',str(e),parent=w)
        def remove():
            if tr.selection():u['schedule'].pop(int(tr.selection()[0]));self.change();refresh()
        bar=ttk.Frame(w,padding=8);bar.pack(fill='x');ttk.Button(bar,text='Dönem ekle',command=edit).pack(side='left');ttk.Button(bar,text='Düzenle',command=lambda:edit(int(tr.selection()[0])) if tr.selection() else None).pack(side='left');ttk.Button(bar,text='Çıkar',command=remove).pack(side='left');ttk.Button(bar,text='Kapat',command=w.destroy).pack(side='right');refresh()
    def edit_params(self):
        i=self.index('facilities')
        if i is None:return
        u=self.p['facilities'][i];k=u['kind'];old=copy.deepcopy(u['params']);fields=[]
        if k in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma'):
            rates=old.get('rates',[None]*18);old.update({f'x{j}':v for j,v in enumerate(rates)})
            fields=[(f'x{j}',c+' ürün yakalama %','number') for j,c in enumerate(COMPONENTS)]+[('input_moisture','Ölçülen girdi nemi (%) — isteğe bağlı','number'),('released_water','Fiilen ayrılan proses suyu / girdi (%) — nemin tamamı değil','number')]
        elif k=='Düzenli depolama':
            fields=[('density','Sıkışmış yoğunluk (t/m³)','number'),('cover','Örtü hacmi / atık hacmi (%)','number'),('lot_volume','İzinli lot hacmi (m³)','number'),('initial_volume','Başlangıçta dolmuş hacim (m³)','number'),('history_text','Önceki fiilî gömme yılları (yıl:ton, satır satır)','multi')]
            old['history_text']='\n'.join(f'{h["year"]}:{h["tons"]}' for h in old.get('history',[]))
        elif k=='Depo gazı/enerji':
            fields=[('site','Bağlı depolama lotu','choice',{z['name']+' / '+z['id']:z['id'] for z in self.p['facilities'] if z['kind']=='Düzenli depolama'}),('L0','Metan potansiyeli Nm³ CH₄/t yaş atık','number'),('k','Bozunma k (1/yıl)','number'),('methane','Metan hacim payı (%)','number'),('collection','Toplama verimi (%)','number'),('motor_share','Motor gaz tahsisi (%)','number'),('aid','CH₄ AID (MJ/Nm³)','number'),('electric','Elektrik verimi (%)','number'),('motor_hours','Motor çalışma saati/yıl','number'),('own_kwh','Santral öz tüketimi kWh/yıl','number')]
        elif k=='Sızıntı suyu/arıtma':
            fields=[('site','Bağlı depolama lotu','choice',{z['name']+' / '+z['id']:z['id'] for z in self.p['facilities'] if z['kind']=='Düzenli depolama'}),('active_area','Aktif hücre alanı m²','number'),('closed_area','Kapalı hücre alanı m²','number'),('pond_area','Açık havuz alanı m²','number'),('runoff_active','Aktif yüzey akış payı %','number'),('runoff_closed','Kapalı yüzey akış payı %','number'),('other_m3_day','Diğer bağlı kirli su m³/gün','number'),('waste_water_m3_year','Atıktan ayrılan su m³/yıl','number'),('treat_m3_day','Arıtma kapasitesi m³/gün','number'),('initial_storage','Havuz başlangıç stoğu m³','number'),('pond_capacity','Kullanılabilir havuz hacmi m³','number')]
            for j in range(12):
                fields.extend([(f'r{j}',f'{j+1}. ay yağış mm','number'),(f'e{j}',f'{j+1}. ay ET mm','number')])
                old[f'r{j}']=(old.get('rain_mm') or [None]*12)[j];old[f'e{j}']=(old.get('evap_mm') or [None]*12)[j]
        elif k in ('Kompost','Biyometanizasyon','Biyokurutma','ATY'):
            fields=[('model','Hesap modeli','choice',['Yaş kütle','Fiziksel denge']),('pre','Ön işlem reddi % (girişten)','number'),('product','Ürün % (ön işlem sonrasından)','number'),('secondary','İkinci ürün % (ön işlem sonrasından)','number'),('loss','Net proses kaybı % (ön işlem sonrasından)','number'),('moisture','Fiziksel model: girdi nemi %','number'),('vs','UKM/KM %','number'),('degradation','UKM bozunma %','number'),('product_moisture','Ürün nemi %','number'),('leach','Serbest su t/t ön işlem sonrası','number')]
            if k=='Biyometanizasyon':fields +=[('bmp','BMP Nm³ CH₄/kg UKM','number'),('realization','BMP gerçekleşme %','number'),('methane','Biyogaz CH₄ %','number'),('gas_density','Biyogaz kg/Nm³','number'),('solid_share','Katı fermente ürün payı %','number'),('aid','CH₄ AID MJ/Nm³','number'),('electric','Elektrik verimi %','number'),('own_kwh','Öz tüketim kWh','number')]
            old.setdefault('model','Yaş kütle')
            if k=='ATY':
                for qkey,qlab in [('calorific','Kalorifik değer kcal/kg'),('size','Tane boyutu mm'),('humidity','Nem %'),('chlorine','Klor %'),('hg','Cıva µg/MJ'),('metals','Ağır metal toplam mg/MJ'),('pcb','PCB ppm'),('solvent','Solvent %'),('source','Parti / analiz dayanağı')]:
                    fields.append(('qa_'+qkey,'ATY analiz: '+qlab,'multi' if qkey=='source' else 'number'));old['qa_'+qkey]=old.get('quality',{}).get(qkey)
        else:return messagebox.showinfo('Parametre',f'{k}: kapasite ve kabul kaydını tesis tanımında girin.')
        fields.append(('param_source','Katsayı kaynağı / deney / kabul gerekçesi','multi'));old['param_source']=u.get('source','')
        d=form(self.root,u['name']+' — proses parametreleri',fields,old)
        if d:
            try:
                u['source']=d.pop('param_source')
                if k in ('Mekanik ayırma','Ayrı toplama/ambalaj ayırma'):d['rates']=[d.pop(f'x{j}') for j in range(18)]
                if k=='Düzenli depolama':d['history']=[{'year':yr(line.split(':',1)[0]),'tons':num(line.split(':',1)[1],'Gömme',0)} for line in d.pop('history_text').splitlines() if line.strip()]
                if k=='Sızıntı suyu/arıtma':d['rain_mm']=[d.pop(f'r{j}') for j in range(12)];d['evap_mm']=[d.pop(f'e{j}') for j in range(12)]
                if k=='ATY':d['quality']={q[3:]:d.pop(q) for q in list(d) if q.startswith('qa_')}
                u['params']=d;self.change()
            except (ModelError,IndexError) as e:messagebox.showerror('Proses',str(e))
    def build_routes(self):
        f=self.tabs['Yönlendirme'];self.note(f,'Atomik akımın varış noktası ve yüzde/önceliği sizin seçiminizdir. Pay: başlangıçtaki akımın yüzdesi; kalan: önceki rotalardan kalan kütlenin yüzdesi. 100% kalan, ikinci tercih için uygundur.')
        self.btns(f,[('Bağlantı ekle',lambda:self.edit_route()),('Düzenle',lambda:self.edit_route(self.index('routes')) if self.trees['routes'].selection() else None),('Çıkar',lambda:self.remove('routes'))])
        t=self.tree(f,'routes',['Kaynak','Çıkış akımı','Hedef','Bileşen','Pay %','Yöntem','Öncelik'],[220,150,240,240,90,90,90]);t.bind('<Double-1>',lambda e:self.edit_route(self.index('routes')))
    def edit_route(self,i=None):
        sources={'Kaynakta ayrı toplama':'AYRI','Karışık belediye atığı':'KARIŞIK',**{u['name']+' / '+u['id']:u['id'] for u in self.p['facilities'] if u['kind'] not in SUPPORT|TERMINALS}}
        targets={u['name']+' / '+u['id']:u['id'] for u in self.p['facilities'] if u['kind'] not in SUPPORT}
        old=self.p['routes'][i] if i is not None else new_route()
        d=form(self.root,'Akım yönlendirme',[('source','Kaynak','choice',sources),('stream','Kaynak çıkışı','choice',['Atık','Ürün','Bakiye','Ön işlem reddi','İkinci ürün','Proses suyu']),('target','Alıcı tesis','choice',targets),('component','Bileşen','choice',{'Bütün bileşenler':-1,**{c:j for j,c in enumerate(COMPONENTS)}}),('share','Pay %','number'),('mode','Pay yöntemi','choice',{'Başlangıç akımının payı':'pay','Kalan akımın payı':'kalan'}),('priority','Öncelik (küçük önce)','number')],old)
        if d:
            try:
                if not d['source'] or not d['target'] or d['component']=='' or not d['stream'] or not d['mode']:raise ModelError('Tüm bağlantı alanlarını seçin.')
                if d['source'] in ('AYRI','KARIŞIK') and d['stream']!='Atık':raise ModelError('Kaynak akımı Atık olmalı.')
                d['id']=old['id'];pct(d['share']);num(d['priority'],'Öncelik',0)
                test=list(self.p['routes'])
                if i is None:test.append(d)
                else:test[i]=d
                topology(self.p['facilities'],test);self.p['routes']=test;self.change()
            except ModelError as e:messagebox.showerror('Yönlendirme',str(e))
    def build_grid(self):
        f=self.tabs['Hesap Akışı']
        self.workbook=WorkbookUI(f,self);self.workbook.pack(fill='both',expand=True)
    def render_grid(self):
        self.workbook.refresh()
        if self.result:self.status.set(f'{len(self.result.rows)} yıl • {len(self.workbook.all_sheets[0].columns)} ana akış sütunu • {len(self.result.issues)} uyarı')
    def details_table(self,kind):
        if not self.result:return messagebox.showinfo('Hesap','Önce hesaplayın.')
        data=getattr(self.result,kind);w=tk.Toplevel(self.root);w.title({'flows':'Akım ayrıntısı','issues':'Uyarılar','monthly':'Aylık su','cohorts':'Gaz kohortları'}[kind]);w.geometry('1200x650')
        if not data:return ttk.Label(w,text='Bu hesapta kayıt yok.',padding=20).pack()
        keys=list(data[0]);tr=ttk.Treeview(w,columns=keys,show='headings')
        for k in keys:tr.heading(k,text=k);tr.column(k,width=400 if k=='message' else 170,stretch=False)
        sy=ttk.Scrollbar(w,orient='vertical',command=tr.yview);sx=ttk.Scrollbar(w,orient='horizontal',command=tr.xview);tr.configure(xscrollcommand=sx.set,yscrollcommand=sy.set);tr.grid(row=0,column=0,sticky='nsew');sy.grid(row=0,column=1,sticky='ns');sx.grid(row=1,column=0,sticky='ew');w.rowconfigure(0,weight=1);w.columnconfigure(0,weight=1)
        for r in data:
            tr.insert('','end',values=[self.unit_name(r[k]) if k in ('source','target','unit','site') else self.area_name(r[k]) if k=='area' else fmt(r[k]) for k in keys])
    def build_diagram(self):
        f=self.tabs['Akım Şeması'];self.note(f,'Şema yalnız hesap motorunun gerçek yönlendirme kayıtlarından çizilir. Ünite seçerek alt akışları, yıl seçerek yıllık toplamı inceleyin.')
        bar=self.btns(f,[('Şemayı yenile',self.render_diagram),('SVG',lambda:self.export('svg')),('PNG',lambda:self.export('png'))])
        self.flow_year=tk.StringVar(value='2026');self.flow_year_box=ttk.Combobox(bar,textvariable=self.flow_year,state='readonly',width=10);self.flow_year_box.pack(side='left',padx=5);self.flow_year_box.bind('<<ComboboxSelected>>',lambda e:self.render_diagram())
        self.flow_unit=tk.StringVar(value='Tümü');self.flow_unit_box=ttk.Combobox(bar,textvariable=self.flow_unit,state='readonly',width=35);self.flow_unit_box.pack(side='left');self.flow_unit_box.bind('<<ComboboxSelected>>',lambda e:self.render_diagram())
        box=ttk.Frame(f);box.pack(fill='both',expand=True);self.canvas=tk.Canvas(box,bg='#F6FAF6',highlightthickness=0);sx=ttk.Scrollbar(box,orient='horizontal',command=self.canvas.xview);sy=ttk.Scrollbar(box,orient='vertical',command=self.canvas.yview);self.canvas.configure(xscrollcommand=sx.set,yscrollcommand=sy.set);self.canvas.grid(row=0,column=0,sticky='nsew');sx.grid(row=1,column=0,sticky='ew');sy.grid(row=0,column=1,sticky='ns');box.rowconfigure(0,weight=1);box.columnconfigure(0,weight=1)
    def selected_flow_unit(self):
        return None if self.flow_unit.get()=='Tümü' else self.flow_unit.get().rsplit(' / ',1)[-1]
    def render_diagram(self):
        if not self.result:return
        from textwrap import wrap
        ys=[str(r.year) for r in self.result.rows];self.flow_year_box.configure(values=ys)
        if self.flow_year.get() not in ys:self.flow_year.set(ys[0])
        opts=['Tümü']+[u['name']+' / '+u['id'] for u in self.p['facilities'] if u['kind'] not in SUPPORT];self.flow_unit_box.configure(values=opts)
        if self.flow_unit.get() not in opts:self.flow_unit.set('Tümü')
        w,h,pos,names,edges=diagram(self.p,self.result,int(self.flow_year.get()),self.selected_flow_unit())
        c=self.canvas;c.delete('all');c.configure(scrollregion=(0,0,w,h));c.create_text(25,20,text=f'NETEN WASTEPLAN PRO — {self.flow_year.get()} — t/yıl',anchor='w',fill=GREEN,font=('Segoe UI',14,'bold'))
        for edge in edges:
            c.create_line(*[v for pt in edge['path'] for v in pt],fill='#527766',width=2,arrow='last')
        for n,(x,y,ww,hh) in pos.items():
            c.create_rectangle(x,y,x+ww,y+hh,fill='#fff2d5' if n=='BEKLEYEN' else '#e5e9ed' if n=='PROSES_KAYBI' else '#e1efdb',outline='#608b54',width=2)
            c.create_text(x+ww/2,y+hh/2,text='\n'.join(wrap(names.get(n,n),28)),fill=GREEN,font=('Segoe UI',10,'bold'),width=ww-12)
        for edge in edges:
            item=c.create_text(edge['lx'],edge['ly'],text=edge['label'],fill=GREEN,font=('Segoe UI',8),width=160)
            bb=c.bbox(item)
            if bb:
                bg=c.create_rectangle(bb[0]-2,bb[1]-2,bb[2]+2,bb[3]+2,fill='#F6FAF6',outline='');c.tag_lower(bg,item)

    def build_legal(self):
        f=self.tabs['Mevzuat / Çıktı'];self.note(f,'Kütüphane yalnız resmî gov.tr dış kaynaklarını izler. Kaynak değişikliği otomatik formül değiştirmez; ayrı inceleme ve NETEN onayı gerekir. İlk sürümde açık mevzuat doğrulamaları kesin uygunluk sonucu üretmez.')
        self.btns(f,[('Mevzuat kütüphanesi',lambda:self.show_doc('Resmi_Mevzuat')),('Formül kütüphanesi',lambda:self.show_doc('Matematiksel')),('Teknik şartname',lambda:self.show_doc('Yazilim_Teknik')),('Resmî kaynağı aç',self.open_source),('Seçili kaynağı kontrol et',self.check_source),('İnceleme kayıtları',self.review_log)])
        self.srcs=legal_urls();self.tree(f,'sources',['Resmî URL','Son kontrol','Durum','Onay'],[730,150,230,95],height=12)
        ttk.Label(f,text='Çıktılar ve fizibilite',style='Title.TLabel').pack(anchor='w',pady=(8,4))
        bar=self.btns(f,[('Formüllü alanlar + Excel',lambda:self.export('xlsx')),('Word raporu',lambda:self.export('docx')),('PDF raporu',lambda:self.export('pdf')),('Finans kayıtları',self.finances),('Nakliye / yıkama',self.transport_inputs),('Mevzuat kıyas girdileri',self.compliance_inputs),('Senaryo karşılaştır',self.compare_scenario),('Rapor saha bilgileri',self.report_inputs),('Fizibilite paketi',self.report_package)])
        self.note(f,'Excel dışa aktarımında bağlantılı projeksiyon ve kompozisyon formülleri bulunur; proses/rota anlık sonuçları formül izleriyle ayrıdır. Tüm senaryo girdilerini değiştirmek için programda yeniden hesaplayın.')
    def show_doc(self,pattern):
        path=next((HERE/'belgeler').glob('*'+pattern+'*'))
        w=tk.Toplevel(self.root);w.title(path.name);w.geometry('1000x720');t=tk.Text(w,wrap='word',font=('Segoe UI',11));sy=ttk.Scrollbar(w,orient='vertical',command=t.yview);t.configure(yscrollcommand=sy.set);sy.pack(side='right',fill='y');t.pack(fill='both',expand=True);t.insert('end',path.read_text(encoding='utf-8'));t.configure(state='disabled')
    def open_source(self):
        i=self.index('sources')
        if i is not None:webbrowser.open(self.srcs[i])
    def check_source(self):
        i=self.index('sources')
        if i is None:return
        url=self.srcs[i];prev=next((x.get('sha256') for x in reversed(self.p.get('legal_reviews',[])) if x['url']==url),None)
        pid=self.p['id'];self.status.set('Resmî kaynak kontrol ediliyor…')
        def worker():
            try:r,data=check_official(url,prev)
            except Exception as e:
                msg=str(e);self.root.after(0,lambda:self.status.set('Kaynak erişilemedi: '+msg));return
            def done():
                if self.p['id']!=pid:return
                r['note']='Otomatik hash kıyası; hukuki inceleme gerekli.'
                self.p['legal_reviews'].append(r);self.dirty=True;self.refresh_data();self.status.set(r['status'])
                if messagebox.askyesno('Resmî belge','İnceleme için indirilen resmî belgeyi ayrı dosya olarak kaydetmek ister misiniz?'):
                    name=filedialog.asksaveasfilename(initialfile='resmi_kaynak_'+r['sha256'][:10],defaultextension='.pdf' if data.startswith(b'%PDF') else '.html')
                    if name:Path(name).write_bytes(data)
            self.root.after(0,done)
        threading.Thread(target=worker,daemon=True).start()
    def review_log(self):
        w=tk.Toplevel(self.root);w.title('Değişiklik inceleme kayıtları');w.geometry('1000x550');tr=ttk.Treeview(w,columns=('url','date','status','approval'),show='headings')
        for k,a in [('url',500),('date',180),('status',240),('approval',100)]:tr.heading(k,text=k);tr.column(k,width=a)
        tr.pack(fill='both',expand=True)
        def refresh():
            tr.delete(*tr.get_children())
            for i,x in enumerate(self.p['legal_reviews']):tr.insert('','end',iid=str(i),values=[x.get(k,'') for k in ('url','date','status','approval')])
        def review():
            if not tr.selection():return
            r=self.p['legal_reviews'][int(tr.selection()[0])]
            d=form(w,'Kaynak inceleme kaydı',[('approval','İnceleme durumu','choice',['Onaysız','İncelendi — formül değişikliği gerekli','İncelendi — değişiklik gerekmiyor']),('note','Madde / ek / değişiklik / inceleyen','multi')],r)
            if d:r.update(d);self.dirty=True;refresh();self.refresh_data()
        ttk.Button(w,text='İnceleme notu gir',command=review).pack(pady=5);refresh()
    def finances(self):
        d=form(self.root,'Yıllık finans girdisi',[('year','Yıl','number'),('revenue','Gelir TL','number'),('opex','OPEX TL','number'),('capex','CAPEX TL','number'),('source','Fiyat tarihi ve kaynak','multi'),('discount_rate','Proje iskonto oranı % (isteğe bağlı)','number')],{'year':self.p['start'],'discount_rate':self.p.get('discount_rate')})
        if d:
            try:d['year']=yr(d['year']);self.p['discount_rate']=d.pop('discount_rate');self.p['finances']=[x for x in self.p['finances'] if x['year']!=d['year']]+[d];self.change()
            except ModelError as e:messagebox.showerror('Finans',str(e))
    def season_inputs(self):
        self.p.setdefault('seasonal',[])
        w=tk.Toplevel(self.root);w.title('Dönem / ek hizmet nüfusu');w.geometry('1020x540');w.transient(self.root);w.grab_set()
        ttk.Label(w,text='Dönemler isteğe bağlıdır. Geriye kalan günlerde temel nüfus ve kişi başı atık kullanılır. Dönemler çakışmamalıdır.',wraplength=900,padding=8).pack(anchor='w')
        cols=('area','name','from','to','days','extra_people','q')
        tr=ttk.Treeview(w,columns=cols,show='headings')
        for k,l in zip(cols,['Alan','Dönem','İlk yıl','Son yıl','Gün/yıl','Ek nüfus','kg/kişi-gün']):tr.heading(k,text=l);tr.column(k,width=125)
        tr.pack(fill='both',expand=True)
        def refresh():
            tr.delete(*tr.get_children())
            for i,x in enumerate(self.p['seasonal']):tr.insert('','end',iid=str(i),values=[self.area_name(x[k]) if k=='area' else fmt(x.get(k)) for k in cols])
        def edit(i=None):
            f=[('area','Hizmet alanı','choice',self.area_labels()),('name','Özel dönem adı','text'),('from','İlk yıl','number'),('to','Son yıl','number'),('days','Takvim günü/yıl','number'),('extra_people','Ek kişi sayısı','number'),('q','Dönem özgül atık (boşsa temel kg/kişi-gün)','number'),('source','Kaynak / dönemlerin çakışmadığına ilişkin dayanak','multi')]
            d=form(w,'Özel dönem',f,self.p['seasonal'][i] if i is not None else {'from':self.p['start'],'to':self.p['end'],'name':'Yazlık nüfus'})
            if d:
                try:
                    d['from']=yr(d['from']);d['to']=yr(d['to'])
                    if not d['area'] or not d['name'] or d['to']<d['from']:raise ModelError('Alan, ad ve tarih aralığı gerekli.')
                    num(d['days'],'Dönem günü',1,366);num(d['extra_people'],'Ek nüfus',0)
                    if i is None:self.p['seasonal'].append(d)
                    else:self.p['seasonal'][i]=d
                    self.change();refresh()
                except ModelError as e:messagebox.showerror('Dönem',str(e),parent=w)
        def drop():
            if tr.selection():self.p['seasonal'].pop(int(tr.selection()[0]));self.change();refresh()
        bar=ttk.Frame(w,padding=8);bar.pack(fill='x');ttk.Button(bar,text='Ekle',command=edit).pack(side='left');ttk.Button(bar,text='Düzenle',command=lambda:edit(int(tr.selection()[0])) if tr.selection() else None).pack(side='left');ttk.Button(bar,text='Çıkar',command=drop).pack(side='left');ttk.Button(bar,text='Kapat',command=w.destroy).pack(side='right');refresh()
    def report_inputs(self):
        f=[('owner','Proje sahibi'),('site','Saha konumu / erişim'),('coordinates','Sınır koordinatları / sistem'),('settlements','Yerleşimlere mesafe'),('property','Mülkiyet/parsel'),('site_area','Ünite alanları'),('life','Tesis ömrü / etaplar'),('additional_units','Kantar, yıkama, bina, trafo, stok vb.'),('water_design','Sızıntı suyu / havuz / arıtma tasarımı'),('surface_water','Yüzeysel su / drenaj'),('domestic_water','Evsel atıksu / su ihtiyacı'),('discharge','Deşarj / alıcı ortam / izin'),('groundwater','Yeraltı suyu ve tedbirler'),('cost_notes','Maliyet kapsamı / fiyat tarihi')]
        d=form(self.root,'Fizibilite raporu proje bilgileri',[(k,label,'multi') for k,label in f],self.p.get('report_info',{}))
        if d:self.p['report_info']=d;self.dirty=True
    def report_package(self):
        if not self.result:return messagebox.showinfo('Rapor','Önce güncel hesaplama yapın.')
        year=simpledialog.askinteger('Fizibilite hedef yılı','Başlangıç ve hedef yıl karşılaştırması için hedef yılı seçin',initialvalue=self.p['end'],minvalue=self.p['start'],maxvalue=self.p['end'])
        if year is None:return
        out=filedialog.asksaveasfilename(defaultextension='.zip',initialfile='NETEN_Fizibilite_Paketi.zip',filetypes=[('ZIP','*.zip')])
        if not out:return
        try:
            from tempfile import TemporaryDirectory
            import zipfile
            with TemporaryDirectory() as d:
                folder=Path(d)
                t,f=write_word(folder/'Fizibilite_Raporu_Taslak.docx',self.p,self.result,year)
                write_pdf(folder/'Fizibilite_Raporu_Taslak.pdf',self.p,self.result,year)
                export_workbook(folder/'Hesap_Tablolari.xlsx',self.p,self.result)
                svg_export(folder/'Genel_Akim.svg',self.p,self.result,year);png_export(folder/'Genel_Akim.png',self.p,self.result,year)
                for i,u in enumerate(self.p['facilities'],1):
                    if u.get('included') and u['kind'] not in SUPPORT:
                        svg_export(folder/f'Unite_{i:02d}.svg',self.p,self.result,year,u['id']);png_export(folder/f'Unite_{i:02d}.png',self.p,self.result,year,u['id'])
                (folder/'OKU.txt').write_text(f'İnceleme taslağı — hedef yıl {year}. {t} tablo, {f} şekil. Açık akımlar ve eksik izin/saha kayıtları onay öncesi çözülmelidir.',encoding='utf-8')
                with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
                    for file in folder.iterdir():z.write(file,file.name)
            messagebox.showinfo('Fizibilite paketi',f'{t} tablo ve {f} şekilli taslak Word/PDF, Excel ve şekiller kaydedildi.')
        except Exception as e:messagebox.showerror('Fizibilite paketi',str(e))
    def transport_inputs(self):
        fields=[('payload','Araç yükü t/sefer','number'),('trips','Sefer/araç-gün','number'),('availability','Filo kullanılabilirliği %','number'),('days','Taşıma günü/yıl','number'),('peak','Pik günlük yük çarpanı','number'),('wash_per_trip','Sefer başı yıkama sayısı','number'),('wash_m3','Yıkama başı su m³','number'),('source','Proje dayanağı','multi')]
        d=form(self.root,'Taşıma ve yıkama',fields,self.p.get('transport',{}))
        if d:self.p['transport']=d;self.change()
    def compliance_inputs(self):
        fields=[('year','Değerlendirme yılı','number'),('scope','2035 belediye atığı kapsamı ve tasarım verisi doğrulandı','check'),('recoverable','Belgeli net geri kazanılabilir tasarım t/yıl','number'),('compare','Belge için referans dönem/kapsam karşılaştırılabilir','check'),('reference','Referans bertaraf t/yıl','number'),('evaluation','Değerlendirme bertaraf t/yıl','number'),('source','Belge, referans dönem ve değerlendirme dayanağı','multi')]
        d=form(self.root,'Bağımsız mevzuat kıyas girdileri',fields,{'year':2035})
        if d:
            try:
                d['year']=yr(d['year']);self.p['compliance']=[r for r in self.p.get('compliance',[]) if r['year']!=d['year']]+[d];self.change()
            except ModelError as e:messagebox.showerror('Mevzuat',str(e))
    def compare_scenario(self):
        if not self.result:return messagebox.showinfo('Senaryo','Önce mevcut projeyi hesaplayın.')
        path=filedialog.askopenfilename(filetypes=[('NETEN proje','*.neten *.json')])
        if not path:return
        try:
            p2=json.loads(Path(path).read_text(encoding='utf-8'));r2=compute(p2)
            w=tk.Toplevel(self.root);w.title('Senaryo karşılaştırma — '+p2['name']);w.geometry('1250x650')
            tr=ttk.Treeview(w,columns=('year','metric','a','b','delta'),show='headings')
            for k,label,width in [('year','Yıl',85),('metric','Gösterge',450),('a',self.p['name'],230),('b',p2['name'],230),('delta','Fark B−A',155)]:tr.heading(k,text=label);tr.column(k,width=width,stretch=False)
            sy=ttk.Scrollbar(w,orient='vertical',command=tr.yview);tr.configure(yscrollcommand=sy.set);sy.pack(side='right',fill='y');tr.pack(fill='both',expand=True)
            other={i.year:i for i in r2.rows}
            keys=['Nüfus|TOPLAM','Atık t/yıl|TOPLAM','Genel denge t/yıl|Düzenli depolama','Genel denge t/yıl|Belgeli geri kazanıma yönelen','Genel denge t/yıl|Bekleyen/rotasız','Genel denge t/yıl|Net proses kaybı','Fizibilite TL|Nakit akışı']
            for a in self.result.rows:
                if a.year not in other:continue
                b=other[a.year]
                for k in keys:
                    va=a.cells.get(k);vb=b.cells.get(k);x=va.value if va else None;y=vb.value if vb else None
                    tr.insert('','end',values=(a.year,k,fmt(x),fmt(y),fmt(y-x if isinstance(x,(int,float)) and isinstance(y,(int,float)) else None)))
        except Exception as e:messagebox.showerror('Karşılaştırma',str(e))
    def export(self,kind):
        if not self.result:return messagebox.showinfo('Çıktı','Önce güncel hesaplama yapın.')
        ext='.'+kind;name=filedialog.asksaveasfilename(defaultextension=ext,initialfile=f'NETEN_{kind}_{self.p["start"]}{ext}',filetypes=[(kind.upper(),'*'+ext)])
        if not name:return
        try:
            if kind=='xlsx':a,b=export_workbook(name,self.p,self.result);msg=f'{a} Excel formülü, {b} girdi/anlık hesap hücresi.'
            elif kind in ('docx','pdf'):
                year=simpledialog.askinteger('Rapor yılı','Raporlanacak yıl',initialvalue=self.p['start'],minvalue=self.p['start'],maxvalue=self.p['end'])
                if year is None:return
                t,f=(write_word if kind=='docx' else write_pdf)(name,self.p,self.result,year);msg=f'Fizibilite taslağı: {t} tablo, {f} şekil.'
            else:(svg_export if kind=='svg' else png_export)(name,self.p,self.result,int(self.flow_year.get()),self.selected_flow_unit());msg='Şema kaydedildi.'
            self.status.set(msg+' '+name);messagebox.showinfo('Çıktı',msg)
        except Exception as e:messagebox.showerror('Çıktı',str(e))
    def refresh_data(self):
        if not self.trees:return
        self.fill('areas',[(a['name'],a.get('code',''),a.get('coverage',100),a.get('method') or 'Proje yöntemi') for a in self.p['areas']])
        for k in ('population','waste'):self.fill(k,[(self.area_name(a['area']),a['year'],a['value'],a.get('kind',''),a.get('source',''),'Evet' if a.get('enabled',True) else 'Hayır') for a in self.p[k]])
        self.fill('profiles',[(a['name'],a.get('weight'),sum(a['values']) if all(isinstance(v,(int,float)) for v in a['values']) else None,a.get('source','')) for a in self.p['profiles']])
        try:fractions,_=profile_for(self.p)
        except ModelError:fractions=[None]*18
        self.fill('charview',[(c,None if fractions[i] is None else fractions[i]*100,self.p['capture'][i]) for i,c in enumerate(COMPONENTS)])
        self.fill('facilities',[(u['name'],u['kind'],'Evet' if u['included'] else 'Hayır',u['start'],u['end'],u.get('capacity'),u.get('unit'),u.get('source')) for u in self.p['facilities']])
        self.fill('routes',[(self.unit_name(r['source']),r['stream'],self.unit_name(r['target']),'Tümü' if r['component']==-1 else COMPONENTS[r['component']],r['share'],r['mode'],r['priority']) for r in self.p['routes']])
        reviews={x['url']:x for x in self.p.get('legal_reviews',[])}
        self.fill('sources',[(u,reviews.get(u,{}).get('date',''),reviews.get(u,{}).get('status','Kontrol bekliyor'),reviews.get(u,{}).get('approval','')) for u in self.srcs])
    def refresh(self):
        self.refreshing=True
        for k,v in self.project_vars.items():v.set('' if self.p.get(k) is None else str(self.p.get(k,'')))
        self.refreshing=False
        self.subtitle.set(self.p['name']+' • İnceleme sürümü '+VERSION+(' • Salt okunur' if self.file and not self.file.writable else ''))
        self.refresh_data()
    def calculate(self):
        if not self.apply_meta():return
        try:
            self.result=compute(self.p);self.render_grid();self.render_diagram();self.book.select(self.tabs['Hesap Akışı'])
        except (ModelError,KeyError,TypeError,ValueError) as e:
            self.result=None;messagebox.showerror('Hesap yapılamadı',str(e))
        except Exception as e:
            self.result=None;messagebox.showerror('Beklenmeyen hata',str(e));traceback.print_exc()
    def can_leave(self):
        if not self.dirty:return True
        a=messagebox.askyesnocancel('Kaydedilmemiş değişiklikler','Proje değişikliklerini kaydetmek ister misiniz?')
        if a is None:return False
        return self.save() if a else True
    def close_file(self):
        if self.file:self.file.release();self.file=None
    def new(self):
        if not self.can_leave():return
        self.close_file();self.p=new_project();self.dirty=False;self.result=None;self.refresh();self.workbook.refresh();self.canvas.delete('all');self.book.select(self.tabs['Hesap Akışı'])
    def open(self):
        if not self.can_leave():return
        path=filedialog.askopenfilename(filetypes=[('NETEN proje','*.json *.neten'),('Tüm dosyalar','*.*')])
        if not path:return
        pf=ProjectFile(path)
        try:
            p=pf.load()
            if p.get('schema')!=2:raise ModelError('Bu proje şeması desteklenmiyor.')
            same=self.file and self.file.path.resolve()==pf.path.resolve()
            if same:
                self.close_file()
            pf.acquire();self.close_file();self.file=pf;self.p=p;self.dirty=False;self.result=None;self.refresh();self.workbook.refresh();self.canvas.delete('all')
            try:self.result=compute(self.p);self.render_grid();self.render_diagram()
            except (ModelError,ValueError,TypeError,KeyError):self.result=None;self.workbook.refresh()
            self.book.select(self.tabs['Hesap Akışı'])
            if not pf.writable:messagebox.showwarning('Proje kilitli','Başka bir oturum tarafından kilitli. Salt okunur erişim; farklı kaydet kullanabilirsiniz.')
        except Exception as e:pf.release();messagebox.showerror('Aç',str(e))
    def save(self,as_new=False):
        if not self.apply_meta():return False
        try:
            if as_new or not self.file or not self.file.writable:
                path=filedialog.asksaveasfilename(defaultextension='.neten',filetypes=[('NETEN proje','*.neten')],initialfile=self.p['name']+'.neten')
                if not path:return False
                pf=ProjectFile(path)
                if self.file and self.file.writable and self.file.path.resolve()==pf.path.resolve():
                    self.file.save(self.p);self.dirty=False;self.refresh();return True
                if not pf.acquire():return messagebox.showwarning('Kilit','Dosya başka oturumda açık.') or False
                self.close_file();self.file=pf
            self.file.save(self.p);self.dirty=False;self.refresh();self.status.set('Kaydedildi • Revizyon '+str(self.p['revision']));return True
        except Exception as e:messagebox.showerror('Kayıt',str(e));return False
    def sample(self,kind='mus'):
        if not self.can_leave():return
        path=HERE/'ornekler'/('MUS_2026_2062.neten' if kind=='mus' else 'USAK_MEDAS.neten')
        try:
            self.close_file();self.p=json.loads(path.read_text(encoding='utf-8'));self.p['id']=uid();self.result=None;self.dirty=True;self.refresh();self.workbook.refresh();self.canvas.delete('all');self.book.select(self.tabs['Hesap Akışı'])
            try:self.result=compute(self.p);self.render_grid();self.render_diagram()
            except (ModelError,ValueError,TypeError,KeyError):self.result=None;self.workbook.refresh()
            self.status.set('Örnek proje açıldı. Sınama kabulleri gerçek tesis kararı değildir.')
        except Exception as e:messagebox.showerror('Örnek',str(e))
    def close(self):
        if self.can_leave():self.close_file();self.root.destroy()
def main():
    r=tk.Tk();App(r);r.mainloop()
if __name__=='__main__':main()
