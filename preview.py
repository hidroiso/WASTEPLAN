"""Accurate screen-layout preview drawn from the same workbook model and visual grid constants.
Not a Windows screenshot; intended for review of layouts without launching the application."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
from engine import compute
from workbook import *
from sheetgrid import bands,cell_fill,col_color,HEADER_H,ROW_H,ROWHEAD,LETTER_H,GROUP_H,SUB_H,TITLE_H,UNIT_H
HERE=Path(__file__).resolve().parent
fontpath=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
boldpath=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def font(n,b=False):return ImageFont.truetype(str(boldpath if b else fontpath),n)
def draw_preview(path,s,project,first=None,selected=None,W=1500,H=880):
    im=Image.new('RGB',(W,H),'#EEF4EC');d=ImageDraw.Draw(im)
    def txt(x,y,t,n=13,b=False,color='#20382C',anchor='la'):d.text((x,y),str(t),font=font(n,b),fill=color,anchor=anchor)
    def box(x,y,xx,yy,fill='#FFFFFF',outline='#CBD4C9'):d.rectangle((x,y,xx,yy),fill=fill,outline=outline,width=1)
    def wrap(t,width,n=12,b=False):
        f=font(n,b);words=str(t).split();lines=[];line=''
        for word in words:
            test=(line+' '+word).strip()
            if d.textlength(test,font=f)<=width or not line:line=test
            else:lines.append(line);line=word
        if line:lines.append(line)
        return lines
    def celltext(x,y,xx,yy,t,n=12,b=False,center=False,color='#20382C'):
        lines=wrap(t,max(8,xx-x-10),n,b)
        maxlines=max(1,int((yy-y-4)/(n+3)));lines=lines[:maxlines]
        if len(lines)==maxlines and len(wrap(t,max(8,xx-x-10),n,b))>maxlines:lines[-1]=lines[-1][:max(1,len(lines[-1])-1)]+'…'
        h=len(lines)*(n+3);start=(y+yy)/2-h/2
        for j,line in enumerate(lines):
            if d.textlength(line,font=font(n,b))>xx-x-10:
                while len(line)>1 and d.textlength(line+'…',font=font(n,b))>xx-x-10:line=line[:-1]
                line+='…'
            txt((x+xx)/2 if center else x+5,start+j*(n+3),line,n,b,color,'ma' if center else 'la')
    # Header and realistic toolbar/worksheet tabs.
    logo=Image.open(HERE/'assets'/'neten_logo.png').convert('RGBA');logo.thumbnail((110,51));im.paste(logo,(20,13),logo)
    txt(145,15,'NETEN WASTEPLAN PRO',23,True);txt(145,45,'Muş · örnek hesap akışı (sınama)   |   2026–2062',13,color='#65786A')
    for i,label in enumerate(['Yeni','Aç','Kaydet','Hesapla  F5']):
        x=W-440+i*101;box(x,18,x+94,49,'#234F3E' if i==3 else '#F8FBF7','#BFCDBC');txt(x+47,33,label,12,True,'white' if i==3 else '#234F3E','mm')
    d.line((12,69,W-12,69),fill='#BCCDBC')
    for i,(label,w) in enumerate([('Çalışma kitabı',150),('Proje',88),('Nüfus / Atık',125),('Karakterizasyon',145),('Tesis ve Üniteler',145),('Yönlendirme',126),('Akım Şeması',123),('Mevzuat / Çıktı',147)]):
        x=14+sum(v[1] for v in [('Çalışma kitabı',150),('Proje',88),('Nüfus / Atık',125),('Karakterizasyon',145),('Tesis ve Üniteler',145),('Yönlendirme',126),('Akım Şeması',123),('Mevzuat / Çıktı',147)][:i])
        box(x,75,x+w-4,109,'#234F3E' if i==0 else '#DDE8D9');txt(x+(w-4)/2,92,label,12,True,'white' if i==0 else '#20382C','mm')
    x=14
    for lab,w in [('Örnek Muş',98),('MEDAS Nüfus',122),('MEDAS Atık',111),('İlçe ekle',88),('Tesis ekle',90),('Yeni rota',89),('Profil ekle',91),('Geri al',74),('Excel',73)]:
        box(x,121,x+w,153,'#F8FBF7');txt(x+w/2,137,lab,12,False,anchor='mm');x+=w+5
    txt(W-210,136,'☐  Seçilmemiş tesisler',12,color='#506B56')
    box(14,165,350,194,'white');grp=s.columns[first if first is not None else 0].group;txt(24,179,grp+'  ▾',12,True,anchor='lm')
    txt(370,179,'☐  Tüm hesap ayrıntılarını aç',12,anchor='lm')
    x=730
    for lab,col,w in [('Girdi','#FFF2B8',95),('Hesap','#FFFFFF',105),('Toplam','#E2F0D9',104),('Açık akım','#FFE3C4',140)]:
        box(x,169,x+16,186,col);txt(x+23,177,lab,12,anchor='lm');x+=w
    cs=selected if selected is not None else (1 if len(s.columns)>1 else 0)
    sel=s.rows[0][cs] if s.rows else GCell()
    box(14,205,110,237,'white');txt(62,221,letters(cs+1)+'5',13,True,anchor='mm');txt(128,221,'ƒx',15,True,anchor='lm')
    box(157,205,W-15,237,'white');txt(168,221,raw_text_preview(sel) if sel.token else ('= '+sel.expression if sel.expression else human(sel.value)),13,anchor='lm')
    TOP=252;fixed=s.frozen;prefix=[0]
    for c in s.columns:prefix.append(prefix[-1]+c.width)
    left=14;fedge=left+ROWHEAD+prefix[min(fixed,len(s.columns))]
    xoff=prefix[first]-prefix[fixed] if first is not None and first>=fixed else 0
    def xx(j):return left+ROWHEAD+prefix[j]-(xoff if j>=fixed else 0)
    right=W-17
    vis=[i for i,c in enumerate(s.columns) if i<fixed or xx(i)+c.width>fedge and xx(i)<right]
    y0=TOP;body_end=H-104
    d.rectangle((left,TOP,right,body_end),fill='white',outline='#BFCDBC')
    def region(indices,lx,rx):
        for j in indices:
            c=s.columns[j];a=max(lx,xx(j));b=min(rx,xx(j)+c.width)
            if b<=a:continue
            box(a,y0,b,y0+LETTER_H,'#E3E9E1');txt((a+b)/2,y0+LETTER_H/2,letters(j+1),11,True,anchor='mm')
        for attr,offset,ht in [('group',LETTER_H,GROUP_H),('sub',LETTER_H+GROUP_H,SUB_H)]:
            for aa,bb,label in bands(s.columns,attr):
                ids=[i for i in indices if aa<=i<bb]
                if not ids:continue
                a=max(lx,xx(ids[0]));b=min(rx,xx(ids[-1])+s.columns[ids[-1]].width)
                if a>=b:continue
                box(a,y0+offset,b,y0+offset+ht,col_color(s.columns[aa]) if attr=='group' else '#EDF3EA');celltext(a,y0+offset,b,y0+offset+ht,label,11,attr=='group',True)
        yy=y0+LETTER_H+GROUP_H+SUB_H
        for j in indices:
            col=s.columns[j];a=max(lx,xx(j));b=min(rx,xx(j)+col.width)
            if b<=a:continue
            box(a,yy,b,yy+TITLE_H,'#EFF2EE');celltext(a,yy,b,yy+TITLE_H,col.title,12,True,True)
            box(a,yy+TITLE_H,b,y0+HEADER_H,'#F3F5F2');celltext(a,yy+TITLE_H,b,y0+HEADER_H,col.unit,10,False,True)
            for i,row in enumerate(s.rows[:max(0,(body_end-y0-HEADER_H)//ROW_H)]):
                c=s.cell(i,j);y=y0+HEADER_H+i*ROW_H;box(a,y,b,y+ROW_H,cell_fill(c))
                v=human(c.value,col.unit)
                if isinstance(c.value,(int,float)) and not isinstance(c.value,bool):
                    txt(b-5,y+ROW_H/2,v,12,c.total,anchor='rm')
                else:celltext(a,y,b,y+ROW_H,v,11,c.total)
                if i==0 and j==cs:d.rectangle((a+1,y+1,b-1,y+ROW_H-1),outline='#117747',width=2)
    region([j for j in vis if j>=fixed],fedge,right);region([j for j in vis if j<fixed],left+ROWHEAD,fedge)
    box(left,y0,left+ROWHEAD,y0+HEADER_H,'#E4E9E1');txt(left+ROWHEAD/2,y0+LETTER_H/2,'◢',10,anchor='mm')
    for i in range(min(len(s.rows),max(0,(body_end-y0-HEADER_H)//ROW_H))):
        y=y0+HEADER_H+i*ROW_H;box(left,y,left+ROWHEAD,y+ROW_H,'#DDE8D9' if i==0 else '#EFF2EE');txt(left+ROWHEAD/2,y+ROW_H/2,str(i+5),10,anchor='mm')
    d.line((fedge,y0,fedge,body_end),fill='#719679',width=2)
    box(left,body_end+4,right,body_end+13,'#E1E8E1');d.rectangle((fedge+min(420,xoff/100),body_end+5,fedge+min(420,xoff/100)+110,body_end+12),fill='#91AA91')
    tx=14
    for lab in ['Atık Projeksiyonu','Nüfus Verileri','Atık Verileri','Karakterizasyon','Tesis Seçimi','Proses Kabulleri','Yönlendirmeler','Ayrıntılar','Kontroller']:
        w=int(d.textlength(lab,font=font(12)))+30
        box(tx,body_end+22,tx+w,body_end+54,'#234F3E' if lab==s.name else '#E2ECDf');txt(tx+w/2,body_end+38,lab,12,lab==s.name,'white' if lab==s.name else '#20382C','mm');tx+=w+3
    txt(15,H-31,'Ekran düzeni önizlemesi — gerçek hesaplanan örnek veriler, Windows ekran görüntüsü değildir.',12,color='#53685A')
    txt(W-18,H-31,'Mühendislik inceleme sürümü 0.3.0',12,color='#53685A',anchor='ra')
    im.save(path)
def raw_text_preview(c):
    return str(c.value).replace('.',',') if isinstance(c.value,(int,float)) else human(c.value)
if __name__=='__main__':
    p=json.loads((HERE/'ornekler'/'MUS_2026_2062.neten').read_text());r=compute(p);m=build_main(p,r);dest=HERE/'ornek_ciktilar';dest.mkdir(exist_ok=True)
    draw_preview(dest/'01_ANA_AKIS_ONIZLEME.png',m,p,selected=1)
    draw_preview(dest/'02_MEKANIK_AYIRMA_ONIZLEME.png',m,p,first=m.idx('ma:in'),selected=m.idx('ma:in'))
    draw_preview(dest/'03_KOMPOST_ONIZLEME.png',m,p,first=m.idx('ko:param:pre'),selected=m.idx('ko:param:pre'))
    draw_preview(dest/'04_TESIS_SECIMI_ONIZLEME.png',facility_sheet(p),p,selected=0)
    print('Previews:',len(m.columns),'ana kolon')
