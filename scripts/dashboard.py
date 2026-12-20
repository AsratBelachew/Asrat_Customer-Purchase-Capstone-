import xlsxwriter

def build(d,path):
    with xlsxwriter.Workbook(path,{'strings_to_formulas':False,'strings_to_urls':False}) as w:
        s,t,u=[w.add_worksheet(n) for n in ['Overview','Breakdown','Records']]
        navy,teal='#17334D','#007D77'
        def style(bg,size,color='white',num='General'):
            return w.add_format(dict(bg_color=bg,font_color=color,font_size=size,bold=True,align='center',valign='vcenter',num_format=num))
        title=style(navy,17)
        band=style(teal,11)
        money=w.add_format({'num_format':'#,##0.00'})
        for a in [s,t,u]:
            a.hide_gridlines(2)
            a.set_landscape()
            a.fit_to_pages(1,1)
        s.set_column('A:P',9)
        s.merge_range('A1:P2','Customer purchases   /   2025',title)
        for i,(label,value,fmt) in enumerate([('Total amount',d.purchaseamount.sum(),'#,##0.00'),('Customers',len(d),'#,##0'),('Mean purchase',d.purchaseamount.mean(),'#,##0.00'),('Median purchase',d.purchaseamount.median(),'#,##0.00')]):
            s.merge_range(3,i*4,3,i*4+3,label,band)
            s.merge_range(4,i*4,5,i*4+3,value,style('#E4F2F1',16,navy,fmt))
        t.set_column('A:D',23)
        for i,(key,label,kind,metric) in enumerate([('month','Monthly amount','line',2),('country','Amount by country','bar',2),('age_group','Mean purchase by age group','column',3),('purchase_category','Purchases by amount band','column',1)]):
            g=d.groupby(key).purchaseamount.agg(['size','sum','mean'])
            if i==1:g=g.sort_values('sum')
            if i==2:g=g.loc[['Teen','Young Adult','Adult','Senior']]
            if i==3:g=g.loc[['Low','Medium','High','VIP']]
            r=[0,15,23,30][i]
            t.write_row(r,0,[key,'Purchases','Amount','Mean'],band)
            for j,row in enumerate(g.itertuples(name=None),r+1):
                t.write_row(j,0,row[:2])
                t.write_row(j,2,row[2:],money)
            c=w.add_chart({'type':kind})
            c.add_series({'categories':['Breakdown',r+1,0,r+len(g),0],'values':['Breakdown',r+1,metric,r+len(g),metric],'fill':{'color':teal},'line':{'color':teal,'width':2}})
            c.set_title({'name':label,'name_font':{'size':13,'color':navy}})
            c.set_legend({'none':True})
            c.set_size({'width':500,'height':250})
            if i==0:c.set_x_axis({'num_font':{'rotation':-45,'size':9}})
            s.insert_chart(['A8','I8','A21','I21'][i],c)
        s.merge_range('A34:P34','Amounts use source units. Currency is unspecified. See Breakdown for exact values and Records for filters.',band)
        s.print_area('A1:P34')
        u.freeze_panes(1,1)
        u.set_column(0,9,21)
        u.set_column(1,1,32)
        for j,row in enumerate(d.itertuples(index=False,name=None),1):u.write_row(j,0,row)
        u.add_table(0,0,len(d),9,{'columns':[{'header':k,'format':money if k=='purchaseamount' else None} for k in d.columns]})
