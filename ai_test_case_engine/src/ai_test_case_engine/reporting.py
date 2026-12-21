"""Central reporting and result-ingestion utilities.

Accepts normalized execution JSON plus common JUnit XML, Playwright JSON and
JMeter CSV/JTL inputs. Unknown schemas are not silently guessed: callers can
supply normalized JSON using the documented shape.
"""
from __future__ import annotations
import csv, json, statistics, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from html import escape

STATUSES = {"passed":"Passed", "pass":"Passed", "success":"Passed", "failed":"Failed",
            "fail":"Failed", "error":"Failed", "skipped":"Skipped", "pending":"Not Executed",
            "not executed":"Not Executed", "blocked":"Blocked", "timedout":"Failed", "timed out":"Failed"}

def _status(value):
    return STATUSES.get(str(value or "Not Executed").strip().lower(), "Not Executed")

def load_json(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def parse_junit_xml(path):
    root = ET.parse(path).getroot(); results=[]
    cases = root.findall('.//testcase')
    for i, tc in enumerate(cases, 1):
        fail = tc.find('failure') is not None or tc.find('error') is not None
        skipped = tc.find('skipped') is not None
        status = 'Failed' if fail else ('Skipped' if skipped else 'Passed')
        node = tc.find('failure')
        if node is None: node = tc.find('error')
        results.append({"test_name":tc.get('name'),"suite":tc.get('classname'),"status":status,
                        "duration_seconds":float(tc.get('time') or 0),
                        "message":(node.get('message') or (node.text or '')[:1000]) if node is not None else "",
                        "source":"JUnit XML"})
    return results

def parse_playwright_json(path):
    data=load_json(path); results=[]
    def visit(suite, parents=()):
        title=suite.get('title',''); chain=parents+((title,) if title else ())
        for spec in suite.get('specs',[]):
            for test in spec.get('tests',[]):
                raw_status=test.get('status')
                if raw_status in ('expected','unexpected','flaky'): raw_status={'expected':'Passed','unexpected':'Failed','flaky':'Passed'}[raw_status]
                if test.get('results'):
                    actual=[r.get('status') for r in test['results']]
                    if any(x in ('failed','timedOut','interrupted') for x in actual): raw_status='Failed'
                    elif all(x in ('skipped','interrupted') for x in actual): raw_status='Skipped'
                    elif any(x=='passed' for x in actual): raw_status='Passed'
                status=_status(raw_status or test.get('expectedStatus'))
                results.append({"test_name":" › ".join(chain+(spec.get('title',''),)),
                    "status":status,"duration_seconds":sum(r.get('duration',0) for r in test.get('results',[]))/1000,
                    "message":"; ".join(r.get('error',{}).get('message','') for r in test.get('results',[]) if r.get('error')),
                    "source":"Playwright JSON"})
        for child in suite.get('suites',[]): visit(child,chain)
    for suite in data.get('suites',[]): visit(suite)
    return results

def parse_jmeter_jtl(path):
    results=[]
    with open(path, newline='', encoding='utf-8-sig') as f:
        sample=f.read(4096); f.seek(0)
        if sample.lstrip().startswith('<'):
            root=ET.parse(path).getroot()
            for node in root.findall('.//httpSample')+root.findall('.//sample'):
                results.append({"test_name":node.get('lb') or node.get('tn') or 'JMeter sample',
                    "status":"Passed" if node.get('s','true').lower()=='true' else 'Failed',
                    "duration_seconds":float(node.get('t') or 0)/1000,
                    "response_code":node.get('rc',''),"thread":node.get('tn',''),"source":"JMeter JTL"})
        else:
            reader=csv.DictReader(f)
            for row in reader:
                success=str(row.get('success','true')).lower()=='true'
                results.append({"test_name":row.get('label') or row.get('sampler') or 'JMeter sample',
                    "status":"Passed" if success else 'Failed',
                    "duration_seconds":float(row.get('elapsed') or row.get('time') or 0)/1000,
                    "response_code":row.get('responseCode',''),"thread":row.get('threadName',''),"source":"JMeter JTL"})
    return results

def load_execution_results(paths=(), normalized_json=None):
    results=[]
    if normalized_json:
        data=load_json(normalized_json); results.extend(data if isinstance(data,list) else data.get('results',[]))
    for path in paths:
        suffix=Path(path).suffix.lower()
        if suffix=='.xml': results.extend(parse_junit_xml(path))
        elif suffix=='.json': results.extend(parse_playwright_json(path))
        elif suffix in ('.csv','.jtl'): results.extend(parse_jmeter_jtl(path))
        else: raise ValueError(f'Unsupported execution result format: {suffix}')
    for r in results: r['status']=_status(r.get('status') or r.get('outcome'))
    return results

def build_report(data, execution_results=None, defects=None, metadata=None):
    execution_results=execution_results or data.get('execution_results',[]); defects=defects or data.get('defects',[])
    statuses=Counter(_status(r.get('status')) for r in execution_results)
    durations=[float(r.get('duration_seconds') or 0) for r in execution_results if r.get('duration_seconds') is not None]
    total=len(execution_results); passed=statuses['Passed']; failed=statuses['Failed']
    coverage=data.get('coverage',{})
    quality=data.get('quality_reviews',[])
    test_cases=data.get('test_cases',[])
    automated=[c for c in test_cases if c.get('automation_status') in ('Automated','Automated and Stable','Automated - Needs Maintenance') or c.get('automated') is True]
    source_counts=dict(Counter(r.get('source','Unknown') for r in execution_results))
    api_results=[r for r in execution_results if r.get('response_code') is not None or r.get('endpoint')]
    perf_results=[r for r in execution_results if r.get('duration_seconds') is not None]
    security_findings=data.get('security_findings',[])
    regression=data.get('regression_analysis',{})
    retrieval=data.get('retrieval_log',[])
    report={"report_version":"1.0","generated_at":datetime.now(timezone.utc).isoformat(),
      "project":data.get('project','Untitled Project'),"summary":{
        "requirements":len(data.get('requirements',[])),"scenarios":len(data.get('scenarios',[])),
        "test_cases":len(data.get('test_cases',[])),"executed":total,"passed":passed,"failed":failed,
        "skipped":statuses['Skipped'],"blocked":statuses['Blocked'],
        "not_executed":statuses['Not Executed'],"pass_rate_pct":round(passed/total*100,2) if total else 0,
        "average_duration_seconds":round(statistics.mean(durations),3) if durations else 0,
        "p95_duration_seconds":round(sorted(durations)[min(len(durations)-1,int(.95*len(durations)))],3) if durations else 0,
        "defects":len(defects),"quality_issues":sum(bool(q.get('issues')) for q in quality),
        "automated_test_cases":len(automated),"automation_coverage_pct":round(len(automated)/len(test_cases)*100,2) if test_cases else 0,
        "execution_sources":len(source_counts),"api_samples":len(api_results),"security_findings":len(security_findings),
        "rag_requirements_retrieved":sum(bool(x.get('matches')) for x in retrieval)},
      "coverage":coverage,"execution_results":execution_results,"defects":defects,
      "quality_reviews":quality,"retrieval_log":retrieval,"automation_inventory":automated,
      "api_results":api_results,"performance_summary":{"sample_count":len(perf_results),
        "average_seconds":round(statistics.mean(durations),3) if durations else 0,
        "min_seconds":round(min(durations),3) if durations else 0,"max_seconds":round(max(durations),3) if durations else 0,
        "p50_seconds":round(sorted(durations)[int(.50*(len(durations)-1))],3) if durations else 0,
        "p90_seconds":round(sorted(durations)[int(.90*(len(durations)-1))],3) if durations else 0,
        "p95_seconds":round(sorted(durations)[int(.95*(len(durations)-1))],3) if durations else 0,
        "p99_seconds":round(sorted(durations)[int(.99*(len(durations)-1))],3) if durations else 0,
        "throughput_per_second":round(len(perf_results)/sum(durations),3) if sum(durations)>0 else None,
        "error_rate_pct":round(failed/total*100,2) if total else 0},
      "security_findings":security_findings,"regression_analysis":regression,
      "audit_events":data.get('audit_events',[]),"trend_snapshots":data.get('trend_snapshots',[]),
      "approval_mode":data.get('approval_mode','unknown'),"metadata":metadata or {}}
    return report

def write_html(report, path):
    s=report['summary']; rows=''.join(f"<tr><td>{escape(str(k))}</td><td>{escape(str(v))}</td></tr>" for k,v in s.items())
    cov=''.join(f"<tr><td>{escape(k)}</td><td>{v.get('covered',0)} / {v.get('total',0)}</td><td>{v.get('coverage_pct',0)}%</td><td>{escape(', '.join(v.get('uncovered',[])))}</td></tr>" for k,v in report.get('coverage',{}).items())
    exec_rows=''.join(f"<tr><td>{escape(str(r.get('test_case_id') or r.get('test_name','')))}</td><td>{escape(str(r.get('status','')))}</td><td>{escape(str(r.get('duration_seconds','')))}</td><td>{escape(str(r.get('message','')))}</td></tr>" for r in report.get('execution_results',[]))
    html=f'''<!doctype html><html><head><meta charset="utf-8"><title>Verification Report</title><style>
    body{{font:14px Arial,sans-serif;margin:32px;color:#172033}}h1,h2{{color:#17365d}}table{{border-collapse:collapse;width:100%;margin:12px 0 28px}}td,th{{border:1px solid #d7deea;padding:8px;text-align:left}}th{{background:#17365d;color:white}}tr:nth-child(even){{background:#f4f7fb}}.meta{{color:#586579}}</style></head><body>
    <h1>{escape(str(report['project']))} — Verification Report</h1><p class="meta">Generated {escape(report['generated_at'])}</p>
    <h2>Executive summary</h2><table><tr><th>Metric</th><th>Value</th></tr>{rows}</table>
    <h2>Coverage</h2><table><tr><th>Type</th><th>Covered</th><th>Coverage</th><th>Uncovered IDs</th></tr>{cov}</table>
    <h2>Execution details</h2><table><tr><th>Test</th><th>Status</th><th>Duration (s)</th><th>Message</th></tr>{exec_rows}</table>
    <p class="meta">Execution status is based only on imported runner results. Missing results remain Not Executed.</p></body></html>'''
    Path(path).parent.mkdir(parents=True,exist_ok=True); Path(path).write_text(html,encoding='utf-8'); return str(path)

def write_pdf(report,path):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    except ImportError as e: raise RuntimeError('PDF output requires reportlab. Install with: pip install reportlab') from e
    styles=getSampleStyleSheet(); story=[Paragraph(f"{report['project']} — Verification Report",styles['Title']),
        Paragraph(f"Generated: {report['generated_at']}",styles['Normal']),Spacer(1,12),Paragraph('Executive Summary',styles['Heading2'])]
    rows=[['Metric','Value']]+[[str(k),str(v)] for k,v in report['summary'].items()]
    t=Table(rows,repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP')])); story += [t,Spacer(1,12),Paragraph('Coverage',styles['Heading2'])]
    cr=[['Type','Covered','Coverage','Uncovered']]+[[k,f"{v.get('covered',0)}/{v.get('total',0)}",f"{v.get('coverage_pct',0)}%",', '.join(v.get('uncovered',[]))] for k,v in report.get('coverage',{}).items()]
    ct=Table(cr,repeatRows=1); ct.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.grey),('FONTSIZE',(0,0),(-1,-1),8)])); story.append(ct)
    Path(path).parent.mkdir(parents=True,exist_ok=True); SimpleDocTemplate(str(path),pagesize=A4).build(story); return str(path)

def export_reporting_workbook(data, report, path):
    from .excel_export import export_workbook
    # Extend the generation payload so the canonical workbook contains real imported outcomes.
    merged=dict(data); merged['execution_results']=report['execution_results']; merged['defects']=report['defects']; merged['report_summary']=report['summary']
    export_workbook(path,merged)
    from openpyxl import load_workbook
    wb=load_workbook(path)
    ws=wb['Execution Results']; ws.delete_rows(1,ws.max_row)
    ws.append(['Test Case ID / Name','Execution Status','Actual Result / Message','Evidence Path','Executed At','Duration (s)','Source'])
    for r in report['execution_results']:
        ws.append([r.get('test_case_id') or r.get('test_name',''),r.get('status','Not Executed'),r.get('actual_result') or r.get('message',''),r.get('evidence_path',''),r.get('executed_at',''),r.get('duration_seconds',''),r.get('source','')])
    from .excel_export import style_sheet, add_sheet
    style_sheet(ws)
    if 'Defects' in wb.sheetnames: del wb['Defects']
    add_sheet(wb,'Defects',['Defect ID','Title','Severity','Priority','Status','Linked Test Case','Owner'],[[d.get('defect_id',''),d.get('title',''),d.get('severity',''),d.get('priority',''),d.get('status',''),d.get('test_case_id',''),d.get('owner','')] for d in report['defects']])
    if 'Execution Summary' in wb.sheetnames: del wb['Execution Summary']
    add_sheet(wb,'Execution Summary',['Metric','Value'],[[k,v] for k,v in report['summary'].items()])
    add_sheet(wb,'Automation',['Test Case ID','Title','Automation Status','Framework','Script Path'],[[c.get('test_case_id',''),c.get('title',''),c.get('automation_status','Automated' if c.get('automated') else 'Not Classified'),c.get('automation_framework',''),c.get('automation_path','')] for c in report.get('automation_inventory',[])])
    add_sheet(wb,'API Results',['Test','Endpoint','Method','Status','HTTP Code','Duration (s)','Assertions','Message'],[[r.get('test_case_id') or r.get('test_name',''),r.get('endpoint',''),r.get('method',''),r.get('status',''),r.get('response_code',''),r.get('duration_seconds',''),r.get('assertions',''),r.get('message','')] for r in report.get('api_results',[])])
    ps=report.get('performance_summary',{})
    add_sheet(wb,'Performance Summary',['Metric','Value'],[[k,v] for k,v in ps.items()])
    add_sheet(wb,'Security Findings',['Finding ID','Title','Severity','Asset','Status','Evidence','Remediation'],[[x.get('finding_id',''),x.get('title',''),x.get('severity',''),x.get('asset',''),x.get('status',''),x.get('evidence',''),x.get('remediation','')] for x in report.get('security_findings',[])])
    ra=report.get('regression_analysis',{})
    add_sheet(wb,'Regression',['Metric','Value'],[[k,json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v] for k,v in ra.items()] or [['Status','No regression analysis supplied']])
    rag_rows=[]
    for item in report.get('retrieval_log',[]):
        for match in item.get('matches',[]): rag_rows.append([item.get('requirement_id',''),match.get('case_id') or match.get('test_case_id',''),match.get('score',''),match.get('reason',''),match.get('source','')])
    add_sheet(wb,'RAG Provenance',['Requirement ID','Retrieved Case ID','Relevance Score','Reuse Decision / Reason','Source'],rag_rows)
    add_sheet(wb,'Audit Trail',['Timestamp','Actor','Action','Entity','Details'],[[e.get('timestamp',''),e.get('actor',''),e.get('action',''),e.get('entity',''),json.dumps(e.get('details',{}),ensure_ascii=False)] for e in report.get('audit_events',[])])
    add_sheet(wb,'Historical Trends',['Snapshot Date','Metric','Value'],[[snap.get('date',''),k,v] for snap in report.get('trend_snapshots',[]) for k,v in snap.get('metrics',{}).items()])
    wb.save(path); return str(path)

def generate_all_reports(generation_path, output_dir, result_paths=(), normalized_results=None, defects_path=None):
    from .io_utils import write_json
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True); data=load_json(generation_path)
    results=load_execution_results(result_paths,normalized_results)
    defects=load_json(defects_path) if defects_path else []
    if isinstance(defects,dict): defects=defects.get('defects',[])
    report=build_report(data,results,defects)
    write_json(out/'verification_report.json',report)
    write_html(report,out/'verification_report.html')
    export_reporting_workbook(data,report,out/'verification_report.xlsx')
    try: write_pdf(report,out/'verification_report.pdf')
    except RuntimeError: report.setdefault('warnings',[]).append('PDF not generated: install reportlab')
    return report
