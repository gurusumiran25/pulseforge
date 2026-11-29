"""Candidate PBIR source generation; native schema/engine acceptance is pending."""
import json
from pathlib import Path
from services.analytics.bi_tmdl import ROOT

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"


def projection(table, name, measure=False):
    kind = "Measure" if measure else "Column"
    return {"field": {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}},
            "queryRef": table + "." + name, "nativeQueryRef": name}


def literal(value):
    return {"expr": {"Literal": {"Value": value}}}


def visual_source(name, kind, position, roles, title):
    document = {"$schema": SCHEMA + "visualContainer/2.0.0/schema.json",
            "name": name, "position": position,
            "visual": {"visualType": kind, "query": {"queryState": {
                role: {"projections": values} for role, values in roles.items() if values
            }}, "drillFilterOtherVisuals": True,
            "visualContainerObjects": {
                "title": [{"properties": {"show": literal("true"),
                    "text": literal("'" + title.replace("'", "''") + "'"),
                    "fontSize": literal("12D")}}],
                "background": [{"properties": {"show": literal("true"),
                    "transparency": literal("0D")}}]
            }}}
    if kind == "slicer" and title == "Currency":
        document["visual"]["objects"] = {
            "selection": [{"properties": {"singleSelect": literal("true"),
                "selectAllCheckboxEnabled": literal("false")}}]
        }
    if kind == "cardVisual":
        for measure in roles.get("Data", []):
            if measure["nativeQueryRef"] == "Session Growth":
                cases = [
                    {"Condition": {"Comparison": {"ComparisonKind": op,
                        "Left": measure["field"], "Right": {"Literal": {"Value": "0D"}}}},
                     "Value": {"Literal": {"Value": "'" + color + "'"}}}
                    for op, color in [(1, "#15803D"), (3, "#B91C1C")]
                ]
                expr = {"Conditional": {"Cases": cases,
                    "DefaultValue": {"Literal": {"Value": "'#64748B'"}}}}
                document["visual"].setdefault("objects", {})["calloutValue"] = [{
                    "selector": {"metadata": measure["queryRef"]},
                    "properties": {"color": {"solid": {"color": {"expr": expr}}}}
                }]
    if kind == "cardVisual":
        exceptions = {"Duplicate Events", "Missing Event Fields", "Orphan Event Sessions",
                      "Orphan Event Customers", "Orphan Event Dates"}
        for measure in roles.get("Data", []):
            metric = measure["nativeQueryRef"]
            if metric not in exceptions and metric != "Event Quality Status":
                continue
            target = "'PASS'" if metric == "Event Quality Status" else "0D"
            expr = {"Conditional": {"Cases": [{
                "Condition": {"Comparison": {"ComparisonKind": 0,
                    "Left": measure["field"], "Right": {"Literal": {"Value": target}}}},
                "Value": {"Literal": {"Value": "'#15803D'"}}
            }], "DefaultValue": {"Literal": {"Value": "'#B91C1C'"}}}}
            document["visual"].setdefault("objects", {}).setdefault("calloutValue", []).append({
                "selector": {"metadata": measure["queryRef"]},
                "properties": {"color": {"solid": {"color": {"expr": expr}}}}
            })
    return document


def report_sources(root=ROOT):
    root = Path(root)
    spec = json.loads((root / "powerbi/report/report_spec.json").read_text())
    layout = json.loads((root / "powerbi/report/navigation_layout.json").read_text())
    positions = {p["id"]: p for p in layout["pages"]}
    files = {}
    def put(path, obj):
        files[path] = json.dumps(obj, indent=2) + "\n"
    put("version.json", {"$schema": SCHEMA + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    put("report.json", {"$schema": SCHEMA + "report/2.0.0/schema.json", "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "2.0.0", "type": "SharedResources"}, "customTheme": {"name": "PulseForge.theme.json", "reportVersionAtImport": "2.0.0", "type": "RegisteredResources"}}, "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "PulseForge.theme.json", "path": "PulseForge.theme.json", "type": "CustomTheme"}]}]})
    titles = {
        "executive": ["Executive KPIs", "Sessions over time", "Observed funnel stages", "Net revenue over time"],
        "journey": ["Journey KPIs", "Observed funnel stages", "Purchase conversion trend", "Events by type"],
        "payments": ["Payment KPIs", "Payment outcomes", "Revenue and refunds"],
        "customers": ["Customer KPIs", "Day 1 observed cohort retention", "Customer RFM", "Daily active customers"],
        "products": ["Product KPIs", "Views by category", "Views by product", "Product views over time"],
        "quality": ["Event health and freshness", "Daily event volume", "Integrity exceptions", "Latest event (UTC)"],
        "insights": ["Growth KPIs", "Current versus prior sessions", "Rolling seven-day sessions"],
    }
    ids = [p["id"] for p in spec["pages"]]
    put("pages/pages.json", {"$schema": SCHEMA + "pagesMetadata/1.0.0/schema.json", "pageOrder": ids, "activePageName": ids[0]})
    for page in spec["pages"]:
        pid = page["id"]
        prefix = "pages/" + pid + "/"
        page_document = {"$schema": SCHEMA + "page/2.0.0/schema.json", "name": pid,
            "displayName": page["title"], "displayOption": "FitToPage", **spec["canvas"]}
        if pid in {item["target"] for item in layout["drillthrough"]}:
            page_document["pageBinding"] = {
                "name": pid + "Drillthrough",
                "type": "Drillthrough",
                "parameters": [{"name": "Date", "boundFilter": "DrillthroughDate"}]
            }
            page_document["filterConfig"] = {"filters": [{
                "name": "DrillthroughDate",
                "field": projection("DimDate", "date_utc")["field"],
                "type": "Categorical"
            }]}
        put(prefix + "page.json", page_document)
        for pos in positions[pid]["visuals"]:
            i = pos["index"]
            v = page["visuals"][i]
            fields = [projection(*f.split(".", 1)) for f in v["fields"]]
            measures = [projection("FactEvent", m, True) for m in v["measures"]]
            kind = v["type"]
            if kind == "matrix":
                native, roles = "pivotTable", {"Rows": fields[:1], "Columns": fields[1:], "Values": measures}
            elif kind == "table":
                native, roles = "tableEx", {"Values": fields + measures}
            elif kind == "cards":
                native, roles = "cardVisual", {"Data": measures}
            elif kind == "funnel":
                native, roles = "funnel", {"Y": measures}
            elif not fields:
                native, roles = "clusteredBarChart", {"Y": measures}
            else:
                native = {"line": "lineChart", "bar": "clusteredBarChart"}[kind]
                roles = {"Category": fields, "Y": measures}
            name = "visual" + str(i)
            geometry = {k: pos[k] for k in ("x", "y", "width", "height")}
            put(prefix + "visuals/" + name + "/visual.json", visual_source(name, native, {**geometry, "z": i, "tabOrder": i}, roles, titles[pid][i]))
        for j, field in enumerate([spec["dateSlicer"]] + (["DimCurrency.currency"] if page.get("currency") else [])):
            name = "slicer" + str(j)
            put(prefix + "visuals/" + name + "/visual.json", visual_source(name, "slicer",
                {"x": 24 + 420*j, "y": 8, "width": 400, "height": 72, "z": 10+j, "tabOrder": 10+j},
                {"Values": [projection(*field.split(".", 1))]}, "Date range" if j == 0 else "Currency"))
        name = "pageNavigator"
        put(prefix + "visuals/" + name + "/visual.json", visual_source(
            name, "pageNavigator",
            {"x": 864, "y": 8, "width": 392, "height": 72, "z": 20, "tabOrder": 20},
            {}, "Report pages"))
    return files
