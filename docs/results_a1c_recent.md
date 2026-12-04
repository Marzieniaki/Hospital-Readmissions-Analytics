# Q4 follow-up: A1C testing compared with published and more recent data

## Summary
Counted the way the original published study of this dataset defined it, the A1C testing rate is **18.36%, which reproduces the published 18.4%**. A 2015–2019 US study reports 38% of inpatients with diabetes having a recent A1C, under a wider definition. Testing appears to have increased since 1999–2008, but it remains far below the clinical guideline of testing every inpatient with diabetes who has no recent result.

## Question
Q4 found that 16.7% of visits included an A1C test. Is that figure consistent with the published literature, and how does it compare with more recent practice?

## Data constraints
- **No visit dates.** The dataset spans 1999–2008 but does not record the year of each visit, so trends within the period cannot be measured.
- **No newer public equivalent.** No freely downloadable, visit-level US dataset with the same fields covers later years. Comparable sources (MIMIC-IV, Cerner Real-World Data, Epic Cosmos, TriNetX) require credentialed access or a licence.
- **Approach.** The testing rate is recalculated to match the original study's definition, as a check on the method. It is then compared with the most recent comparable US figure found in the literature.

## Method
- **Query:** `sql/04_analysis.sql`, Query 6. Output: `results/q6_a1c_first_visit.csv`.
- **Matching the original study:** Strack et al. (2014) used one visit per patient and excluded visits ending in death or hospice. Query 6 reproduces this:
  - `ROW_NUMBER() OVER (PARTITION BY patient_nbr ORDER BY encounter_id)` selects each patient's first visit.
  - Visits with a death or hospice discharge code are then filtered out.
- **Definition:** a visit is tested when `a1c_result <> 'None'`, as in Q4.

## Results

### Reproducing the published figure

| Scope | Visits | A1C tested | Rate |
|---|---|---|---|
| All visits (Q4) | 101,766 | 17,018 | 16.72% |
| First visit per patient | 71,518 | 12,986 | 18.16% |
| First visit per patient, excluding death or hospice | 69,973 | 12,845 | **18.36%** |

The like-for-like rate (18.36% of 69,973 patients) matches Strack et al.'s 18.4% of about 70,000. This independently confirms the cleaning, the star-schema load and the testing definition.

### Comparison with more recent data

| Source | Years | Setting | Definition of "tested" | Rate |
|---|---|---|---|---|
| This project | 1999–2008 | 130 US hospitals | A1C during the visit | 16.7% of visits; 18.4% of patients |
| Strack et al., 2014 | 1999–2008 | Same database | A1C during the visit | 18.4% |
| Latifi et al., 2026 | 2015–2019 | 5 hospitals, one US health system | A1C during the stay **or in the 90 days before admission** | 38% of 5,914 patients with diabetes |

## Interpretation
- **Direction:** the recent figure is about twice as high, which suggests testing has increased.
- **Size:** the increase is probably smaller than it looks.
  - The recent study also counts tests in the 90 days before admission.
  - It covers a single health system.
  - It includes only non-critically ill patients managed with correctional insulin.
- **Gap to guideline:** since at least 2018, the American Diabetes Association has recommended an A1C test for every hospitalised patient with diabetes or hyperglycaemia without a result from the previous three months. Both the historical and the recent rates are far below that standard. The testing gap identified in Q4 is likely still relevant.
- **Not testable:** whether the age gradient (lower testing in older patients) persists cannot be assessed from the published figure.

## Recommended next step
A like-for-like trend needs visit-level data with admission dates after 2008. Running Queries 4a and 6 on such data, by year, would measure the change directly. MIMIC-IV, from a single Boston hospital covering 2008–2019, is the most accessible option: it is free, with credentialed access through PhysioNet.

## Limitations
- Only one recent US figure with a comparable population was found, and it uses a wider definition. Published testing rates vary widely between hospitals and countries.
- The first visit is taken as the lowest `encounter_id`, because the data has no visit dates.

## Sources
- Strack B, DeShazo JP, Gennings C, et al. Impact of HbA1c measurement on hospital readmission rates: analysis of 70,000 clinical database patient records. *BioMed Research International*, 2014. https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/
- Latifi N, et al. Low-value glucose monitoring in noncritically ill hospitalized patients. *Journal of Hospital Medicine*, 2026. https://pmc.ncbi.nlm.nih.gov/articles/PMC13211314/
- American Diabetes Association. Diabetes care in the hospital: Standards of Medical Care in Diabetes – 2018. *Diabetes Care* 41 (Suppl. 1). https://pubmed.ncbi.nlm.nih.gov/29222385/
