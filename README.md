# Zero-rated electricity imports and the carbon intensity of Thailand's power supply: analysis code

Analysis scripts for the manuscript "Carbon outside the meter: zero-rated electricity imports and the apparent decarbonisation of Thailand's power supply" (prepared for the Journal of Cleaner Production).

Author: Thanapon Saengsuwan, Chiang Rai Rajabhat University, Thailand. ORCID 0000-0003-1283-5454. To cite the code, see CITATION.cff. Licence: MIT (LICENSE).

## Data are not included

This repository holds code only. Without the input files below the scripts cannot be run.

- National inputs come from public sources (EPPO, EGAT, TGO, Bunnak 2025, Open-Meteo/ERA5). They are cited in Table 1 and Table S14 of the article and can be obtained from the providers.
- The records of the hospital and of the 702 kWp solar plant were used with the permission of their owners, who do not allow them to be published.

## Scripts

| Script | Purpose |
|---|---|
| code/00_inputs.py | Builds the yearly and hourly national inputs from the raw public files |
| code/00_temperature_download.py | Downloads ERA5 temperature from Open-Meteo |
| code/01_analysis.py | Accounting rules, test of the TGO project factors, life-cycle Monte Carlo, hourly analysis, carbon cost |
| code/02_economics.py | Swap tests and base-year checks |
| code/04_facility_prep.py, code/04b_site_aggregates.py | Author only: reduce the private site records to yearly totals and regression results |
| code/05_facility.py | Hospital inventory, break-even share, avoided emissions per kWh of solar power |
| code/06_robustness.py | Reversal condition, error tests, omitted share, TGO corporate factors, Hongsa cross-check, response by period, IV check |
| code/03_figures.py | Figures 1-7 |
| run_all.py | Runs 01, 02, 05, 06 and 03 in this order |

## Input files expected in data/

| File | Columns or content |
|---|---|
| annual_inputs.csv | year, supply_twh, imports_twh, exports_twh, hongsa_twh, overseas_coal_mt, gas_twh, coal_twh, oil_twh, hydro_twh, re_twh, lignite_share, lng_share, co2_kt, co2_gas_kt, co2_coal_kt, co2_oil_kt, sales_gwh, eppo_published, tgo_generation, tgo_use |
| hourly_flows.csv | time, dem, gen, hs, li, lx, mi, mx, cx, residual (MW): demand, Thai generation, Hongsa, Lao grid import and export, Malaysia import and export, Cambodia export, balance residual |
| monthly_validation.csv | month, residual_gwh, dedicated_gwh |
| egat_annual_reports.csv | year, variable (ipp_coal_mt, ipp_coal_gwh, overseas_coal_mt, all_ipp_coal_mt), value, and the report and page |
| temperature_hourly.csv | time, temp_c |
| site_aggregates.json | yearly totals and regression results of the two sites, written by 04b_site_aggregates.py |
| SOURCES.csv | only for 00_inputs.py: raw_file, url, sha256 of each raw file |

## Running

Python 3.13:

```
pip install -r requirements.txt
python run_all.py
```

The scripts write results/ and figures/. Random seeds are fixed. With the files used in the article, the scripts give the numbers reported there.
