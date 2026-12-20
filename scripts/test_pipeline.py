from tempfile import TemporaryDirectory
from pathlib import Path
import shutil, subprocess, sys, pandas as pd
with TemporaryDirectory() as folder:
    base=Path(folder)
    for part in ['scripts','sql','data/raw']:
        shutil.copytree(Path(__file__).resolve().parents[1]/part,base/part)
    cmd=[sys.executable,str(base/'scripts/run.py')]
    subprocess.run(cmd,check=True)
    target=base/'data/cleaned/capstone.db'
    original=target.read_bytes()
    source=base/'data/raw/dataset.csv'
    d=pd.read_csv(source)
    for key,value,reason in [('Age',101,'integer ages'),('CustomerID',2,'unique positive'),('PurchaseAmount',-1,'amount range')]:
        bad=d.copy()
        bad.loc[0,key]=value
        bad.to_csv(source,index=False)
        result=subprocess.run(cmd,capture_output=True,text=True)
        assert result.returncode and reason in result.stderr and original==target.read_bytes()
        print('Rejected invalid',key,'and preserved database')
