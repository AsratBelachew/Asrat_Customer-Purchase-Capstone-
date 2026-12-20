from pathlib import Path
import logging, sqlite3, time
import pandas as pd
from dashboard import build

root = Path(__file__).resolve().parents[1]
out = root/'data/cleaned'
for folder in [out,root/'logs',root/'dashboards']:
    folder.mkdir(parents=True,exist_ok=True)
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',
    handlers=[logging.FileHandler(root/'logs/pipeline.log'),logging.StreamHandler()])

def check(condition,label):
    if not condition:
        raise ValueError(label)
    logging.info('PASS %s',label)

def main():
    raw = pd.read_csv(root/'data/raw/dataset.csv')
    check(list(raw)==['CustomerID','Name','Age','PurchaseAmount','Country','Date'],'source schema')
    check(len(raw)==10000,'10,000 source records')
    d = raw.rename(columns=str.lower)
    for field in ['name','country']:
        d[field] = d[field].str.strip().replace('',pd.NA)
    d = d.dropna().drop_duplicates().copy()
    check(len(d)==len(raw),'no blanks, nulls or duplicate rows removed')
    for col in ['customerid','age','purchaseamount']:
        d[col] = pd.to_numeric(d[col],errors='raise')
    check(d.customerid.is_unique and d.customerid.gt(0).all() and d.customerid.mod(1).eq(0).all(),'unique positive integer IDs')
    check(d.age.between(1,100).all() and d.age.mod(1).eq(0).all(),'integer ages 1–100')
    cents = d.purchaseamount*100
    check(cents.round().between(1,500000).all() and (cents-cents.round()).abs().lt(1e-7).all(),'amount range and precision')
    dt = pd.to_datetime(d.date,format='%Y-%m-%d')
    d['date'] = dt.dt.strftime('%Y-%m-%d')
    clean = d.copy()
    d['age_group'] = pd.cut(d.age,[0,18,35,50,100],labels=['Teen','Young Adult','Adult','Senior'])
    d['purchase_category'] = pd.cut(d.purchaseamount,[0,100,500,1000,5000],labels=['Low','Medium','High','VIP'])
    calendar = pd.DataFrame(dict(date=d.date,month=dt.dt.strftime('%Y-%m'),quarter=dt.dt.to_period('Q').astype(str))).drop_duplicates()
    final = d.merge(calendar,on='date',how='left',validate='many_to_one')
    check(len(final)==len(raw) and not final.isna().any().any(),'calendar join and enrichment coverage')
    tmp = out/'stage.db'
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    try:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript((root/'sql/schema.sql').read_text())
        d[['customerid','name','age','age_group','country']].to_sql('customer',db,index=False,if_exists='append')
        calendar.to_sql('calendar',db,index=False,if_exists='append')
        d[['customerid','date','purchase_category']].assign(cents=cents.round().astype(int)).to_sql('purchase',db,index=False,if_exists='append')
        check(not db.execute('PRAGMA foreign_key_check').fetchall(),'foreign keys')
        loaded = pd.read_sql('SELECT * FROM analytics ORDER BY customerid',db)
        pd.testing.assert_frame_equal(loaded,final[loaded.columns].sort_values('customerid').reset_index(drop=True).astype({'age_group':'str','purchase_category':'str'}),check_dtype=False,check_categorical=False)
        logging.info('Matched every loaded field. Total %.2f',loaded.purchaseamount.sum())
    finally:
        db.close()
    for suffix,frame in [('storage',raw),('cleaned',clean),('enriched',final),('final',loaded)]:
        frame.to_csv(out/f'dataset_{suffix}.csv',index=False)
    tmp.replace(out/'capstone.db')
    build(loaded,root/'dashboards/Purchase_Overview.xlsx')

if __name__=='__main__':
    start=time.perf_counter()
    logging.info('START')
    try:
        main()
    except Exception:
        logging.exception('FAILED after %.2fs',time.perf_counter()-start)
        raise
    logging.info('SUCCESS after %.2fs',time.perf_counter()-start)
