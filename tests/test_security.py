from __future__ import annotations

import httpx
import pytest

import webcite


def test_config_repr_never_shows_the_api_key() -> None:
    client = webcite.Webcite(api_key="webcite_secret_value", http_client=httpx.Client())
    assert "webcite_secret_value" not in repr(client._config)
    assert "base_url='https://api.webcite.co'" in repr(client._config)


@pytest.mark.parametrize(
    "url", ["http://api.webcite.co", "http://10.0.0.5:8080", "ftp://api.webcite.co"]
)
def test_plain_http_base_url_is_refused(url: str) -> None:
    with pytest.raises(webcite.WebciteError, match="must use https"):
        webcite.Webcite(api_key="k", base_url=url, http_client=httpx.Client())


@pytest.mark.parametrize(
    "url",
    [
        "https://api.webcite.co/durable",
        "http://localhost:3000",
        "http://127.0.0.1:4000",
        "http://[::1]:4000",
    ],
)
def test_https_and_localhost_base_urls_are_accepted(url: str) -> None:
    assert webcite.Webcite(api_key="k", base_url=url, http_client=httpx.Client()).base_url == url


def test_plain_http_env_base_url_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WEBCITE_API_URL", "http://webcite.internal.example")
    with pytest.raises(webcite.WebciteError, match="must use https"):
        webcite.Webcite(api_key="k", http_client=httpx.Client())
