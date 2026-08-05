"""Evaluation metrics tests."""
from __future__ import annotations

from videoforge.evaluation.metrics import (
    combine_scores,
    compute_metrics,
    parse_metadata_duration,
)
from videoforge.evaluation.content_analyzer import jaccard_similarity, keyword_coverage


def test_missing_file_scores_zero() -> None:
    result = compute_metrics(file_path="/nonexistent.mp4", expected_width=1280, expected_height=720, expected_duration=5)
    assert result.overall_score == 0.0
    assert result.structure_score == 0.0
    assert "video file missing" in result.issues


def test_combine_scores_weighted() -> None:
    scores = {"a": 1.0, "b": 0.0}
    weights = {"a": 0.75, "b": 0.25}
    assert abs(combine_scores(scores, weights) - 0.75) < 1e-6


def test_jaccard() -> None:
    assert jaccard_similarity("hello world", "hello world") == 1.0
    assert jaccard_similarity("hello world", "completely different") < 1.0


def test_keyword_coverage() -> None:
    result = keyword_coverage("red car on road", "a red car driving on the road")
    assert result["coverage"] > 0.5


def test_parse_metadata_duration_malformed() -> None:
    assert parse_metadata_duration(b"") is None
    assert parse_metadata_duration(b"no mvhd here") is None
