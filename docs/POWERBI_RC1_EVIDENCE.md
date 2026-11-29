# Power BI v1.1.0 release candidate evidence

Validated source commit: c189537315cb89b8b0600b74b1f0ce382a145f0a.

- 20 observed CI runs passed on this exact commit.
- 7 pages, 42 authored measures, 10 semantic tables, 12 relationships, 43 visual containers.
- [M92 acceptance](https://github.com/gurusumiran25/pulseforge/actions/runs/46276632635): three-day and fourteen-day fixtures, independent quality and KPI evidence.
- [Native TOM](https://github.com/gurusumiran25/pulseforge/actions/runs/46276632637): TMDL deserialization and expression roundtrip, not DAX evaluation.
- [Native source](https://github.com/gurusumiran25/pulseforge/actions/runs/46276632612): generated report schema checks.
- [Security](https://github.com/gurusumiran25/pulseforge/actions/runs/46276632764): tracked content scan.

## Outstanding release gates

Earlier Desktop inspection covered all seven pages before the quality and layout upgrades. Latest native rendering, quality measure execution, fourteen-day growth parity, slicer/drillthrough behavior and screenshots remain unverified. Historical fixture freshness uses a fixed reference clock in Python but live UTC in DAX; do not expect identical freshness at a later Desktop opening.

Production publication, immutable snapshot parameter orchestration and Power BI Service refresh require separate evidence. No claim of Service deployment or refresh certification is made. Do not publish v1.1.0 as fully certified until these gates are resolved or explicitly excluded from scope.
