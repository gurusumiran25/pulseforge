# M88 core DAX measure definitions

Authoring source; create these as individual measures in Power BI. Requires M87 relationships and numeric flags.

```dax
Events = COUNTROWS(FactEvent)
Sessions = COUNTROWS(FactSession)
Customers = DISTINCTCOUNT(FactEvent[user_id])
Product View Sessions = SUM(FactSession[viewed_product])
Cart Sessions = SUM(FactSession[added_to_cart])
Checkout Sessions = SUM(FactSession[started_checkout])
Paid Sessions = SUM(FactSession[completed_payment])
Purchase Conversion = DIVIDE([Paid Sessions], [Sessions])
Cart Addition Rate = DIVIDE([Cart Sessions], [Sessions])
Checkout Rate = DIVIDE([Checkout Sessions], [Sessions])
Successful Payments = CALCULATE(COUNTROWS(FactEvent), FactEvent[event_name] = "payment_succeeded")
Failed Payments = CALCULATE(COUNTROWS(FactEvent), FactEvent[event_name] = "payment_failed")
Payment Failure Rate = DIVIDE([Failed Payments], [Failed Payments] + [Successful Payments])
Gross Revenue = IF(HASONEVALUE(DimCurrency[currency]), COALESCE(CALCULATE(SUM(FactPayment[amount]), FactPayment[event_name] = "payment_succeeded"), 0))
Refund Amount = IF(HASONEVALUE(DimCurrency[currency]), COALESCE(CALCULATE(SUM(FactPayment[amount]), FactPayment[event_name] = "order_refunded"), 0))
Net Revenue = IF(HASONEVALUE(DimCurrency[currency]), COALESCE([Gross Revenue],0) - COALESCE([Refund Amount],0))
Product Views = COUNTROWS(FactProductView)
Product Viewers = DISTINCTCOUNT(FactProductView[user_id])
Product Viewing Sessions = DISTINCTCOUNT(FactProductView[session_id])
Active Customer Days = COUNTROWS(FactDailyUser)
Duplicate Events = COALESCE(COUNTROWS(FactEvent) - DISTINCTCOUNT(FactEvent[event_id]), 0)
Missing Event Fields = COALESCE(SUMX(FactEvent, INT(ISBLANK(FactEvent[event_id])) + INT(ISBLANK(FactEvent[session_id])) + INT(ISBLANK(FactEvent[user_id])) + INT(ISBLANK(FactEvent[event_name])) + INT(ISBLANK(FactEvent[event_time_utc])) + INT(ISBLANK(FactEvent[date_utc]))), 0)
Orphan Event Sessions = COALESCE(COUNTROWS(EXCEPT(SELECTCOLUMNS(FactEvent, "SessionKey", FactEvent[session_id]), SELECTCOLUMNS(ALL(FactSession), "SessionKey", FactSession[session_id]))), 0)
Orphan Event Customers = COALESCE(COUNTROWS(EXCEPT(SELECTCOLUMNS(FactEvent, "CustomerKey", FactEvent[user_id]), SELECTCOLUMNS(ALLNOBLANKROW(DimCustomer), "CustomerKey", DimCustomer[user_id]))), 0)
Orphan Event Dates = COALESCE(COUNTROWS(EXCEPT(SELECTCOLUMNS(FactEvent, "DateKey", FactEvent[date_utc]), SELECTCOLUMNS(ALLNOBLANKROW(DimDate), "DateKey", DimDate[date_utc]))), 0)
Latest Event UTC = CALCULATE(MAX(FactEvent[event_time_utc]), REMOVEFILTERS())
Event Age Hours = IF(NOT ISBLANK([Latest Event UTC]), (UTCNOW() - [Latest Event UTC]) * 24)
Event Quality Status = IF([Events] > 0 && [Duplicate Events] + [Missing Event Fields] + [Orphan Event Sessions] + [Orphan Event Customers] + [Orphan Event Dates] = 0 && NOT ISBLANK([Event Age Hours]) && [Event Age Hours] >= 0 && [Event Age Hours] <= 48, "PASS", "FAIL")
```

Format rates as percentages. Display selected currency alongside amounts; never sum currencies. Session conversion is observed session-level completion, not ordered funnel attribution. Product measures respond to product filters; general session and revenue measures do not. Event date and session-start date have distinct semantics. Customer counts represent the selected observation window.

Native DAX engine execution and parity tests are pending. Retention and RFM require separate cohort and customer-window definitions.
