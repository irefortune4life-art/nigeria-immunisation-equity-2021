# 7. Dashboard user guide

[← Back to README](../README.md) · [Page-by-page guide](../dashboard/page_guide.md)

This guide explains how to read the seven-page Power BI dashboard. Screenshots of all seven pages are in the [dashboard overview](../dashboard/README.md). The interactive file is not included, so the notes on selectors and clicking describe the original Power BI version.

## Four rules for every page
1. **The data are from 2021.** They describe the survey period, not current coverage.
2. **Estimates and tests were calculated before import.** Power BI only displays them. Sample sizes, cluster counts and the NICS share of a state's sample are descriptive values, not estimates.
3. **Each percentage uses the denominator stated for its indicator.** It is a survey-weighted proportion, not a number of children.
4. **Differences are descriptive associations, not evidence of cause.**

## Navigating
- **Pages:** tabs at the bottom. Pages 2–7 are tall pages that scroll as a whole.
- **Selectors:** Pages 4 and 5 have an indicator selector; Page 7 has a state selector. Choose one item at a time.
- **Clicking a bar or row:**
  - on Pages 1, 3, 4, 5 and 6, it highlights the item but does not change other visuals;
  - on Page 2, it filters the two tables to that indicator.
- **Error bars:** the thin line across each bar is the 95% confidence interval.

## Reading the labels
| Label | Meaning |
|---|---|
| `x% (95% CI a–b)` | Estimate with its design-based 95% confidence interval |
| `(point estimate only, no CI)` | A sensitivity check without a design-based interval; for comparison only |
| `Suppressed (n<25)` | Fewer than 25 children; not shown. **Not zero** |
| Amber bar / "Interpret with caution" | Relative SE > 30%, effective sample < 50, or concentrated sampling weights |
| `WEIGHT-CONCENTRATION WARNING` | Ebonyi, Anambra, Imo, Enugu: estimates rest on few clusters and are unstable |
| `Significant (Holm-adjusted)` | Difference confirmed by a design-based test adjusted for multiple comparisons |
| `NOT ROBUST - not a confirmed difference` | Significant only before the full adjustment |
| `Not significant` | No confirmed difference |

**Never judge significance from whether confidence intervals overlap.**

## Things the dashboard deliberately does not do
- Rank states, or label any state "best" or "worst".
- Add up or average percentages.
- Convert percentages into numbers of children.
- Show state-by-wealth or state-by-education tables.
