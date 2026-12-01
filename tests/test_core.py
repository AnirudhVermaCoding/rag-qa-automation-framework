import pytest

from rag_qa.core import ABSTENTION, Document, answer, retrieve
from rag_qa.evaluation import evaluate, load_cases


@pytest.mark.parametrize("case", load_cases(), ids=lambda case: case["id"])
def test_golden_case(case):
    result = answer(case["question"])
    if case["expected_source"] is None:
        assert result.abstained and result.answer == ABSTENTION and not result.sources
    else:
        assert result.sources == [case["expected_source"]]
        assert not result.abstained
        assert all(term.lower() in result.answer.lower() for term in case["required_terms"])
        assert result.answer in result.contexts


def test_retrieval_tie_is_stable():
    docs = [Document("z", "Retention", "Retention policy."), Document("a", "Retention", "Retention policy.")]
    assert [doc.id for doc in retrieve("Retention policy", docs)] == ["a", "z"]


@pytest.mark.parametrize("question", ["", " ", "x" * 501])
def test_invalid_question(question):
    with pytest.raises(ValueError):
        answer(question)


def test_quality_gate_and_report_shape():
    report = evaluate()
    assert report["case_count"] == len(load_cases())
    assert set(report["metrics"]) == {"retrieval_recall_at_2", "citation_accuracy", "groundedness", "answer_completeness", "abstention_accuracy", "overall_pass_rate"}
    assert all(row["passed"] for row in report["cases"])

