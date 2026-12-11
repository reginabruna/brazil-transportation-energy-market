# Brazil's Transportation Energy Market — Bruna Pereira
Preliminary research exercise, December 2026.

## Run the analysis
Extract the ZIP, open a terminal in Research_Code_Final and run:

```sh
python -m pip install -r requirements.txt
python preprocess.py raw
python prepare_vehicles.py
python analyze.py
```

The first script aggregates monthly ANP distributor sales and joins national retail prices. The second calculates market shares from manually transcribed vehicle records. The third produces seven figures, annual fuel sales and two regression summaries. The processed CSVs and outputs are included. The source PDFs used for vehicle compilation and ANP metadata are in sources/.

## Definitions and limitations
Fuel volumes are cubic metres; prices are nominal BRL/litre. Price ratio and volume share in the CSV are fractions; regression converts both to percentages. September 2020 lacks price observations and is excluded from regression. Vehicle registrations cover light vehicles; missing categories are blank, not zero. ABVE reporting classifications changed; comparable technology totals exclude MHEV. Source totals can differ slightly. All 70 populated vehicle input fields were cross-checked against the supplied source PDFs; see vehicle_data_sources.csv. This is a source cross-check, not an independent third-party audit. The 51 blank fields remain unfilled. The regression is descriptive, not causal or a long-term forecast.

## Validation
All three scripts were executed in sequence. See validation.txt for output: 132 calendar months, 131 complete regression months, 11 vehicle years; simple OLS coefficient -0.7336423, R² 0.4142771; sensitivity coefficient -0.8098469, R² 0.4738091. Reproduction confirms calculations, not the accuracy of every manually transcribed source value.

## Vehicle source cross-check
The source register identifies PDF pages for each populated field. Earlier ABVE publications differ from the later series for BEV 2022 and PHEV 2021–2022; the later series is retained. Published ABVE totals include MHEV in 2022–2024 but exclude them in 2025. ANFAVEA category sums differ from the separate total series by -3, +1, +2 and -85 in 2015, 2016, 2017 and 2024. The 2025 difference of -12 is explained by 12 ethanol-only vehicles in Carta 486, p. 6, not included in the original category sum. No source values were changed.
