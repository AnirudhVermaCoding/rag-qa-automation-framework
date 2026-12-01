"""HTTP and browser surface for the reference application."""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from rag_qa.core import answer

app = FastAPI(title="RAG QA reference API")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.post("/ask")
def ask(payload: Question) -> dict:
    try:
        return answer(payload.question).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>RAG QA Console</title><style>body{font:16px system-ui;max-width:720px;margin:3rem auto;padding:0 1rem;color:#182337}textarea{width:100%;min-height:5rem}button{margin-top:1rem;padding:.6rem 1.2rem}section{margin-top:2rem;padding:1rem;background:#f0f4f8;border-radius:8px}</style><main><h1>RAG QA Console</h1><p>Ask about the sample operations knowledge base.</p><form id="ask-form"><label for="question">Question</label><textarea id="question" maxlength="500" required></textarea><button>Ask</button></form><section aria-live="polite"><h2>Answer</h2><p id="answer">Submit a question to see a grounded answer.</p><p id="sources"></p></section></main><script>document.querySelector('#ask-form').addEventListener('submit',async event=>{event.preventDefault();const response=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:document.querySelector('#question').value})});const data=await response.json();document.querySelector('#answer').textContent=response.ok?data.answer:'Unable to answer this question.';document.querySelector('#sources').textContent=response.ok&&data.sources.length?'Source: '+data.sources.join(', '):''})</script></html>"""

