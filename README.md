# Aviation safety in Excel

**Saurabh Malik** · [Analytics portfolio](https://github.com/Galilio1208/ecommerce-dashboard/tree/main/portfolio) · [MRI capacity planning](https://github.com/Galilio1208/ecommerce-dashboard/tree/main/portfolio/hospital-capacity-review) · [Grid peak response](https://github.com/Galilio1208/ecommerce-dashboard/tree/main/portfolio/grid-peak-planning)

[Excel dashboard](Aviation_Dashboard.xlsx) · [Project report](docs/Aviation_Accident_Dashboard_Project_Overview.pdf) · [KPI cards](Images/kpi-cards.png) · [Filter controls](Images/filters.png)

## What does the accident count measure?

The dashboard's first card shows **88,889**. Its pivot table counts populated `Event.Id` rows. The data sheet contains **84,468 distinct event identifiers**, including records classified as incidents. That distinction changes how a safety team should interpret the dashboard.

| Workbook check | Count |
| --- | ---: |
| Rows classified as Accident | 85,015 |
| Rows classified as Incident | 3,874 |
| Rows beyond one per event ID | 4,421 |

For an accident-only overview, filter `Investigation.Type` first and then count distinct event IDs. Inspect repeated identifiers before combining injury totals. Several records may describe different aircraft associated with one event.

![Excel dashboard showing event counts, injuries, flight purpose, damage and phase](Images/dashboard-overview.png)

## Where to investigate

Landing and takeoff stand out in the phase-of-flight chart. Compare them within the same time period, aircraft category, flight purpose and country. Review records with missing phase information before ranking causes.

Use these counts to choose records for review. Comparing safety rates across locations requires a matching exposure measure such as departures, landings or flight hours. Higher traffic alone can increase a location's incident count.

## Using the workbook

Open the dashboard in Excel, clear the timeline and slicers, and note the starting totals. Change one filter at a time. The supporting sheets contain pivot tables for location, year, flight purpose, flight phase, damage and injury counts. To reproduce the row checks, use the Data sheet and compare a count of Event.Id with its distinct count in the Excel Data Model.
