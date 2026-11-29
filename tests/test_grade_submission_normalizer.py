from __future__ import annotations

import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from grading.scoring.grade_submission_normalizer import (
    normalize_grade_submission,
    normalize_pipeline_call,
)


class GradeSubmissionNormalizerTest(
    unittest.TestCase
):
    def test_normal_answer_is_preserved(
        self,
    ) -> None:
        source = (
            "문제: PID 제어기의 특성을 "
            "설명하시오.\n"
            "1. 개요\n"
            "비례·적분·미분 동작을 설명한다."
        )
        result = normalize_grade_submission(
            source
        )
        self.assertEqual(
            result["normalized_text"],
            source,
        )
        self.assertFalse(result["changed"])

    def test_explicit_dabyeon_labels_preserve_boundaries(self) -> None:
        newline = chr(10)
        question_lines = [
            "문제: PID 제어기의 특성을",
            "정상상태 오차를 설명하시오.",
        ]
        expected_question = newline.join(
            ["PID 제어기의 특성을", "정상상태 오차를 설명하시오."]
        )
        cases = (
            (
                "답변: Kₚ = 2.0,",
                ["Tᵢ = 1.5, P₁ + P₂ → 0"],
                ["Kₚ = 2.0,", "Tᵢ = 1.5, P₁ + P₂ → 0"],
            ),
            (
                "답변：",
                ["Kₚ = 2.0, Tᵢ = 1.5, P₁ + P₂ → 0"],
                ["Kₚ = 2.0, Tᵢ = 1.5, P₁ + P₂ → 0"],
            ),
            ("답안", ["기존 답안"], ["기존 답안"]),
            ("답안:", ["인라인 기존 답안"], ["인라인 기존 답안"]),
            ("[답안]", ["괄호 기존 답안"], ["괄호 기존 답안"]),
        )

        for marker_line, answer_lines, expected_answer_lines in cases:
            with self.subTest(marker_line=marker_line):
                source = newline.join(
                    [*question_lines, marker_line, *answer_lines]
                )
                result = normalize_grade_submission(source)
                self.assertEqual(result["normalized_text"], source)
                self.assertEqual(result["question_text"], expected_question)
                self.assertEqual(
                    result["answer_text"],
                    newline.join(expected_answer_lines),
                )
                self.assertEqual(
                    result["question_answer_boundary"]["status"],
                    "explicit_question_answer_markers",
                )

        timestamped_source = newline.join(
            [
                *question_lines,
                "[2026-08-19 오후 3:05] 답변: Kₚ = 2.0,",
            ]
        )
        timestamped = normalize_grade_submission(timestamped_source)
        self.assertEqual(
            timestamped["normalized_text"],
            newline.join([*question_lines, "답변: Kₚ = 2.0,"]),
        )
        self.assertEqual(timestamped["answer_text"], "Kₚ = 2.0,")
        self.assertEqual(
            timestamped["question_answer_boundary"]["status"],
            "explicit_question_answer_markers",
        )
        self.assertIn("timestamp_prefix_removed", timestamped["events"])

        natural_language_source = newline.join(
            [
                "문제: PID 제어기의 특성을 설명하시오.",
                "답변에서 제어 이득을 설명한다.",
                "답변의 목적은 안정성을 높이는 것이다.",
            ]
        )
        natural_language = normalize_grade_submission(natural_language_source)
        self.assertEqual(
            natural_language["question_answer_boundary"]["status"],
            "explicit_question_line",
        )
        self.assertEqual(
            natural_language["answer_text"],
            newline.join(
                [
                    "답변에서 제어 이득을 설명한다.",
                    "답변의 목적은 안정성을 높이는 것이다.",
                ]
            ),
        )

        questionless_source = "답변: Kₚ = 2.0, Tᵢ = 1.5"
        questionless = normalize_grade_submission(questionless_source)
        self.assertEqual(questionless["question_text"], "")
        self.assertEqual(questionless["answer_text"], questionless_source)
        self.assertEqual(
            questionless["question_answer_boundary"]["status"],
            "unknown_answer_only",
        )
        self.assertTrue(
            questionless["question_answer_boundary"]["manual_review_required"]
        )

        idempotent_source = newline.join(
            [*question_lines, "답변: Kₚ = 2.0,", "Tᵢ = 1.5"]
        )
        first = normalize_grade_submission(idempotent_source)
        second = normalize_grade_submission(first["normalized_text"])
        self.assertEqual(first["normalized_text"], second["normalized_text"])
        self.assertEqual(
            first["question_answer_boundary"]["status"],
            second["question_answer_boundary"]["status"],
        )
        self.assertEqual(first["answer_text"], second["answer_text"])

    def test_nested_grade_uses_last_submission(
        self,
    ) -> None:
        source = (
            "[2026-08-19 오후 2:00] "
            "이 대원: /grade\n"
            "문제: 이전 문제\n"
            "이전 답안\n"
            "[2026-08-19 오후 2:01] "
            "Bot name: 채점기: 안내\n"
            "이 메시지는 제거되어야 한다.\n"
            "[2026-08-19 오후 2:02] "
            "이 대원: /grade\n"
            "문제: 최종 문제\n"
            "최종 답안\n"
            "끝.\n"
            "[2026-08-19 오후 2:03] "
            "Bot name: 채점기: 채점 시작\n"
            "채점 엔진 안내\n"
        )
        result = normalize_grade_submission(
            source
        )
        self.assertEqual(
            result["normalized_text"],
            "문제: 최종 문제\n최종 답안",
        )
        self.assertIn(
            "nested_grade_segments_removed",
            result["events"],
        )
        self.assertNotIn(
            "이전 문제",
            result["normalized_text"],
        )
        self.assertNotIn(
            "채점 엔진",
            result["normalized_text"],
        )

    def test_idempotent(self) -> None:
        source = (
            "[2026-08-19 오후 3:05] "
            "이 대원: /grade\n"
            "문제: V-model을 설명하시오.\n"
            "답안 내용\n"
            "끝.\n"
        )
        first = normalize_grade_submission(
            source
        )
        second = normalize_grade_submission(
            first["normalized_text"]
        )
        self.assertEqual(
            first["normalized_text"],
            second["normalized_text"],
        )

    def test_kwargs_pipeline_call_normalized(
        self,
    ) -> None:
        def target(*args, **kwargs):
            return args, kwargs

        args, kwargs, evidence = (
            normalize_pipeline_call(
                target,
                (),
                {
                    "raw_text": (
                        "/grade\n"
                        "문제: 최종 문제\n"
                        "최종 답안\n"
                        "끝."
                    )
                },
            )
        )
        self.assertEqual(args, ())
        self.assertEqual(
            kwargs["raw_text"],
            "문제: 최종 문제\n최종 답안",
        )
        self.assertTrue(evidence["changed"])


class FinalGradeReuseTest(
    unittest.TestCase
):
    def _identity_and_contract(
        self,
        root: Path,
    ):
        from grading.scoring.grading_identity import (
            build_grading_identity,
        )
        from grading.routing.question_contract import (
            build_question_contract,
        )

        identity = build_grading_identity(
            "V-model 검증 방안을 설명하시오.",
            "단위시험, 통합시험, 시스템시험을 설명한다.",
        ).to_dict()

        snapshot = root / "rubric_snapshot.json"
        snapshot.write_text(
            json.dumps(
                {
                    "version": "stage18b1-test",
                    "items": [],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        contract = build_question_contract(
            grading_identity=identity,
            question_type_evaluation={
                "primary_type": {
                    "id": "PROCEDURE",
                },
                "question_type": "PROCEDURE",
                "confidence": "high",
                "status": "locked",
                "question_type_locked": True,
                "source": "question_type_router",
                "matched_rules": ["stage18b1-test"],
            },
            fact_evaluation={
                "topic_id": "SW-TEST",
            },
            model_answer_reference={
                "primary_reference": {
                    "topic_id": "SW-TEST",
                },
            },
            rubric_snapshot_path=snapshot,
            subject_rubric={
                "name": "stage18b1-test",
                "version": "1",
            },
        )

        return identity, contract

    def test_final_grade_cache_round_trip(
        self,
    ) -> None:
        import grading_agents

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            identity, contract = (
                self._identity_and_contract(
                    root
                )
            )
            cache_dir = root / "final_grade_cache"
            grade = {
                "total_score": 14.23,
                "final_total_score": 14.23,
                "breakdown": [
                    {
                        "layer_id": "A",
                        "score": 2.0,
                    },
                    {
                        "layer_id": "B",
                        "score": 3.0,
                    },
                    {
                        "layer_id": "C",
                        "score": 4.0,
                    },
                    {
                        "layer_id": "D",
                        "score": 4.0,
                    },
                    {
                        "layer_id": "E",
                        "score": 1.23,
                    },
                ],
                "strong_verdict_allowed": False,
                "requirements_full_credit_allowed": (
                    False
                ),
                "grading_identity": identity,
                "question_contract": contract,
            }

            with mock.patch.object(
                grading_agents,
                "_STAGE18B1_FINAL_GRADE_CACHE_DIR",
                cache_dir,
            ):
                stored = (
                    grading_agents
                    ._stage18b1_store_final_grade_cache(
                        grade
                    )
                )
                self.assertTrue(stored)

                first = (
                    grading_agents
                    ._stage18b1_load_final_grade_cache(
                        grading_identity=identity,
                        question_contract=contract,
                    )
                )
                self.assertEqual(first, grade)

                first["total_score"] = 99.0

                second = (
                    grading_agents
                    ._stage18b1_load_final_grade_cache(
                        grading_identity=identity,
                        question_contract=contract,
                    )
                )
                self.assertEqual(
                    second["total_score"],
                    14.23,
                )
                self.assertEqual(
                    len(list(cache_dir.glob("*.json"))),
                    1,
                )

    def test_final_grade_cache_identity_includes_scoring_policy_version(
        self,
    ) -> None:
        import grading_agents

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            identity, contract = self._identity_and_contract(root)
            cache_identity = grading_agents._stage18b1_final_grade_cache_identity(
                grading_identity=identity,
                question_contract=contract,
            )
            self.assertEqual(
                cache_identity["scoring_policy_version"],
                grading_agents._STAGE18B1_FINAL_GRADE_CACHE_SCORING_POLICY_VERSION,
            )
            path = grading_agents._stage18b1_final_grade_cache_path(cache_identity)
            self.assertIn(cache_identity["scoring_policy_version"], path.name)

    def test_final_grade_cache_can_be_disabled_for_release_regrading(self) -> None:
        import grading_agents

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            identity, contract = self._identity_and_contract(root)
            grade = {
                "total_score": 14.0,
                "grading_identity": identity,
                "question_contract": contract,
            }
            with mock.patch.object(
                grading_agents,
                "_STAGE18B1_FINAL_GRADE_CACHE_DIR",
                root / "final_grade_cache",
            ), mock.patch.dict(
                "os.environ",
                {"FINAL_GRADE_CACHE_ENABLED": "0"},
            ):
                self.assertFalse(
                    grading_agents._stage18b1_store_final_grade_cache(grade)
                )
                self.assertIsNone(
                    grading_agents._stage18b1_load_final_grade_cache(
                        grading_identity=identity,
                        question_contract=contract,
                    )
                )

    def test_production_path_cache_boundaries(
        self,
    ) -> None:
        import grading_agents

        source = Path(
            grading_agents.__file__
        ).read_text(encoding="utf-8")
        tree = ast.parse(source)

        def call_name(node):
            target = node.func
            parts = []
            while isinstance(
                target,
                ast.Attribute,
            ):
                parts.append(target.attr)
                target = target.value
            if isinstance(target, ast.Name):
                parts.append(target.id)
            return ".".join(
                reversed(parts)
            ).rsplit(".", 1)[-1]

        functions = [
            node
            for node in ast.walk(tree)
            if isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            )
        ]

        contract_owners = []
        for function in functions:
            calls = [
                (
                    call_name(node),
                    node.lineno,
                )
                for node in ast.walk(function)
                if isinstance(node, ast.Call)
            ]
            names = {
                name for name, _ in calls
            }
            if {
                "resolve_question_contract_cache",
                "persist_question_contract",
                "_stage18b1_load_final_grade_cache",
            }.issubset(names):
                contract_owners.append(
                    calls
                )

        self.assertEqual(
            len(contract_owners),
            1,
        )

        calls = contract_owners[0]
        persist_line = min(
            line
            for name, line in calls
            if name == "persist_question_contract"
        )
        load_line = min(
            line
            for name, line in calls
            if name
            == "_stage18b1_load_final_grade_cache"
        )
        self.assertLess(
            persist_line,
            load_line,
        )

        wrappers = []
        for function in functions:
            if function.name != "run_agent_pipeline":
                continue

            calls = [
                (
                    call_name(node),
                    node.lineno,
                )
                for node in ast.walk(function)
                if isinstance(node, ast.Call)
            ]
            names = {
                name for name, _ in calls
            }
            if {
                "_run_agent_pipeline_core",
                "_stage17e5_finalize_pipeline_result",
                "_stage18b1_store_final_grade_cache",
            }.issubset(names):
                wrappers.append(calls)

        self.assertEqual(len(wrappers), 1)
        wrapper_calls = wrappers[0]
        finalize_line = min(
            line
            for name, line in wrapper_calls
            if name
            == "_stage17e5_finalize_pipeline_result"
        )
        store_line = max(
            line
            for name, line in wrapper_calls
            if name
            == "_stage18b1_store_final_grade_cache"
        )
        self.assertLess(
            finalize_line,
            store_line,
        )
        # Deterministic-primary returns through its own normalized/provenance path.
        stores = [line for name, line in wrapper_calls if name == "_stage18b1_store_final_grade_cache"]
        self.assertEqual(len(stores), 2)
        primary_store = min(stores)
        primary_normalization = min(line for name, line in wrapper_calls if name == "attach_submission_normalization")
        primary_provenance = min(line for name, line in wrapper_calls if name == "_stage23j_attach_runtime_provenance")
        self.assertLess(primary_normalization, primary_provenance)
        self.assertLess(primary_provenance, primary_store)
        self.assertLess(primary_store, finalize_line)


if __name__ == "__main__":
    unittest.main()
