import inspect

import grading_agents


def _sample_layers(c_score: float, d_score: float = 5.5, e_score: float = 1.9):
    return [
        {"layer_id": "A", "score": 2.5},
        {"layer_id": "B", "score": 5.0},
        {"layer_id": "C", "score": c_score},
        {"layer_id": "D", "score": d_score},
        {"layer_id": "E", "score": e_score},
    ]


def test_phase2_apply_caps_uses_scoring_model_cap_rules():
    layers = _sample_layers(c_score=4.0, d_score=5.5, e_score=1.9)
    custom_scoring_model = {
        "cap_rules": [
            {
                "id": "fact_error_limits_solution_and_opinion",
                "if_layer": "C",
                "ranges": [
                    {"lt": 5.0, "caps": {"D": 1.5, "E": 0.4}},
                ],
            }
        ]
    }

    grading_agents._phase2_apply_caps(
        layers,
        {"cap": None, "level": "three_page", "reason": ""},
        topic_cap_context=None,
        scoring_model=custom_scoring_model,
    )
    by_id = {x["layer_id"]: x["score"] for x in layers}
    assert by_id["D"] == 1.5
    assert by_id["E"] == 0.4


def test_phase2_apply_caps_sorts_unsorted_cap_rule_ranges():
    layers = _sample_layers(c_score=2.0, d_score=5.5, e_score=1.9)
    unsorted_model = {
        "cap_rules": [
            {
                "id": "fact_error_limits_solution_and_opinion",
                "if_layer": "C",
                "ranges": [
                    {"lt": 6.5, "caps": {"D": 4.5, "E": 1.5}},
                    {"lt": 3.0, "caps": {"D": 1.2, "E": 0.3}},
                    {"lt": 5.0, "caps": {"D": 3.0, "E": 1.0}},
                ],
            }
        ]
    }

    grading_agents._phase2_apply_caps(
        layers,
        {"cap": None, "level": "three_page", "reason": ""},
        topic_cap_context=None,
        scoring_model=unsorted_model,
    )
    by_id = {x["layer_id"]: x["score"] for x in layers}
    assert by_id["D"] == 1.2
    assert by_id["E"] == 0.3


def test_phase2_apply_caps_legacy_call_without_scoring_model_falls_back():
    layers = _sample_layers(c_score=2.5, d_score=5.5, e_score=1.9)
    grading_agents._phase2_apply_caps(
        layers,
        {"cap": None, "level": "three_page", "reason": ""},
        None,
    )
    by_id = {x["layer_id"]: x["score"] for x in layers}
    assert by_id["D"] == 2.0
    assert by_id["E"] == 0.5


def test_phase2_apply_caps_has_explicit_scoring_model_param_and_no_locals_hack():
    sig = inspect.signature(grading_agents._phase2_apply_caps)
    assert "scoring_model" in sig.parameters
    src = inspect.getsource(grading_agents._phase2_apply_caps)
    assert 'locals().get("scoring_model")' not in src
    assert 'locals().get("rubric")' not in src


def test_build_breakdown_honors_custom_fallback_score_ratio():
    rubric_custom = {
        "total_points": 25,
        "fallback_score_ratio": 0.4,
        "items": [{"name": "항목1", "points": 10}],
    }
    total_custom, rows_custom = grading_agents.build_breakdown({"scores": []}, rubric_custom)
    assert total_custom == 4.0
    assert rows_custom[0]["score"] == 4.0

    rubric_default = {
        "total_points": 25,
        "items": [{"name": "항목1", "points": 10}],
    }
    total_default, rows_default = grading_agents.build_breakdown({"scores": []}, rubric_default)
    assert total_default == 5.2
    assert rows_default[0]["score"] == 5.2
