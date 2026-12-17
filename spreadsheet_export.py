"""Excel export with the actual on-screen grouped worksheet; detail formula sheet preserved.
Integrated projection and input links are formula cells. Validated process/route snapshots
that are not spreadsheet expressions are explicitly identified as such in the audit sheet.
"""
from pathlib import Path
from dataio import excel_export as motor_export,ordered_keys,safe_cell
from workbook import sheets,build_main,letters,GROUP_PALETTE,common_q
from sheetgrid import bands,cell_fill
from engine import COMPONENTS,GROUPS

def export_workbook(path,p,result,expanded=False):
    import openpyxl as x
    from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
    from openpyxl.utils import get_column_letter as L
    from openpyxl.workbook.properties import CalcProperties
    n,m=motor_export(path,p,result);w=x.load_workbook(path);detail=w['Yıllık hesap akışı'];detail.title='Motor Formülleri'
    # Save previous canonical formula references on the same renamed worksheet, no other references exist in motor export.
    main=build_main(p,result,expanded=expanded)
    data=sheets(p,result)
    detailcols={k:i+2 for i,k in enumerate(ordered_keys(result.keys()))}
    s=w.create_sheet('Atık Projeksiyonu',0)
    thin=Side(style='thin',color='CAD3C8')
    def colorhex(a):return a.lstrip('#')
    def border():return Border(left=thin,right=thin,top=thin,bottom=thin)
    def add_sheet(ws,model,main_sheet=False):
        for attr,row in [('group',1),('sub',2)]:
            for a,b,label in bands(model.columns,attr):
                for c in range(a+1,b+1):
                    cell=ws.cell(row,c);cell.fill=PatternFill('solid',fgColor=colorhex(GROUP_PALETTE.get(model.columns[a].group,'#DDE6DC') if attr=='group' else '#EDF3EA'));cell.border=border()
                if b>a+1:ws.merge_cells(start_row=row,start_column=a+1,end_row=row,end_column=b)
                c=ws.cell(row,a+1,safe_cell(label));c.font=Font(name='Arial',size=10,bold=True,color='20382C');c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
        for j,c in enumerate(model.columns,1):
            for row,v in [(3,c.title),(4,c.unit)]:
                cell=ws.cell(row,j,safe_cell(v));cell.fill=PatternFill('solid',fgColor='EEF2ED');cell.border=border();cell.font=Font(name='Arial',size=9,bold=row==3,color='20382C');cell.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
            ws.column_dimensions[L(j)].width=max(10,min(36,c.width/7))
        ws.row_dimensions[1].height=31;ws.row_dimensions[2].height=27;ws.row_dimensions[3].height=60;ws.row_dimensions[4].height=18
        ws.freeze_panes=L(model.frozen+1)+'5';ws.sheet_view.showGridLines=True
        for i,row in enumerate(model.rows,5):
            for j,c in enumerate(row,1):
                v=c.value
                if main_sheet and i-5<len(result.rows):
                    if not c.token and c.engine_key in detailcols and v is not None:
                        v=f"='Motor Formülleri'!{L(detailcols[c.engine_key])}{i-3}"
                    elif c.token is None:
                        # Explicit derived cells evaluated in the application: do not invent forensic formulas.
                        v=safe_cell(v)
                    else:v=safe_cell(v)
                else:v=safe_cell(v)
                cell=ws.cell(i,j,v);cell.fill=PatternFill('solid',fgColor=colorhex(cell_fill(c)));cell.border=border();cell.font=Font(name='Arial',size=10,bold=c.total,color='20382C')
                if isinstance(c.value,(int,float)) and not isinstance(c.value,bool):
                    unit=model.columns[j-1].unit;cell.number_format='#,##0' if unit in ('kişi','adet','gün','saat') else '0' if unit=='yıl' else '#,##0.000'
                cell.alignment=Alignment(vertical='center',horizontal='right' if isinstance(c.value,(int,float)) else 'left')
            ws.row_dimensions[i].height=19
        ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.print_title_rows='1:4'
    add_sheet(s,main,True)
    # Editable projection cells are real inputs in the Excel view. Tie projected raw motor
    # cells directly to them rather than presenting a static duplicate.
    mi={c.id:i+1 for i,c in enumerate(main.columns)}
    applied=0
    for oi,row in enumerate(result.rows,2):
        ri=oi+3;mr=main.rows[oi-2]
        if common_q(p) and 'q' in mi and mr[mi['q']-1].token:
            for a in p['areas']:
                k=f'Özgül atık|{a["name"]} [{a["id"]}]'
                if k in detailcols:detail.cell(oi,detailcols[k],f"='Atık Projeksiyonu'!{L(mi['q'])}{ri}");applied+=1
        for a in p['areas']:
            id_='n:'+a['id'];k=f'Nüfus|{a["name"]} [{a["id"]}]'
            if id_ in mi and mr[mi[id_]-1].token and k in detailcols:
                detail.cell(oi,detailcols[k],f"='Atık Projeksiyonu'!{L(mi[id_])}{ri}");applied+=1
    # Direct formulas for known derived columns in the visible projection.
    for r in range(5,5+len(main.rows)):
        if 'np:sum' in mi:
            refs=[L(mi['np:'+a['id']])+str(r) for a in p['areas']]
            if refs:s.cell(r,mi['np:sum'],'=SUM('+','.join(refs)+')');applied+=1
        if {'capturecheck','m:sum','capture','mixed'}<=set(mi):
            s.cell(r,mi['capturecheck'],'='+L(mi['m:sum'])+str(r)+'-'+L(mi['capture'])+str(r)+'-'+L(mi['mixed'])+str(r));applied+=1
        for c in ('Kâğıt-karton','Plastik','Cam','Metal'):
            cid='norm:'+c
            if cid in mi and 'pack:'+c in mi and 'part:Ambalaj:sum' in mi:
                z=L(mi['part:Ambalaj:sum'])+str(r);val=L(mi['pack:'+c])+str(r)
                s.cell(r,mi[cid],f'=IF({z}>0,{val}/{z}*100,0)');applied+=1
    # Additional workbook input tabs in the same visual layout. They are documented as
    # reference/project-entry snapshots except the explicit base projection links above.
    for model in data[1:8]+[z for z in data if z.name=='Özgün Excel Referansı']:
        ws=w.create_sheet(model.name,w.index(detail));add_sheet(ws,model)
    info=w.create_sheet('Çalışma Kitabı Açıklaması',1)
    for line in [
        'NETEN WASTEPLAN PRO — çalışma kitabı 0.3.0',
        'Ana Atık Projeksiyonu sayfası programın aynı sıralı, iki kademeli başlık yapısını içerir.',
        'Sarı: girdi; yeşil: toplam; turuncu: açık rota/kanıt; beyaz: hesap.',
        'Bu Excel çıktısında ana q ve uygun nüfus girişleri formül motoruna bağlıdır. Diğer proje/tesis yönlendirme ve proses verileri programda yeniden hesaplanmalıdır.',
        'Anlık ileri proses hücreleri "Formül izleri" sayfasında ayrıdır. Excel tek başına tüm yönlendirme motorunu çalıştırmaz.',
        'Veri, kapsam ve mevzuat eksikleri kesin tasarım sonucu olarak gösterilmemiştir.',
        f'Özgün motor formule: {n}; ek girdi ve türev bağlantıları: {applied}.',
    ]:info.append([line])
    info.column_dimensions['A'].width=125
    for row in info:
        row[0].alignment=Alignment(wrap_text=True,vertical='center');info.row_dimensions[row[0].row].height=34
    w.active=0
    w.calculation=CalcProperties(calcMode='auto',fullCalcOnLoad=True)
    w.save(path)
    # Excel formulas in primary sheet are also real cell formulas.
    visible_links=sum(1 for row in s.iter_rows(min_row=5) for c in row if c.data_type=='f')
    return n+applied+visible_links,m
