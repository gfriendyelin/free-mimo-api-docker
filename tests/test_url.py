from mimo_api.config import CONFIG
from mimo_api.mimo_client import MiMoClient


def test_url_uses_new_mimo_ph_tracker(monkeypatch):
    monkeypatch.setattr(
        CONFIG,
        "cookie",
        "mimo-mi-st_serviceToken=abc; mimo-mi-st_ph=xyz; userId=1",
    )
    client = MiMoClient()
    assert client._url("/open-apis/bot/chat").endswith("?mimo-mi-st_ph=xyz")


def test_url_uses_legacy_ph_tracker(monkeypatch):
    monkeypatch.setattr(
        CONFIG,
        "cookie",
        "xiaomichatbot_serviceToken=abc; xiaomichatbot_ph=old; userId=1",
    )
    client = MiMoClient()
    assert client._url("/open-apis/bot/chat").endswith("?xiaomichatbot_ph=old")
