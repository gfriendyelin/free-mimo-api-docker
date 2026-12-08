import pytest

from mimo_api.config import CONFIG
from mimo_api.login_service import save_cookie


def test_save_cookie_rejects_bare_token(monkeypatch, tmp_path):
    monkeypatch.setattr(CONFIG, "cookie", "")
    monkeypatch.setattr(CONFIG, "cookie_file", str(tmp_path / "cookies.json"))

    with pytest.raises(ValueError):
        save_cookie("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ==")


def test_save_cookie_accepts_full_header(monkeypatch, tmp_path):
    monkeypatch.setattr(CONFIG, "cookie", "")
    monkeypatch.setattr(CONFIG, "cookie_file", str(tmp_path / "cookies.json"))

    result = save_cookie("Cookie: xiaomichatbot_serviceToken=abc; userId=42")

    assert result["count"] == 2
    assert CONFIG.cookie == "xiaomichatbot_serviceToken=abc; userId=42"
    saved = (tmp_path / "cookies.json").read_text(encoding="utf-8").strip()
    assert saved == CONFIG.cookie
