# 4. Methodology

[← Back to README](../README.md)

## 4.1 Study population
| Group | Definition |
|---|---|
| Main cohort | Children aged **12–23 months** with a completed under-5 interview |
| Older cohort | Children aged **24–35 months**: for MCV2, "all antigens" full immunisation, and a zero-dose sensitivity analysis |

## 4.2 Survey design
- **Design variables:**
  - strata = the 37 states (36 states + FCT);
  - primary sampling units = survey clusters;
  - weight = the child sample weight of the combined MICS + NICS sample (the sample used for the survey's own immunisation tables).
- **Why weights and clustering matter:** children in the same cluster are more alike than children chosen at random, and households had different chances of selection. Unweighted percentages, or standard errors that ignore clustering, would misrepresent the population and overstate precision.
- **Standard errors:** Taylor linearisation for ratio estimators. Clusters are treated as sampled with replacement, with no finite-population correction.
- **Subgroups:** each subgroup (zone, state, urban/rural, wealth quintile, education level) is a *domain* of the full design. All strata and clusters are retained.
- **Weights are normalised:** survey-weighted counts are **not population numbers**, and no population headcounts are estimated.

## 4.3 Confidence intervals
95% intervals are calculated on the **logit scale** and transformed back, so they always lie between 0% and 100%. They use a *t* distribution with design-based degrees of freedom:

| Level | Degrees of freedom |
|---|---|
| National and non-geographic subgroups | Clusters − strata |
| Zone | Clusters in the zone − states in the zone |
| State | Clusters in the state − 1 |

## 4.4 Vaccination evidence and coding
- **Evidence:** a vaccination card (dates or tick marks) **or** the mother's/caretaker's report. A child counts as vaccinated for a dose if either source shows it.
- **Later-dose credit:** a later dose on the card also credits the earlier doses of the same series.
- **Unknown answers:** "don't know" and "no response" are **not** evidence of vaccination. The child stays in the denominator.
- **Campaign doses:** credited as in the survey report. Yellow fever and MenA campaign doses count; polio and measles campaign doses count for one dose only when no routine dose was reported.
- **Coding specification:** written **before** any results were calculated and kept unchanged. Alternative rules were run only as clearly labelled sensitivity checks.
- **Historical conversion rules:** the published values are numerically consistent with historical data-conversion rules in the VCQI ecosystem. Those rules were used only as a **replication check**, because the configuration actually used for the 2021 survey is not published.

## 4.5 Statistical comparisons
| Comparison | Test | Multiple-comparison control |
|---|---|---|
| Are all groups in a dimension equal? (zones, urban/rural, wealth, education) | Design-adjusted Wald F test | Holm adjustment across the family of tests |
| Two-group equity gaps (poorest vs richest; no education vs higher; rural vs urban) | Design-based *t* test of the difference (accounting for covariance) | Holm adjustment across the family |
| Zone-to-zone comparisons | Design-based *t* test | Holm, within indicator **and** across all zone-pair tests. A difference is called significant only if it survives both |

**Rules:**
- **Never from intervals:** significance is never inferred from whether confidence intervals overlap.
- **NOT ROBUST:** a result significant only before the full adjustment is labelled "NOT ROBUST" and is not treated as a confirmed difference.
- **States are not compared statistically.**

## 4.6 Precision and disclosure safeguards
| Rule | Treatment |
|---|---|
| Fewer than 25 children | Estimate suppressed |
| 25–49 children | Shown with caution |
| Relative standard error > 30% | Caution flag |
| Effective sample size < 50 | Caution flag |
| States with concentrated sampling weights (Ebonyi, Anambra, Imo, Enugu) | Weight-concentration warning on every estimate |
| States | Alphabetical order (FCT last); no rankings, league tables or state × subgroup tables |

## 4.7 What was deliberately not done
- No multivariable models.
- No inequality indices.
- No causal analysis.
- No population headcounts.
- No state rankings.
