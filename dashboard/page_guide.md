# Dashboard page guide

[← Dashboard overview](README.md) · [User guide](../docs/07_dashboard_user_guide.md)

This guide describes each of the seven pages of the actual dashboard. Numerical values are not reproduced here (see [data permissions](../docs/03_data_sources_and_permissions.md)).

Every page carries:
- a notice that the data are from the 2021 survey and are not current coverage;
- a source and methods footnote.

---

## Page 1: Executive Overview
| Item | Description |
|---|---|
| **Purpose** | The national immunisation picture at a glance |
| **Key question** | How many children aged 12–23 months had started and completed the routine schedule in 2021, and how many were zero-dose? |
| **Visuals** | Five headline cards (Penta1, Penta3, MCV1, zero-dose, dropout), each with its 95% CI and stated denominator; bar chart of five key antigens with 95% CI error bars (axis fixed 0–100); vaccination-pathway table (zero-dose / started but not completed / completed, summing to 100%); box explaining denominators; key national findings; source footnote |
| **Indicators** | Penta1, Penta3, MCV1, BCG, PCV3 coverage; zero-dose; Penta1-to-Penta3 dropout; pathway categories |
| **Interactions** | Clicking a bar highlights it without changing the cards |
| **How to interpret** | Coverage and zero-dose are % of all children 12–23 months. Dropout is % of children who received Penta1. "Started but not completed" in the pathway is a share of all children, so it is not the same as dropout |
| **Limitations** | National level only; 2021 data |

## Page 2: National Immunisation Coverage
| Item | Description |
|---|---|
| **Purpose** | All validated national indicators in one place |
| **Key question** | What was national coverage for each antigen and composite indicator, and how does each compare with the published survey table? |
| **Visuals** | Single-antigen chart (16 antigens, 12–23 months); combined-schedules chart (OPV3+IPV, basic antigens, all antigens in the first year); separate chart for children 24–35 months (MCV2, all antigens); estimates table (age group, estimate, 95% CI, sample size, weighted n, unknown-status count, published value, difference); methods-notes table |
| **Indicators** | 16 single antigens, 3 composites (12–23 months); MCV2 and all antigens (24–35 months); no recorded vaccinations |
| **Interactions** | Clicking a bar filters the two tables to that indicator; clicking a table row filters the charts; the charts do not filter each other |
| **How to interpret** | Values are combined (card or caregiver report) estimates. Each chart contains one age group only. Small documented differences from the published table are explained in the methods notes |
| **Limitations** | The split between card and recall evidence is not shown |

## Page 3: Zero-Dose and Dropout
| Item | Description |
|---|---|
| **Purpose** | The zero-dose and dropout results with their robustness checks |
| **Key question** | How many children were never reached, and how many who started did not complete? Are these findings robust to definitional choices? |
| **Visuals** | Cards for primary zero-dose, sensitivity S1 (unknown status excluded), S2 (children 24–35 months) and "no recorded vaccinations"; dropout card and WHO-formula sensitivity card (point estimate only); pathway table; results table with every denominator; unknown-status table; definitions panel |
| **Indicators** | Zero-dose (primary, S1, S2); no recorded vaccinations; dropout (primary and WHO formula); pathway categories; unknown-status counts |
| **Interactions** | Clicking a table row does not change other visuals |
| **How to interpret** | Sensitivity analyses check robustness and do not replace the primary results. Zero-dose and "no recorded vaccinations" are different indicators |
| **Limitations** | National level only. The WHO-formula result has no confidence interval |

## Page 4: Geographical Equity
| Item | Description |
|---|---|
| **Purpose** | Differences between zones, between urban and rural areas, and across the 37 states |
| **Key question** | Where were children missed, and which differences between zones are statistically supported? |
| **Visuals** | Indicator selector (Penta1, Penta3, MCV1, zero-dose, dropout); zone chart with 95% CIs; overall zone test; zone-by-zone comparison table (difference, CI, Holm-adjusted p-value, result); urban/rural chart and test; uncertainty panel; chart and table of all 37 states in alphabetical order (FCT last) with CIs, sample size, effective sample size and precision status |
| **Indicators** | The five indicators above, by zone, area and state |
| **Interactions** | The selector drives every visual; clicking bars or rows does not filter other visuals |
| **How to interpret** | Zone differences are "significant" only when confirmed by Holm-adjusted tests; "NOT ROBUST" pairs are not confirmed. States are not ranked and were not compared statistically. Amber bars mark imprecise estimates. Four states carry a weight-concentration warning |
| **Limitations** | State estimates are imprecise; no state-by-subgroup breakdowns |

## Page 5: Socioeconomic Equity
| Item | Description |
|---|---|
| **Purpose** | Differences by household wealth and mother's/caretaker's education |
| **Key question** | How large are the gaps between the poorest and richest households, and between children of mothers with no education and those with higher education? |
| **Visuals** | Indicator selector; wealth-quintile and education charts with 95% CIs; group tables (sample size, weighted n, estimate, CI, precision); equity-gap table (difference, CI, ratio, Holm-adjusted result) for poorest vs richest, no education vs higher, and rural vs urban; overall tests; interpretation panel |
| **Indicators** | The five indicators by wealth and education; three equity gaps |
| **Interactions** | The selector drives every visual; clicks do not filter other visuals |
| **How to interpret** | Gaps are descriptive associations. Wealth, education, residence and region overlap, and their independent effects were not estimated |
| **Limitations** | The education category "Missing/don't know" is suppressed because of its very small sample |

## Page 6: Methods, Data Quality and Limitations
| Item | Description |
|---|---|
| **Purpose** | A self-contained technical explanation for readers of the dashboard |
| **Key question** | How were the estimates produced, and what can and cannot be concluded? |
| **Visuals** | Text sections: data source and population; survey design and estimation; indicator definitions; vaccination evidence and coding; confidence intervals and statistical comparisons; data quality; limitations. Plus a table of documented differences from published values and a table counting dashboard estimates by status |
| **Indicators** | (Methods page) |
| **Interactions** | None needed |
| **How to interpret** | Read before quoting any figure from the dashboard |
| **Limitations** | Summarises the detailed project documentation |

## Page 7: State Profile
| Item | Description |
|---|---|
| **Purpose** | A careful look at one state at a time |
| **Key question** | What do the survey estimates and their uncertainty look like for a particular state? |
| **Visuals** | State selector (alphabetical, FCT last); state identity table (zone, survey clusters in the data, share of the state's sample from the NICS supplement); sample note; results table (indicator, age group, denominator, sample size, estimate, 95% CI, effective sample size, precision status); weight-concentration warning table (only for affected states); coverage/zero-dose chart and a separate dropout chart with CIs; notes on intervals and interpretation |
| **Indicators** | Penta1, Penta3, MCV1, zero-dose, dropout for the selected state |
| **Interactions** | The selector drives the page |
| **How to interpret** | One state only. No comparison with other states, the zone or the national value was tested. Penta3 state standard errors match the published survey values; the other intervals use the same validated method without a published state benchmark. The NICS share describes the sample and is not a coverage estimate |
| **Limitations** | State estimates are imprecise; dropout uses small denominators |
