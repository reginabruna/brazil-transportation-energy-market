import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from pathlib import Path

# Run from the folder containing this script.
Path('figures').mkdir(exist_ok=True)
fuel = pd.read_csv('fuel_monthly_2015_2025.csv', parse_dates=['month'])
vehicles = pd.read_csv('vehicle_annual_2015_2025.csv')
fuel['year'] = fuel['month'].dt.year
fuel['month_number'] = fuel['month'].dt.month
fuel['trend'] = range(len(fuel))
annual = fuel.groupby('year')[['gasoline_c_m3', 'hydrous_ethanol_m3']].sum()

# Plot annual fuel sales (million cubic metres).
(annual / 1e6).rename(columns={'gasoline_c_m3':'Gasoline C','hydrous_ethanol_m3':'Hydrous ethanol'}).plot(marker='o')
plt.ylabel('Million cubic metres'); plt.title('Annual fuel sales in Brazil'); plt.tight_layout(); plt.savefig('figures/01_fuel_sales.png', dpi=180); plt.close()

fuel.set_index('month')[['gasoline_brl_l','ethanol_brl_l']].rename(columns={'gasoline_brl_l':'Gasoline','ethanol_brl_l':'Ethanol'}).plot()
plt.ylabel('Nominal BRL per litre'); plt.title('Monthly retail fuel prices'); plt.tight_layout(); plt.savefig('figures/02_prices.png',dpi=180); plt.close()

plt.plot(fuel['month'], fuel['ethanol_price_ratio']); plt.axhline(.7, linestyle='--', label='70% reference'); plt.legend(); plt.ylabel('Ethanol / gasoline price'); plt.title('Relative fuel price'); plt.tight_layout(); plt.savefig('figures/03_ratio.png',dpi=180); plt.close()
plt.plot(fuel['month'], fuel['ethanol_volume_share']*100); plt.ylabel('Volume share (%)'); plt.title('Hydrous ethanol share of combined fuel sales'); plt.tight_layout(); plt.savefig('figures/04_share.png',dpi=180); plt.close()
plt.plot(vehicles['year'],vehicles['bev'],marker='o'); plt.ylabel('Registrations'); plt.title('Battery electric vehicle registrations'); plt.tight_layout(); plt.savefig('figures/05_bev.png',dpi=180); plt.close()
recent = vehicles[vehicles['year'] >= 2022].copy()
recent['HEV and HEV Flex'] = recent['hev'] + recent['hev_flex']
recent.set_index('year')[['bev','phev','HEV and HEV Flex']].rename(columns={'bev':'BEV','phev':'PHEV'}).plot.bar()
plt.ylabel('Registrations'); plt.title('Electrified technologies (excluding MHEV)'); plt.tight_layout(); plt.savefig('figures/06_technologies.png',dpi=180); plt.close()

# Keep only months with both price and volume share.
model_data = fuel.dropna(subset=['ethanol_price_ratio','ethanol_volume_share']).copy()
model_data['share_pct'] = model_data['ethanol_volume_share']*100
model_data['ratio_pct'] = model_data['ethanol_price_ratio']*100
model = smf.ols('share_pct ~ ratio_pct', data=model_data).fit(cov_type='HC3')
# Sensitivity check: account for trend, seasonality and serial correlation.
check = smf.ols('share_pct ~ ratio_pct + trend + C(month_number)',data=model_data).fit(cov_type='HAC',cov_kwds={'maxlags':12})
ordered = model_data.sort_values('ratio_pct')
plt.scatter(model_data['ratio_pct'],model_data['share_pct'],alpha=.6)
plt.plot(ordered['ratio_pct'],model.predict(ordered),label='Linear fit'); plt.legend(); plt.xlabel('Ethanol / gasoline price (%)'); plt.ylabel('Ethanol volume share (%)'); plt.title('Relative price and ethanol sales share'); plt.tight_layout(); plt.savefig('figures/07_regression.png',dpi=180); plt.close()
with open('model_results.txt','w') as f:
    f.write(model.summary().as_text()+'\n\n'+check.summary().as_text())
annual.to_csv('annual_fuel_sales.csv')
print(annual.to_string()); print(fuel.groupby('year')[['gasoline_brl_l','ethanol_brl_l','ethanol_volume_share','ethanol_price_ratio']].mean().to_string()); print('Simple:',model.nobs,model.params.to_dict(),model.rsquared,model.pvalues.to_dict(),model.conf_int().to_dict()); print('Adjusted:',check.params['ratio_pct'],check.pvalues['ratio_pct'],check.rsquared,check.conf_int().loc['ratio_pct'].tolist())
