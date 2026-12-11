from pathlib import Path
import sys
import pandas as pd
raw=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
out=Path(__file__).resolve().parent
months='JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ'.split()
idx=pd.date_range('2015-01-01','2025-12-01',freq='MS',name='month')
s=pd.read_csv(raw/'vendas-combustiveis-m3-1990-2025.csv',sep=';',decimal=',')
s=s[s.ANO.between(2015,2025)&s.PRODUTO.isin(['GASOLINA C','ETANOL HIDRATADO'])].copy()
s['month']=pd.to_datetime(dict(year=s.ANO,month=s['MÊS'].map(dict(zip(months,range(1,13)))),day=1))
assert not s.duplicated(['month','PRODUTO','UNIDADE DA FEDERAÇÃO']).any()
v=s.pivot_table(index='month',columns='PRODUTO',values='VENDAS',aggfunc='sum').reindex(idx).rename(columns={'GASOLINA C':'gasoline_c_m3','ETANOL HIDRATADO':'hydrous_ethanol_m3'})
c=s.groupby(['month','PRODUTO'])['UNIDADE DA FEDERAÇÃO'].nunique().unstack().reindex(idx).rename(columns={'GASOLINA C':'gasoline_state_count','ETANOL HIDRATADO':'ethanol_state_count'})
p=pd.read_excel(raw/'mensal-brasil-desde-jan2013.xlsx',header=16)
p['month']=pd.to_datetime(p['MÊS'],errors='coerce');p=p[p.PRODUTO.isin(['GASOLINA COMUM','ETANOL HIDRATADO'])].copy();p['PREÇO MÉDIO REVENDA']=pd.to_numeric(p['PREÇO MÉDIO REVENDA'],errors='coerce')
assert not p.duplicated(['month','PRODUTO']).any()
p=p.pivot(index='month',columns='PRODUTO',values='PREÇO MÉDIO REVENDA').reindex(idx).rename(columns={'GASOLINA COMUM':'gasoline_brl_l','ETANOL HIDRATADO':'ethanol_brl_l'})
d=v.join(p).join(c);d['ethanol_price_ratio']=d.ethanol_brl_l/d.gasoline_brl_l;d['ethanol_volume_share']=d.hydrous_ethanol_m3/(d.hydrous_ethanol_m3+d.gasoline_c_m3);d['complete_for_model']=d[['ethanol_price_ratio','ethanol_volume_share']].notna().all(axis=1)
d.to_csv(out/'fuel_monthly_2015_2025.csv'); print(d.isna().sum());print(d.loc[~d.complete_for_model]);print(c.min());print('Complete model months:',d.complete_for_model.sum())
