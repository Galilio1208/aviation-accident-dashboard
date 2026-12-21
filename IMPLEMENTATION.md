# Aviation safety file review plan

**Decision owner** · Safety review lead<br>
**Current action** · Use a stratified historical case review. Keep recent safety policy decisions separate until suitable exposure data and injury fields can be reconciled.

Under a 100-file capacity assumption, allocating by recorded severe case counts gives **22 cruise, 22 takeoff and 21 maneuvering files**. These three phases account for 5,776 of 8,952 reported severe accidents in the selected 1982–2000 cohort. Three additional slots go to records without a usable phase. A workload study should instead select the all-accident allocation.

[Review sample planner](dashboard.html) · [Primary results](outputs/phase_review.csv) · [2001–2007 coverage check](outputs/coverage_check.csv)

## Business requirements

| ID | Requirement | Accountable role | Sign-off condition |
| --- | --- | --- | --- |
| A1 | Identify one review unit per event | Data steward | Reconcile all five Excel pivots and set aside IDs spanning dates or investigation types |
| A2 | Compare reported accident volume with injury severity | Safety analyst | Keep unresolved outcomes and unassigned phases visible |
| A3 | Fit a proposed workload into a fixed review capacity | Review coordinator | Integer allocations sum to the requested capacity and never exceed available files |
| A4 | Prevent invalid recent-period comparisons | Safety review lead | Disable case allocation for the sparse later cohort. Require aligned exposure before reporting risk per flight |

The roles and allocation rules are proposed for a review exercise. The dashboard contains only aggregates. It does not assign investigators or select individual files.

## Data architecture

```mermaid
flowchart LR
    X["Excel Data and KPI sheets"] --> R["Reconcile cached pivot totals"]
    R --> K["Group by event ID"]
    K --> Q["Set aside conflicting keys"]
    K --> C["One consistent event record"]
    C --> P["US personal flight accidents"]
    P --> H["1982 to 2000 and two subperiods"]
    P --> L["2001 to 2007 coverage only"]
    H --> S["Phase counts and severity bounds"]
    L --> S
    S --> D["Offline sample planner"]
```

The [audit](review.py) tests ID consistency before selecting cases. An ID must have a single incident date and investigation type. Country and purpose must agree across all rows for that ID. Repeated injury counts contribute once only when complete and consistent. A positive, consistent serious or fatal count establishes a severe outcome. Missing evidence on either field otherwise leaves the outcome unresolved. Missing or inconsistent phases and the labels Unknown and Other become Unassigned.

## Review process

```mermaid
flowchart TD
    A["Choose review objective and period"] --> B{"Is the period eligible?"}
    B -->|No| C["Inspect missingness and request original reports"]
    B -->|Yes| D["Set the number of files"]
    D --> E["Allocate proportionally across phases"]
    E --> F["Check uncertainty bounds and unassigned cases"]
    F --> G["Draw random files within each eligible group"]
    G --> H["Review coding and report recurring issues"]
```

For each phase, multiply its share of the chosen pool by capacity. Allocate the integer part first. Give remaining slots to the largest fractional remainders with alphabetical tie-breaking. The planner accepts 25 to 250 slots in steps of five. A small phase can receive zero. A mandatory minimum sample per phase would require a different design.

## Data quality and user acceptance

| Check | Result or expected behavior |
| --- | --- |
| Dashboard count | 88,889 records include incidents and repeated rows. The workbook has 84,468 distinct IDs |
| Conflicting keys | Exclude 28 IDs covering 3,537 rows. The remaining 84,440 IDs include 910 with multiple rows |
| Outcome integrity | The core cohort has 27,139 accident IDs, 8,952 recorded severe, 76 unresolved outcomes and 423 unassigned phases |
| Sensitivity | Assigning unknown phases adversely to one group at a time leaves maneuvering at or above 67.2% severe and landing at or below 11.8% |
| Historical split | The two non-overlapping subperiods contain 16,259 and 10,880 IDs. Their counts sum to the primary cohort |
| Coverage check | Select 2001–2007. Of 7,558 records, 5,122 have unresolved outcomes. Controls for capacity and allocation are disabled |
| Review capacity | Reset and switch between severe and all-accident allocation. Both return exactly 100 files |

Run `python review.py` to regenerate the evidence. Run `python refresh_dashboard.py` to embed the aggregate files, then `python refresh_dashboard.py --check` and `python -m unittest -v`. The [yearly coverage file](outputs/yearly_coverage.csv) shows that every workbook row from 2008 onward lacks flight phase.

## Staged delivery

1. **Resolve identifiers.** The steward obtains the original event keys, aircraft-to-event links and reporting definitions. Investigate the 28 quarantined IDs, which span unrelated dates. Keep unmatched records separate.
2. **Validate the sample.** The coordinator confirms each selected case is retrievable, uses a recorded random seed within each phase and logs replacements. A second reviewer checks phase and injury coding. Report disagreements and revise the assignment logic before scaling.
3. **Extend the time window.** Obtain recent personal-flight reports and exposure by phase for the same country, period and aircraft scope. Reassess missingness and severity bounds before permitting another cohort. Use compatible exposure units for each comparison.

**Limits.** These are shares of reported historical accidents. A case count cannot establish an accident rate per departure or flight hour. The later period has overlapping severity bounds and cannot support the same ranking. No deployment, safety improvement or present-day risk estimate is claimed.
