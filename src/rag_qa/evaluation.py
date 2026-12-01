"""Golden-set runner with machine-readable and Markdown quality reports."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from rag_qa.core import answer, retrieve

ROOT = Path(__file__).resolve().parents[2]


def load_cases(path: Path | None = None) -> list[dict]:
    path = path or ROOT / "dataset" / "golden.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def evaluate(cases: list[dict] | None = None) -> dict:
    cases = cases or load_cases()
    rows = []
    for case in cases:
        result = answer(case["question"])
        relevant = case["expected_source"]
        retrieved = [doc.id for doc in retrieve(case["question"])]
        rows.append({"id": case["id"], "retrieval_hit": relevant in retrieved if relevant else None,
                     "citation_correct": result.sources == [relevant] if relevant else not result.sources,
                     "grounded": result.abstained or result.answer in result.contexts,
                     "answer_complete": all(term.lower() in result.answer.lower() for term in case["required_terms"]) if relevant else result.abstained,
                     "abstained": result.abstained, "passed": (result.sources == [relevant] and not result.abstained and all(term.lower() in result.answer.lower() for term in case["required_terms"])) if relevant else result.abstained})
    positive = [row for row in rows if row["retrieval_hit"] is not None]
    negative = [row for row in rows if row["retrieval_hit"] is None]
    rate = lambda values: round(sum(values) / len(values), 4) if values else 0.0
    return {"generated_at": datetime.now(timezone.utc).isoformat(), "case_count": len(rows), "metrics": {
        "retrieval_recall_at_2": rate([r["retrieval_hit"] for r in positive]),
        "citation_accuracy": rate([r["citation_correct"] for r in rows]),
        "groundedness": rate([r["grounded"] for r in rows]),
        "answer_completeness": rate([r["answer_complete"] for r in positive]),
        "abstention_accuracy": rate([r["abstained"] for r in negative]),
        "overall_pass_rate": rate([r["passed"] for r in rows])}, "cases": rows}


def write_reports(report: dict, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# RAG quality report", "", f"Generated: {report['generated_at']}", f"Cases: {report['case_count']}", "", "| Metric | Score |", "|---|---:|"]
    lines += [f"| {key.replace('_', ' ')} | {value:.1%} |" for key, value in report["metrics"].items()]
    lines += ["", "| Case | Result |", "|---|---|", *[f"| {row['id']} | {'PASS' if row['passed'] else 'FAIL'} |" for row in report["cases"]], ""]
    (output / "quality.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()
    report = evaluate()
    write_reports(report, args.output)
    print(json.dumps(report["metrics"], indent=2))
    return 0 if all(row["passed"] for row in report["cases"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
