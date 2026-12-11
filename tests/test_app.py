"""Streamlit app tests with the webhook call mocked."""
from unittest.mock import MagicMock, patch

import pytest
import requests
from streamlit.testing.v1 import AppTest

APP = "../app.py"


@pytest.fixture(autouse=True)
def env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.invalid/webhook/test")
    monkeypatch.setenv("N8N_WEBHOOK_TOKEN", "secret-token")
    monkeypatch.setenv("N8N_WEBHOOK_AUTH_HEADER", "X-Nova-Token")


def _ok(output: str) -> MagicMock:
    resp = MagicMock()
    resp.json.return_value = [{"output": output}]
    resp.raise_for_status.return_value = None
    return resp


def test_sends_session_id_and_auth_header() -> None:
    with patch("requests.post", return_value=_ok("hi")) as post:
        at = AppTest.from_file(APP).run()
        at.chat_input[0].set_value("hello").run()
        at.chat_input[0].set_value("again").run()
    first, second = post.call_args_list
    assert first.kwargs["headers"] == {"X-Nova-Token": "secret-token"}
    sid = first.kwargs["json"]["session_id"]
    assert sid and second.kwargs["json"]["session_id"] == sid  # stable within a session


def test_clear_conversation_starts_new_memory_session() -> None:
    with patch("requests.post", return_value=_ok("hi")) as post:
        at = AppTest.from_file(APP).run()
        at.chat_input[0].set_value("hello").run()
        at.sidebar.button[0].click().run()
        at.chat_input[0].set_value("hello").run()
    a, b = (c.kwargs["json"]["session_id"] for c in post.call_args_list)
    assert a != b


def test_http_error_shows_friendly_message() -> None:
    resp = MagicMock()
    resp.raise_for_status.side_effect = requests.HTTPError(response=MagicMock(status_code=403))
    with patch("requests.post", return_value=resp):
        at = AppTest.from_file(APP).run()
        at.chat_input[0].set_value("hello").run()
    assert "something went wrong" in at.chat_message[-1].markdown[0].value


def test_missing_token_stops_app(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("N8N_WEBHOOK_TOKEN")
    with patch("app.load_dotenv", create=True), patch("dotenv.load_dotenv"):
        at = AppTest.from_file(APP).run()
    assert at.error and "N8N_WEBHOOK_TOKEN" in at.error[0].value
