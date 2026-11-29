# Date intelligence and observed cohort retention

Create a contiguous DimDate query by replacing its import expression with:

```powerquery
let
    Source = LoadSnapshotTable("DimDate.csv", {{"date_utc", type date}}),
    Start = List.Min(Source[date_utc]),
    Finish = List.Max(Source[date_utc]),
    Dates = List.Dates(Start, Duration.Days(Finish-Start)+1, #duration(1,0,0,0)),
    Result = Table.TransformColumnTypes(Table.FromList(Dates, Splitter.SplitByNothing(), {"date_utc"}), {{"date_utc", type date}})
in Result
```

Mark DimDate as the date table. Create each measure separately.

```dax
Daily Active Customers = DISTINCTCOUNT(FactDailyUser[user_id])
Rolling 7 Day Sessions = 
    VAR WindowEndDate = MAX(DimDate[date_utc])
    VAR WindowStartDate = WindowEndDate - 6
    RETURN IF(WindowStartDate >= CALCULATE(MIN(DimDate[date_utc]), REMOVEFILTERS(DimDate)),
        DIVIDE(CALCULATE([Sessions], REMOVEFILTERS(DimDate), DATESBETWEEN(DimDate[date_utc], WindowStartDate, WindowEndDate)), 7))
Prior Window Sessions =
    VAR WindowStartDate = MIN(DimDate[date_utc])
    VAR WindowEndDate = MAX(DimDate[date_utc])
    VAR Days = DATEDIFF(WindowStartDate, WindowEndDate, DAY)+1
    RETURN IF(COUNTROWS(VALUES(DimDate[date_utc])) = Days && WindowStartDate-Days >= CALCULATE(MIN(DimDate[date_utc]), REMOVEFILTERS(DimDate)),
        CALCULATE([Sessions], REMOVEFILTERS(DimDate), DATESBETWEEN(DimDate[date_utc], WindowStartDate-Days, WindowStartDate-1)))
Session Growth = DIVIDE([Sessions]-[Prior Window Sessions], [Prior Window Sessions])
```

Cohort retention: create disconnected CohortDay table using GENERATESERIES(1,7,1). Select exactly one cohort date using DimDate. The runtime-safe report uses day 1 by default; an explicit single CohortDay offset can override it. First observed activity within the snapshot defines membership, not acquisition. Suppress immature cohorts.

```dax
Observed Cohort Retention =
    VAR C = SELECTEDVALUE(DimDate[date_utc])
    VAR N = SELECTEDVALUE(CohortDay[Value], 1)
    VAR SnapshotEndDate = CALCULATE(MAX(DimDate[date_utc]), REMOVEFILTERS(DimDate))
    VAR CohortCustomerSet = FILTER(VALUES(DimCustomer[user_id]),
        CALCULATE(MIN(FactDailyUser[date_utc]), REMOVEFILTERS(DimDate)) = C)
    VAR ReturningCustomerSet = FILTER(CohortCustomerSet,
        CALCULATE(COUNTROWS(FactDailyUser), REMOVEFILTERS(DimDate), DimDate[date_utc] = C+N) > 0)
    RETURN IF(NOT ISBLANK(C) && NOT ISBLANK(N) && C+N <= SnapshotEndDate, DIVIDE(COUNTROWS(ReturningCustomerSet), COUNTROWS(CohortCustomerSet)))
```

Native engine tests pending. A missing activity date is treated as zero only within a verified complete snapshot. Use cohort offsets 1, 3 and 7 for report cards.
