# RAG QA Automation Framework

[![Quality gates](https://github.com/AnirudhVermaCoding/rag-qa-automation-framework/actions/workflows/quality.yml/badge.svg)](https://github.com/AnirudhVermaCoding/rag-qa-automation-framework/actions/workflows/quality.yml)

An offline, reproducible test harness for a source-grounded retrieval augmented generation (RAG) application. I designed the evaluation dataset, retrieval and answer pipeline, API and browser tests, DeepEval integration, report generator, and CI quality gates. The project demonstrates how to turn RAG failure modes into release evidence without relying on a paid model or unstable external service.

## Architecture

```text
dataset/golden.jsonl ──> evaluation runner ──> JSON and Markdown reports
                              │
knowledge.json ──> retriever ──> extractive answer ──> FastAPI /ask ──> browser UI
                      │                 │                   │              │
                 retrieval tests   DeepEval grounding    API tests    Playwright
```

The reference application retrieves the two most relevant knowledge entries by content word overlap, selects the highest scoring sentence, and cites its document. It abstains if evidence is too weak. Its deliberate simplicity makes failures inspectable and keeps CI deterministic. It is a test target, not a production LLM service.

## Quality coverage

| Layer | Checks |
|---|---|
| Pytest | Golden answers, stable ranking, input boundaries, report schema |
| HTTP API | Grounded response, abstention, health, invalid payloads |
| Playwright | Browser answer and source display, unknown question flow |
| DeepEval | Custom, local `BaseMetric` checks each answer against retrieved context |
| Evaluation runner | Retrieval recall@2, citation accuracy, groundedness, answer completeness, abstention accuracy, overall case pass rate |

The 13 original cases cover operational policies and unknown questions. The dataset declares expected source IDs and essential answer terms. A failing case exits the evaluation command with status 1, so GitHub Actions blocks a successful run. Each run uploads `reports/quality.json`, `reports/quality.md`, and JUnit XML.

## Install and run

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --extra test
uv run playwright install chromium
uv run pytest --browser chromium
uv run python -m rag_qa.evaluation --output reports
uv run uvicorn rag_qa.api:app --reload
```

Open `http://127.0.0.1:8000` for the browser UI. CI installs Chromium system dependencies with `uv run playwright install --with-deps chromium` on Ubuntu.

## Metrics and results

`retrieval_recall_at_2` is the fraction of answerable cases whose expected source is in the top two retrieved entries. `citation_accuracy` checks the cited source against the expected source, including empty citations on abstentions. `groundedness` requires an answer to be an exact retrieved excerpt or an abstention. `answer_completeness` checks case specific required terms. `abstention_accuracy` measures unknown questions. `overall_pass_rate` requires all case conditions to hold.

Local verification on 1 December 2026: **35 tests passed**; all **13 golden cases passed**; each of the six evaluation metrics scored **100%**. The latest CI run publishes a [quality report artifact](https://github.com/AnirudhVermaCoding/rag-qa-automation-framework/actions/workflows/quality.yml). These lexical metrics are useful regression gates, but they do not measure semantic equivalence, nuanced factuality, or safety of a generative model.

## Scope and provenance

The [K11 Software Solutions AI Quality Engineer project](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer) informed the choice of testing tools and the offline quality gate concept. This repository has its own package layout, original sample domain, original cases, implementation, and reports. No source code or written tutorial material was copied from that project, so its MIT and CC BY notices are not redistributed here. Python dependencies retain their own upstream licenses.

No credentials are needed. Local `.env` files and generated reports are excluded from Git.
