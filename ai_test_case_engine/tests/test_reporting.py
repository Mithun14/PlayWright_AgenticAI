import json
from pathlib import Path
from ai_test_case_engine.reporting import build_report, parse_junit_xml, parse_playwright_json, parse_jmeter_jtl, write_html

def test_junit_xml(tmp_path):
    p=tmp_path/'junit.xml'; p.write_text('<testsuite><testcase name="ok" time="1"/><testcase name="bad"><failure message="oops">trace</failure></testcase><testcase name="skip"><skipped/></testcase></testsuite>')
    rows=parse_junit_xml(p)
    assert [x['status'] for x in rows]==['Passed','Failed','Skipped']

def test_playwright_json(tmp_path):
    p=tmp_path/'pw.json'; p.write_text(json.dumps({'suites':[{'title':'suite','specs':[{'title':'case','tests':[{'status':'expected','results':[{'status':'passed','duration':120}]}]}]}]}))
    rows=parse_playwright_json(p)
    assert rows[0]['status']=='Passed' and rows[0]['duration_seconds']==0.12

def test_jmeter_csv(tmp_path):
    p=tmp_path/'run.jtl'; p.write_text('timeStamp,elapsed,label,responseCode,success,threadName\n1,250,GET /health,200,true,t1\n2,500,POST /save,500,false,t1\n')
    rows=parse_jmeter_jtl(p)
    assert [x['status'] for x in rows]==['Passed','Failed']

def test_report_metrics_and_html(tmp_path):
    data={'project':'Demo','requirements':[],'scenarios':[],'test_cases':[],'coverage':{},'quality_reviews':[]}
    report=build_report(data,[{'test_name':'a','status':'Passed','duration_seconds':1},{'test_name':'b','status':'Failed','duration_seconds':2}])
    assert report['summary']['pass_rate_pct']==50
    out=tmp_path/'report.html'; write_html(report,out); assert out.exists() and 'Verification Report' in out.read_text()
