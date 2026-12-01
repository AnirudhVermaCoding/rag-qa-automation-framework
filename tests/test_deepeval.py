"""DeepEval integration uses a transparent local metric; no judge API key is required."""

import pytest
from deepeval import assert_test
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

from rag_qa.core import answer
from rag_qa.evaluation import load_cases


class GroundedExtractiveMetric(BaseMetric):
    def __init__(self, threshold: float = 1.0):
        self.threshold = threshold
        self.score = 0.0
        self.success = False

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        self.score = float(test_case.actual_output in (test_case.retrieval_context or []))
        self.success = self.score >= self.threshold
        self.reason = "Answer is an exact excerpt from a retrieved context" if self.success else "Answer is not supported by retrieved context"
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "Grounded extractive answer"


@pytest.mark.deepeval
@pytest.mark.parametrize("case", [case for case in load_cases() if case["expected_source"]], ids=lambda case: case["id"])
def test_deepeval_grounding(case):
    result = answer(case["question"])
    test_case = LLMTestCase(input=case["question"], actual_output=result.answer, retrieval_context=result.contexts)
    assert_test(test_case, [GroundedExtractiveMetric()], run_async=False)

