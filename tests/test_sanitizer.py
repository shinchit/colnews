import pytest

from handler import _inline_digest_styles
from sanitizer import sanitize_digest

URL = "https://example.com/a?x=1&y=2"


def test_keeps_expected_digest_html():
    digest = f'<h2>今日のトレンド</h2><p>概要</p><ul><li><a href="{URL}">記事</a> - 要約</li></ul>'

    result = sanitize_digest(digest, [URL])

    assert result == (
        "<h2>今日のトレンド</h2><p>概要</p>"
        '<ul><li><a href="https://example.com/a?x=1&amp;y=2">記事</a> - 要約</li></ul>'
    )


def test_keeps_link_when_url_is_html_escaped():
    result = sanitize_digest(f'<a href="{URL.replace("&", "&amp;")}">記事</a>', [URL])

    assert "href=" in result


@pytest.mark.parametrize(
    "payload",
    [
        "<script>alert(1)</script>",
        '<img src="https://evil.example/track.png">',
        '<form action="https://evil.example"><input name="password"></form>',
        '<iframe src="https://evil.example"></iframe>',
        "<style>body{display:none}</style>",
        '<p style="position:fixed" onclick="alert(1)">x</p>',
        '<a href="javascript:alert(1)">x</a>',
        "<!-- comment -->",
    ],
)
def test_removes_dangerous_html(payload):
    result = sanitize_digest(f"<h2>OK</h2>{payload}", [URL])

    assert "<h2>OK</h2>" in result
    for token in ("<script", "<img", "<form", "<input", "<iframe", "<style", "style=", "onclick", "javascript:", "evil", "<!--"):
        assert token not in result


def test_removes_link_not_in_articles_but_keeps_text():
    result = sanitize_digest('<a href="https://evil.example/login">再ログイン</a>', [URL])

    assert result == "<a>再ログイン</a>"


def test_rejects_unsafe_scheme_even_if_feed_contains_it():
    url = "javascript:alert(1)"

    assert "javascript" not in sanitize_digest(f'<a href="{url}">x</a>', [url])


def test_sanitized_digest_can_still_be_styled():
    result = _inline_digest_styles(sanitize_digest("<h2>見出し</h2>", []))

    assert result.startswith('<h2 style="')
