import time
import pytest
from unittest.mock import MagicMock
import httpx

from spyfu_mcp.client import SpyFuAPI, BASE_URL, RATE_LIMIT_SECONDS


@pytest.fixture
def fake_env(monkeypatch):
    monkeypatch.setenv("SPYFU_API_KEY", "test-key-123")
    monkeypatch.delenv("SPYFU_COUNTRY_CODE", raising=False)


def test_constructor_reads_api_key_from_env(fake_env):
    api = SpyFuAPI()
    assert api.api_key == "test-key-123"
    assert api.country_code == "US"


def test_constructor_reads_country_from_env(monkeypatch):
    monkeypatch.setenv("SPYFU_API_KEY", "k")
    monkeypatch.setenv("SPYFU_COUNTRY_CODE", "GB")
    api = SpyFuAPI()
    assert api.country_code == "GB"


def test_constructor_raises_when_api_key_missing(monkeypatch):
    monkeypatch.delenv("SPYFU_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SPYFU_API_KEY"):
        SpyFuAPI()


def test_explicit_args_override_env(monkeypatch):
    monkeypatch.setenv("SPYFU_API_KEY", "env-key")
    api = SpyFuAPI(api_key="explicit", country_code="DE")
    assert api.api_key == "explicit"
    assert api.country_code == "DE"


@pytest.fixture
def api_with_mock_client(fake_env):
    api = SpyFuAPI()
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"results": []}
    mock_resp.raise_for_status.return_value = None
    mock_client.get.return_value = mock_resp
    api._client = mock_client
    api._last_request_time = time.time()  # skip the initial rate-limit sleep
    return api, mock_client


def _called_with(mock_client):
    call = mock_client.get.call_args
    return call.args[0], call.kwargs.get("params", {})


def test_domain_stats_url_and_params(api_with_mock_client):
    api, mock = api_with_mock_client
    api.domain_stats("gyg.com")
    url, params = _called_with(mock)
    assert url == f"{BASE_URL}/domain_stats_api/v2/getAllDomainStats"
    assert params["domain"] == "gyg.com"
    assert params["api_key"] == "test-key-123"
    assert params["countryCode"] == "US"


def test_domain_stats_for_date(api_with_mock_client):
    api, mock = api_with_mock_client
    api.domain_stats_for_date("gyg.com", 3, 2026)
    url, params = _called_with(mock)
    assert url.endswith("/domain_stats_api/v2/getDomainStatsForExactDate")
    assert params["month"] == 3
    assert params["year"] == 2026


def test_ad_history(api_with_mock_client):
    api, mock = api_with_mock_client
    api.ad_history("gyg.com", starting_row=5, page_size=50)
    url, params = _called_with(mock)
    assert url.endswith("/cloud_ad_history_api/v2/domain/getDomainAdHistory")
    assert params["startingRow"] == 5
    assert params["pageSize"] == 50


def test_top_ppc_competitors(api_with_mock_client):
    api, mock = api_with_mock_client
    api.top_ppc_competitors("gyg.com")
    url, params = _called_with(mock)
    assert url.endswith("/competitors_api/v2/ppc/getTopCompetitors")
    assert params["domain"] == "gyg.com"


def test_paid_serps(api_with_mock_client):
    api, mock = api_with_mock_client
    api.paid_serps("colosseum tickets", starting_row=1, page_size=20)
    url, params = _called_with(mock)
    assert url.endswith("/serp_api/v2/ppc/getPaidSerps")
    assert params["query"] == "colosseum tickets"


def test_domain_paid_keywords(api_with_mock_client):
    api, mock = api_with_mock_client
    api.domain_paid_keywords("gyg.com")
    url, params = _called_with(mock)
    assert url.endswith("/url_api/v2/domain/getUrlKeywords")
    assert params["isOrganic"] == "false"


def test_competing_ppc_keywords(api_with_mock_client):
    api, mock = api_with_mock_client
    api.competing_ppc_keywords(["a.com", "b.com"], page_size=10)
    url, params = _called_with(mock)
    assert url.endswith("/keyword_api/v2/kombat/getCompetingPpcKeywords")
    assert params["includeDomainsCsv"] == "a.com,b.com"


def test_related_keywords(api_with_mock_client):
    api, mock = api_with_mock_client
    api.related_keywords("paris tickets")
    url, params = _called_with(mock)
    assert url.endswith("/keyword_api/v2/related/getRelatedKeywords")
    assert params["query"] == "paris tickets"


def test_most_valuable_keywords(api_with_mock_client):
    api, mock = api_with_mock_client
    api.most_valuable_keywords("viator.com")
    url, params = _called_with(mock)
    assert url.endswith("/serp_api/v2/seo/getMostValuableKeywords")


def test_historic_rankings(api_with_mock_client):
    api, mock = api_with_mock_client
    api.historic_rankings("gyg.com")
    url, params = _called_with(mock)
    assert url.endswith("/organic_history_api/v2/historic/getHistoricRankingsForDomain")


def test_country_code_override(api_with_mock_client):
    api, mock = api_with_mock_client
    api.domain_stats("gyg.com", country_code="IT")
    _, params = _called_with(mock)
    assert params["countryCode"] == "IT"


def test_http_error_returns_structured_error(fake_env):
    api = SpyFuAPI()
    api._last_request_time = time.time()
    mock_client = MagicMock()
    response = MagicMock()
    response.status_code = 403
    response.text = '{"title": "Forbidden", "detail": "bad key"}'
    response.json.return_value = {"title": "Forbidden", "detail": "bad key"}
    err = httpx.HTTPStatusError("403", request=MagicMock(), response=response)
    response.raise_for_status.side_effect = err
    mock_client.get.return_value = response
    api._client = mock_client

    result = api.domain_stats("gyg.com")
    assert "error" in result
    assert result["error"]["status"] == 403
    assert result["error"]["title"] == "Forbidden"


def test_rate_limit_sleep_invoked(fake_env, monkeypatch):
    api = SpyFuAPI()
    api._last_request_time = time.time()  # just made a request
    sleeps = []
    monkeypatch.setattr("spyfu_mcp.client.time.sleep", lambda s: sleeps.append(s))
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.json.return_value = {}
    mock_resp.raise_for_status.return_value = None
    mock_client.get.return_value = mock_resp
    api._client = mock_client

    api.domain_stats("gyg.com")
    assert len(sleeps) == 1
    assert 0 < sleeps[0] <= RATE_LIMIT_SECONDS
