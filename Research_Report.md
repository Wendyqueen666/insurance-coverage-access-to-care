# Insurance Coverage, Cost-Related Barriers, and Access to Care Among U.S. Adults

美国成年人医疗保险覆盖、费用障碍与医疗服务获取

Analysis completed December 7, 2026. Original analysis of real public-use data; no simulated observations or invented results.

## 中文解读

最终主分析样本为340,728人。加权描述结果显示，无保险者44.7%曾在过去12个月因费用无法看医生，有保险者为9.3%。这不是控制其他因素后的比较。控制人口、社会经济特征、慢病和州别后，主模型调整后概率差为18.8个百分点（95%置信区间17.5–20.2）。

允许保险与收入、慢病的关系不同后，低收入家庭（年家庭收入低于35,000美元）的调整后差距为24.8个百分点，慢病人群为23.3个百分点。低收入的有保险者仍有16.3%报告费用障碍，提示可以同时关注保险覆盖和保障的可负担性。该数据不能区分具体自付额、网络限制或共付设计的作用，不能据此声称某项保险改革有效。

## Data and population

Source: [CDC 2024 BRFSS annual data and documentation](https://www.cdc.gov/brfss/annual_data/annual_2024.html). Downloaded the original combined landline/cell-phone ASCII ZIP and the official variable layout, codebook, SAS import program, overview and survey-weight guidance. The download script records URLs, byte counts and SHA-256 hashes. The original data and all individual records are excluded from this repository. The scripts create local copies only.

The public file has 457,670 records. Excluding Guam, Puerto Rico and the US Virgin Islands leaves 450,353 records from 49 states and Washington, DC. Tennessee is unavailable in this public release. The main complete-case sample is 340,728 (323,022 insured; 17,706 uninsured). It comprises noninstitutionalized adult survey respondents; these estimates are not a complete 50-state national estimate. The data were collected in 2024, not 2026.

The current CDC release has removed some questionnaire items. Only verified, available core variables were used. Selected-variable parsing was checked against exact official all-area frequencies for insurance, cost barriers and sex. Weights contain explicit decimal points and were not rescaled during extraction.

## Measures

- Exposure: current insurance status, `_HLTHPL2`: 1 insured, 2 uninsured; 9 missing. This follows CDC's broad calculated definition, including all PRIMINS2 categories 1–10, rather than classifying specific benefits or generosity.
- Primary outcome: `MEDCOST1` yes/no: unable to see a doctor when needed because of cost at any time in the past 12 months. This is self-reported unmet need, not a medical-record measure of utilization or spending.
- Lower income: annual household income below $35,000 (`INCOME3` categories 1–5). This is an absolute household-income threshold; it does not adjust for household size or federal poverty level.
- Chronic condition: at least one of six condition groups: diabetes (excluding gestational-only and borderline diabetes), cardiovascular disease (heart attack, coronary disease or stroke), current asthma, COPD, kidney disease or arthritis. A confirmed positive suffices; a negative requires valid negative responses for every group. It does not cover every possible chronic diagnosis. See code for asthma skip-pattern handling.
- Covariates: age (13 categories), sex (2), race/ethnicity (5), household income (11), education (4), employment (5), and reporting-state/DC fixed effects. The sex and race measures follow available CDC variables. These controls are prespecified descriptive adjustments, not a causal identification design.
- Secondary outcome: no personal health-care provider (`PERSDOC3=3` versus one or more providers). It is not identical to having no usual place of care.

All substantive unknown/refused codes are treated as missing. Main results use complete cases. The missing-income sensitivity retains unknown/refused income as a separate category and includes 405,802 cases; it is not multiple imputation and does not assume missing-at-random.

## Survey estimation and regression

Used `_LLCPWT` as the final weight, `_STSTR` nested in state as strata, and `_PSU` nested in state/stratum as primary sampling units. PSU identifiers are unique per respondent in this file. The 450,353 reporting-state/DC design records and all 2,377 strata are retained for domain variance estimation even when a record is outside the complete-case or subgroup domain. Inactive PSU scores are zero. There are 109 singleton strata; their variance contribution is imputed using the average estimable stratum contribution. This is an explicit analytic choice and could differ from other software defaults. Variance estimation uses the with-replacement Taylor approximation, without finite population correction. Tests and 95% CIs use design degrees of freedom (447,976).

Fit weighted logistic regression by Newton/IRLS with a likelihood line search. Calculate design-based sandwich covariance using PSU score contributions. To express associations as probabilities rather than odds ratios, standardize predictions over the survey-weighted covariate distribution, once setting insurance to insured and once to uninsured. The adjusted difference is the average predicted probability difference. These are model-based descriptive contrasts, not estimated causal treatment effects. Their Taylor influence functions include both coefficient uncertainty and variation in the standardization population, with their covariance.

The interaction model includes uninsured × lower-income and uninsured × chronic-condition terms simultaneously. Income and chronic-condition subgroup margins average over each subgroup's observed covariates; comparisons therefore also reflect subgroup covariate distributions. They are not contrasts for an identical shared population. Log-odds interactions and probability-scale differences answer different questions: a smaller relative odds association can coexist with a larger absolute probability difference.

## Observed prevalence in the main analytic sample

The following are survey-weighted, unadjusted prevalences. Counts are unweighted.

| Group | N | Cost-related unmet need | 95% survey CI |
| --- | ---: | ---: | ---: |
| Insured | 323,022 | 9.3% | 9.1–9.6% |
| Uninsured | 17,706 | 44.7% | 43.1–46.3% |
| Insured / Income < $35k | 75,190 | 16.3% | 15.7–17.0% |
| Uninsured / Income < $35k | 8,718 | 50.0% | 47.7–52.2% |
| Insured / Chronic condition | 172,331 | 10.6% | 10.2–11.0% |
| Uninsured / Chronic condition | 5,415 | 57.4% | 54.4–60.4% |

## Main adjusted association

Primary adjusted probability: insured 9.9%, uninsured 28.8%. Difference: **18.8 percentage points** (95% CI 17.5–20.2; p<0.001).

Adjusted odds ratio: **4.39** (95% CI 4.04–4.77). An odds ratio is not a risk ratio; it does not mean the probability is 4.39 times higher. These adjusted probabilities differ from the observed prevalence because they standardize the exposure groups to the same analytic-population covariate distribution.

## Income and chronic-condition heterogeneity

These margins come from the model with both insurance interaction terms, not the main model without interactions.

| Subgroup | Adjusted insured probability | Adjusted uninsured probability | Difference (pp) | 95% survey CI (pp) |
| --- | ---: | ---: | ---: | ---: |
| Income < $35k | 17.2% | 42.0% | 24.8 | 22.5–27.2 |
| Income >= $35k | 7.5% | 26.2% | 18.7 | 16.9–20.5 |
| Chronic condition | 11.2% | 34.5% | 23.3 | 20.9–25.8 |
| No listed chronic condition | 9.0% | 26.8% | 17.8 | 16.1–19.5 |

Formal probability-scale contrasts of subgroup gaps, including their covariance:

- Income < $35k minus Income >= $35k: 6.2 pp (95% CI 3.4–8.9; p=1.22e-05).
- Chronic condition minus No listed chronic condition: 5.5 pp (95% CI 2.7–8.3; p=0.0001008).

## Sensitivity and secondary analyses

| Specification / outcome | N | Adjusted difference (pp) | 95% survey CI (pp) |
| --- | ---: | ---: | ---: |
| Primary logit | 340,728 | 18.8 | 17.5–20.2 |
| Interaction logit | 340,728 | 20.2 | 18.7–21.7 |
| Age 18–64 | 215,405 | 21.9 | 20.4–23.4 |
| Income nonresponse category | 405,802 | 18.9 | 17.7–20.1 |
| Additional self-rated health adjustment | 340,186 | 18.5 | 17.2–19.8 |
| Linear probability model | 340,728 | 27.9 | 26.3–29.6 |
| Secondary outcome: no personal provider | 338,705 | 30.7 | 29.1–32.3 |

All cost-barrier specifications show a positive association. Logit contrasts range from 18.5 to 21.9 pp for the full-sample, interaction, working-age and additional-adjustment specifications. The linear probability estimate is materially larger (27.9 pp), so the magnitude is sensitive to functional form; do not claim an invariant effect size across models. The working-age result uses its own younger reference population and is not an independent replication. The secondary-provider outcome measures a different access dimension and should not be presented as cost-related unmet need.

## Policy interpretation and limits

The findings support prioritizing the evaluation of coverage gaps and affordability among lower-income adults and those with diagnosed chronic conditions. The 16.3% observed unmet-need prevalence among insured lower-income adults suggests enrollment alone is an incomplete description of access. A useful next study would examine continuity of coverage, cost sharing and out-of-pocket burden with data that directly measure them. This analysis does not identify which benefit design causes the remaining barriers or assess the effect or fiscal cost of a particular reform.

Cross-sectional associations cannot establish that insurance caused these differences. Current insurance and past-year unmet need have different reference periods. Health needs, insurance selection and unmeasured characteristics may confound the comparison. Self-report and survey nonresponse can bias estimates. Diagnosed conditions depend partly on access to diagnosis. Complete-case exclusion may alter representativeness even with survey weights; the income sensitivity addresses one source of missingness only. Standardizing all older respondents to uninsured status can involve limited overlap, which motivates the 18–64 sensitivity. No propensity/positivity diagnostic or causal design is claimed. The chronic measure is selected, not exhaustive, and lower income is not poverty status. Tennessee is absent. Results should not be labeled estimates for all 50 states.

## Reproduction and files

Run Python 3.12 with numpy, pandas, scipy, matplotlib, lxml and python-docx. `requirements.txt` lists the versions used. From the repository root:

```bash
python download.py
python prepare.py
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python analyze.py
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python validate.py
```

`prepare.py` streams the original compressed ASCII file and checks published frequencies. The uncompressed ASCII is approximately 944 MB but need not be extracted. Expect several minutes and roughly 1–2 GB RAM for parsing and model matrices. `raw/selected_variables.csv.gz` preserves the 25 extracted variables and design records. `results/analysis_sample.csv.gz` contains the main analytic sample with derived variables. `results/*coefficients.csv`, `adjusted_risk_differences.csv`, `heterogeneity_gap_contrasts.csv`, `weighted_prevalences.csv`, `sample_flow.csv`, `summary.json` and `validation.json` preserve unrounded estimates and checks. The original public data contain no direct identifiers; PSU codes are survey identifiers.

The included figure has descriptive prevalences on the left and adjusted model contrasts on the right; its samples, measures and confidence intervals are labeled. All percentages in this report are calculated from these downloaded data. No API key or paid data access was needed.
