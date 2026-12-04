# A1C testing: how this dataset compares with more recent data

## Question
Q4 found that only 16.7% of visits included an A1C test (1999–2008). Has inpatient A1C testing changed in more recent data?

## What data were available
- **This dataset has no visit dates.** It covers 1999–2008 but does not say which year each visit happened, so it cannot show a trend within those years.
- **No newer public dataset matches it.** No freely downloadable, visit-level US dataset with the same fields covers later years. Comparable hospital records (for example MIMIC-IV, or commercial EHR databases such as Cerner Real-World Data, Epic Cosmos or TriNetX) need approved access, a data use agreement or a licence.
- **So this step compares with published studies.** The dataset's rate is calculated the way each study defines it, and set against the most recent comparable US figure found.

## Method
- Query: `sql/04_analysis.sql`, Query 6. Output: `results/q6_a1c_first_visit.csv`.
- The published analysis of this same database (Strack et al., 2014) counted one visit per patient and left out visits that ended in death or hospice. Query 6 calculates the rate on all visits and on the first visit per patient. It uses `ROW_NUMBER()` ordered by `encounter_id`, because the data have no dates.
- A visit counts as tested when `a1c_result <> 'None'`, as in Q4.

## Results

### This dataset, three ways

| Scope | Visits | A1C tested | Rate |
|---|---|---|---|
| All visits (Q4) | 101,766 | 17,018 | 16.72% |
| First visit per patient | 71,518 | 12,986 | 18.16% |
| First visit per patient, excluding death or hospice | 69,973 | 12,845 | **18.36%** |

The last row matches the published figure for this database: Strack et al. reported A1C measured in 18.4% of about 70,000 encounters. This confirms the Q4 query is counting tests the same way.

### Compared with more recent data

| Source | Years | Setting | What counts as tested | Rate |
|---|---|---|---|---|
| This project (Query 6) | 1999–2008 | 130 US hospitals | A1C during the visit | 16.7% of visits; 18.4% of patients |
| Strack et al., 2014 | 1999–2008 | Same database | A1C during the visit | 18.4% |
| Latifi et al., 2026 | 2015–2019 | 5 Johns Hopkins hospitals, US | A1C during the stay **or in the 90 days before admission** | 38% of 5,914 patients with diabetes |

### Interpretation
- In the more recent study, about twice as many patients had an A1C result available: 38%, against 18% here.
- The two numbers are not measured the same way. The recent study also counts tests done in the 90 days before admission, so 38% overstates testing during the stay itself. It also covers one health system, not 130 hospitals. The real increase in testing during the stay is probably smaller than the doubling suggests.
- Either way, most inpatients with diabetes still do not have a recent A1C. Since at least 2018, the American Diabetes Association has recommended an A1C test for every hospitalized patient with diabetes or high blood sugar who has not had one in the previous 3 months. Both the 1999–2008 rate and the 2015–2019 rate fall well short of that.
- **Conclusion:** testing appears to have increased, but it is still far from routine. The gap found in Q4 is probably still present today. The data cannot show whether the age pattern (higher testing for younger patients) still holds.

## What would answer this properly
Visit-level data from the same kind of hospitals with admission dates after 2008 would answer this properly. Running Query 4a and Query 6 on such data, split by year, would give a like-for-like trend. MIMIC-IV, from one Boston hospital (2008–2019), is the most accessible option. It is free but needs credentialed access through PhysioNet.

## Sources
- Strack B, DeShazo JP, Gennings C, et al. *Impact of HbA1c measurement on hospital readmission rates: analysis of 70,000 clinical database patient records.* BioMed Research International, 2014. https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/
- Latifi N, et al. *Low-value glucose monitoring in noncritically ill hospitalized patients.* Journal of Hospital Medicine, 2026. https://pmc.ncbi.nlm.nih.gov/articles/PMC13211314/
- American Diabetes Association. *Diabetes Care in the Hospital: Standards of Medical Care in Diabetes – 2018.* Diabetes Care 41(Suppl 1). https://pubmed.ncbi.nlm.nih.gov/29222385/

## Limits
- Only one recent US multi-hospital figure was found, and it uses a wider definition. Published rates vary a lot by hospital and country.
- First visit per patient uses the lowest `encounter_id`, because the data have no dates.
