# Term‑Project：Does Worse County‑Level Air Quality Associate with Higher Respiratory Disease Mortality?
> Pair project for CISC7204
> Group Member: LENG YU (MC651943), LIU YANGSHAN (MC649554)

## Project Overview
This project explores the association between county‑level air quality (AQI) and age‑adjusted respiratory disease mortality in the United States.
- Assignment 01: Cross‑sectional analysis for year **2015**
- Assignment 02: Revised multi‑year analysis covering **2015‑2020**, adding regional stratification and interactive Dash dashboard design.

### Research Question
1. Assignment01: In 2015, do U.S. counties with higher annual median AQI levels exhibit a higher age‑adjusted mortality rate from respiratory diseases (ICD‑10 J00–J99)?
2. Assignment02 (Revised): Across 2015‑2020, do counties with higher median AQI show higher respiratory mortality? Whether this association varies across census regions.

## Dataset Sources
1. **EPA AirData**: Annual AQI dataset by county. Provides county‑level median and 90‑percentile AQI values.
    Download: https://aqs.epa.gov/aqsweb/airdata/download_files.html
2. **CDC WONDER Underlying Cause of Death**: Respiratory‑disease mortality data (ICD‑10 J00‑J99), age‑adjusted death rate per 100 000 population, grouped by US county.
    Download: https://wonder.cdc.gov/ucd‑icd10.html

## Key Findings
1. For the 2015 single‑year cross‑section, the overall correlation between median AQI and respiratory mortality is near zero (Pearson r = −0.025). No obvious positive association was observed at the national county level.
2. This null aggregate result may come from confounding factors: heavily‑polluted counties are often urban areas with better medical resources and higher average income, which may offset the health harm of air pollution.
3. When stratifying counties by census region, offsetting regional patterns appear. The relationship between AQI and mortality differs among regions, indicating strong regional confounding effects.
4. Extending analysis to 2015‑2020 helps verify whether this pattern is stable over multiple years.

## Project Content in this Folder
- [`CISC7204‑Assgn01‑MC651943‑PreliminaryProjectProposal`](./CISC7204-Assgn01-MC651943-PreliminaryProjectProposal): Preliminary proposal, 2015 single‑year analysis
- [`CISC7204‑Assgn02‑Pair01‑RevisedProjectProposal`](./CISC7204-Assgn02-Pair01-RevisedProjectProposal): Revised multi‑year proposal (2015‑2020), regional analysis & interactive dashboard plan

## Work Division
- **LENG YU (MC651943)**: EPA dataset download and cleaning; scatter & quartile visualizations; Dash dashboard layout and callback design; project coordinator & liaison.
- **LIU YANGSHAN (MC649554)**: CDC WONDER data query & export; mortality table cleaning; AQI‑category visualization; dashboard testing and deployment.
- Shared work: Defining research question, result interpretation, document review.

## Important Limitation
This is observational county‑level ecological analysis. We can only discuss **association**, not causal effects. Ecological fallacy should be noted: county‑level trends cannot be directly inferred to individual‑level health outcomes. Confounding variables including poverty, smoking rate and population age‑structure are not fully controlled in current analysis.
