"""Hesaplanmış akımlardan ortak ekran/SVG/PNG yerleşimi."""
from collections import defaultdict
from pathlib import Path
from textwrap import wrap
import html
def diagram(p,result,year,selected=None):
    names={'AYRI':'Kaynakta ayrı toplama','KARIŞIK':'Karışık belediye atığı','BEKLEYEN':'Bekleyen / rota eksik','PROSES_KAYBI':'Tanımlı net proses çıkışı/kayıp'}
    names.update({u['id']:u['name'] for u in p['facilities']})
    pairs=defaultdict(lambda:defaultdict(float))
    for f in result.flows:
        if f['year']==year and (selected is None or selected in (f['source'],f['target'])):pairs[(f['source'],f['target'])][f['stream']]+=f['tons']
    row=next((r for r in result.rows if r.year==year),None)
    if row:
        for u in p['facilities']:
            key=f'{u["name"]} [{u["id"]}]|Net proses çıkışı/kayıp t'
            c=row.cells.get(key)
            if c and c.value>1e-6 and (selected is None or selected==u['id']):pairs[(u['id'],'PROSES_KAYBI')]['Net proses çıkışı/kayıp']+=c.value
    active={'AYRI','KARIŞIK'} if selected is None else {selected}
    for a,b in pairs:active.update([a,b])
    if selected is None:active.update(u['id'] for u in p['facilities'] if u.get('included',True) and u['kind'] not in ('Depo gazı/enerji','Sızıntı suyu/arıtma'))
    level={n:0 for n in active}
    for _ in range(len(active)):
        for a,b in pairs:
            if a!=b:level[b]=max(level[b],level[a]+1)
    buckets=defaultdict(list)
    for n,l in level.items():buckets[l].append(n)
    positions={}
    for l,ls in buckets.items():
        for i,n in enumerate(sorted(ls,key=lambda x:(x in ('BEKLEYEN','PROSES_KAYBI'),x))):
            positions[n]=(44+l*390,95+i*136,245,68)
    # Ports and edge labels are unique for a pair. Long edges bypass intermediate boxes below.
    right=defaultdict(list);left=defaultdict(list)
    for a,b in pairs:right[a].append(b);left[b].append(a)
    for a in right:right[a].sort(key=lambda x:(positions[x][1],x))
    for b in left:left[b].sort(key=lambda x:(positions[x][1],x))
    base=max([310]+[y+h+65 for x,y,w,h in positions.values()]);bottom=0;edges=[]
    for (a,b),streams in pairs.items():
        x1,y1,w1,h1=positions[a];x2,y2,w2,h2=positions[b]
        yy1=y1+12+(h1-24)*(right[a].index(b)+.5)/len(right[a]);yy2=y2+12+(h2-24)*(left[b].index(a)+.5)/len(left[b])
        start=x1+w1;end=x2
        if level[b]>level[a]+1:
            by=base+bottom*48;bottom+=1
            path=[(start,yy1),(start+36,yy1),(start+36,by),(end-45,by),(end-45,yy2),(end,yy2)]
            tx=(start+end)/2;ty=by-14
        else:
            channel=start+45+(right[a].index(b)%3)*22
            path=[(start,yy1),(channel,yy1),(channel,yy2),(end,yy2)]
            tx=(channel+end)/2;ty=yy2-12
        amount=sum(streams.values())
        label=f'{amount:,.2f}'.replace(',','_').replace('.',',').replace('_','.')+' t'
        if len(streams)>1:label+=' ('+str(len(streams))+' çıkış)'
        edges.append(dict(a=a,b=b,streams=streams,value=amount,label=label,path=path,lx=tx,ly=ty))
    width=max([740]+[x+w+55 for x,y,w,h in positions.values()])
    height=max([base+20]+[base+bottom*48+25])
    return width,height,positions,names,edges
def svg_export(path,p,result,year,selected=None):
    w,h,pos,names,edges=diagram(p,result,year,selected)
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">','<defs><marker id="a" markerWidth="10" markerHeight="7" refX="8" refY="3.5" orient="auto"><path d="M0 0 L10 3.5 L0 7 Z" fill="#527766"/></marker></defs>',f'<rect width="{w}" height="{h}" fill="#f6faf6"/>',f'<text x="28" y="34" font-size="18" font-family="Arial" font-weight="bold" fill="#234f3e">NETEN WASTEPLAN PRO — {year} — t/yıl</text>','<text x="28" y="58" font-size="12" font-family="Arial" fill="#607467">Aynı alıcıya giden akımlar toplanmıştır; çıkış ayrıntıları akım tablosunda.</text>']
    for e in edges:
        pts=' '.join(f'{x},{y}' for x,y in e['path']);tip='; '.join(f'{k}: {v:,.3f} t' for k,v in e['streams'].items())
        lines.append(f'<polyline points="{pts}" fill="none" stroke="#527766" stroke-width="2" marker-end="url(#a)"><title>{html.escape(tip)}</title></polyline>')
    for n,(x,y,ww,hh) in pos.items():
        fill='#fff2d5' if n=='BEKLEYEN' else '#e5e9ed' if n=='PROSES_KAYBI' else '#e1efdb'
        lines.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="8" fill="{fill}" stroke="#608b54" stroke-width="1.5"/>')
        for i,s in enumerate(wrap(names.get(n,n),30)[:3]):lines.append(f'<text x="{x+ww/2}" y="{y+23+i*17}" font-family="Arial" text-anchor="middle" font-size="13" fill="#234f3e">{html.escape(s)}</text>')
    for e in edges:
        lines.append(f'<text x="{e["lx"]}" y="{e["ly"]}" text-anchor="middle" font-size="11" fill="#25382f" font-family="Arial" stroke="#f6faf6" stroke-width="4" paint-order="stroke">{html.escape(e["label"])}</text>')
    lines.append('</svg>');Path(path).write_text('\n'.join(lines),encoding='utf-8')
def png_export(path,p,result,year,selected=None):
    try:from PIL import Image, ImageDraw, ImageFont
    except ImportError:raise RuntimeError('PNG için Pillow gerekli. KURULUM.cmd çalıştırın.')
    import os
    w,h,pos,names,edges=diagram(p,result,year,selected)
    if w*h>50_000_000:raise RuntimeError('Çok büyük şema; ünite veya yıl seçin.')
    im=Image.new('RGB',(int(w),int(h)),'#f6faf6');d=ImageDraw.Draw(im)
    file=next((x for x in [Path(__file__).parent/'assets'/'DejaVuSans.ttf',Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'arial.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')] if x.exists()),None)
    font=ImageFont.truetype(str(file),13) if file else ImageFont.load_default();small=ImageFont.truetype(str(file),11) if file else font
    d.text((25,20),f'NETEN WASTEPLAN PRO — {year} — t/yıl',fill='#234f3e',font=font);d.text((25,43),'Aynı alıcıya giden akımlar toplanmıştır; çıkış ayrıntıları akım tablosunda.',fill='#607467',font=small)
    for e in edges:
        pts=e['path'];d.line(pts,fill='#527766',width=2);xx,yy=pts[-1];d.polygon([(xx,yy),(xx-9,yy-4),(xx-9,yy+4)],fill='#527766')
    for n,(x,y,ww,hh) in pos.items():
        d.rounded_rectangle((x,y,x+ww,y+hh),radius=8,fill='#fff2d5' if n=='BEKLEYEN' else '#e5e9ed' if n=='PROSES_KAYBI' else '#e1efdb',outline='#608b54',width=2)
        d.multiline_text((x+ww/2,y+hh/2),'\n'.join(wrap(names.get(n,n),30)[:3]),anchor='mm',font=font,fill='#234f3e',align='center')
    for e in edges:
        xy=(e['lx'],e['ly']);bbox=d.textbbox(xy,e['label'],font=small,anchor='mm');d.rectangle((bbox[0]-3,bbox[1]-1,bbox[2]+3,bbox[3]+1),fill='#f6faf6');d.text(xy,e['label'],fill='#25382f',font=small,anchor='mm')
    im.save(path)
