# Findings

[← Back to README](../README.md) · [Methods](../docs/04_methodology.md) · [Limitations](../docs/09_limitations.md) · [Dashboard screenshots](../dashboard/README.md)

> **These results describe 2021, not current coverage.** They are survey-weighted estimates for children aged 12–23 months unless stated otherwise. They are descriptive associations, not evidence of cause.
>
> **Independent analysis.** This is the author's own work. It is not an official publication of the National Bureau of Statistics (NBS) or UNICEF, and neither has endorsed it.

## How to read the tables
Each cell shows the estimate in % with its 95% confidence interval.

| Term or mark | Meaning |
|---|---|
| Zero-dose | No evidence of Penta1, the first dose of the DTP-containing vaccine |
| Dropout | Percentage of children who **received Penta1** but not Penta3. The other columns use all children |
| `suppressed` | Based on fewer than 25 children, so not shown |
| `( … )` around the whole cell | Based on 25–49 children: interpret with caution |
| † | Relative standard error above 30% |
| ‡ | Effective sample size below 50 |
| § | A few survey clusters carry much of the state's weight, so the estimates are unstable |

The "children surveyed" column is the sample size for every indicator except dropout, whose denominator is smaller.

## National picture

| Indicator | Estimate % (95% CI) | Counted among |
|---|---|---|
| Penta1 coverage | 70.3 (68.0–72.5) | All children |
| Penta3 coverage | 56.6 (54.2–58.9) | All children |
| First measles dose (MCV1) coverage | 60.3 (58.1–62.5) | All children |
| **Zero-dose** | **29.7 (27.5–32.0)** | All children |
| **Penta1-to-Penta3 dropout** | **19.6 (17.8–21.4)** | Children who received Penta1 |

- **About three in ten children were zero-dose.**
- **Among children who started the series, about one in five did not receive the third dose.**
- **Every child falls into one of three groups:** 29.7% zero-dose, 13.7% started but did not complete, and 56.6% received both Penta1 and Penta3.
- **The zero-dose result is similar under other definitions:** 28.8% (26.6–31.1) when children with unknown status are left out, and 27.7% (25.7–29.8) among children aged 24–35 months.
- **Benchmark:** Penta1, Penta3 and MCV1 match the published survey values. Zero-dose and dropout are derived by this project and are not official MICS indicators.

## Geopolitical zones

| Zone | Children surveyed (n) | Penta1 | Penta3 | MCV1 | Zero-dose | Dropout |
|---|---|---|---|---|---|---|
| North Central | 1,144 | 75.2 (69.9–79.9) | 57.2 (52.4–61.9) | 65.8 (61.5–70.0) | 24.8 (20.1–30.1) | 24.2 (20.7–28.1) |
| North East | 1,285 | 58.7 (53.0–64.2) | 41.7 (36.7–46.8) | 46.4 (41.5–51.2) | 41.3 (35.8–47.0) | 29.0 (24.0–34.5) |
| North West | 1,434 | 55.5 (51.4–59.6) | 42.9 (39.0–47.0) | 46.7 (42.8–50.7) | 44.5 (40.4–48.6) | 22.6 (19.1–26.7) |
| South East | 462 | 93.1 (85.5–96.8) | 86.3 (78.1–91.7) | 78.6 (68.7–86.1) | 6.9 (3.2–14.5)† | 7.3 (4.2–12.5) |
| South South | 595 | 87.1 (82.7–90.6) | 75.2 (70.1–79.7) | 77.2 (71.8–81.9) | 12.9 (9.4–17.3) | 13.7 (10.4–17.8) |
| South West | 662 | 82.8 (77.8–86.9) | 69.3 (64.1–74.0) | 74.3 (69.6–78.5) | 17.2 (13.1–22.2) | 16.4 (13.1–20.3) |

- **Zero-dose was higher in the North East (41.3%) and North West (44.5%)** than in the North Central zone and each of the three southern zones. All eight of these differences are statistically significant after adjustment for multiple comparisons.
- **North East and North West** did not differ significantly from each other.
- **South East and South West:** the zero-dose difference did not hold after full adjustment, so it is not reported as a confirmed difference.

All pairwise tests: [`07_zone_pair_tests.csv`](tables/07_zone_pair_tests.csv).

## Urban and rural areas

| Residence | Children surveyed (n) | Penta1 | Penta3 | MCV1 | Zero-dose | Dropout |
|---|---|---|---|---|---|---|
| Urban | 1,617 | 84.1 (80.6–87.0) | 72.7 (68.7–76.4) | 73.7 (69.8–77.3) | 15.9 (13.0–19.4) | 13.5 (11.2–16.2) |
| Rural | 3,965 | 62.5 (59.8–65.2) | 47.5 (44.9–50.1) | 52.8 (50.2–55.3) | 37.5 (34.8–40.2) | 24.1 (21.9–26.5) |

## Household wealth

| Wealth quintile | Children surveyed (n) | Penta1 | Penta3 | MCV1 | Zero-dose | Dropout |
|---|---|---|---|---|---|---|
| Poorest | 1,508 | 51.5 (47.3–55.7) | 38.7 (34.8–42.8) | 44.3 (40.5–48.2) | 48.5 (44.3–52.7) | 25.1 (21.0–29.7) |
| Second | 1,382 | 60.3 (56.2–64.2) | 44.1 (40.3–47.8) | 50.4 (46.4–54.4) | 39.7 (35.8–43.8) | 26.9 (23.3–30.9) |
| Middle | 1,168 | 74.3 (70.5–77.7) | 57.4 (53.5–61.3) | 61.2 (57.3–65.1) | 25.7 (22.3–29.5) | 22.7 (19.4–26.4) |
| Fourth | 886 | 83.6 (79.4–87.0) | 70.5 (65.7–74.9) | 69.7 (65.1–73.9) | 16.4 (13.0–20.6) | 15.6 (12.1–19.9) |
| Richest | 638 | 93.2 (90.3–95.3) | 84.6 (80.4–87.9) | 86.6 (82.7–89.7) | 6.8 (4.7–9.7) | 9.3 (6.8–12.5) |

## Mother's or caretaker's education

| Education | Children surveyed (n) | Penta1 | Penta3 | MCV1 | Zero-dose | Dropout |
|---|---|---|---|---|---|---|
| No education | 2,246 | 49.5 (46.2–52.8) | 36.2 (33.3–39.2) | 42.4 (39.3–45.6) | 50.5 (47.2–53.8) | 27.0 (23.7–30.7) |
| Primary | 895 | 69.2 (64.5–73.5) | 52.0 (47.1–57.0) | 52.9 (48.1–57.7) | 30.8 (26.5–35.5) | 24.8 (20.0–30.2) |
| Junior secondary | 445 | 75.8 (69.8–81.0) | 61.4 (55.2–67.2) | 59.3 (52.9–65.4) | 24.2 (19.0–30.2) | 19.1 (14.5–24.7) |
| Senior secondary | 1,522 | 87.6 (84.8–89.9) | 72.8 (69.3–76.0) | 76.5 (73.2–79.4) | 12.4 (10.1–15.2) | 16.9 (14.3–19.9) |
| Higher/tertiary | 472 | 96.5 (94.3–97.8) | 88.9 (84.7–92.1) | 92.0 (88.6–94.5) | 3.5 (2.2–5.7) | 7.8 (5.3–11.3) |
| Missing/DK | <25 | suppressed | suppressed | suppressed | suppressed | suppressed |

## How large are the gaps?

| Indicator | Comparison (A vs B) | A % | B % | Difference, pp (95% CI) | Ratio A/B (95% CI) |
|---|---|---|---|---|---|
| Zero-dose | Poorest vs Richest | 48.5 | 6.8 | 41.7 (36.7 to 46.7) | 7.12 (4.89–10.36) |
| Zero-dose | No education vs Higher/tertiary | 50.5 | 3.5 | 47.0 (43.2 to 50.7) | 14.31 (8.84–23.17) |
| Zero-dose | Rural vs Urban | 37.5 | 15.9 | 21.6 (17.3 to 25.9) | 2.36 (1.89–2.93) |
| Dropout | Poorest vs Richest | 25.1 | 9.3 | 15.8 (10.6 to 21.0) | 2.71 (1.91–3.84) |
| Dropout | No education vs Higher/tertiary | 27.0 | 7.8 | 19.2 (14.7 to 23.8) | 3.47 (2.33–5.16) |
| Dropout | Rural vs Urban | 24.1 | 13.5 | 10.6 (7.1 to 14.1) | 1.78 (1.44–2.20) |

Every gap in this table is statistically significant (Holm-adjusted p < 0.001).

- Wealth, education, residence and region overlap. This analysis does **not** estimate the separate effect of each one.
- The education and wealth gaps were **not** tested against each other, so neither is described as the larger.

## States

**This is not a ranking.** States are listed alphabetically, with the FCT last. No statistical comparison between states was made, and many intervals are wide, so states must not be ordered from this table.

| State | Children surveyed (n) | Penta1 | Penta3 | MCV1 | Zero-dose | Dropout |
|---|---|---|---|---|---|---|
| Abia | 92 | 88.2 (76.8–94.4) | 75.0 (63.3–83.8) | 74.9 (61.7–84.7) | 11.8 (5.6–23.2)† | 15.0 (7.9–26.7)† |
| Adamawa | 200 | 75.0 (65.4–82.6) | 53.9 (44.1–63.5) | 61.3 (52.0–69.8) | 25.0 (17.4–34.6) | 28.0 (20.1–37.7) |
| Akwa Ibom | 144 | 86.2 (75.3–92.7) | 73.1 (60.5–82.9) | 72.0 (58.0–82.7) | 13.8 (7.3–24.7)† | 15.1 (8.4–25.6) |
| Anambra § | 85 | 82.9 (45.6–96.6)‡ | 73.6 (43.9–90.9)‡ | 67.1 (42.0–85.1)‡ | 17.1 (3.4–54.4)†‡ | 11.2 (2.8–35.7)†‡ |
| Bauchi | 208 | 42.3 (29.6–56.2) | 31.3 (21.7–42.7) | 30.8 (22.5–40.7) | 57.7 (43.8–70.4) | 26.2 (17.1–37.8) |
| Bayelsa | 112 | 77.5 (64.0–86.9) | 70.2 (57.6–80.4) | 66.4 (53.9–77.0) | 22.5 (13.1–36.0) | 9.3 (4.2–19.2)† |
| Benue | 174 | 80.8 (64.8–90.5) | 62.8 (52.4–72.1) | 68.0 (56.6–77.6) | 19.2 (9.5–35.2)† | 23.3 (17.2–30.7) |
| Borno | 227 | 57.9 (42.6–71.9) | 30.1 (20.7–41.6) | 38.7 (26.2–52.8) | 42.1 (28.1–57.4) | 48.0 (34.1–62.3) |
| Cross River | 63 | 93.1 (69.0–98.8)‡ | 75.0 (61.9–84.7)‡ | 79.6 (57.8–91.7)‡ | 6.9 (1.2–31.0)†‡ | 19.4 (10.2–34.0)‡ |
| Delta | 97 | 81.0 (65.1–90.7) | 69.9 (55.6–81.2) | 73.2 (58.5–84.1) | 19.0 (9.3–34.9)† | 13.6 (6.7–25.8)† |
| Ebonyi § | 116 | 99.1 (96.3–99.8)‡ | 98.7 (95.0–99.7)‡ | 92.3 (67.8–98.6)‡ | 0.9 (0.2–3.7)†‡ | 0.4 (0.1–1.9)†‡ |
| Edo | 82 | 92.2 (78.1–97.5) | 82.7 (69.4–91.0) | 79.8 (66.4–88.7) | 7.8 (2.5–21.9)† | 10.3 (4.7–21.0)† |
| Ekiti | 63 | 95.5 (79.5–99.2) | 84.9 (72.2–92.4) | 94.5 (81.2–98.5) | 4.5 (0.8–20.5)† | 11.2 (5.2–22.2)†‡ |
| Enugu § | 93 | 98.5 (95.5–99.5)‡ | 90.8 (82.3–95.4)‡ | 79.6 (59.6–91.1)‡ | 1.5 (0.5–4.5)†‡ | 7.9 (3.5–16.8)†‡ |
| Gombe | 200 | 54.2 (43.2–64.9) | 38.0 (26.7–50.7) | 36.7 (26.4–48.4) | 45.8 (35.1–56.8) | 30.0 (19.1–43.7) |
| Imo § | 76 | 94.1 (82.5–98.2)‡ | 88.8 (73.5–95.8)‡ | 75.3 (54.3–88.7)‡ | 5.9 (1.8–17.5)†‡ | 5.6 (1.6–17.6)†‡ |
| Jigawa | 236 | 61.4 (52.9–69.4) | 48.8 (39.1–58.6) | 55.9 (47.0–64.5) | 38.6 (30.6–47.1) | 20.6 (10.9–35.5) |
| Kaduna | 223 | 72.6 (62.1–81.0) | 60.3 (48.6–70.9) | 56.7 (45.8–67.1) | 27.4 (19.0–37.9) | 16.9 (10.2–26.8) |
| Kano | 228 | 54.9 (45.0–64.5) | 42.4 (33.7–51.6) | 40.5 (31.0–50.7) | 45.1 (35.5–55.0) | 22.8 (15.6–32.0) |
| Katsina | 230 | 53.0 (41.9–63.7) | 41.2 (31.4–51.7) | 43.7 (34.6–53.3) | 47.0 (36.3–58.1) | 22.2 (14.6–32.3) |
| Kebbi | 222 | 59.5 (49.8–68.5) | 55.1 (45.4–64.5) | 63.2 (55.3–70.4) | 40.5 (31.5–50.2) | 7.4 (3.6–14.4)† |
| Kogi | 135 | 86.2 (74.7–92.9) | 63.2 (52.3–72.9) | 72.3 (63.3–79.8) | 13.8 (7.1–25.3)† | 26.7 (17.6–38.3) |
| Kwara | 166 | 66.3 (45.6–82.2) | 55.1 (37.7–71.4) | 64.2 (49.7–76.6) | 33.7 (17.8–54.4) | 16.8 (10.0–26.9) |
| Lagos | 156 | 92.4 (86.1–96.0) | 84.7 (77.2–90.0) | 86.3 (79.5–91.1) | 7.6 (4.0–13.9)† | 8.3 (4.6–14.7) |
| Nasarawa | 190 | 71.9 (60.9–80.8) | 54.0 (43.6–64.1) | 56.6 (46.1–66.6) | 28.1 (19.2–39.1) | 24.9 (18.0–33.5) |
| Niger | 208 | 62.1 (50.4–72.6) | 39.4 (28.9–50.9) | 54.6 (44.7–64.1) | 37.9 (27.4–49.6) | 36.6 (26.2–48.5) |
| Ogun | 119 | 66.7 (49.8–80.1) | 41.3 (30.1–53.4) | 56.0 (44.0–67.3) | 33.3 (19.9–50.2) | 38.1 (27.0–50.6) |
| Ondo | 117 | 73.4 (56.9–85.2) | 62.6 (46.8–76.1) | 66.0 (51.8–77.8) | 26.6 (14.8–43.1) | 14.7 (8.8–23.7) |
| Osun | 99 | 91.4 (84.9–95.3) | 81.5 (71.2–88.7) | 80.4 (69.3–88.2) | 8.6 (4.7–15.1) | 10.8 (5.1–21.5)† |
| Oyo | 108 | 75.6 (62.5–85.2) | 56.9 (44.6–68.4) | 61.1 (47.1–73.5) | 24.4 (14.8–37.5) | 24.8 (16.8–34.9) |
| Plateau | 170 | 80.0 (69.1–87.8) | 65.4 (53.3–75.8) | 70.3 (59.5–79.2) | 20.0 (12.2–30.9) | 18.3 (11.3–28.3) |
| Rivers | 97 | 89.6 (81.1–94.6) | 78.1 (66.7–86.3) | 84.6 (74.1–91.3) | 10.4 (5.4–18.9)† | 12.9 (7.0–22.6) |
| Sokoto | 128 | 28.8 (18.4–42.1) | 11.5 (6.2–20.4) | 19.1 (10.3–32.8) | 71.2 (57.9–81.6) | (60.1 (44.7–73.7))‡ |
| Taraba | 155 | 71.5 (60.3–80.5) | 52.4 (42.4–62.2) | 65.4 (57.1–72.8) | 28.5 (19.5–39.7) | 26.7 (18.7–36.5) |
| Yobe | 295 | 73.8 (61.1–83.5) | 64.2 (50.1–76.2) | 71.3 (60.6–80.1) | 26.2 (16.5–38.9) | 13.0 (7.1–22.5) |
| Zamfara | 167 | 45.0 (35.2–55.1) | 24.8 (18.0–33.2) | 46.0 (35.6–56.7) | 55.0 (44.9–64.8) | 44.9 (33.4–56.9) |
| FCT | 101 | 90.5 (78.7–96.1) | 79.6 (65.5–88.9) | 89.5 (79.6–94.9) | 9.5 (3.9–21.3)† | 12.1 (4.4–29.1)† |

## Data files
Aggregate estimates only. Values are rounded once, to one decimal place (standard errors and ratios to two), from the validated outputs.

| File | Contents |
|---|---|
| [`01_national_indicators.csv`](tables/01_national_indicators.csv) | All national indicators, with the published survey value where one exists |
| [`02_national_sensitivity.csv`](tables/02_national_sensitivity.csv) | Zero-dose and dropout under alternative definitions |
| [`03_equity_groups.csv`](tables/03_equity_groups.csv) | Five indicators by zone, residence, wealth and education |
| [`04_states.csv`](tables/04_states.csv) | Five indicators for the 36 states and the FCT |
| [`05_vaccination_pathway.csv`](tables/05_vaccination_pathway.csv) | Zero-dose, started but not completed, and completed |
| [`06_equity_gap_tests.csv`](tables/06_equity_gap_tests.csv) | Tests for wealth, education and residence gaps |
| [`07_zone_pair_tests.csv`](tables/07_zone_pair_tests.csv) | All 75 zone-by-zone tests |
| [`08_overall_group_tests.csv`](tables/08_overall_group_tests.csv) | Overall tests across all groups |

### Disclosure safeguards
- Estimates based on fewer than 25 children are suppressed, and those based on 25–49 are flagged.
- State dropout sample sizes are given as a range (`25-49` or `50+`). Exact figures could reveal very small numbers of children by subtraction.
- Unknown-status counts below national level and cluster-level details are left out.
- No individual or household records are included.

## Source and citation
- **Data:** National Bureau of Statistics (NBS) and United Nations Children's Fund (UNICEF), Nigeria Multiple Indicator Cluster Survey 2021 (MICS6) with the National Immunization Coverage Survey (NICS) supplement. Analysis by Fortune Ireotoi.
- **Published comparison values:** NBS and UNICEF. August, 2022. *Multiple Indicator Cluster Survey 2021, Survey Findings Report.* Abuja, Nigeria. Table TC.1.1.
- **Disclaimer:** the data producers bear no responsibility for this analysis or its interpretations.
