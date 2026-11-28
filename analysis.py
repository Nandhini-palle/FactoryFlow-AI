import pandas as pd
from pathlib import Path
p=Path(__file__).parent/'data'
prod=pd.read_csv(p/'production.csv')
mach=pd.read_csv(p/'machine.csv')
mat=pd.read_csv(p/'material.csv')
print('Overall achievement:',round(prod.Actual_Units.sum()/prod.Target_Units.sum()*100,2),'%')
print('Production gap:',int((prod.Target_Units-prod.Actual_Units).sum()))
print('Weighted defect rate:',round(prod.Defects.sum()/prod.Actual_Units.sum()*100,2),'%')
print('Downtime total:',prod.Downtime_Hours.sum(),'hours')
print('Material variance:',int((mat.Actual_kg-mat.Expected_kg).sum()),'kg')
