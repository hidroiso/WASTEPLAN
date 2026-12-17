"""Spreadsheet-style Tk canvas: fixed year/q, merged group bands, visible cells only,
multi-cell copy/paste, editable input cells, formula bar and workbook tabs.
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import bisect, copy, math
from workbook import sheets, build_main, human, letters, GROUP_PALETTE, apply_edits
from engine import compute, ModelError
BG='#FFFFFF'; GRID='#C9D0C7'; HEADER='#EFF2EE'; INPUT='#FFF2B8'; TOTAL='#E2F0D9'; WARNING='#FFE3C4'; SELECT='#117747'; TEXT='#20382C'; MUTED='#647567'
ROWHEAD=38; LETTER_H=24; GROUP_H=34; SUB_H=30; TITLE_H=65; UNIT_H=23
HEADER_H=LETTER_H+GROUP_H+SUB_H+TITLE_H+UNIT_H; ROW_H=27; DATA_ROW=5
def col_color(c):return GROUP_PALETTE.get(c.group,'#DDE6DC')
def cell_fill(c):
    if c.warning and (isinstance(c.value,(int,float)) and abs(c.value)>1e-6 or isinstance(c.value,str) and c.value):return WARNING
    if c.token:return INPUT
    if c.total:return TOTAL
    return BG
def raw_text(c):
    if c.value is None:return ''
    if c.choices:
        return next((k for k,v in c.choices.items() if v==c.value),str(c.value))
    if isinstance(c.value,bool):return 'Evet' if c.value else 'Hayır'
    if isinstance(c.value,(float,int)):return ('%.15g'%c.value).replace('.',',')
    return str(c.value)
def bands(columns,attr):
    if not columns:return []
    start=0;cur=getattr(columns[0],attr);out=[]
    for i,c in enumerate(columns[1:],1):
        key=getattr(c,attr)
        # subgroup never merges over a parent boundary
        if key!=cur or attr=='sub' and c.group!=columns[i-1].group:
            out.append((start,i,cur));start=i;cur=key
    out.append((start,len(columns),cur));return out

class Worksheet(ttk.Frame):
    def __init__(self,parent,on_select,on_commit):
        super().__init__(parent);self.on_select=on_select;self.on_commit=on_commit;self.sheet=None;self.c=0;self.r=0;self.anchor=(0,0);self.xoff=0;self.yoff=0;self.editor=None;self.prefix=[0]
        self.can=tk.Canvas(self,bg=BG,highlightthickness=0,takefocus=True);self.can.grid(row=0,column=0,sticky='nsew')
        self.hsb=ttk.Scrollbar(self,orient='horizontal',command=self.xscroll);self.vsb=ttk.Scrollbar(self,orient='vertical',command=self.yscroll)
        self.hsb.grid(row=1,column=0,sticky='ew');self.vsb.grid(row=0,column=1,sticky='ns');self.rowconfigure(0,weight=1);self.columnconfigure(0,weight=1)
        self.can.bind('<Configure>',lambda e:self.draw());self.can.bind('<Button-1>',self.click);self.can.bind('<B1-Motion>',self.drag);self.can.bind('<Double-Button-1>',lambda e:self.edit())
        self.can.bind('<MouseWheel>',self.wheel);self.can.bind('<Shift-MouseWheel>',self.hwheel);self.can.bind('<Button-4>',lambda e:self.yscroll('scroll',-3,'units'));self.can.bind('<Button-5>',lambda e:self.yscroll('scroll',3,'units'))
        for key,dr,dc in [('Left',0,-1),('Right',0,1),('Up',-1,0),('Down',1,0),('Tab',0,1),('Return',1,0)]:
            self.can.bind('<'+key+'>',lambda e,dr=dr,dc=dc:self.move(dr,dc,False))
            self.can.bind('<Shift-'+key+'>',lambda e,dr=dr,dc=dc:self.move(dr,dc,True))
        self.can.bind('<F2>',lambda e:self.edit());self.can.bind('<Control-c>',self.copy);self.can.bind('<Control-C>',self.copy);self.can.bind('<Control-v>',self.paste);self.can.bind('<Control-V>',self.paste)
        self.can.bind('<Delete>',lambda e:self.delete_cells())
        self.can.bind('<KeyPress>',self.key)
    def set_sheet(self,s,preserve=False):
        last=self.sheet.name if self.sheet else None
        self.cancel_editor();self.sheet=s;self.prefix=[0]
        for c in s.columns:self.prefix.append(self.prefix[-1]+c.width)
        if not preserve or last!=s.name:self.r=self.c=0;self.anchor=(0,0);self.xoff=self.yoff=0
        self.r=min(self.r,max(0,len(s.rows)-1));self.c=min(self.c,max(0,len(s.columns)-1));self.anchor=(self.r,self.c)
        self.clamp();self.draw();self.notify()
    @property
    def freeze(self):return min(self.sheet.frozen,len(self.sheet.columns)) if self.sheet else 0
    @property
    def fixed(self):return ROWHEAD+self.prefix[self.freeze]
    def dims(self):return max(10,self.can.winfo_width()),max(10,self.can.winfo_height())
    def clamp(self):
        if not self.sheet:return
        w,h=self.dims();area=max(0,w-self.fixed);scrollwidth=self.prefix[-1]-self.prefix[self.freeze]
        self.xoff=max(0,min(self.xoff,max(0,scrollwidth-area)))
        self.yoff=max(0,min(self.yoff,max(0,len(self.sheet.rows)-(max(1,(h-HEADER_H)//ROW_H)))))
    def xcoord(self,j):return ROWHEAD+self.prefix[j]-(self.xoff if j>=self.freeze else 0)
    def hit(self,x,y):
        if not self.sheet or x<ROWHEAD or y<HEADER_H:return None
        j=bisect.bisect_right(self.prefix,x-ROWHEAD+(self.xoff if x>=self.fixed else 0))-1;r=self.yoff+(y-HEADER_H)//ROW_H
        if 0<=r<len(self.sheet.rows) and 0<=j<len(self.sheet.columns):return int(r),j
        return None
    def visible(self):
        w,h=self.dims();f=self.freeze
        i=max(f,bisect.bisect_right(self.prefix,self.prefix[f]+self.xoff)-1);i=min(i,len(self.sheet.columns))
        j=min(len(self.sheet.columns),bisect.bisect_left(self.prefix,self.prefix[f]+self.xoff+max(0,w-self.fixed))+1)
        return list(range(f))+list(range(i,j)),min(len(self.sheet.rows),self.yoff+max(1,(h-HEADER_H)//ROW_H+2))
    def draw(self):
        self.can.delete('draw')
        if not self.sheet:return
        self.clamp();w,h=self.dims();can=self.can;s=self.sheet;vis,rmax=self.visible();r0=self.yoff;f=self.freeze
        can.create_rectangle(0,0,w,HEADER_H,fill=HEADER,outline='',tags='draw')
        def rect(x1,y1,x2,y2,fill,outline=GRID,width=1):
            if x2>x1 and y2>y1:can.create_rectangle(x1,y1,x2,y2,fill=fill,outline=outline,width=width,tags='draw')
        def txt(x,y,t,width=None,fill=TEXT,anchor='center',bold=False,size=9):
            if t is None or t=='':return
            opt={'text':str(t),'fill':fill,'anchor':anchor,'font':('Segoe UI',size,'bold' if bold else 'normal'),'tags':'draw'}
            if width:opt['width']=max(5,int(width))
            can.create_text(x,y,**opt)
        # Draw independently within fixed and scrolled regions; clipped by their viewport.
        def draw_region(indices,left,right):
            if not indices:return
            idxset=set(indices)
            def clip_span(a,b):
                inds=[j for j in indices if a<=j<b]
                if not inds:return
                x=max(left,self.xcoord(inds[0]));xx=min(right,self.xcoord(inds[-1])+s.columns[inds[-1]].width)
                if xx>x:return x,xx
            for j in indices:
                col=s.columns[j];x=self.xcoord(j);xx=x+col.width
                a,b=max(x,left),min(xx,right)
                if b<=a:continue
                rect(a,0,b,LETTER_H,'#E3E9E1');txt((a+b)/2,LETTER_H/2,letters(j+1),bold=True)
            for attr,off,hh in [('group',LETTER_H,GROUP_H),('sub',LETTER_H+GROUP_H,SUB_H)]:
                for a,b,lab in bands(s.columns,attr):
                    hit=clip_span(a,b)
                    if not hit:continue
                    x,xx=hit;co=col_color(s.columns[a]) if attr=='group' else '#EDF3EA'
                    rect(x,off,xx,off+hh,co);txt((x+xx)/2,off+hh/2,lab,xx-x-7,bold=attr=='group',size=9 if attr=='group' else 8)
            top=LETTER_H+GROUP_H+SUB_H
            for j in indices:
                col=s.columns[j];x=self.xcoord(j);xx=x+col.width;a,b=max(x,left),min(xx,right)
                if b<=a:continue
                rect(a,top,b,top+TITLE_H,HEADER);txt((a+b)/2,top+TITLE_H/2,col.title,b-a-7,bold=True,size=9)
                rect(a,top+TITLE_H,b,HEADER_H,'#F3F5F2');txt((a+b)/2,HEADER_H-UNIT_H/2,col.unit,b-a-6,fill=MUTED,size=8)
                for i in range(r0,rmax):
                    cell=s.cell(i,j);y=HEADER_H+(i-r0)*ROW_H
                    rect(a,y,b,y+ROW_H,cell_fill(cell))
                    v=human(cell.value,col.unit)
                    # A text cell is abbreviated locally; full content is in the formula bar.
                    if isinstance(cell.value,(int,float)) and not isinstance(cell.value,bool):
                        txt(b-6,y+ROW_H/2,v,anchor='e',bold=cell.total,size=9)
                    else:
                        if len(v)>max(3,int((b-a)/6)):v=v[:max(3,int((b-a)/6))-1]+'…'
                        txt(a+5,y+ROW_H/2,v,anchor='w',bold=cell.total,size=9)
                    rlo,rhi=sorted((self.r,self.anchor[0]));clo,chi=sorted((self.c,self.anchor[1]))
                    if rlo<=i<=rhi and clo<=j<=chi:
                        if i==self.r and j==self.c:rect(a+1,y+1,b-1,y+ROW_H-1,'',SELECT,2)
                        else:rect(a+1,y+1,b-1,y+ROW_H-1,'','#85B48F',1)
        draw_region([j for j in vis if j>=f],self.fixed,w)
        draw_region([j for j in vis if j<f],ROWHEAD,min(self.fixed,w))
        rect(0,0,ROWHEAD,HEADER_H,'#E4E9E1');txt(ROWHEAD/2,LETTER_H/2,'◢',fill=MUTED)
        for i in range(r0,rmax):
            y=HEADER_H+(i-r0)*ROW_H;rect(0,y,ROWHEAD,y+ROW_H,'#DCE9D7' if i==self.r else HEADER);txt(ROWHEAD/2,y+ROW_H/2,str(i+DATA_ROW),size=8)
        if f:can.create_line(self.fixed,0,self.fixed,h,fill='#7C9980',width=2,tags='draw')
        if not s.rows:txt(w/2,HEADER_H+45,'Bu sayfada henüz kayıt yok. İlgili girdi veya ilçe/tesis ekleyin.',w-50,fill=MUTED,size=11)
        sw=max(0,self.prefix[-1]-self.prefix[f]);aw=max(0,w-self.fixed);self.hsb.set(0,1) if sw<=aw else self.hsb.set(self.xoff/sw,min(1,(self.xoff+aw)/sw))
        n=len(s.rows);count=max(1,(h-HEADER_H)//ROW_H);self.vsb.set(0,1) if n<=count else self.vsb.set(self.yoff/n,min(1,(self.yoff+count)/n))
    def xscroll(self,action,*args):
        if not self.sheet:return
        self.cancel_editor();sw=self.prefix[-1]-self.prefix[self.freeze]
        if action=='moveto':self.xoff=int(float(args[0])*sw)
        else:self.xoff+=int(args[0])*(max(80,self.dims()[0]-self.fixed) if args[1]=='pages' else 100)
        self.draw()
    def yscroll(self,action,*args):
        if not self.sheet:return
        self.cancel_editor()
        if action=='moveto':self.yoff=int(float(args[0])*len(self.sheet.rows))
        else:self.yoff+=int(args[0])*(max(1,(self.dims()[1]-HEADER_H)//ROW_H-1) if args[1]=='pages' else 1)
        self.draw()
    def wheel(self,e):self.yscroll('scroll',-int(e.delta/120)*3,'units');return 'break'
    def hwheel(self,e):self.xscroll('scroll',-int(e.delta/120)*2,'units');return 'break'
    def goto_group(self,g):
        if not self.sheet:return
        i=next((i for i,c in enumerate(self.sheet.columns) if c.group==g),None)
        if i is None:return
        self.xoff=max(0,self.prefix[i]-self.prefix[self.freeze]);self.c=i;self.anchor=(self.r,self.c);self.draw();self.notify()
    def ensure(self):
        w,h=self.dims()
        if self.c>=self.freeze:
            left=self.prefix[self.c]-self.prefix[self.freeze];right=left+self.sheet.columns[self.c].width;aw=max(0,w-self.fixed)
            if left<self.xoff:self.xoff=left
            elif right>self.xoff+aw:self.xoff=right-aw
        rc=max(1,(h-HEADER_H)//ROW_H)
        if self.r<self.yoff:self.yoff=self.r
        elif self.r>=self.yoff+rc:self.yoff=self.r-rc+1
        self.clamp()
    def click(self,e):
        self.cancel_editor();pos=self.hit(e.x,e.y)
        if pos:
            self.r,self.c=pos
            if not e.state&1:self.anchor=pos
            self.can.focus_set();self.draw();self.notify()
    def drag(self,e):
        pos=self.hit(e.x,e.y)
        if pos:self.r,self.c=pos;self.draw();self.notify()
    def notify(self):
        if self.sheet and self.sheet.rows and self.sheet.columns:self.on_select(self.r,self.c,self.sheet.cell(self.r,self.c),self.sheet.columns[self.c])
        else:self.on_select(0,0,None,None)
    def move(self,dr,dc,extend=False):
        if not self.sheet or not self.sheet.rows:return 'break'
        self.cancel_editor();self.r=max(0,min(len(self.sheet.rows)-1,self.r+dr));self.c=max(0,min(len(self.sheet.columns)-1,self.c+dc))
        if not extend:self.anchor=(self.r,self.c)
        self.ensure();self.draw();self.notify();return 'break'
    def key(self,e):
        if e.keysym in ('Left','Right','Up','Down','Tab','Return','F2','Delete','Escape') or e.state&4:return
        if e.char and e.char.isprintable() and self.sheet and self.sheet.rows:
            c=self.sheet.cell(self.r,self.c)
            if c.token:self.edit(e.char);return 'break'
    def cancel_editor(self):
        if self.editor:
            try:self.editor[0].destroy();self.can.delete(self.editor[1])
            except Exception:pass
            self.editor=None
    def edit(self,replace=None):
        if not self.sheet or not self.sheet.rows:return 'break'
        c=self.sheet.cell(self.r,self.c)
        if not c.token:return 'break'
        self.cancel_editor();self.ensure();self.draw()
        x=self.xcoord(self.c);y=HEADER_H+(self.r-self.yoff)*ROW_H;ww=self.sheet.columns[self.c].width
        if c.choices:
            v=tk.StringVar(value=raw_text(c));entry=ttk.Combobox(self.can,values=list(c.choices),textvariable=v,state='readonly',width=15)
        else:
            v=tk.StringVar(value=raw_text(c) if replace is None else replace);entry=ttk.Entry(self.can,textvariable=v)
        win=self.can.create_window(x+1,y+1,anchor='nw',window=entry,width=max(80,ww-2),height=ROW_H-2)
        self.editor=(entry,win);entry.focus_set()
        if isinstance(entry,ttk.Entry) and not c.choices:
            if replace is None:entry.selection_range(0,'end')
            entry.icursor('end')
        def commit(e=None,dr=0,dc=0):
            raw=v.get();self.cancel_editor()
            if self.on_commit([(c,raw)]):
                if dr or dc:self.move(dr,dc)
            self.can.focus_set();return 'break'
        entry.bind('<Return>',lambda e:commit(e,1,0));entry.bind('<Tab>',lambda e:commit(e,0,1));entry.bind('<Escape>',lambda e:(self.cancel_editor(),self.can.focus_set(),'break')[-1])
        if c.choices:entry.bind('<<ComboboxSelected>>',commit)
        return 'break'
    def copy(self,e=None):
        if not self.sheet or not self.sheet.rows:return 'break'
        r0,r1=sorted((self.r,self.anchor[0]));c0,c1=sorted((self.c,self.anchor[1]))
        t='\n'.join('\t'.join(raw_text(self.sheet.cell(i,j)) for j in range(c0,c1+1)) for i in range(r0,r1+1))
        self.clipboard_clear();self.clipboard_append(t);return 'break'
    def paste(self,e=None):
        if not self.sheet or not self.sheet.rows:return 'break'
        try:text=self.clipboard_get()
        except tk.TclError:return 'break'
        start_r,start_c=min(self.r,self.anchor[0]),min(self.c,self.anchor[1]);items=[]
        for i,line in enumerate(text.replace('\r','').rstrip('\n').split('\n')):
            for j,v in enumerate(line.split('\t')):
                r=start_r+i;c=start_c+j
                if r>=len(self.sheet.rows) or c>=len(self.sheet.columns):messagebox.showwarning('Aralık','Yapıştırılan veri tablonun sınırını aşıyor.');return 'break'
                cell=self.sheet.cell(r,c)
                if not cell.token:messagebox.showwarning('Korumalı hücre','Hesaplanan hücreye veri yapıştırılamaz. Sarı girdi aralığını seçin.');return 'break'
                items.append((cell,v))
        if items:self.on_commit(items)
        self.can.focus_set();return 'break'
    def delete_cells(self):
        if not self.sheet or not self.sheet.rows:return 'break'
        r0,r1=sorted((self.r,self.anchor[0]));c0,c1=sorted((self.c,self.anchor[1]));items=[]
        for r in range(r0,r1+1):
            for c in range(c0,c1+1):
                cell=self.sheet.cell(r,c)
                if not cell.token or cell.choices:messagebox.showwarning('Hücre','Bu aralıkta silinemeyen hesap/seçim hücresi var.');return 'break'
                items.append((cell,''))
        self.on_commit(items);return 'break'

class WorkbookUI(ttk.Frame):
    def __init__(self,parent,app):
        super().__init__(parent);self.app=app;self.active='Atık Projeksiyonu';self.undo=[];self.redo=[];self.all_sheets=[];self.selected=None;self.current_project=None
        self.show_unselected=tk.BooleanVar(value=False);self.expanded=tk.BooleanVar(value=False)
        top=ttk.Frame(self,padding=(0,0,0,6));top.pack(fill='x')
        for text,fn in [('Örnek Muş',app.sample),('MEDAS Nüfus',lambda:app.import_data('population')),('MEDAS Atık',lambda:app.import_data('waste')),('İlçe ekle',lambda:app.edit_area()),('Tesis ekle',lambda:app.edit_unit()),('Yeni rota',lambda:app.edit_route()),('Profil ekle',self.add_profile),('Geri al',self.undo_once),('Excel',lambda:app.export('xlsx'))]:
            ttk.Button(top,text=text,command=fn).pack(side='left',padx=2)
        ttk.Checkbutton(top,text='Seçilmemiş tesisler',variable=self.show_unselected,command=self.refresh).pack(side='right',padx=4)
        ribbon=ttk.Frame(self,padding=(0,0,0,5));ribbon.pack(fill='x')
        self.group=tk.StringVar(value='Sütun grubuna git');self.groups=ttk.Combobox(ribbon,textvariable=self.group,state='readonly',width=34);self.groups.pack(side='left');self.groups.bind('<<ComboboxSelected>>',lambda e:self.grid.goto_group(self.group.get()))
        ttk.Checkbutton(ribbon,text='Tüm hesap ayrıntılarını ana sayfada aç',variable=self.expanded,command=self.refresh).pack(side='left',padx=14)
        ttk.Label(ribbon,text='  Sarı: Girdi  •  Beyaz: Hesap  •  Yeşil: Toplam  •  Turuncu: Açık akım').pack(side='left',padx=6)
        formula=ttk.Frame(self,padding=(0,0,0,5));formula.pack(fill='x')
        self.address=tk.StringVar(value='A5');ttk.Entry(formula,textvariable=self.address,width=9,state='readonly').pack(side='left',padx=(0,6))
        ttk.Label(formula,text='ƒx',font=('Segoe UI',12,'bold')).pack(side='left',padx=(1,7))
        self.fx=tk.StringVar();self.formula_entry=ttk.Entry(formula,textvariable=self.fx);self.formula_entry.pack(side='left',fill='x',expand=True)
        self.formula_entry.bind('<Return>',self.fx_commit);ttk.Button(formula,text='Uygula',command=self.fx_commit).pack(side='left',padx=5)
        self.grid=Worksheet(self,self.selection,self.commit);self.grid.pack(fill='both',expand=True)
        lower=ttk.Frame(self,padding=(0,3,0,0));lower.pack(fill='x')
        self.tabbox=tk.Canvas(lower,bg='#EEF4EC',height=35,highlightthickness=0);self.tabbox.pack(fill='x',expand=True)
        self.tabbar=ttk.Frame(self.tabbox);self.tabbox.create_window(0,0,window=self.tabbar,anchor='nw');self.tabbar.bind('<Configure>',lambda e:self.tabbox.configure(scrollregion=self.tabbox.bbox('all')))
        sb=ttk.Scrollbar(lower,orient='horizontal',command=self.tabbox.xview);self.tabbox.configure(xscrollcommand=sb.set);sb.pack(fill='x')
        self.detail=tk.StringVar(value='Bir hücre seçin.');ttk.Label(self,textvariable=self.detail,wraplength=1350,style='Sub.TLabel',padding=(0,4)).pack(fill='x',anchor='w')
        self.buttons={};self.grid.can.bind('<Control-z>',lambda e:(self.undo_once(),'break')[-1])
    def add_profile(self):
        name=simpledialog.askstring('Karakterizasyon','Yeni profil adı',initialvalue='Yıllık ortalama',parent=self.app.root)
        if name:
            self.undo.append(copy.deepcopy(self.app.p));self.app.p['profiles'].append({'name':name,'weight':1,'values':[None]*18,'source':'Ana çalışma kitabı — kullanıcı girdisi'})
            self.app.dirty=True;self.app.result=None;self.active='Karakterizasyon';self.app.refresh_data();self.refresh()
    def refresh(self,result=None,preserve=True):
        # app.result is authoritative; caller clears it on a changed/stale project.
        if self.current_project!=self.app.p.get('id'):self.undo.clear();self.redo.clear();self.current_project=self.app.p.get('id');self.active='Atık Projeksiyonu';preserve=False
        self.all_sheets=sheets(self.app.p,self.app.result,self.show_unselected.get(),self.expanded.get())
        if self.active not in [s.name for s in self.all_sheets]:self.active=self.all_sheets[0].name
        for w in self.tabbar.winfo_children():w.destroy()
        for s in self.all_sheets:
            b=ttk.Button(self.tabbar,text=s.name,style='Accent.TButton' if s.name==self.active else 'TButton',command=lambda name=s.name:self.select(name));b.pack(side='left',padx=(0,3))
        self.select(self.active,preserve)
    def select(self,name,preserve=False):
        if not self.all_sheets:return
        self.active=name;s=next(x for x in self.all_sheets if x.name==name)
        for b in self.tabbar.winfo_children():b.configure(style='Accent.TButton' if b.cget('text')==name else 'TButton')
        self.grid.set_sheet(s,preserve);groups=list(dict.fromkeys(c.group for c in s.columns));self.groups.configure(values=groups)
        if groups:self.group.set(next((x for x in groups if x==self.group.get()),groups[0]))
    def selection(self,r,c,cell,col):
        self.address.set(f'{letters(c+1)}{r+DATA_ROW}')
        self.selected=cell
        if cell is None:self.fx.set('');self.detail.set(self.grid.sheet.note if self.grid.sheet else 'Bu sayfada henüz veri yok.');self.formula_entry.configure(state='readonly');return
        self.formula_entry.configure(state='normal' if cell.token else 'readonly')
        if cell.token:self.fx.set(raw_text(cell))
        else:self.fx.set(('= '+cell.expression) if cell.expression else (human(cell.value,col.unit)))
        self.detail.set(f'{col.group} / {col.title} • {human(cell.value,col.unit)} {col.unit}   |   '+('Girdi — F2 veya çift tık' if cell.token else 'Hesap — korumalı')+'   |   '+(cell.rule or 'Proje kaydı')+((' — '+cell.source[:240]) if cell.source else ''))
    def fx_commit(self,e=None):
        if self.selected and self.selected.token:self.commit([(self.selected,self.fx.get())]);self.grid.can.focus_set()
        return 'break'
    def commit(self,items):
        if self.app.file and not self.app.file.writable:
            messagebox.showwarning('Salt okunur','Önce projeyi farklı adla kaydedin.');return False
        try:p=apply_edits(self.app.p,items)
        except (ModelError,ValueError,KeyError,TypeError) as e:messagebox.showwarning('Girdi kontrolü',str(e));return False
        self.undo.append(copy.deepcopy(self.app.p));self.undo=self.undo[-30:];self.redo.clear();self.app.p=p;self.app.dirty=True
        # A newly edited incomplete data sheet is kept; old result is never displayed as valid.
        try:self.app.result=compute(p);msg=f'{len(self.app.result.rows)} yıl • Girdiler ve bütün hesap zinciri güncellendi.'
        except (ModelError,TypeError,KeyError,ValueError) as e:self.app.result=None;msg='Girdi kaydedildi; hesap eksik / geçersiz: '+str(e)
        self.app.refresh();self.refresh(preserve=True)
        if self.app.result:self.app.render_diagram()
        else:self.app.canvas.delete('all')
        self.app.status.set(msg);return True
    def undo_once(self):
        if not self.undo:return
        self.redo.append(copy.deepcopy(self.app.p));self.app.p=self.undo.pop();self.app.dirty=True
        try:self.app.result=compute(self.app.p)
        except (ModelError,ValueError,KeyError,TypeError):self.app.result=None
        self.app.refresh();self.refresh(preserve=True)
        if self.app.result:self.app.render_diagram()
        else:self.app.canvas.delete('all')
        self.app.status.set('Son çalışma kitabı değişikliği geri alındı.')
