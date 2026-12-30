import json
from unittest.mock import patch, MagicMock

from hotwave.core import fetch, format_text, format_markdown, HotItem
import pytest


def fake_response(payload):
    mock = MagicMock()
    mock.read.return_value = json.dumps(payload).encode()
    mock.__enter__ = lambda s: mock
    mock.__exit__ = lambda s, *a: False
    return mock


def test_fetch_parses_items():
    payload = {"items": [
        {"title": "话题一", "url": "https://example.com/1"},
        {"title": "  ", "url": "https://example.com/skip"},
        {"title": "话题二", "mobileUrl": "https://m.example.com/2"},
        "not-a-dict",
    ]}
    with patch("hotwave.core.urllib.request.urlopen", return_value=fake_response(payload)):
        items = fetch("weibo")
    assert [i.title for i in items] == ["话题一", "话题二"]
    assert items[1].url == "https://m.example.com/2"
    assert items[0].platform == "weibo"


def test_fetch_unknown_platform():
    with pytest.raises(ValueError):
        fetch("myspace")


def test_format_text_and_markdown():
    boards = {"weibo": [HotItem(1, "标题", "https://example.com", "weibo")]}
    assert "1. 标题" in format_text(boards)
    assert "[标题](https://example.com)" in format_markdown(boards)
