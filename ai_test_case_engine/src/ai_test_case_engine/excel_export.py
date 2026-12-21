
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from pathlib import Path

HEAD = "17365D"
def style_sheet(ws):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=HEAD)
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[1].height = 30
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        max_len = max([len(str(c.value or "")) for c in col[:100]] + [12])
        ws.column_dimensions[letter].width = min(max(max_len + 2, 14), 48)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")

def add_sheet(wb, name, headers, rows):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for row in rows: ws.append(row)
    style_sheet(ws)
    if rows:
        ref = f"A1:{get_column_letter(len(headers))}{len(rows)+1}"
        tab = Table(displayName=("T" + "".join(x for x in name if x.isalnum()))[:25], ref=ref)
        tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True, showColumnStripes=False)
        ws.add_table(tab)
    return ws

def export_workbook(path, data):
    wb = Workbook()
    ws = wb.active
    ws.title = "Dashboard"
    ws.append(["AI Test Case Generation Summary","Value"])
    cov = data["coverage"]
    metrics = [
      ["Project",data["project"]],
      ["Requirements",len(data["requirements"])],
      ["Scenarios",len(data["scenarios"])],
      ["Test Cases",len(data["test_cases"])],
      ["Requirement Coverage %",cov["requirements"]["coverage_pct"]],
      ["Scenario Coverage %",cov["scenarios"]["coverage_pct"]],
      ["Business Rule Coverage %",cov["business_rules"]["coverage_pct"]],
      ["Potential Duplicates",len(data["duplicates"])],
      ["Cases Pending Review",sum(c["review_status"]=="Pending Review" for c in data["test_cases"])],
      ["Cases Needing Changes",sum(c["review_status"]=="Needs Changes" for c in data["test_cases"])]
    ]
    for row in metrics: ws.append(row)
    style_sheet(ws)
    add_sheet(wb,"Requirements",["Requirement ID","Requirement","Priority","Acceptance Criteria"],
      [[r["requirement_id"],r["text"],r.get("priority"),"\n".join(r.get("acceptance_criteria",[]))] for r in data["requirements"]])
    add_sheet(wb,"Business Rules",["Rule ID","Requirement ID","Rule"],
      [[b["rule_id"],r["requirement_id"],b["text"]] for r in data["requirements"] for b in r.get("business_rules",[])])
    add_sheet(wb,"Scenarios",["Scenario ID","Requirement IDs","Business Rule IDs","Title","Description","Category","Techniques","Risk"],
      [[s["scenario_id"],", ".join(s["requirement_ids"]),", ".join(s["business_rule_ids"]),s["title"],s["description"],s["category"],", ".join(s["techniques"]),s["risk"]] for s in data["scenarios"]])
    add_sheet(wb,"Test Cases",["Suite Name","Sub Suite Name","Test Case ID","Test Case Name","Requirement IDs","Scenario IDs","Summary","Precondition","Importance","Actions","Expected Results","Test Technique","Test Data","Quality Score","Review Status","Duplicate Of"],
      [[data.get("suite_name","Generated Suite"),data.get("sub_suite_name","Generated Tests"),c["test_case_id"],c["title"],", ".join(c["requirement_ids"]),", ".join(c["scenario_ids"]),c["summary"],"\n".join(c["preconditions"]),c["priority"],"\n".join(f'{s["step"]}. {s["action"]}' for s in c["steps"]),"\n".join(c["expected_results"]),", ".join(c["techniques"]),str(c.get("test_data",[])),c.get("quality_score"),c["review_status"],c.get("duplicate_of") or ""] for c in data["test_cases"]])
    add_sheet(wb,"Traceability",["Requirement ID","Scenario ID","Test Case ID"],
      [[rid,sid,c["test_case_id"]] for c in data["test_cases"] for rid in c["requirement_ids"] for sid in c["scenario_ids"]])
    add_sheet(wb,"Coverage",["Coverage Type","Total","Covered","Coverage %","Uncovered IDs"],
      [[k,v["total"],v["covered"],v["coverage_pct"],", ".join(v["uncovered"])] for k,v in cov.items()])
    add_sheet(wb,"Quality & Duplicates",["Test Case ID","Quality Score","Status","Issues","Duplicate Of"],
      [[r["test_case_id"],r["quality_score"],r["status"],"; ".join(r["issues"]),next((d["duplicate_of"] for d in data["duplicates"] if d["test_case_id"]==r["test_case_id"]),"")] for r in data["quality_reviews"]])
    add_sheet(wb,"Execution Results",["Test Case ID","Execution Status","Actual Result","Evidence Path","Executed At"],
      [[c["test_case_id"],"Not Executed","","",""] for c in data["test_cases"]])
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    wb.save(path)
    return str(path)
