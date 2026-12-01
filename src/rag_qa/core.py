"""Small, inspectable retrieval and extractive answer pipeline."""

import json
import re
from dataclasses import asdict, dataclass
from importlib.resources import files

STOP = {"a", "an", "and", "are", "as", "at", "be", "can", "do", "does", "for", "from", "how", "i", "in", "is", "it", "my", "of", "on", "or", "our", "the", "to", "we", "what", "when", "where", "who", "with"}
ABSTENTION = "I cannot answer that from the available documents."


def tokens(value: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", value.lower()) if word not in STOP}


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str


@dataclass(frozen=True)
class Result:
    answer: str
    sources: list[str]
    contexts: list[str]
    abstained: bool

    def to_dict(self) -> dict:
        return asdict(self)


def load_documents() -> list[Document]:
    raw = json.loads(files("rag_qa").joinpath("knowledge.json").read_text(encoding="utf-8"))
    return [Document(**item) for item in raw]


def retrieve(question: str, documents: list[Document] | None = None, limit: int = 2) -> list[Document]:
    query = tokens(question)
    documents = load_documents() if documents is None else documents
    ranked = sorted(documents, key=lambda doc: (-len(query & tokens(doc.title + " " + doc.text)), doc.id))
    return [doc for doc in ranked if query & tokens(doc.title + " " + doc.text)][:limit]


def answer(question: str, documents: list[Document] | None = None) -> Result:
    if not question.strip() or len(question) > 500:
        raise ValueError("Question must contain 1 to 500 characters")
    query = tokens(question)
    candidates = retrieve(question, documents)
    best: tuple[int, Document | None, str] = (0, None, "")
    for doc in candidates:
        for sentence in re.split(r"(?<=\.)\s+", doc.text):
            score = len(query & tokens(sentence))
            if score > best[0]:
                best = (score, doc, sentence)
    # Two content-word matches avoid a single shared term creating a fabricated answer.
    if best[0] < 2 or best[1] is None:
        return Result(ABSTENTION, [], [], True)
    return Result(best[2], [best[1].id], [best[2]], False)

