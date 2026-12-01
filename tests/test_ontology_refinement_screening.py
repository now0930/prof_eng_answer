from scripts.audit_ontology_refinement import audit, prose_flags, statement, ROOT


def test_statement_precedence_and_linguistic_screening():
    row = {"statement": "피토관은 차압을 이용한다. 국소 유속을 구한다.",
           "claim": "다른 표현"}
    assert statement(row) == row["statement"]
    assert "MULTI_SENTENCE" in prose_flags(row)
    assert "MIRROR_DIFFERENCE" in prose_flags(row)
    assert prose_flags({"statement": "Pt100의 공칭저항은 0℃에서 100 Ω이다."}) == []
    assert "INSTRUCTION_OR_BOUNDARY_CUE" in prose_flags(
        {"statement": "이 내용은 Topic 3에서 다룬다."})


def test_full_inventory_reconciles_and_is_non_scoring():
    report = audit(ROOT)
    summary = report["summary"]
    assert summary["topic_files"] == summary["manifest_topics"]
    assert summary["anchors"] == sum(t["anchor_count"] for t in report["topics"])
    assert summary["anchors"] == len(report["rows"])
    assert summary["anchors"] == summary["unique_anchor_identities"]
    assert summary["flagged_anchors"] == sum(bool(r["flags"]) for r in report["rows"])
    assert all(r["review_status"] == "UNREVIEWED" and r["score_effect"] == "none"
               for r in report["rows"])
    assert report["score_effect"] == "none"
    assert summary["historical_rows"] >= summary["historical_unique_ids"]
    assert (summary["historical_matched"] + summary["historical_changed"]
            + summary["historical_missing_ids"] == summary["historical_unique_ids"])
    assert summary["machine_contract_topics"] > 0
    assert summary["canonical_facts"] > 0
