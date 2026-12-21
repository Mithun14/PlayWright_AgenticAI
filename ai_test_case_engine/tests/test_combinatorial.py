
from ai_test_case_engine.combinatorial import cartesian_cases, pairwise_cases
from ai_test_case_engine.test_data import boundary_values, synthetic_identifier

def test_cartesian_reports_truncation():
    result=cartesian_cases({"a":[1,2],"b":["x","y","z"]},max_rows=4)
    assert result["theoretical_count"] == 6
    assert result["generated_count"] == 4
    assert result["truncated"]

def test_pairwise_covers_pairs():
    result=pairwise_cases({"browser":["c","f"],"role":["admin","learner"],"state":["open","full"]})
    assert result["generated_count"] <= 8
    assert not result["uncovered_pairs"]

def test_boundary_and_synthetic():
    assert boundary_values(1,10)==[1,2,9,10]
    assert synthetic_identifier()==synthetic_identifier()
