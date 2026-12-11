import pandas as pd

# Read the annual values transcribed from the source tables.
df = pd.read_csv('vehicle_data_input.csv')

# Keep the original reported totals and calculate comparable totals
# only where all four technology categories are available.
df['electrified_excluding_mhev'] = df[['bev', 'phev', 'hev', 'hev_flex']].sum(axis=1, min_count=4)
df['bev_share_pct'] = 100 * df['bev'] / df['total_light']
df['reported_electrified_share_pct'] = 100 * df['abve_reported'] / df['total_light']
df['electrified_excluding_mhev_share_pct'] = 100 * df['electrified_excluding_mhev'] / df['total_light']

# Check the ANFAVEA categories against the separate total series.
df['anfavea_category_sum'] = df[['gasoline', 'flex_fuel', 'diesel', 'anfavea_electrified']].sum(axis=1, min_count=4)
df['anfavea_difference'] = df['anfavea_category_sum'] - df['total_light']

# Missing values stay empty. They do not mean zero registrations.
assert df['year'].tolist() == list(range(2015, 2026))
df.to_csv('vehicle_annual_2015_2025.csv', index=False)
print(df[['year', 'bev', 'bev_share_pct', 'anfavea_difference']].round(2).to_string(index=False))
