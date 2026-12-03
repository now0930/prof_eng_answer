import json
from pathlib import Path


def test_default_scoring_model_matches_issue3_thresholds():
    scoring_model = json.loads(
        Path("rubrics/scoring_model/default.json").read_text(encoding="utf-8")
    )
    scale = scoring_model["scale_reference"]
    assert scale["official_pass_score_per_question"] == 15
    assert scale["practical_target_score_per_question"] == 17.5
    assert scale["high_score_target_per_question"] == 20

    fact_rule = next(
        r for r in scoring_model["cap_rules"]
        if r.get("id") == "fact_error_limits_solution_and_opinion"
    )
    assert [band["lt"] for band in fact_rule["ranges"]] == [3, 5, 6.5]
    assert fact_rule["ranges"][0]["caps"] == {"D": 2, "E": 0.5}
    assert fact_rule["ranges"][1]["caps"] == {"D": 3, "E": 1}
    assert fact_rule["ranges"][2]["caps"] == {"D": 4.5, "E": 1.5}


def test_grading_agents_uses_configured_fact_cap_ranges():
    src = Path("grading_agents.py").read_text(encoding="utf-8")
    assert 'r.get("id") == "fact_error_limits_solution_and_opinion"' in src
    assert 'band.get("lt")' in src
