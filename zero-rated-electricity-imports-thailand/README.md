# Zero-rated electricity imports and the carbon intensity of Thailand's power supply: code and data

Analysis scripts, national data and results for the manuscript "Carbon outside the meter: zero-rated electricity imports and the apparent decarbonisation of Thailand's power supply" (prepared for the Journal of Cleaner Production).

Author: Thanapon Saengsuwan, Chiang Rai Rajabhat University, Thailand. ORCID 0000-0003-1283-5454. To cite the code or data, see CITATION.cff.

## What is included

| Folder | Content |
|---|---|
| data/ | National inputs: yearly power statistics, hourly flows, temperature, and the source of every file (SOURCES.csv) |
| code/ | Scripts |
| results/ | All national results |
| figures/ | Figures 1-5 and 7 |
| paper/ | Supplementary Tables S1-S12 and S14 and Notes 1-2 as text |

## What is not included

The records of a hospital and of a 702 kWp solar plant were used with the permission of their owners, who do not allow them to be published. The records, and the totals and results calculated from them, are not in this repository. The following parts of the article can therefore not be recomputed here: Table 6 (except the break-even share), Fig. 6, the site results in Section 3.8, and Table S13. The scripts for these parts are included.

## Running

Python 3.13:

```
pip install -r requirements.txt
python run_all.py
```

This rewrites results/ and figures/ from data/ and then compares the numbers printed in the article and in Tables S1-S12 with the results. Random seeds are fixed. `python code/verify_results.py -v` lists every comparison.

## Scripts

| Script | Purpose |
|---|---|
| code/00_inputs.py | Builds the yearly and hourly national inputs from the raw public files |
| code/00_temperature_download.py | Downloads ERA5 temperature from Open-Meteo |
| code/01_analysis.py | Accounting rules, test of the TGO project factors, life-cycle Monte Carlo, hourly analysis, carbon cost |
| code/02_economics.py | Swap tests and base-year checks |
| code/04_facility_prep.py, code/04b_site_aggregates.py | Author only: reduce the private site records to yearly totals and regression results |
| code/05_facility.py | National factors per kWh sold and break-even share; with the site totals, also the hospital inventory and avoided emissions |
| code/06_robustness.py | Reversal condition, error tests, omitted share, TGO corporate factors, Hongsa cross-check, response by period, IV check |
| code/03_figures.py | Figures 1-7 (Fig. 6 only if the site results are present) |
| code/verify_results.py | Compares printed numbers with the results |
| run_all.py | Runs 01, 02, 05, 06, 03 and the comparison in this order |

## Data files

| File | Columns or content |
|---|---|
| annual_inputs.csv | year, supply_twh, imports_twh, exports_twh, hongsa_twh, overseas_coal_mt, gas_twh, coal_twh, oil_twh, hydro_twh, re_twh, lignite_share, lng_share, co2_kt, co2_gas_kt, co2_coal_kt, co2_oil_kt, sales_gwh, eppo_published, tgo_generation, tgo_use |
| hourly_flows.csv | time, dem, gen, hs, li, lx, mi, mx, cx, residual (MW): demand, Thai generation, Hongsa, Lao grid import and export, Malaysia import and export, Cambodia export, balance residual |
| monthly_validation.csv | month, residual_gwh, dedicated_gwh |
| egat_annual_reports.csv | year, variable (ipp_coal_mt, ipp_coal_gwh, overseas_coal_mt, all_ipp_coal_mt), value, and the report and page |
| temperature_hourly.csv | time, temp_c |
| SOURCES.csv | provider, document, address, checksum, access date and terms of every source |

## Terms of use

Code: MIT (LICENSE). Data and results: see LICENSE-DATA.md. Values of EPPO, EGAT and TGO remain under the terms of these providers.
