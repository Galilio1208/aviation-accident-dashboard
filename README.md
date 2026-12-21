# Aviation safety review | Accident volume and injury severity

[Interactive case study](https://galilio1208.github.io/Galilio1208/cases/aviation.html) · [2-minute walkthrough](https://galilio1208.github.io/Galilio1208/cases/aviation.html#film) · [Offline dashboard](dashboard.html) · [Implementation plan and acceptance tests](IMPLEMENTATION.md)

[![Verify analysis](https://github.com/Galilio1208/aviation-accident-dashboard/actions/workflows/analysis.yml/badge.svg?branch=main)](https://github.com/Galilio1208/aviation-accident-dashboard/actions/workflows/analysis.yml) · [Portfolio](https://galilio1208.github.io/Galilio1208/)

**Saurabh Malik** · [GitHub profile](https://github.com/Galilio1208) · [Excel dashboard](Aviation_Dashboard.xlsx) · [Review code](review.py) · [Phase results](outputs/phase_review.csv)

**Which historical cases should a safety team review first?** Landing accounted for the most reported accidents in this sample (6,931). Maneuvering accounted for fewer (2,692), yet 1,888 involved a recorded fatal or serious injury, compared with 520 on landing.

For a review focused on severe outcomes, sample maneuvering, cruise and takeoff cases together. They account for **5,776 of 8,952 severe accidents** in the review, including 306 unassigned severe cases in the denominator. Keep landing in a separate review of high-volume events. Any present-day intervention would need newer data and exposure measures such as flight hours or departures.

![Comparison of accident counts and severe shares by flight phase. Landing leads volume and maneuvering leads severe share among assigned phases.](outputs/phase_review.svg)

## Explore the decision

Set **100 review slots** and allocate by recorded severe cases. Cruise, takeoff and maneuvering receive 65 slots together. Switch to [2001–2007](outputs/coverage_check.csv) to see why 5,122 unresolved outcomes among 7,558 cases prevent extending the sample plan.

Download the HTML file and open it locally to use the dashboard offline. Run `python refresh_dashboard.py` after rebuilding the analysis, then `python refresh_dashboard.py --check` and `python -m unittest -v` to verify the report.

## Which records qualify?

The analysis covers **27,139 accident IDs** from U.S. personal flights in 1982–2000. Sustained coverage begins in 1982. Fatal injury counts are populated on 2,129 of 2,220 rows in 2000 and only 425 of 2,063 in 2001. Every row from 2008 onward lacks flight phase. Blank, conflicting, Unknown and Other phase labels remain unassigned. The [annual coverage audit](outputs/yearly_coverage.csv) shows why the full workbook cannot support this comparison.

Each ID must have one date and investigation type. Country and flight purpose must agree across all associated rows. An accident counts once as severe if a consistent fatal or serious injury count is positive. If neither is positive and either is missing or inconsistent, the outcome stays unresolved. The plotted shares use all accident IDs in each phase as the denominator. They describe reported cases and cannot establish risk per flight or causation.

**Sensitivity check.** The maneuvering share exceeded the landing share in both 1982–1991 and 1992–2000. Across the full period, 76 IDs had unresolved severity and 423 had no usable phase. Even assigning all 306 severe unassigned cases to landing and treating its 27 unresolved outcomes as severe raises its share only to **11.8%**. Assigning all 117 remaining unassigned cases to maneuvering lowers its share to **67.2%**. The [results](outputs/phase_review.csv) include outcome-only bounds and separate phase reassignment bounds for each period.

## Reconciling the Excel dashboard

| Check | What it means |
| --- | --- |
| 88,889 rows | The first pivot counts populated IDs, including 85,015 accident rows and 3,874 incident rows. |
| 84,468 distinct IDs | A distinct count still merges unrelated records. Just 12 IDs appear across 1,607 rows from 2022. |
| 28 IDs spanning multiple dates | The analysis sets aside all 3,537 affected rows before applying filters. Review these keys against source records before any longitudinal reporting. |
| 84,440 remaining IDs | Of these, 910 occur on multiple rows. The analysis uses one record per ID as a working assumption. |

The dashboard sums **50,201 fatal injuries** across rows. Quarantined rows contribute 1,377. Counting repeated, consistent values once per remaining ID removes another 1,598, leaving 47,226 recorded fatalities under that assumption. Missing fatal counts on 11,267 remaining IDs and uncertainty about the original reporting unit prevent treating this as a definitive death toll.

[Scope reconciliation](outputs/scope.csv) · [Quarantined keys](outputs/quarantined_ids.csv) · [All four injury and uninjured measures](outputs/injury_bridge.csv)

## Reproduce the analysis

Use Python 3.12 in a virtual environment from this directory.

```sh
python -m pip install -r requirements.txt
python review.py
python -m unittest -v
```

The script reads the existing Data and KPI sheets, checks all five cached pivot totals, and rebuilds the CSV files and SVG. The Excel reader may warn about unsupported slicers. It never saves the workbook. The supplied workbook is the source for this analysis. Its upstream extract and transformations have not been independently verified.

<details>
<summary>Original Excel dashboard and supporting report</summary>

Open the workbook in Excel and clear the timeline and slicers to reproduce the original row totals.

![Original Excel dashboard](Images/dashboard-overview.png)

[Project report](docs/Aviation_Accident_Dashboard_Project_Overview.pdf) · [KPI cards](Images/kpi-cards.png) · [Filter controls](Images/filters.png)

</details>
