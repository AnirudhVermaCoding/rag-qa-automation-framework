"""Browser tests exercise the real server and user-visible answer flow."""

import socket
import subprocess
import sys
import time

import pytest
from playwright.sync_api import Page, expect


@pytest.fixture(scope="module")
def server_url():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen([sys.executable, "-m", "uvicorn", "rag_qa.api:app", "--host", "127.0.0.1", "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    import urllib.request
    try:
        for _ in range(100):
            try:
                with urllib.request.urlopen(url + "/health", timeout=0.5) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Test server did not start")
        yield url
    finally:
        process.terminate()
        process.wait(timeout=5)


@pytest.mark.ui
def test_browser_grounded_answer(page: Page, server_url: str):
    page.goto(server_url)
    page.get_by_label("Question").fill("How long are daily backups retained?")
    page.get_by_role("button", name="Ask").click()
    expect(page.locator("#answer")).to_contain_text("30 days")
    expect(page.locator("#sources")).to_contain_text("kb-03")


@pytest.mark.ui
def test_browser_abstention(page: Page, server_url: str):
    page.goto(server_url)
    page.get_by_label("Question").fill("What is annual enterprise pricing?")
    page.get_by_role("button", name="Ask").click()
    expect(page.locator("#answer")).to_contain_text("cannot answer")
    expect(page.locator("#sources")).to_be_empty()

