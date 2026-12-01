from fastapi.testclient import TestClient

from rag_qa.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_grounded_response():
    response = client.post("/ask", json={"question": "How long are daily backups retained?"})
    assert response.status_code == 200
    assert response.json()["sources"] == ["kb-03"]
    assert "30 days" in response.json()["answer"]


def test_unknown_question_abstains():
    result = client.post("/ask", json={"question": "What is annual enterprise pricing?"}).json()
    assert result["abstained"] and result["sources"] == []


def test_rejects_invalid_payload():
    assert client.post("/ask", json={"question": ""}).status_code == 422
    assert client.post("/ask", json={"question": "x" * 501}).status_code == 422

